import logging
import re
from datetime import datetime
from urllib.parse import quote

import httpx
from sqlalchemy.orm import Session

from app.database import SessionLocal
from app.models import ScanStatus, SoftwareInventory, SoftwareVulnerability

logger = logging.getLogger(__name__)

CIRCL_BASE_URL = "https://vulnerability.circl.lu/api"
CRITICAL_CVSS_THRESHOLD = 7.0


def _normalize_slug(value: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", value.lower()).strip("_")


def _extract_cvss(cve_data: dict) -> tuple[float | None, str | None]:
    cvss = cve_data.get("cvss")
    if isinstance(cvss, (int, float)):
        score = float(cvss)
        return score, _score_to_severity(score)

    if isinstance(cvss, dict):
        for key in ("baseScore", "score", "BaseScore"):
            if key in cvss and cvss[key] is not None:
                score = float(cvss[key])
                return score, _score_to_severity(score)

    impact = cve_data.get("impact", {})
    if isinstance(impact, dict):
        base = impact.get("baseMetricV3") or impact.get("baseMetricV2")
        if isinstance(base, dict):
            cvss_data = base.get("cvssV3") or base.get("cvssV2")
            if isinstance(cvss_data, dict) and cvss_data.get("baseScore") is not None:
                score = float(cvss_data["baseScore"])
                return score, _score_to_severity(score)

    return None, None


def _score_to_severity(score: float) -> str:
    if score >= 9.0:
        return "critical"
    if score >= 7.0:
        return "high"
    if score >= 4.0:
        return "medium"
    if score > 0:
        return "low"
    return "none"


def _version_matches(cve_data: dict, version: str) -> bool:
    version_lower = version.lower()
    searchable = " ".join(
        filter(
            None,
            [
                str(cve_data.get("summary", "")),
                str(cve_data.get("vulnerable_configuration", "")),
                str(cve_data.get("vulnerable_product", "")),
            ],
        )
    ).lower()
    return version_lower in searchable or not searchable.strip()


async def _fetch_cves(vendor: str, product: str) -> list[dict]:
    vendor_slug = _normalize_slug(vendor)
    product_slug = _normalize_slug(product)

    url = f"{CIRCL_BASE_URL}/search/{quote(vendor_slug)}/{quote(product_slug)}"
    async with httpx.AsyncClient(timeout=30.0) as client:
        response = await client.get(url)
        response.raise_for_status()
        data = response.json()

    if isinstance(data, dict):
        return list(data.values())
    if isinstance(data, list):
        return data
    return []


async def scan_software_vulnerabilities(software_id: int) -> None:
    db: Session = SessionLocal()
    try:
        software = db.query(SoftwareInventory).filter(SoftwareInventory.id == software_id).first()
        if not software:
            return

        db.query(SoftwareVulnerability).filter(
            SoftwareVulnerability.software_id == software_id
        ).delete()

        try:
            cves = await _fetch_cves(software.vendor, software.name)
        except Exception:
            logger.exception("CVE scan failed for software_id=%s", software_id)
            software.scan_status = ScanStatus.ERROR
            software.last_scanned_at = datetime.utcnow()
            db.commit()
            return

        critical_found = False
        matched_count = 0

        for cve_data in cves:
            if not isinstance(cve_data, dict):
                continue
            if not _version_matches(cve_data, software.version):
                continue

            cve_id = cve_data.get("id") or cve_data.get("cve-id")
            if not cve_id:
                continue

            cvss_score, severity = _extract_cvss(cve_data)
            if cvss_score is not None and cvss_score >= CRITICAL_CVSS_THRESHOLD:
                critical_found = True

            db.add(
                SoftwareVulnerability(
                    software_id=software_id,
                    cve_id=str(cve_id),
                    summary=cve_data.get("summary"),
                    cvss_score=cvss_score,
                    severity=severity,
                )
            )
            matched_count += 1

        software.vulnerability_count = matched_count
        software.last_scanned_at = datetime.utcnow()
        software.scan_status = (
            ScanStatus.CRITICAL if critical_found else ScanStatus.SCANNED
        )
        db.commit()
    finally:
        db.close()

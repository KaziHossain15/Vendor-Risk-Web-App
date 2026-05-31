from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.models import ScanStatus, SoftwareType


class SoftwareCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=255, examples=["Apache Tomcat"])
    vendor: str = Field(..., min_length=1, max_length=255, examples=["Apache"])
    version: str = Field(..., min_length=1, max_length=100, examples=["9.0.37"])
    software_type: SoftwareType
    description: Optional[str] = Field(None, max_length=2000)

    @field_validator("name", "vendor", "version")
    @classmethod
    def strip_whitespace(cls, value: str) -> str:
        stripped = value.strip()
        if not stripped:
            raise ValueError("Field cannot be blank or whitespace only")
        return stripped


class VulnerabilityRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    cve_id: str
    summary: Optional[str] = None
    cvss_score: Optional[float] = None
    severity: Optional[str] = None
    cached_at: datetime


class SoftwareRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    vendor: str
    version: str
    software_type: SoftwareType
    description: Optional[str] = None
    scan_status: ScanStatus
    vulnerability_count: int
    created_at: datetime
    last_scanned_at: Optional[datetime] = None
    vulnerabilities: list[VulnerabilityRead] = []


class AssetSoftwareLinkResponse(BaseModel):
    asset_id: int
    software_id: int
    message: str


class CompanyAssetRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    asset_type: str
    hostname: Optional[str] = None
    ip_address: Optional[str] = None
    created_at: datetime

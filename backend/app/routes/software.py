from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, status
from sqlalchemy.orm import Session, joinedload

from app.database import get_db
from app.models import CompanyAsset, SoftwareInventory
from app.schemas import AssetSoftwareLinkResponse, SoftwareCreate, SoftwareRead
from app.services.cve_scanner import scan_software_vulnerabilities

router = APIRouter(prefix="/software", tags=["Software Inventory"])


@router.post("", response_model=SoftwareRead, status_code=status.HTTP_201_CREATED)
async def create_software(
    payload: SoftwareCreate,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
):
    software = SoftwareInventory(
        name=payload.name,
        vendor=payload.vendor,
        version=payload.version,
        software_type=payload.software_type,
        description=payload.description,
    )
    db.add(software)
    db.commit()
    db.refresh(software)

    background_tasks.add_task(scan_software_vulnerabilities, software.id)

    return software


@router.get("", response_model=list[SoftwareRead])
def list_software(db: Session = Depends(get_db)):
    return (
        db.query(SoftwareInventory)
        .options(joinedload(SoftwareInventory.vulnerabilities))
        .order_by(SoftwareInventory.created_at.desc())
        .all()
    )


@router.delete("/{software_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_software(software_id: int, db: Session = Depends(get_db)):
    software = db.query(SoftwareInventory).filter(SoftwareInventory.id == software_id).first()
    if not software:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Software not found")
    db.delete(software)
    db.commit()

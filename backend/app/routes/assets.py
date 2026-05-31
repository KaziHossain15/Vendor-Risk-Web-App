from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import CompanyAsset, SoftwareInventory
from app.schemas import AssetSoftwareLinkResponse

router = APIRouter(prefix="/assets", tags=["Assets"])


@router.post(
    "/{asset_id}/software/{software_id}",
    response_model=AssetSoftwareLinkResponse,
    status_code=status.HTTP_201_CREATED,
)
def link_software_to_asset(
    asset_id: int,
    software_id: int,
    db: Session = Depends(get_db),
):
    asset = db.query(CompanyAsset).filter(CompanyAsset.id == asset_id).first()
    if not asset:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Asset not found")

    software = db.query(SoftwareInventory).filter(SoftwareInventory.id == software_id).first()
    if not software:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Software not found")

    if software in asset.software_packages:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Software is already linked to this asset",
        )

    asset.software_packages.append(software)
    db.commit()

    return AssetSoftwareLinkResponse(
        asset_id=asset_id,
        software_id=software_id,
        message=f"Linked '{software.name}' to asset '{asset.name}'",
    )

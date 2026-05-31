import enum
from datetime import datetime

from sqlalchemy import (
    Column,
    DateTime,
    Enum,
    Float,
    ForeignKey,
    Integer,
    String,
    Table,
    Text,
)
from sqlalchemy.orm import relationship

from app.database import Base


class SoftwareType(str, enum.Enum):
    LIBRARY = "Library"
    OPERATING_SYSTEM = "Operating System"
    APPLICATION = "Application"
    MIDDLEWARE = "Middleware"


class ScanStatus(str, enum.Enum):
    PENDING = "pending"
    SCANNED = "scanned"
    CRITICAL = "critical"
    ERROR = "error"


asset_software = Table(
    "asset_software",
    Base.metadata,
    Column("asset_id", Integer, ForeignKey("company_assets.id", ondelete="CASCADE"), primary_key=True),
    Column("software_id", Integer, ForeignKey("software_inventory.id", ondelete="CASCADE"), primary_key=True),
)


class CompanyAsset(Base):
    __tablename__ = "company_assets"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    asset_type = Column(String(100), nullable=False)
    hostname = Column(String(255), nullable=True)
    ip_address = Column(String(45), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    software_packages = relationship(
        "SoftwareInventory",
        secondary=asset_software,
        back_populates="assets",
    )


class SoftwareInventory(Base):
    __tablename__ = "software_inventory"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False, index=True)
    vendor = Column(String(255), nullable=False, index=True)
    version = Column(String(100), nullable=False)
    software_type = Column(Enum(SoftwareType), nullable=False)
    description = Column(Text, nullable=True)
    scan_status = Column(Enum(ScanStatus), default=ScanStatus.PENDING, nullable=False)
    vulnerability_count = Column(Integer, default=0, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    last_scanned_at = Column(DateTime, nullable=True)

    assets = relationship(
        "CompanyAsset",
        secondary=asset_software,
        back_populates="software_packages",
    )
    vulnerabilities = relationship(
        "SoftwareVulnerability",
        back_populates="software",
        cascade="all, delete-orphan",
    )


class SoftwareVulnerability(Base):
    __tablename__ = "software_vulnerabilities"

    id = Column(Integer, primary_key=True, index=True)
    software_id = Column(Integer, ForeignKey("software_inventory.id", ondelete="CASCADE"), nullable=False)
    cve_id = Column(String(50), nullable=False, index=True)
    summary = Column(Text, nullable=True)
    cvss_score = Column(Float, nullable=True)
    severity = Column(String(20), nullable=True)
    cached_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    software = relationship("SoftwareInventory", back_populates="vulnerabilities")

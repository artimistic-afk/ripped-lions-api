from sqlalchemy import select
from sqlalchemy.orm import Session

from packages.models import Package
from packages.serializers import PackageCreate, PackageUpdate


def list_packages(db: Session) -> list[Package]:
    """All packages, shortest first."""
    return list(db.scalars(select(Package).order_by(Package.days)))


def get_package(db: Session, package_id: int) -> Package | None:
    """One package by its number, or None if there isn't one."""
    return db.get(Package, package_id)


def name_taken(db: Session, name: str) -> bool:
    """True if a package with this name already exists."""
    return db.scalar(select(Package).where(Package.name == name)) is not None


def create_package(db: Session, data: PackageCreate) -> Package:
    """Save a new package."""
    package = Package(**data.model_dump())
    db.add(package)
    db.commit()
    db.refresh(package)
    return package


def update_package(db: Session, package: Package, data: PackageUpdate) -> Package:
    """Change only the fields the client sent."""
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(package, field, value)
    db.commit()
    db.refresh(package)
    return package
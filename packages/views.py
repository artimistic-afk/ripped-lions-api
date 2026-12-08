from fastapi import HTTPException

from config.database import DbSession
from packages import services
from packages.models import Package
from packages.serializers import PackageCreate, PackageOut, PackageUpdate


def find_or_404(db: DbSession, package_id: int) -> Package:
    """Get the package, or stop the request with 404 if there isn't one."""
    package = services.get_package(db, package_id)
    if package is None:
        raise HTTPException(status_code=404, detail="Package not found")
    return package


def list_packages(db: DbSession) -> list[PackageOut]:
    """GET /api/v1/packages: list all packages."""
    return services.list_packages(db)


def create_package(data: PackageCreate, db: DbSession) -> PackageOut:
    """POST /api/v1/packages: add a package (409 if the name is taken)."""
    if services.name_taken(db, data.name):
        raise HTTPException(status_code=409, detail="A package with this name exists")
    return services.create_package(db, data)


def get_package(package_id: int, db: DbSession) -> PackageOut:
    """GET /api/v1/packages/{package_id}: one package."""
    return find_or_404(db, package_id)


def update_package(package_id: int, data: PackageUpdate, db: DbSession) -> PackageOut:
    """PUT /api/v1/packages/{package_id}: change days, fee, name or active."""
    package = find_or_404(db, package_id)
    return services.update_package(db, package, data)
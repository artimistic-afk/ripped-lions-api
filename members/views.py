from fastapi import HTTPException

from config.database import DbSession
from members import services
from members.models import Member
from members.serializers import MemberCreate, MemberOut, MemberUpdate


def find_or_404(db: DbSession, member_id: str) -> Member:
    """Get the member, or stop the request with 404 if there isn't one."""
    member = services.get_member(db, member_id)
    if member is None:
        raise HTTPException(status_code=404, detail="Member not found")
    return member


def list_members(db: DbSession) -> list[MemberOut]:
    """GET /api/v1/members: list all members."""
    return services.list_members(db)


def create_member(data: MemberCreate, db: DbSession) -> MemberOut:
    """POST /api/v1/members: add a new member."""
    return services.create_member(db, data)


def get_member(member_id: str, db: DbSession) -> MemberOut:
    """GET /api/v1/members/{member_id}: one member's details."""
    return find_or_404(db, member_id)


def update_member(member_id: str, data: MemberUpdate, db: DbSession) -> MemberOut:
    """PUT /api/v1/members/{member_id}: change name, gender or phone."""
    member = find_or_404(db, member_id)
    return services.update_member(db, member, data)


def deactivate_member(member_id: str, db: DbSession) -> None:
    """DELETE /api/v1/members/{member_id}: deactivate (history is kept)."""
    member = find_or_404(db, member_id)
    services.deactivate_member(db, member)
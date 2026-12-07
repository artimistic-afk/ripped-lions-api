from config.database import DbSession
from members import services
from members.serializers import MemberCreate, MemberOut


def list_members(db: DbSession) -> list[MemberOut]:
    """GET /api/v1/members: list all members."""
    return services.list_members(db)


def create_member(data: MemberCreate, db: DbSession) -> MemberOut:
    """POST /api/v1/members: add a new member."""
    return services.create_member(db, data)
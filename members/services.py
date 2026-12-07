from datetime import date

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from members.models import Member
from members.serializers import MemberCreate


def clean_name(name: str) -> str:
    """'  zeeshan   ali ' -> 'Zeeshan Ali' (same rule as the gym app)."""
    return " ".join(name.split()).title()


def new_member_id(db: Session) -> str:
    """Next ID: M-101 for the first member, M-102 for the second, and so on."""
    count = db.scalar(select(func.count()).select_from(Member))
    return f"M-{101 + count}"


def list_members(db: Session) -> list[Member]:
    """All members, ordered by ID."""
    return list(db.scalars(select(Member).order_by(Member.id)))


def create_member(db: Session, data: MemberCreate) -> Member:
    """Save a new member with a cleaned name and the next free ID."""
    member = Member(
        id=new_member_id(db),
        name=clean_name(data.name),
        gender=data.gender,
        phone=data.phone,
        joined_on=date.today(),
    )
    db.add(member)
    db.commit()
    db.refresh(member)
    return member
from datetime import date

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from members.models import Member
from members.serializers import MemberCreate, MemberUpdate


def clean_name(name: str) -> str:
    """'  zeeshan   ali ' -> 'Zeeshan Ali' (same rule as the gym app)."""
    return " ".join(name.split()).title()


def new_member_id(db: Session) -> str:
    """Next ID: the highest M-number + 1 (M-101 if there are no members yet)."""
    numbers = [
        int(member_id[2:])
        for member_id in db.scalars(select(Member.id))
        if member_id.startswith("M-") and member_id[2:].isdigit()
    ]
    return f"M-{max(numbers, default=100) + 1}"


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
        joined_on=data.joined_on or date.today(),
    )
    db.add(member)
    db.commit()
    db.refresh(member)
    return member

def get_member(db: Session, member_id: str) -> Member | None:
    """Get a member by ID ("M-102", "m102", " m-102 "), or None if not found."""
    member_id = member_id.strip().upper()
    if "-" not in member_id:
        member_id = f"{member_id[0]}-{member_id[1:]}"
    return db.get(Member, member_id)

def update_member(db: Session, member: Member, data: MemberUpdate) -> Member:
    """Change only the fields the client sent."""
    changes = data.model_dump(exclude_unset=True)
    if "name" in changes:
        changes["name"] = clean_name(changes["name"])
    for field, value in changes.items():
        setattr(member, field, value)
    db.commit()
    db.refresh(member)
    return member


def deactivate_member(db: Session, member: Member) -> None:
    """Mark a member as inactive. The row and its history are kept."""
    member.is_active = False
    db.commit()
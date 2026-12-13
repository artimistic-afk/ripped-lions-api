from datetime import date, timedelta

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from members.models import Member
from packages.models import Package
from payments.models import Payment
from payments.serializers import PaymentCreate, PaymentUpdate


def receipt_taken(db: Session, receipt_no: int) -> bool:
    """True if this receipt number has already been entered."""
    query = select(Payment).where(Payment.receipt_no == receipt_no)
    return db.scalar(query) is not None

def next_receipt_no(db: Session) -> int:
    """The highest receipt number so far + 1: a suggestion for the next receipt."""
    highest = db.scalar(select(func.max(Payment.receipt_no)))
    return (highest or 0) + 1

def create_payment(
    db: Session, member: Member, package: Package, data: PaymentCreate
) -> Payment:
    """Save a receipt. The end date comes from the package's number of days."""
    start = data.start_date or date.today()
    payment = Payment(
        receipt_no=data.receipt_no,
        member_id=member.id,
        package_id=package.id,
        fee=data.fee or package.default_fee,
        start_date=start,
        end_date=start + timedelta(days=package.days),
        reg_fee_paid=data.reg_fee_paid,
        mode=data.mode,
        status=data.status,
    )
    member.is_active = True  # a returning member who pays is active again
    db.add(payment)
    db.commit()
    db.refresh(payment)
    return payment


def month_bounds(month: str) -> tuple[date, date]:
    """'2026-11' -> (1 Nov 2026, 1 Dec 2026): the first day and the next month's."""
    year, number = int(month[:4]), int(month[5:])
    first = date(year, number, 1)
    after = date(year + 1, 1, 1) if number == 12 else date(year, number + 1, 1)
    return first, after


def list_payments(
    db: Session, month: str | None = None, member_id: str | None = None
) -> list[Payment]:
    """Payments, newest first. Optionally only one month's, or one member's."""
    query = select(Payment).order_by(Payment.start_date.desc(), Payment.id.desc())
    if month is not None:
        first, after = month_bounds(month)
        query = query.where(Payment.start_date >= first, Payment.start_date < after)
    if member_id is not None:
        query = query.where(Payment.member_id == member_id)
    return list(db.scalars(query))


def get_payment(db: Session, payment_id: int) -> Payment | None:
    """One payment by its number, or None if there isn't one."""
    return db.get(Payment, payment_id)


def update_payment(db: Session, payment: Payment, data: PaymentUpdate) -> Payment:
    """Correct only the fields the client sent."""
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(payment, field, value)
    db.commit()
    db.refresh(payment)
    return payment


def delete_payment(db: Session, payment: Payment) -> None:
    """Remove a wrongly entered receipt."""
    db.delete(payment)
    db.commit()


def membership_status(latest: Payment | None, today: date | None = None) -> str:
    """Active, Fees Pending or Not Active, from the member's latest payment."""
    today = today or date.today()
    if latest is None:
        return "No payments yet"
    if latest.status != "Paid":
        return "Not Active"
    if latest.end_date < today:
        return "Fees Pending"
    return "Active"
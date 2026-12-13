from fastapi import HTTPException

from config.database import DbSession
from config.validators import MonthQuery
from members.services import get_member
from packages.services import get_package
from payments import services
from payments.models import Payment
from payments.serializers import (
    MemberStatus,
    PaymentCreate,
    PaymentOut,
    PaymentUpdate,
)


def find_or_404(db: DbSession, payment_id: int) -> Payment:
    """Get the payment, or stop the request with 404 if there isn't one."""
    payment = services.get_payment(db, payment_id)
    if payment is None:
        raise HTTPException(status_code=404, detail="Payment not found")
    return payment


def record_payment(data: PaymentCreate, db: DbSession) -> PaymentOut:
    """POST /api/v1/payments: enter a receipt from the receipt book."""
    if services.receipt_taken(db, data.receipt_no):
        raise HTTPException(status_code=409, detail="This receipt number exists")
    member = get_member(db, data.member_id)
    if member is None:
        raise HTTPException(status_code=404, detail="Member not found")
    package = get_package(db, data.package_id)
    if package is None:
        raise HTTPException(status_code=404, detail="Package not found")
    if not package.is_active:
        raise HTTPException(status_code=400, detail="This package is not offered")
    return services.create_payment(db, member, package, data)

def next_receipt(db: DbSession) -> dict:
    """GET /api/v1/payments/next-receipt: a suggested number for a new receipt."""
    return {"receipt_no": services.next_receipt_no(db)}

def list_payments(
    db: DbSession, month: MonthQuery = None, member_id: str | None = None
) -> list[PaymentOut]:
    """GET /api/v1/payments?month=2026-11&member_id=M-101: list payments."""
    if member_id is not None:
        member = get_member(db, member_id)
        member_id = member.id if member else member_id
    return services.list_payments(db, month, member_id)


def get_payment(payment_id: int, db: DbSession) -> PaymentOut:
    """GET /api/v1/payments/{payment_id}: one payment."""
    return find_or_404(db, payment_id)


def update_payment(payment_id: int, data: PaymentUpdate, db: DbSession) -> PaymentOut:
    """PUT /api/v1/payments/{payment_id}: correct fee, status, mode or reg fee."""
    payment = find_or_404(db, payment_id)
    return services.update_payment(db, payment, data)


def delete_payment(payment_id: int, db: DbSession) -> None:
    """DELETE /api/v1/payments/{payment_id}: remove a wrong receipt."""
    payment = find_or_404(db, payment_id)
    services.delete_payment(db, payment)


def member_status(member_id: str, db: DbSession) -> MemberStatus:
    """GET /api/v1/payments/status/{member_id}: status and payment history."""
    member = get_member(db, member_id)
    if member is None:
        raise HTTPException(status_code=404, detail="Member not found")
    history = services.list_payments(db, member_id=member.id)
    latest = history[0] if history else None
    return MemberStatus(
        member_id=member.id,
        status=services.membership_status(latest),
        current_period_ends=latest.end_date if latest else None,
        payments=history,
    )
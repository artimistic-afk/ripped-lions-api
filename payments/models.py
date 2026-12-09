from datetime import date

from sqlalchemy import CheckConstraint, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column

from config.database import Base


class Payment(Base):
    """One receipt from the receipt book = one row in the payments table."""

    __tablename__ = "payments"
    __table_args__ = (CheckConstraint("fee > 0", name="payment_fee_positive"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    receipt_no: Mapped[int] = mapped_column(unique=True)
    member_id: Mapped[str] = mapped_column(ForeignKey("members.id"))
    package_id: Mapped[int] = mapped_column(ForeignKey("packages.id"))
    fee: Mapped[int]
    start_date: Mapped[date]
    end_date: Mapped[date]
    reg_fee_paid: Mapped[bool] = mapped_column(default=False)
    mode: Mapped[str] = mapped_column(String(10))
    status: Mapped[str] = mapped_column(String(10))
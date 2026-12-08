from datetime import date

from sqlalchemy import CheckConstraint, String
from sqlalchemy.orm import Mapped, mapped_column

from config.database import Base


class Expense(Base):
    """One gym expense for one month = one row in the expenses table."""

    __tablename__ = "expenses"
    __table_args__ = (CheckConstraint("amount > 0", name="expense_amount_positive"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    month: Mapped[str] = mapped_column(String(7))
    category: Mapped[str] = mapped_column(String(20))
    amount: Mapped[int]
    note: Mapped[str | None] = mapped_column(String(200))
    entered_on: Mapped[date]
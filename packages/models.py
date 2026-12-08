from sqlalchemy import CheckConstraint, String
from sqlalchemy.orm import Mapped, mapped_column

from config.database import Base


class Package(Base):
    """One membership plan, e.g. Monthly = 30 days."""

    __tablename__ = "packages"
    __table_args__ = (
        CheckConstraint("days > 0", name="package_days_positive"),
        CheckConstraint("default_fee > 0", name="package_fee_positive"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(30), unique=True)
    days: Mapped[int]
    default_fee: Mapped[int]
    is_active: Mapped[bool] = mapped_column(default=True)
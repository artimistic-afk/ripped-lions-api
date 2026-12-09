from datetime import date

from sqlalchemy import CheckConstraint, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column

from config.database import Base


class SupplementProduct(Base):
    """A supplement the gym sells by the scoop, e.g. Creatine at PKR 250."""

    __tablename__ = "Supplement_Products"
    __table_args__ = (CheckConstraint("price_per_scoop > 0", name="price_positive"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(50), unique=True)
    price_per_scoop: Mapped[int]
    is_active: Mapped[bool] = mapped_column(default=True)


class SupplementSale(Base):
    """One sale: how many scoops of which product, on which day."""

    __tablename__ = "Supplement_Sales"
    __table_args__ = (CheckConstraint("scoops > 0", name="scoops_positive"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    product_id: Mapped[int] = mapped_column(ForeignKey("Supplement_Products.id"))
    sale_date: Mapped[date]
    scoops: Mapped[int]
    price_per_scoop: Mapped[int]
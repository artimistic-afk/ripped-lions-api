from datetime import date

from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column
from config.database import Base

class Member(Base):
    __tablename__ = "members"

    id: Mapped [str] = mapped_column(String(10), primary_key = True)
    name: Mapped [str] = mapped_column(String(100))
    gender: Mapped [str] = mapped_column(String(10))
    phone: Mapped [str | None] = mapped_column(String(15))
    joined_on: Mapped[date]
    is_active: Mapped[bool] = mapped_column(default=True)
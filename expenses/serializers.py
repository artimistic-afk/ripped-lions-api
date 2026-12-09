from datetime import date
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field
from config.validators import MONTH_PATTERN

Category = Literal["Rent", "Electricity", "Salary", "Other"]


class ExpenseCreate(BaseModel):
    """What the client must send to add an expense."""

    month: str = Field(pattern=MONTH_PATTERN, examples=["2026-11"])
    category: Category
    amount: int = Field(gt=0)
    note: str | None = Field(default=None, max_length=200)


class ExpenseUpdate(BaseModel):
    """What the client may change. Send only the fields that change."""

    month: str | None = Field(default=None, pattern=MONTH_PATTERN)
    category: Category | None = None
    amount: int | None = Field(default=None, gt=0)
    note: str | None = Field(default=None, max_length=200)


class ExpenseOut(BaseModel):
    """What the API sends back for an expense."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    month: str
    category: str
    amount: int
    note: str | None
    entered_on: date
from datetime import date
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

Mode = Literal["Cash", "Online"]
Status = Literal["Paid", "Unpaid", "Pending"]


class PaymentCreate(BaseModel):
    """One receipt. Leave out fee to use the package's price, start_date for today."""

    receipt_no: int = Field(gt=0, examples=[1043])
    member_id: str = Field(examples=["M-101"])
    package_id: int = Field(examples=[1])
    fee: int | None = Field(default=None, gt=0)
    start_date: date | None = None
    reg_fee_paid: bool = False
    mode: Mode = "Cash"
    status: Status = "Paid"


class PaymentUpdate(BaseModel):
    """What may be corrected later. Send only the fields that change."""

    fee: int | None = Field(default=None, gt=0)
    reg_fee_paid: bool | None = None
    mode: Mode | None = None
    status: Status | None = None


class PaymentOut(BaseModel):
    """What the API sends back for a payment."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    receipt_no: int
    member_id: str
    package_id: int
    fee: int
    start_date: date
    end_date: date
    reg_fee_paid: bool
    mode: str
    status: str


class MemberStatus(BaseModel):
    """A member's current status, worked out from their latest payment."""

    member_id: str
    status: str
    current_period_ends: date | None
    payments: list[PaymentOut]
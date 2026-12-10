from datetime import date
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

class MemberCreate(BaseModel):
    """What the client must send to create a new member"""

    name: str = Field(min_length=2, max_length=100)
    gender: Literal["Male", "Female"]
    phone: str | None = Field(default=None, pattern=r"^03\d{2}-?\d{7}$")
    joined_on: date | None = None



class MemberOut(BaseModel):
    """What the API sends back for a member"""

    model_config = ConfigDict(from_attributes=True)

    id: str
    name: str
    gender: Literal["Male", "Female"]
    phone: str | None
    joined_on: date
    is_active: bool

class MemberUpdate(BaseModel):
    """What the client may change. Every field is optional: send only what changes."""

    name: str | None = Field(default=None, min_length=2, max_length=100)
    gender: Literal["Male", "Female"] | None = None
    phone: str | None = Field(default=None, pattern=r"^03\d{2}-?\d{7}$")
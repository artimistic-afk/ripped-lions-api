from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

Role = Literal["owner", "staff"]


class UserCreate(BaseModel):
    username: str = Field(pattern=r"^[a-z0-9_]{3,30}$", examples=["ahmed"])
    full_name: str = Field(min_length=2, max_length=100)
    password: str = Field(min_length=8, max_length=72)
    role: Role = "staff"


class UserUpdate(BaseModel):
    full_name: str | None = Field(default=None, min_length=2, max_length=100)
    password: str | None = Field(default=None, min_length=8, max_length=72)
    role: Role | None = None
    is_active: bool | None = None


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    username: str
    full_name: str
    role: str
    is_active: bool


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
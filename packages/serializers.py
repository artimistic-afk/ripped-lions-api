from pydantic import BaseModel, ConfigDict, Field


class PackageCreate(BaseModel):
    """What the client must send to add a package."""

    name: str = Field(min_length=2, max_length=30, examples=["Monthly"])
    days: int = Field(gt=0, examples=[30])
    default_fee: int = Field(gt=0, examples=[3000])


class PackageUpdate(BaseModel):
    """What the client may change. Send only the fields that change."""

    name: str | None = Field(default=None, min_length=2, max_length=30)
    days: int | None = Field(default=None, gt=0)
    default_fee: int | None = Field(default=None, gt=0)
    is_active: bool | None = None


class PackageOut(BaseModel):
    """What the API sends back for a package."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    days: int
    default_fee: int
    is_active: bool
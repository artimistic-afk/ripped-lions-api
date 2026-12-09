from datetime import date

from pydantic import BaseModel, ConfigDict, Field


class ProductCreate(BaseModel):
    """What the client must send to add a product."""

    name: str = Field(min_length=2, max_length=50, examples=["Creatine"])
    price_per_scoop: int = Field(gt=0, examples=[250])


class ProductUpdate(BaseModel):
    """What the client may change. Send only the fields that change."""

    name: str | None = Field(default=None, min_length=2, max_length=50)
    price_per_scoop: int | None = Field(default=None, gt=0)
    is_active: bool | None = None


class ProductOut(BaseModel):
    """What the API sends back for a product."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    price_per_scoop: int
    is_active: bool


class SaleCreate(BaseModel):
    """What the client must send to record a sale. The price comes from the product."""

    product_id: int
    scoops: int = Field(gt=0, examples=[1])
    sale_date: date | None = None


class SaleOut(BaseModel):
    """What the API sends back for a sale, including the total."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    product_id: int
    sale_date: date
    scoops: int
    price_per_scoop: int
    total: int
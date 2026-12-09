from fastapi import HTTPException

from config.database import DbSession
from config.validators import MonthQuery
from supplements import services
from supplements.models import SupplementProduct
from supplements.serializers import (
    ProductCreate,
    ProductOut,
    ProductUpdate,
    SaleCreate,
    SaleOut,
)


def find_product_or_404(db: DbSession, product_id: int) -> SupplementProduct:
    """Get the product, or stop the request with 404 if there isn't one."""
    product = services.get_product(db, product_id)
    if product is None:
        raise HTTPException(status_code=404, detail="Product not found")
    return product


def list_products(db: DbSession) -> list[ProductOut]:
    """GET /api/v1/supplements/products: all products."""
    return services.list_products(db)


def create_product(data: ProductCreate, db: DbSession) -> ProductOut:
    """POST /api/v1/supplements/products: add a product (409 if the name exists)."""
    if services.product_name_taken(db, data.name):
        raise HTTPException(status_code=409, detail="A product with this name exists")
    return services.create_product(db, data)


def update_product(product_id: int, data: ProductUpdate, db: DbSession) -> ProductOut:
    """PUT /api/v1/supplements/products/{product_id}: change price, name or active."""
    product = find_product_or_404(db, product_id)
    return services.update_product(db, product, data)


def list_sales(db: DbSession, month: MonthQuery = None) -> list[SaleOut]:
    """GET /api/v1/supplements/sales?month=2026-12: sales with totals."""
    return services.list_sales(db, month)


def record_sale(data: SaleCreate, db: DbSession) -> SaleOut:
    """POST /api/v1/supplements/sales: record a sale (uses the product's price)."""
    product = find_product_or_404(db, data.product_id)
    if not product.is_active:
        raise HTTPException(status_code=400, detail="This product is not sold anymore")
    return services.record_sale(db, product, data)


def delete_sale(sale_id: int, db: DbSession) -> None:
    """DELETE /api/v1/supplements/sales/{sale_id}: remove a wrong sale."""
    sale = services.get_sale(db, sale_id)
    if sale is None:
        raise HTTPException(status_code=404, detail="Sale not found")
    services.delete_sale(db, sale)
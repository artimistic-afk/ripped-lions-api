from datetime import date

from sqlalchemy import select
from sqlalchemy.orm import Session

from supplements.models import SupplementProduct, SupplementSale
from supplements.serializers import ProductCreate, ProductUpdate, SaleCreate


def list_products(db: Session) -> list[SupplementProduct]:
    """All products, by name."""
    return list(db.scalars(select(SupplementProduct).order_by(SupplementProduct.name)))


def get_product(db: Session, product_id: int) -> SupplementProduct | None:
    """One product by its number, or None if there isn't one."""
    return db.get(SupplementProduct, product_id)


def product_name_taken(db: Session, name: str) -> bool:
    """True if a product with this name already exists."""
    query = select(SupplementProduct).where(SupplementProduct.name == name)
    return db.scalar(query) is not None


def create_product(db: Session, data: ProductCreate) -> SupplementProduct:
    """Save a new product."""
    product = SupplementProduct(**data.model_dump())
    db.add(product)
    db.commit()
    db.refresh(product)
    return product


def update_product(
    db: Session, product: SupplementProduct, data: ProductUpdate
) -> SupplementProduct:
    """Change only the fields the client sent."""
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(product, field, value)
    db.commit()
    db.refresh(product)
    return product


def with_total(sale: SupplementSale) -> dict:
    """A sale as a dict, plus its total (scoops x price)."""
    return {
        "id": sale.id,
        "product_id": sale.product_id,
        "sale_date": sale.sale_date,
        "scoops": sale.scoops,
        "price_per_scoop": sale.price_per_scoop,
        "total": sale.scoops * sale.price_per_scoop,
    }


def list_sales(db: Session, month: str | None = None) -> list[dict]:
    """All sales (or one month's, e.g. "2026-12"), newest first, with totals."""
    query = select(SupplementSale).order_by(SupplementSale.sale_date.desc())
    sales = db.scalars(query)
    if month is not None:
        sales = [s for s in sales if s.sale_date.isoformat().startswith(month)]
    return [with_total(s) for s in sales]


def record_sale(db: Session, product: SupplementProduct, data: SaleCreate) -> dict:
    """Save a sale, copying today's price so old sales keep their old price."""
    sale = SupplementSale(
        product_id=product.id,
        scoops=data.scoops,
        sale_date=data.sale_date or date.today(),
        price_per_scoop=product.price_per_scoop,
    )
    db.add(sale)
    db.commit()
    db.refresh(sale)
    return with_total(sale)


def get_sale(db: Session, sale_id: int) -> SupplementSale | None:
    """One sale by its number, or None if there isn't one."""
    return db.get(SupplementSale, sale_id)


def delete_sale(db: Session, sale: SupplementSale) -> None:
    """Remove a wrongly entered sale."""
    db.delete(sale)
    db.commit()
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.tax_rate import TaxRate


def get_tax_rate(db: Session, tax_rate_id: int) -> TaxRate | None:
    return db.get(TaxRate, tax_rate_id)


def list_tax_rates(db: Session, active_only: bool = True) -> list[TaxRate]:
    stmt = select(TaxRate)
    if active_only:
        stmt = stmt.where(TaxRate.is_active.is_(True))
    return list(db.scalars(stmt.order_by(TaxRate.rate_percent)))

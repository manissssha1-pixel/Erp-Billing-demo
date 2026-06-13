from datetime import date

from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload

from app.models.invoice import Invoice


def get_invoice(db: Session, invoice_id: int) -> Invoice | None:
    stmt = (
        select(Invoice)
        .where(Invoice.id == invoice_id)
        .options(selectinload(Invoice.items))
    )
    return db.scalar(stmt)


def list_invoices(
    db: Session,
    *,
    status: str | None = None,
    customer_id: int | None = None,
    created_by: int | None = None,
    skip: int = 0,
    limit: int = 100,
) -> list[Invoice]:
    stmt = select(Invoice)
    if status:
        stmt = stmt.where(Invoice.status == status)
    if customer_id:
        stmt = stmt.where(Invoice.customer_id == customer_id)
    if created_by:
        stmt = stmt.where(Invoice.created_by == created_by)
    stmt = stmt.order_by(Invoice.created_at.desc()).offset(skip).limit(limit)
    return list(db.scalars(stmt))


def count_invoices_for_year(db: Session, year: int) -> int:
    """Count invoices whose invoice_date falls within the given calendar year.

    Used to generate the next sequence number for invoice numbering.
    """
    stmt = select(func.count(Invoice.id)).where(
        Invoice.invoice_date >= date(year, 1, 1),
        Invoice.invoice_date <= date(year, 12, 31),
    )
    return db.scalar(stmt) or 0


def save_invoice(db: Session, invoice: Invoice) -> Invoice:
    db.add(invoice)
    db.commit()
    db.refresh(invoice)
    return invoice


def delete_invoice(db: Session, invoice: Invoice) -> None:
    db.delete(invoice)
    db.commit()

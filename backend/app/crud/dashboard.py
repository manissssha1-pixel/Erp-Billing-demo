from decimal import Decimal

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.constants import InvoiceStatus
from app.models.invoice import Invoice

# Statuses considered "recognized" revenue (i.e. the invoice has been
# approved and is therefore a confirmed billing, regardless of payment state).
REVENUE_STATUSES = (InvoiceStatus.APPROVED, InvoiceStatus.PARTIALLY_PAID, InvoiceStatus.PAID)


def count_invoices(db: Session) -> int:
    return db.scalar(select(func.count(Invoice.id))) or 0


def count_invoices_by_status(db: Session, status: str) -> int:
    stmt = select(func.count(Invoice.id)).where(Invoice.status == status)
    return db.scalar(stmt) or 0


def sum_total_amount(db: Session, statuses: tuple[str, ...] = REVENUE_STATUSES) -> Decimal:
    stmt = select(func.coalesce(func.sum(Invoice.total_amount), 0)).where(Invoice.status.in_(statuses))
    return Decimal(str(db.scalar(stmt) or 0))


def sum_outstanding_amount(db: Session) -> Decimal:
    stmt = select(func.coalesce(func.sum(Invoice.outstanding_amount), 0)).where(
        Invoice.status.in_((InvoiceStatus.APPROVED, InvoiceStatus.PARTIALLY_PAID))
    )
    return Decimal(str(db.scalar(stmt) or 0))


def monthly_revenue(db: Session, months: int = 12) -> list[tuple[str, Decimal]]:
    """Sum of `total_amount` for revenue-recognized invoices, grouped by
    `YYYY-MM` of `invoice_date`, for the most recent `months` months that
    have at least one matching invoice."""
    month_expr = func.to_char(Invoice.invoice_date, "YYYY-MM")
    stmt = (
        select(month_expr.label("month"), func.coalesce(func.sum(Invoice.total_amount), 0))
        .where(Invoice.status.in_(REVENUE_STATUSES))
        .group_by(month_expr)
        .order_by(month_expr.desc())
        .limit(months)
    )
    rows = db.execute(stmt).all()
    return [(row[0], Decimal(str(row[1]))) for row in reversed(rows)]

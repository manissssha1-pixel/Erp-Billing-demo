from sqlalchemy.orm import Session

from app.constants import InvoiceStatus
from app.crud.dashboard import (
    count_invoices,
    count_invoices_by_status,
    monthly_revenue,
    sum_outstanding_amount,
    sum_total_amount,
)
from app.schemas.dashboard import DashboardSummary, MonthlyRevenuePoint


def get_dashboard_summary(db: Session) -> DashboardSummary:
    return DashboardSummary(
        total_invoices=count_invoices(db),
        total_revenue=float(sum_total_amount(db)),
        pending_invoices=count_invoices_by_status(db, InvoiceStatus.PENDING_APPROVAL),
        paid_invoices=count_invoices_by_status(db, InvoiceStatus.PAID),
        outstanding_amount=float(sum_outstanding_amount(db)),
    )


def get_monthly_revenue(db: Session, months: int = 12) -> list[MonthlyRevenuePoint]:
    return [
        MonthlyRevenuePoint(month=month, revenue=float(revenue))
        for month, revenue in monthly_revenue(db, months)
    ]

from pydantic import BaseModel


class DashboardSummary(BaseModel):
    total_invoices: int
    total_revenue: float
    pending_invoices: int
    paid_invoices: int
    outstanding_amount: float


class MonthlyRevenuePoint(BaseModel):
    month: str  # e.g. "2026-01"
    revenue: float

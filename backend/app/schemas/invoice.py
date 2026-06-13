from datetime import date, datetime

from pydantic import BaseModel, Field

from app.constants import InvoiceStatus


# ── Invoice Items ────────────────────────────────────────────────────────

class InvoiceItemCreate(BaseModel):
    description: str = Field(min_length=1, max_length=255)
    quantity: float = Field(gt=0)
    unit_price: float = Field(ge=0)
    discount_percent: float = Field(default=0, ge=0, le=100)
    tax_rate_id: int | None = None


class InvoiceItemOut(BaseModel):
    id: int
    description: str
    quantity: float
    unit_price: float
    discount_percent: float
    tax_rate_id: int | None
    tax_percent: float
    line_subtotal: float
    line_tax_amount: float
    line_total: float

    model_config = {"from_attributes": True}


# ── Invoices ─────────────────────────────────────────────────────────────

class InvoiceCreate(BaseModel):
    customer_id: int
    invoice_date: date = Field(default_factory=date.today)
    due_date: date | None = None
    discount_amount: float = Field(default=0, ge=0)
    notes: str | None = None
    items: list[InvoiceItemCreate] = Field(min_length=1)


class InvoiceUpdate(BaseModel):
    customer_id: int | None = None
    invoice_date: date | None = None
    due_date: date | None = None
    discount_amount: float | None = Field(default=None, ge=0)
    notes: str | None = None
    items: list[InvoiceItemCreate] | None = Field(default=None, min_length=1)


class InvoiceStatusUpdate(BaseModel):
    status: str = Field(description=f"One of: {', '.join(InvoiceStatus.ALL)}")
    notes: str | None = Field(default=None, description="Optional reason, e.g. for rejection")


class InvoiceOut(BaseModel):
    id: int
    invoice_number: str
    customer_id: int
    status: str
    invoice_date: date
    due_date: date | None
    subtotal: float
    discount_amount: float
    tax_amount: float
    total_amount: float
    paid_amount: float
    outstanding_amount: float
    notes: str | None
    created_by: int
    approved_by: int | None
    approved_at: datetime | None
    created_at: datetime
    updated_at: datetime
    items: list[InvoiceItemOut] = []

    model_config = {"from_attributes": True}


class InvoiceListItem(BaseModel):
    """Lightweight representation for list views."""
    id: int
    invoice_number: str
    customer_id: int
    status: str
    invoice_date: date
    due_date: date | None
    total_amount: float
    paid_amount: float
    outstanding_amount: float

    model_config = {"from_attributes": True}

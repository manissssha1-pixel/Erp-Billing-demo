from datetime import date, datetime

from pydantic import BaseModel, Field

from app.constants import PaymentMethod


class PaymentCreate(BaseModel):
    amount: float = Field(gt=0)
    payment_date: date = Field(default_factory=date.today)
    payment_method: str = Field(description=f"One of: {', '.join(PaymentMethod.ALL)}")
    reference_number: str | None = Field(default=None, max_length=100)
    notes: str | None = None


class PaymentOut(BaseModel):
    id: int
    invoice_id: int
    amount: float
    payment_date: date
    payment_method: str
    reference_number: str | None
    notes: str | None
    recorded_by: int
    created_at: datetime

    model_config = {"from_attributes": True}

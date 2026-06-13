from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.payment import Payment


def list_payments_for_invoice(db: Session, invoice_id: int) -> list[Payment]:
    stmt = (
        select(Payment)
        .where(Payment.invoice_id == invoice_id)
        .order_by(Payment.payment_date.desc(), Payment.id.desc())
    )
    return list(db.scalars(stmt))


def create_payment(db: Session, payment: Payment) -> Payment:
    db.add(payment)
    db.commit()
    db.refresh(payment)
    return payment

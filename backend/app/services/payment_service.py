"""
Payment recording and the resulting invoice status updates.

An invoice can only receive payments once it has been approved. Recording a
payment updates `paid_amount` / `outstanding_amount` and moves the invoice to
`partially_paid` or `paid` depending on the remaining balance.
"""
from decimal import Decimal

from sqlalchemy.orm import Session

from app.constants import AuditAction, InvoiceStatus, PaymentMethod
from app.crud.invoice import save_invoice
from app.crud.payment import create_payment, list_payments_for_invoice
from app.models.invoice import Invoice
from app.models.payment import Payment
from app.models.user import User
from app.schemas.payment import PaymentCreate
from app.services.audit_service import log_action
from app.services.billing_calculations import recalculate_invoice_totals
from app.services.exceptions import InvalidStatusTransitionError, ValidationError

_PAYABLE_STATUSES = {InvoiceStatus.APPROVED, InvoiceStatus.PARTIALLY_PAID}


def record_payment(db: Session, invoice: Invoice, data: PaymentCreate, current_user: User) -> Payment:
    if invoice.status not in _PAYABLE_STATUSES:
        raise InvalidStatusTransitionError(
            f"Cannot record a payment for an invoice in status '{invoice.status}'"
        )

    if data.payment_method not in PaymentMethod.ALL:
        raise ValidationError(f"Unknown payment_method: {data.payment_method}")

    amount = Decimal(str(data.amount))
    outstanding = Decimal(str(invoice.outstanding_amount))
    if amount > outstanding:
        raise ValidationError(
            f"Payment amount ({amount}) exceeds outstanding balance ({outstanding})"
        )

    payment = Payment(
        invoice_id=invoice.id,
        amount=data.amount,
        payment_date=data.payment_date,
        payment_method=data.payment_method,
        reference_number=data.reference_number,
        notes=data.notes,
        recorded_by=current_user.id,
    )
    payment = create_payment(db, payment)

    invoice.paid_amount = Decimal(str(invoice.paid_amount or 0)) + amount
    recalculate_invoice_totals(invoice)
    invoice.status = (
        InvoiceStatus.PAID if invoice.outstanding_amount == 0 else InvoiceStatus.PARTIALLY_PAID
    )
    save_invoice(db, invoice)

    log_action(
        db,
        user_id=current_user.id,
        action=AuditAction.RECORD_PAYMENT,
        entity_type="invoice",
        entity_id=invoice.id,
        details={"amount": float(amount), "payment_method": data.payment_method, "new_status": invoice.status},
    )
    return payment


def get_payment_history(db: Session, invoice: Invoice) -> list[Payment]:
    return list_payments_for_invoice(db, invoice.id)

"""
Invoice business logic: creation, editing, status transitions.

Permission checks for *role* (e.g. "only Finance/Admin may approve") are
enforced at the router layer via `require_roles`. This service additionally
enforces *state* rules (e.g. "only draft invoices may be edited") and
*ownership* rules (e.g. "Employees may only edit their own drafts").
"""
from sqlalchemy.orm import Session

from app.constants import AuditAction, InvoiceStatus, UserRole
from app.crud.customer import get_customer
from app.crud.invoice import delete_invoice as crud_delete_invoice
from app.crud.invoice import get_invoice, list_invoices, save_invoice
from app.crud.tax_rate import get_tax_rate
from app.models.invoice import Invoice
from app.models.user import User
from app.schemas.invoice import InvoiceCreate, InvoiceStatusUpdate, InvoiceUpdate
from app.services.audit_service import log_action
from app.services.billing_calculations import build_invoice_item, recalculate_invoice_totals
from app.services.invoice_numbering import generate_invoice_number
from app.services.exceptions import (
    InvalidStatusTransitionError,
    NotFoundError,
    ValidationError,
)

# Statuses in which an invoice's header/items can still be edited.
_EDITABLE_STATUSES = {InvoiceStatus.DRAFT, InvoiceStatus.REJECTED}

# Valid status transitions: current -> {allowed next states}
_TRANSITIONS: dict[str, set[str]] = {
    InvoiceStatus.DRAFT: {InvoiceStatus.PENDING_APPROVAL},
    InvoiceStatus.PENDING_APPROVAL: {InvoiceStatus.APPROVED, InvoiceStatus.REJECTED},
    InvoiceStatus.REJECTED: {InvoiceStatus.PENDING_APPROVAL},
    InvoiceStatus.APPROVED: set(),  # transitions to partially_paid/paid happen via payment_service
    InvoiceStatus.PARTIALLY_PAID: set(),
    InvoiceStatus.PAID: set(),
}


def get_invoice_or_404(db: Session, invoice_id: int) -> Invoice:
    invoice = get_invoice(db, invoice_id)
    if invoice is None:
        raise NotFoundError(f"Invoice {invoice_id} not found")
    return invoice


def _resolve_tax_percent(db: Session, tax_rate_id: int | None) -> float:
    if tax_rate_id is None:
        return 0.0
    tax_rate = get_tax_rate(db, tax_rate_id)
    if tax_rate is None:
        raise ValidationError(f"Unknown tax_rate_id: {tax_rate_id}")
    return float(tax_rate.rate_percent)


def _build_items(db: Session, items_data):
    items = []
    for item_data in items_data:
        tax_percent = _resolve_tax_percent(db, item_data.tax_rate_id)
        items.append(build_invoice_item(item_data, tax_percent))
    return items


def _assert_can_modify(invoice: Invoice, current_user: User) -> None:
    if invoice.status not in _EDITABLE_STATUSES:
        raise InvalidStatusTransitionError(
            f"Invoice in status '{invoice.status}' cannot be edited"
        )
    is_owner = invoice.created_by == current_user.id
    is_privileged = current_user.role.name in UserRole.APPROVER_ROLES
    if not (is_owner or is_privileged):
        raise InvalidStatusTransitionError("You do not have permission to edit this invoice")


# ── Create ───────────────────────────────────────────────────────────────

def create_invoice(db: Session, data: InvoiceCreate, current_user: User) -> Invoice:
    if get_customer(db, data.customer_id) is None:
        raise NotFoundError(f"Customer {data.customer_id} not found")

    invoice = Invoice(
        invoice_number=generate_invoice_number(db, data.invoice_date),
        customer_id=data.customer_id,
        status=InvoiceStatus.DRAFT,
        invoice_date=data.invoice_date,
        due_date=data.due_date,
        discount_amount=data.discount_amount,
        notes=data.notes,
        created_by=current_user.id,
        items=_build_items(db, data.items),
    )
    recalculate_invoice_totals(invoice)
    invoice = save_invoice(db, invoice)

    log_action(
        db,
        user_id=current_user.id,
        action=AuditAction.CREATE_INVOICE,
        entity_type="invoice",
        entity_id=invoice.id,
        details={"invoice_number": invoice.invoice_number, "total_amount": float(invoice.total_amount)},
    )
    return invoice


# ── Update ───────────────────────────────────────────────────────────────

def update_invoice(db: Session, invoice: Invoice, data: InvoiceUpdate, current_user: User) -> Invoice:
    _assert_can_modify(invoice, current_user)

    if data.customer_id is not None:
        if get_customer(db, data.customer_id) is None:
            raise NotFoundError(f"Customer {data.customer_id} not found")
        invoice.customer_id = data.customer_id

    for field in ("invoice_date", "due_date", "discount_amount", "notes"):
        value = getattr(data, field)
        if value is not None:
            setattr(invoice, field, value)

    if data.items is not None:
        invoice.items.clear()
        invoice.items.extend(_build_items(db, data.items))

    recalculate_invoice_totals(invoice)
    invoice = save_invoice(db, invoice)

    log_action(
        db,
        user_id=current_user.id,
        action=AuditAction.UPDATE_INVOICE,
        entity_type="invoice",
        entity_id=invoice.id,
    )
    return invoice


# ── Delete ───────────────────────────────────────────────────────────────

def delete_invoice(db: Session, invoice: Invoice, current_user: User) -> None:
    if invoice.status != InvoiceStatus.DRAFT:
        raise InvalidStatusTransitionError("Only draft invoices can be deleted")

    is_owner = invoice.created_by == current_user.id
    is_admin = current_user.role.name == UserRole.ADMIN
    if not (is_owner or is_admin):
        raise InvalidStatusTransitionError("You do not have permission to delete this invoice")

    invoice_id = invoice.id
    crud_delete_invoice(db, invoice)

    log_action(
        db,
        user_id=current_user.id,
        action=AuditAction.DELETE_INVOICE,
        entity_type="invoice",
        entity_id=invoice_id,
    )


# ── Status transitions ──────────────────────────────────────────────────

def _transition(db: Session, invoice: Invoice, new_status: str, current_user: User, action: str, notes: str | None = None) -> Invoice:
    allowed = _TRANSITIONS.get(invoice.status, set())
    if new_status not in allowed:
        raise InvalidStatusTransitionError(
            f"Cannot transition invoice from '{invoice.status}' to '{new_status}'"
        )

    invoice.status = new_status
    if notes:
        invoice.notes = notes
    invoice = save_invoice(db, invoice)

    log_action(
        db,
        user_id=current_user.id,
        action=action,
        entity_type="invoice",
        entity_id=invoice.id,
        details={"new_status": new_status},
    )
    return invoice


def submit_invoice(db: Session, invoice: Invoice, current_user: User) -> Invoice:
    """Move a draft/rejected invoice into the approval queue."""
    is_owner = invoice.created_by == current_user.id
    is_privileged = current_user.role.name in UserRole.APPROVER_ROLES
    if not (is_owner or is_privileged):
        raise InvalidStatusTransitionError("You do not have permission to submit this invoice")

    return _transition(
        db, invoice, InvoiceStatus.PENDING_APPROVAL, current_user, AuditAction.SUBMIT_INVOICE
    )


def review_invoice(db: Session, invoice: Invoice, data: InvoiceStatusUpdate, current_user: User) -> Invoice:
    """Approve or reject a pending invoice. Caller must be Finance/Admin (router-enforced)."""
    if data.status == InvoiceStatus.APPROVED:
        invoice = _transition(
            db, invoice, InvoiceStatus.APPROVED, current_user, AuditAction.APPROVE_INVOICE, data.notes
        )
        invoice.approved_by = current_user.id
        return save_invoice(db, invoice)

    if data.status == InvoiceStatus.REJECTED:
        return _transition(
            db, invoice, InvoiceStatus.REJECTED, current_user, AuditAction.REJECT_INVOICE, data.notes
        )

    raise InvalidStatusTransitionError(
        f"'{data.status}' is not a valid review outcome (use 'approved' or 'rejected')"
    )


# ── Listing ──────────────────────────────────────────────────────────────

def list_invoices_for_user(
    db: Session, current_user: User, *, status: str | None, customer_id: int | None, skip: int, limit: int
) -> list[Invoice]:
    """Employees see only their own invoices; Finance/Admin see all."""
    created_by = None
    if current_user.role.name == UserRole.EMPLOYEE:
        created_by = current_user.id

    return list_invoices(
        db, status=status, customer_id=customer_id, created_by=created_by, skip=skip, limit=limit
    )

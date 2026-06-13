from fastapi import APIRouter, Depends
from fastapi.responses import Response
from sqlalchemy.orm import Session

from app.constants import UserRole
from app.core.database import get_db
from app.core.deps import get_current_user, require_roles
from app.models.user import User
from app.schemas.invoice import (
    InvoiceCreate,
    InvoiceListItem,
    InvoiceOut,
    InvoiceStatusUpdate,
    InvoiceUpdate,
)
from app.schemas.payment import PaymentCreate, PaymentOut
from app.services import invoice_service, payment_service
from app.services.pdf_service import generate_invoice_pdf

router = APIRouter(prefix="/api/v1/invoices", tags=["Invoices"])


@router.get("/", response_model=list[InvoiceListItem])
def list_invoices(
    status: str | None = None,
    customer_id: int | None = None,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> list[InvoiceListItem]:
    return invoice_service.list_invoices_for_user(
        db, current_user, status=status, customer_id=customer_id, skip=skip, limit=limit
    )


@router.post("/", response_model=InvoiceOut, status_code=201)
def create_invoice(
    data: InvoiceCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)
) -> InvoiceOut:
    return invoice_service.create_invoice(db, data, current_user)


@router.get("/{invoice_id}", response_model=InvoiceOut)
def get_invoice(
    invoice_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)
) -> InvoiceOut:
    return invoice_service.get_invoice_or_404(db, invoice_id)


@router.put("/{invoice_id}", response_model=InvoiceOut)
def update_invoice(
    invoice_id: int,
    data: InvoiceUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> InvoiceOut:
    invoice = invoice_service.get_invoice_or_404(db, invoice_id)
    return invoice_service.update_invoice(db, invoice, data, current_user)


@router.delete("/{invoice_id}", status_code=204)
def delete_invoice(
    invoice_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)
) -> None:
    invoice = invoice_service.get_invoice_or_404(db, invoice_id)
    invoice_service.delete_invoice(db, invoice, current_user)


@router.post("/{invoice_id}/submit", response_model=InvoiceOut)
def submit_invoice(
    invoice_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)
) -> InvoiceOut:
    invoice = invoice_service.get_invoice_or_404(db, invoice_id)
    return invoice_service.submit_invoice(db, invoice, current_user)


@router.post(
    "/{invoice_id}/review",
    response_model=InvoiceOut,
    dependencies=[Depends(require_roles(UserRole.ADMIN, UserRole.FINANCE))],
)
def review_invoice(
    invoice_id: int,
    data: InvoiceStatusUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> InvoiceOut:
    invoice = invoice_service.get_invoice_or_404(db, invoice_id)
    return invoice_service.review_invoice(db, invoice, data, current_user)


@router.get("/{invoice_id}/pdf")
def download_invoice_pdf(
    invoice_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)
) -> Response:
    invoice = invoice_service.get_invoice_or_404(db, invoice_id)
    pdf_bytes = generate_invoice_pdf(invoice)
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="{invoice.invoice_number}.pdf"'},
    )


@router.get("/{invoice_id}/payments", response_model=list[PaymentOut])
def list_invoice_payments(
    invoice_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)
) -> list[PaymentOut]:
    invoice = invoice_service.get_invoice_or_404(db, invoice_id)
    return payment_service.get_payment_history(db, invoice)


@router.post(
    "/{invoice_id}/payments",
    response_model=PaymentOut,
    status_code=201,
    dependencies=[Depends(require_roles(UserRole.ADMIN, UserRole.FINANCE))],
)
def record_invoice_payment(
    invoice_id: int,
    data: PaymentCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> PaymentOut:
    invoice = invoice_service.get_invoice_or_404(db, invoice_id)
    return payment_service.record_payment(db, invoice, data, current_user)

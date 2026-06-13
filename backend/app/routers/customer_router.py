from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.constants import AuditAction, UserRole
from app.core.database import get_db
from app.core.deps import get_current_user, require_roles
from app.crud.customer import (
    create_customer,
    delete_customer,
    get_customer,
    list_customers,
    update_customer,
)
from app.models.user import User
from app.schemas.customer import CustomerCreate, CustomerOut, CustomerUpdate
from app.services.audit_service import log_action
from app.services.exceptions import NotFoundError

router = APIRouter(prefix="/api/v1/customers", tags=["Customers"])


def _get_customer_or_404(db: Session, customer_id: int):
    customer = get_customer(db, customer_id)
    if customer is None:
        raise NotFoundError(f"Customer {customer_id} not found")
    return customer


@router.get("/", response_model=list[CustomerOut])
def list_all_customers(
    search: str | None = None,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> list[CustomerOut]:
    return list_customers(db, search=search, skip=skip, limit=limit)


@router.post("/", response_model=CustomerOut, status_code=201)
def create_new_customer(
    data: CustomerCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)
) -> CustomerOut:
    customer = create_customer(db, data, created_by=current_user.id)
    log_action(
        db,
        user_id=current_user.id,
        action=AuditAction.CREATE_CUSTOMER,
        entity_type="customer",
        entity_id=customer.id,
    )
    return customer


@router.get("/{customer_id}", response_model=CustomerOut)
def get_customer_by_id(
    customer_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)
) -> CustomerOut:
    return _get_customer_or_404(db, customer_id)


@router.put("/{customer_id}", response_model=CustomerOut)
def update_existing_customer(
    customer_id: int,
    data: CustomerUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> CustomerOut:
    customer = _get_customer_or_404(db, customer_id)
    customer = update_customer(db, customer, data)
    log_action(
        db,
        user_id=current_user.id,
        action=AuditAction.UPDATE_CUSTOMER,
        entity_type="customer",
        entity_id=customer.id,
    )
    return customer


@router.delete("/{customer_id}", status_code=204)
def delete_existing_customer(
    customer_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(UserRole.ADMIN, UserRole.FINANCE)),
) -> None:
    customer = _get_customer_or_404(db, customer_id)
    delete_customer(db, customer)

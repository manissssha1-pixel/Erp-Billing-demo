from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from app.models.customer import Customer
from app.schemas.customer import CustomerCreate, CustomerUpdate


def get_customer(db: Session, customer_id: int) -> Customer | None:
    return db.get(Customer, customer_id)


def list_customers(
    db: Session, *, search: str | None = None, skip: int = 0, limit: int = 100
) -> list[Customer]:
    stmt = select(Customer)
    if search:
        like = f"%{search}%"
        stmt = stmt.where(
            or_(Customer.name.ilike(like), Customer.email.ilike(like), Customer.gstin.ilike(like))
        )
    stmt = stmt.order_by(Customer.name).offset(skip).limit(limit)
    return list(db.scalars(stmt))


def create_customer(db: Session, data: CustomerCreate, created_by: int) -> Customer:
    customer = Customer(**data.model_dump(), created_by=created_by)
    db.add(customer)
    db.commit()
    db.refresh(customer)
    return customer


def update_customer(db: Session, customer: Customer, data: CustomerUpdate) -> Customer:
    for key, value in data.model_dump(exclude_unset=True).items():
        setattr(customer, key, value)
    db.commit()
    db.refresh(customer)
    return customer


def delete_customer(db: Session, customer: Customer) -> None:
    db.delete(customer)
    db.commit()

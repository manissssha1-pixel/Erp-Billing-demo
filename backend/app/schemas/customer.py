from datetime import datetime

from pydantic import BaseModel, EmailStr, Field


class CustomerCreate(BaseModel):
    name: str = Field(min_length=2, max_length=150)
    email: EmailStr | None = None
    phone: str | None = Field(default=None, max_length=20)
    gstin: str | None = Field(default=None, max_length=20)
    billing_address: str | None = None


class CustomerUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=150)
    email: EmailStr | None = None
    phone: str | None = Field(default=None, max_length=20)
    gstin: str | None = Field(default=None, max_length=20)
    billing_address: str | None = None


class CustomerOut(BaseModel):
    id: int
    name: str
    email: EmailStr | None
    phone: str | None
    gstin: str | None
    billing_address: str | None
    created_at: datetime

    model_config = {"from_attributes": True}

"""
Shared pytest fixtures.

These tests run against a real PostgreSQL database (the app relies on
Postgres-specific features such as JSONB and NUMERIC types, so SQLite is not
a suitable substitute). By default they connect to a database named
`erp_billing_demo_test` on the same server as `DATABASE_URL`. Override with
the `TEST_DATABASE_URL` environment variable if needed.

Each test gets a freshly created/dropped schema for full isolation.
"""
import os

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.core.config import get_settings
from app.core.database import Base, get_db
from app.core.security import hash_password
from app.main import app
from app.models.role import Role
from app.models.tax_rate import TaxRate
from app.models.user import User


def _test_database_url() -> str:
    url = os.environ.get("TEST_DATABASE_URL")
    if url:
        return url
    base_url = get_settings().database_url
    base, _, db_name = base_url.rpartition("/")
    if db_name == "erp_billing_demo_test":
        return base_url
    return f"{base}/erp_billing_demo_test"


engine = create_engine(_test_database_url())
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


@pytest.fixture()
def db_session():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)

    session = TestingSessionLocal()
    session.add_all(
        [
            Role(name="Admin", description="Full system access"),
            Role(name="Finance", description="Manage invoices and payments"),
            Role(name="Employee", description="Create draft invoices"),
        ]
    )
    session.add_all(
        [
            TaxRate(name="GST 0%", rate_percent=0),
            TaxRate(name="GST 5%", rate_percent=5),
            TaxRate(name="GST 18%", rate_percent=18),
        ]
    )
    session.commit()

    try:
        yield session
    finally:
        session.close()
        Base.metadata.drop_all(bind=engine)


@pytest.fixture()
def client(db_session):
    def _override_get_db():
        yield db_session

    app.dependency_overrides[get_db] = _override_get_db
    try:
        yield TestClient(app)
    finally:
        app.dependency_overrides.clear()


@pytest.fixture()
def create_user(db_session):
    def _create(*, email: str, password: str, role_name: str, full_name: str = "Test User") -> User:
        role = db_session.query(Role).filter(Role.name == role_name).one()
        user = User(
            full_name=full_name,
            email=email,
            password_hash=hash_password(password),
            role_id=role.id,
        )
        db_session.add(user)
        db_session.commit()
        db_session.refresh(user)
        return user

    return _create


@pytest.fixture()
def login_as(client, create_user):
    """Create a user with the given role and return Authorization headers for them."""

    def _login(*, role_name: str, email: str | None = None, password: str = "Test@1234") -> dict[str, str]:
        email = email or f"{role_name.lower()}@test.local"
        create_user(email=email, password=password, role_name=role_name)
        response = client.post("/api/v1/auth/login", json={"email": email, "password": password})
        assert response.status_code == 200, response.text
        token = response.json()["access_token"]
        return {"Authorization": f"Bearer {token}"}

    return _login


@pytest.fixture()
def approved_invoice(client, login_as):
    """Create a customer + a fully approved invoice (total 2124.00, GST 18%, qty 2 @ 1000, 10% discount)."""
    headers = login_as(role_name="Admin")

    resp = client.post(
        "/api/v1/customers/", json={"name": "Acme Corp", "email": "billing@acme.test"}, headers=headers
    )
    customer_id = resp.json()["id"]

    resp = client.get("/api/v1/tax-rates/", headers=headers)
    gst18_id = next(t["id"] for t in resp.json() if t["name"] == "GST 18%")

    payload = {
        "customer_id": customer_id,
        "items": [
            {
                "description": "Consulting services",
                "quantity": 2,
                "unit_price": 1000,
                "discount_percent": 10,
                "tax_rate_id": gst18_id,
            }
        ],
    }
    resp = client.post("/api/v1/invoices/", json=payload, headers=headers)
    invoice = resp.json()

    client.post(f"/api/v1/invoices/{invoice['id']}/submit", headers=headers)
    resp = client.post(
        f"/api/v1/invoices/{invoice['id']}/review", json={"status": "approved"}, headers=headers
    )
    return resp.json(), headers

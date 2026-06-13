# ERP Billing Demo — Backend

FastAPI + PostgreSQL backend for the ERP Billing & Invoice Management System.

## Stack

- **FastAPI** — REST API framework
- **SQLAlchemy 2.0** — ORM (declarative `Mapped[]` style)
- **Alembic** — database migrations
- **PostgreSQL** — primary datastore
- **Pydantic v2** — request/response validation
- **python-jose + passlib[bcrypt]** — JWT authentication & password hashing
- **ReportLab** — invoice PDF generation
- **pytest + httpx** — testing

## Architecture

```
app/
├── core/        # config, database session, security, shared dependencies
├── constants.py # roles, invoice statuses, payment methods, audit actions
├── models/       # SQLAlchemy ORM models
├── schemas/      # Pydantic request/response schemas
├── crud/         # database access functions
├── services/     # business logic (billing math, invoice numbering, workflows, PDF)
├── routers/      # FastAPI route handlers
└── main.py       # app factory, middleware, exception handlers, router registration
```

See [../docs/ARCHITECTURE.md](../docs/ARCHITECTURE.md) for the full design.

## Local Setup

### 1. Create a virtual environment and install dependencies

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate        # Windows
# source .venv/bin/activate    # macOS/Linux

pip install -r requirements.txt
```

### 2. Configure environment variables

```bash
cp .env.example .env
```

Edit `.env` and set `DATABASE_URL` to point at your PostgreSQL instance, e.g.:

```
DATABASE_URL=postgresql+psycopg://postgres:postgres@localhost:5432/erp_billing_demo
```

Create the database itself (one time):

```sql
CREATE DATABASE erp_billing_demo;
```

### 3. Run database migrations

```bash
alembic upgrade head
```

This creates all tables and seeds the `roles` (Admin/Finance/Employee) and
`tax_rates` (GST 0/5/12/18/28%) reference data.

### 4. Seed a default admin user

```bash
python -m app.seed
```

This creates `admin@example.com` / `Admin@123` with the **Admin** role.
**Change this password immediately in any non-local environment.**

### 5. Run the development server

```bash
uvicorn app.main:app --reload --port 8000
```

- API docs (Swagger UI): http://localhost:8000/docs
- Health check: http://localhost:8000/api/v1/health

## Running Tests

Tests run against a real PostgreSQL database (Postgres-specific features like
`JSONB` and `NUMERIC` are used, so SQLite is not supported). By default they
connect to `erp_billing_demo_test` on the same server as `DATABASE_URL`.

```sql
CREATE DATABASE erp_billing_demo_test;
```

```bash
pytest
```

Each test creates and drops its own tables for isolation. Override the target
database with the `TEST_DATABASE_URL` environment variable if needed.

## API Overview

| Resource | Base path | Notes |
|---|---|---|
| Auth | `/api/v1/auth` | login, current user |
| Users | `/api/v1/users` | Admin-only user management |
| Customers | `/api/v1/customers` | CRUD + search |
| Tax Rates | `/api/v1/tax-rates` | active GST rates for dropdowns |
| Invoices | `/api/v1/invoices` | CRUD, submit/review workflow, PDF, payments |
| Dashboard | `/api/v1/dashboard` | summary KPIs, monthly revenue |
| Audit Logs | `/api/v1/audit-logs` | Admin-only activity history |

Full request/response schemas are available interactively via `/docs` once
the server is running.

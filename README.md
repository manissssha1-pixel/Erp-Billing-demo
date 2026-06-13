# ERP Billing & Invoice Management System

An open-source, full-stack ERP billing and invoicing platform built for portfolio
and educational purposes. Implements industry-standard invoicing, GST/tax
calculation, approval workflows, payment tracking, and financial dashboards.

> This is an independent, from-scratch project. It does not reuse code from, or
> replicate, any proprietary system.

## Tech Stack

| Layer | Technology |
|---|---|
| Frontend | React 18, TypeScript, Tailwind CSS, React Query, React Router |
| Backend | FastAPI (Python), SQLAlchemy 2.0, Alembic |
| Database | PostgreSQL |
| Auth | JWT (python-jose) + bcrypt |
| Deployment | Docker, Docker Compose |

## Project Structure

```
erp-billing-demo/
├── frontend/     # React + TypeScript SPA
├── backend/      # FastAPI application
├── docs/         # Architecture & schema documentation
├── database/     # SQL schema reference
├── docker/       # Dockerfiles & compose configs
└── README.md
```

## Documentation

- [System Architecture](docs/ARCHITECTURE.md) — high-level design, layered
  architecture, folder structures, sequence/state diagrams
- [Database Schema](docs/DATABASE_SCHEMA.md) — ER diagram, table definitions,
  enums, relationships
- [Deployment Guide](docs/DEPLOYMENT.md) — Docker Compose stack, environment
  variables, migrations, production notes
- [database/schema.sql](database/schema.sql) — executable PostgreSQL DDL
- [backend/README.md](backend/README.md) — backend setup, migrations,
  seeding, running tests, API overview
- [frontend/README.md](frontend/README.md) — frontend setup, structure,
  pages & features

## Quick Start with Docker

Requires Docker and Docker Compose.

```bash
cd erp-billing-demo
cp .env.example .env
# Edit .env: set SECRET_KEY and POSTGRES_PASSWORD to your own values.

docker compose up -d --build
```

- Frontend: http://localhost:8080
- Backend API docs: http://localhost:8000/docs
- Default admin login: `admin@example.com` / `Admin@123` (change immediately)

See the [Deployment Guide](docs/DEPLOYMENT.md) for details, environment
variables, and production notes.

## Development Status

This project is being built in phases:

- [x] **Phase 1** — Project structure, architecture docs, database schema
- [x] **Phase 2** — FastAPI backend, REST APIs, PostgreSQL integration
- [x] **Phase 3** — React frontend, dashboard, invoice management UI
- [x] **Phase 4** — Dockerization, deployment guide, full documentation

## Roles

| Role | Description |
|---|---|
| **Admin** | Full system access, user management, all approvals |
| **Finance** | Manage invoices, approvals, payments, financial dashboards |
| **Employee** | Create draft invoices, view own records |

## Core Features

- [x] JWT authentication with role-based access control (Admin/Finance/Employee)
- [x] Customer management (CRUD + search)
- [x] Invoice management with auto-numbering and status workflow
  (Draft → Pending Approval → Approved/Rejected → Partially Paid → Paid)
- [x] GST/tax and discount calculations, invoice PDF generation
- [x] Partial/full payment tracking with outstanding balance
- [x] Dashboard summary KPIs and monthly revenue series
- [x] Audit logs for user actions
- [x] React frontend: dashboard, customer/invoice/user management, payments, PDF download

## License

MIT — see [LICENSE](LICENSE).

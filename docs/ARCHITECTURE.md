# System Architecture — ERP Billing & Invoice Management System

> Educational / portfolio project. All concepts (invoicing, approvals, GST, payment
> tracking) are based on generic, industry-standard ERP practices and are not derived
> from any proprietary system.

## 1. Overview

This system is a multi-role ERP billing application that lets organizations:

- Manage customers
- Create and approve invoices through a defined workflow
- Calculate GST, discounts, and totals automatically
- Track partial/full payments and outstanding balances
- Visualize revenue and invoice status on a dashboard
- Maintain an audit trail of user actions

It is built as two independently deployable applications:

- **Backend**: FastAPI REST API (Python) backed by PostgreSQL
- **Frontend**: React + TypeScript SPA (Vite) consuming the REST API

## 2. High-Level Architecture

```mermaid
graph TB
    subgraph Client
        A[React + TypeScript SPA<br/>Tailwind CSS, React Query, React Router]
    end

    subgraph Server
        B[FastAPI Application]
        B1[Auth Module<br/>JWT Issue/Verify]
        B2[Invoice Module]
        B3[Customer Module]
        B4[Payment Module]
        B5[Dashboard / Reporting Module]
        B6[Audit Log Module]
    end

    subgraph Data
        C[(PostgreSQL Database)]
        D[Generated Invoice PDFs<br/>local/object storage]
    end

    A -- "HTTPS / JSON (JWT Bearer)" --> B
    B --> B1
    B --> B2
    B --> B3
    B --> B4
    B --> B5
    B --> B6
    B1 --> C
    B2 --> C
    B3 --> C
    B4 --> C
    B5 --> C
    B6 --> C
    B2 -- "renders" --> D
```

## 3. Backend Architecture (Layered / Clean Architecture)

The backend follows a clean, layered architecture so business logic stays independent
of HTTP and database concerns:

```mermaid
graph LR
    R[Routers<br/>HTTP request/response, validation] --> S[Services<br/>Business logic, rules, orchestration]
    S --> C[Repositories / CRUD<br/>Database queries via SQLAlchemy]
    C --> M[(PostgreSQL via SQLAlchemy Models)]
    R -. "Pydantic Schemas" .-> R
    S -. "Domain exceptions" .-> R
```

| Layer | Responsibility | Example |
|---|---|---|
| **Routers (API)** | Define endpoints, parse/validate request, return responses | `POST /invoices` |
| **Schemas** | Pydantic models for request/response validation | `InvoiceCreate`, `InvoiceOut` |
| **Services** | Business rules: invoice numbering, GST calc, status transitions, audit logging | `create_invoice()`, `approve_invoice()` |
| **CRUD / Repositories** | Pure data-access functions, no business rules | `get_invoice_by_id()`, `create_payment()` |
| **Models** | SQLAlchemy ORM models mapping to tables | `Invoice`, `Customer`, `Payment` |
| **Core** | Config, security (JWT/password hashing), DB session, dependencies | `core/security.py`, `core/database.py` |

### Backend Folder Structure

```
backend/
├── app/
│   ├── main.py                  # FastAPI app entrypoint
│   ├── core/
│   │   ├── config.py             # Settings (env vars via pydantic-settings)
│   │   ├── database.py           # SQLAlchemy engine & session
│   │   ├── security.py           # Password hashing, JWT helpers
│   │   └── deps.py                # Shared FastAPI dependencies (get_db, get_current_user)
│   ├── models/
│   │   ├── user.py
│   │   ├── role.py
│   │   ├── customer.py
│   │   ├── invoice.py
│   │   ├── invoice_item.py
│   │   ├── payment.py
│   │   ├── tax_rate.py
│   │   └── audit_log.py
│   ├── schemas/
│   │   ├── auth.py
│   │   ├── user.py
│   │   ├── customer.py
│   │   ├── invoice.py
│   │   ├── payment.py
│   │   └── dashboard.py
│   ├── crud/
│   │   ├── user.py
│   │   ├── customer.py
│   │   ├── invoice.py
│   │   ├── payment.py
│   │   └── audit_log.py
│   ├── services/
│   │   ├── auth_service.py
│   │   ├── invoice_service.py
│   │   ├── invoice_numbering.py
│   │   ├── billing_calculations.py
│   │   ├── payment_service.py
│   │   ├── pdf_service.py
│   │   ├── dashboard_service.py
│   │   └── audit_service.py
│   ├── routers/
│   │   ├── auth_router.py
│   │   ├── user_router.py
│   │   ├── customer_router.py
│   │   ├── invoice_router.py
│   │   ├── payment_router.py
│   │   ├── dashboard_router.py
│   │   └── audit_router.py
│   └── middleware/
│       └── audit_middleware.py
├── alembic/
│   ├── env.py
│   └── versions/
├── tests/
├── alembic.ini
├── requirements.txt
└── .env.example
```

## 4. Frontend Architecture

Feature-based folder structure, keeping pages/components/hooks/services grouped by
domain rather than by type:

```
frontend/
├── src/
│   ├── app/
│   │   ├── App.tsx
│   │   ├── routes.tsx              # Route definitions + role-based guards
│   │   └── providers.tsx           # React Query, Router, Auth providers
│   ├── core/
│   │   ├── api/
│   │   │   ├── apiClient.ts         # Axios instance + interceptors
│   │   │   └── endpoints.ts
│   │   ├── auth/
│   │   │   ├── AuthProvider.tsx
│   │   │   └── useAuth.ts
│   │   └── types/
│   │       └── common.ts
│   ├── features/
│   │   ├── auth/
│   │   │   ├── pages/LoginPage.tsx
│   │   │   └── api/authApi.ts
│   │   ├── customers/
│   │   │   ├── pages/CustomerListPage.tsx
│   │   │   ├── pages/CustomerFormPage.tsx
│   │   │   ├── components/CustomerTable.tsx
│   │   │   ├── components/CustomerForm.tsx
│   │   │   └── api/customerApi.ts
│   │   ├── invoices/
│   │   │   ├── pages/InvoiceListPage.tsx
│   │   │   ├── pages/InvoiceFormPage.tsx
│   │   │   ├── pages/InvoiceDetailPage.tsx
│   │   │   ├── components/InvoiceTable.tsx
│   │   │   ├── components/InvoiceItemsEditor.tsx
│   │   │   ├── components/InvoiceStatusBadge.tsx
│   │   │   └── api/invoiceApi.ts
│   │   ├── payments/
│   │   │   ├── pages/PaymentHistoryPage.tsx
│   │   │   ├── components/PaymentForm.tsx
│   │   │   └── api/paymentApi.ts
│   │   ├── dashboard/
│   │   │   ├── pages/DashboardPage.tsx
│   │   │   ├── components/RevenueChart.tsx
│   │   │   ├── components/KpiCard.tsx
│   │   │   └── api/dashboardApi.ts
│   │   └── audit/
│   │       ├── pages/AuditLogPage.tsx
│   │       └── api/auditApi.ts
│   ├── shared/
│   │   ├── components/             # Button, Modal, Table, Pagination, etc.
│   │   ├── hooks/
│   │   └── utils/
│   └── styles/
│       └── index.css                # Tailwind entrypoint
├── index.html
├── package.json
├── tailwind.config.ts
└── vite.config.ts
```

## 5. Authentication & Authorization Flow

```mermaid
sequenceDiagram
    actor U as User
    participant F as React Frontend
    participant API as FastAPI Backend
    participant DB as PostgreSQL

    U->>F: Enter email + password
    F->>API: POST /api/v1/auth/login
    API->>DB: Verify user by email
    DB-->>API: User record (hashed password)
    API->>API: Verify password hash (bcrypt)
    API->>API: Generate JWT (sub=user_id, role, exp)
    API-->>F: { access_token, token_type, user }
    F->>F: Store token (memory / localStorage)
    F->>API: GET /api/v1/invoices (Authorization: Bearer <token>)
    API->>API: Decode & verify JWT, load user + role
    API->>API: Check role permission for endpoint
    API->>DB: Query invoices
    DB-->>API: Rows
    API-->>F: 200 OK + JSON
```

### Role-Based Access Summary

| Role | Customers | Invoices | Approve/Reject | Payments | Dashboard | Audit Logs | User Management |
|---|---|---|---|---|---|---|---|
| **Admin** | Full | Full | Yes | Full | Full | Full | Full |
| **Finance** | Full | Create/Edit/View | Yes | Full | Full (financial) | View | No |
| **Employee** | View / Create | Create (Draft) / View own | No | View | Limited (own) | No | No |

## 6. Invoice Lifecycle (State Machine)

```mermaid
stateDiagram-v2
    [*] --> Draft
    Draft --> PendingApproval: Submit for approval
    PendingApproval --> Approved: Finance/Admin approves
    PendingApproval --> Rejected: Finance/Admin rejects
    Rejected --> Draft: Edit & resubmit
    Approved --> PartiallyPaid: Partial payment recorded
    Approved --> Paid: Full payment recorded
    PartiallyPaid --> Paid: Remaining balance paid
    Paid --> [*]
```

> `PartiallyPaid` is a derived/extended status used internally to drive the
> outstanding-balance UI; the five core statuses required by the spec
> (Draft, Pending Approval, Approved, Rejected, Paid) remain the primary
> reporting statuses.

## 7. Request Lifecycle Example — Creating an Invoice

```mermaid
sequenceDiagram
    actor U as User (Employee/Finance)
    participant F as Frontend
    participant API as invoice_router
    participant SVC as invoice_service
    participant CRUD as crud/invoice
    participant DB as PostgreSQL
    participant AUD as audit_service

    U->>F: Fill invoice form (customer, items, discounts)
    F->>API: POST /api/v1/invoices (JSON payload)
    API->>API: Validate via InvoiceCreate schema
    API->>SVC: create_invoice(data, current_user)
    SVC->>SVC: Generate invoice_number (FY-based sequence)
    SVC->>SVC: Calculate subtotal, GST, discount, total
    SVC->>CRUD: insert invoice + invoice_items
    CRUD->>DB: INSERT ... RETURNING id
    DB-->>CRUD: invoice row
    SVC->>AUD: log_action(user, "CREATE_INVOICE", invoice.id)
    AUD->>DB: INSERT audit_logs
    SVC-->>API: InvoiceOut
    API-->>F: 201 Created
    F-->>U: Show new invoice
```

## 8. Cross-Cutting Concerns

- **Validation**: Pydantic v2 schemas on the backend, Zod (or React Hook Form
  resolvers) on the frontend mirror the same rules.
- **Error Handling**: Centralized exception handlers map domain exceptions
  (e.g. `InvoiceNotFound`, `InvalidStatusTransition`) to consistent JSON error
  responses (`{ "detail": "..." }`).
- **Audit Logging**: A service-layer helper (`audit_service.log_action`) is
  called from invoice, payment, and user services to record who did what, when.
- **Security**: Passwords hashed with bcrypt; JWT access tokens with expiry;
  role checks enforced via FastAPI dependencies (`require_role(["Admin", "Finance"])`).
- **Migrations**: All schema changes via Alembic revisions — no manual DDL in app code.

## 9. Tech Stack Summary

| Layer | Technology |
|---|---|
| Frontend Framework | React 18 + TypeScript |
| Build Tool | Vite |
| Styling | Tailwind CSS |
| Data Fetching/Cache | React Query (TanStack Query) |
| Routing | React Router v6 |
| Backend Framework | FastAPI |
| ORM | SQLAlchemy 2.0 |
| Migrations | Alembic |
| Database | PostgreSQL |
| Auth | JWT (python-jose) + bcrypt (passlib) |
| PDF Generation | ReportLab / WeasyPrint |
| Containerization | Docker + Docker Compose |

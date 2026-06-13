# Database Schema — ERP Billing & Invoice Management System

Database: **PostgreSQL 15+**
Schema management: **Alembic** migrations (no manual DDL changes after initial setup)

## 1. Entity-Relationship Diagram

```mermaid
erDiagram
    ROLES ||--o{ USERS : "has many"
    USERS ||--o{ CUSTOMERS : "creates"
    USERS ||--o{ INVOICES : "creates"
    USERS ||--o{ INVOICES : "approves"
    USERS ||--o{ PAYMENTS : "records"
    USERS ||--o{ AUDIT_LOGS : "performs"
    CUSTOMERS ||--o{ INVOICES : "billed to"
    INVOICES ||--o{ INVOICE_ITEMS : "contains"
    INVOICES ||--o{ PAYMENTS : "receives"
    TAX_RATES ||--o{ INVOICE_ITEMS : "applied to"

    ROLES {
        int id PK
        string name
        string description
    }

    USERS {
        int id PK
        string full_name
        string email
        string password_hash
        int role_id FK
        bool is_active
        datetime created_at
        datetime updated_at
    }

    CUSTOMERS {
        int id PK
        string name
        string email
        string phone
        string gstin
        text billing_address
        int created_by FK
        datetime created_at
        datetime updated_at
    }

    TAX_RATES {
        int id PK
        string name
        numeric rate_percent
        bool is_active
    }

    INVOICES {
        int id PK
        string invoice_number
        int customer_id FK
        string status
        date invoice_date
        date due_date
        numeric subtotal
        numeric discount_amount
        numeric tax_amount
        numeric total_amount
        numeric paid_amount
        numeric outstanding_amount
        text notes
        int created_by FK
        int approved_by FK
        datetime approved_at
        datetime created_at
        datetime updated_at
    }

    INVOICE_ITEMS {
        int id PK
        int invoice_id FK
        string description
        numeric quantity
        numeric unit_price
        numeric discount_percent
        int tax_rate_id FK
        numeric tax_percent
        numeric line_subtotal
        numeric line_tax_amount
        numeric line_total
    }

    PAYMENTS {
        int id PK
        int invoice_id FK
        numeric amount
        date payment_date
        string payment_method
        string reference_number
        text notes
        int recorded_by FK
        datetime created_at
    }

    AUDIT_LOGS {
        int id PK
        int user_id FK
        string action
        string entity_type
        int entity_id
        jsonb details
        string ip_address
        datetime created_at
    }
```

## 2. Table Definitions

### 2.1 `roles`

| Column | Type | Constraints |
|---|---|---|
| id | SERIAL | PK |
| name | VARCHAR(50) | UNIQUE, NOT NULL — `Admin`, `Finance`, `Employee` |
| description | VARCHAR(255) | NULL |

### 2.2 `users`

| Column | Type | Constraints |
|---|---|---|
| id | SERIAL | PK |
| full_name | VARCHAR(150) | NOT NULL |
| email | VARCHAR(150) | UNIQUE, NOT NULL |
| password_hash | VARCHAR(255) | NOT NULL (bcrypt) |
| role_id | INTEGER | FK → roles.id, NOT NULL |
| is_active | BOOLEAN | NOT NULL, DEFAULT TRUE |
| created_at | TIMESTAMP | NOT NULL, DEFAULT now() |
| updated_at | TIMESTAMP | NOT NULL, DEFAULT now() |

### 2.3 `customers`

| Column | Type | Constraints |
|---|---|---|
| id | SERIAL | PK |
| name | VARCHAR(150) | NOT NULL |
| email | VARCHAR(150) | NULL |
| phone | VARCHAR(20) | NULL |
| gstin | VARCHAR(20) | NULL — customer's GST registration number |
| billing_address | TEXT | NULL |
| created_by | INTEGER | FK → users.id, NOT NULL |
| created_at | TIMESTAMP | NOT NULL, DEFAULT now() |
| updated_at | TIMESTAMP | NOT NULL, DEFAULT now() |

Indexes: `idx_customers_name` (for search), `idx_customers_gstin`

### 2.4 `tax_rates`

Master data for selectable GST slabs (e.g. 0%, 5%, 12%, 18%, 28%).

| Column | Type | Constraints |
|---|---|---|
| id | SERIAL | PK |
| name | VARCHAR(50) | NOT NULL — e.g. `GST 18%` |
| rate_percent | NUMERIC(5,2) | NOT NULL |
| is_active | BOOLEAN | NOT NULL, DEFAULT TRUE |

### 2.5 `invoices`

| Column | Type | Constraints |
|---|---|---|
| id | SERIAL | PK |
| invoice_number | VARCHAR(50) | UNIQUE, NOT NULL — e.g. `INV-2026-0001` |
| customer_id | INTEGER | FK → customers.id, NOT NULL |
| status | VARCHAR(20) | NOT NULL, DEFAULT `'draft'` — see [Invoice Status Enum](#3-enums) |
| invoice_date | DATE | NOT NULL |
| due_date | DATE | NULL |
| subtotal | NUMERIC(14,2) | NOT NULL, DEFAULT 0 |
| discount_amount | NUMERIC(14,2) | NOT NULL, DEFAULT 0 |
| tax_amount | NUMERIC(14,2) | NOT NULL, DEFAULT 0 |
| total_amount | NUMERIC(14,2) | NOT NULL, DEFAULT 0 |
| paid_amount | NUMERIC(14,2) | NOT NULL, DEFAULT 0 |
| outstanding_amount | NUMERIC(14,2) | NOT NULL, DEFAULT 0 — `total_amount - paid_amount` |
| notes | TEXT | NULL |
| created_by | INTEGER | FK → users.id, NOT NULL |
| approved_by | INTEGER | FK → users.id, NULL |
| approved_at | TIMESTAMP | NULL |
| created_at | TIMESTAMP | NOT NULL, DEFAULT now() |
| updated_at | TIMESTAMP | NOT NULL, DEFAULT now() |

Indexes: `idx_invoices_customer_id`, `idx_invoices_status`, `idx_invoices_invoice_date`

### 2.6 `invoice_items`

| Column | Type | Constraints |
|---|---|---|
| id | SERIAL | PK |
| invoice_id | INTEGER | FK → invoices.id, NOT NULL, ON DELETE CASCADE |
| description | VARCHAR(255) | NOT NULL |
| quantity | NUMERIC(10,2) | NOT NULL, DEFAULT 1 |
| unit_price | NUMERIC(14,2) | NOT NULL |
| discount_percent | NUMERIC(5,2) | NOT NULL, DEFAULT 0 |
| tax_rate_id | INTEGER | FK → tax_rates.id, NULL |
| tax_percent | NUMERIC(5,2) | NOT NULL, DEFAULT 0 — snapshot of rate at time of billing |
| line_subtotal | NUMERIC(14,2) | NOT NULL — `(quantity * unit_price) - discount` |
| line_tax_amount | NUMERIC(14,2) | NOT NULL, DEFAULT 0 |
| line_total | NUMERIC(14,2) | NOT NULL — `line_subtotal + line_tax_amount` |

### 2.7 `payments`

| Column | Type | Constraints |
|---|---|---|
| id | SERIAL | PK |
| invoice_id | INTEGER | FK → invoices.id, NOT NULL, ON DELETE CASCADE |
| amount | NUMERIC(14,2) | NOT NULL, CHECK (amount > 0) |
| payment_date | DATE | NOT NULL, DEFAULT CURRENT_DATE |
| payment_method | VARCHAR(20) | NOT NULL — see [Payment Method Enum](#3-enums) |
| reference_number | VARCHAR(100) | NULL — cheque no. / UTR / transaction id |
| notes | TEXT | NULL |
| recorded_by | INTEGER | FK → users.id, NOT NULL |
| created_at | TIMESTAMP | NOT NULL, DEFAULT now() |

Indexes: `idx_payments_invoice_id`

### 2.8 `audit_logs`

| Column | Type | Constraints |
|---|---|---|
| id | SERIAL | PK |
| user_id | INTEGER | FK → users.id, NULL (nullable for system events) |
| action | VARCHAR(50) | NOT NULL — e.g. `CREATE_INVOICE`, `APPROVE_INVOICE`, `LOGIN` |
| entity_type | VARCHAR(50) | NULL — e.g. `invoice`, `customer`, `payment` |
| entity_id | INTEGER | NULL |
| details | JSONB | NULL — before/after snapshot or extra metadata |
| ip_address | VARCHAR(45) | NULL |
| created_at | TIMESTAMP | NOT NULL, DEFAULT now() |

Indexes: `idx_audit_logs_user_id`, `idx_audit_logs_entity` (entity_type, entity_id)

## 3. Enums

These are implemented as `VARCHAR` + `CHECK` constraints (portable, easy to extend
via migration) rather than native Postgres `ENUM` types.

**Invoice Status** (`invoices.status`)
| Value | Meaning |
|---|---|
| `draft` | Editable, not yet submitted |
| `pending_approval` | Submitted, awaiting Finance/Admin review |
| `approved` | Approved, billable/sendable |
| `rejected` | Returned to creator with feedback |
| `partially_paid` | Approved invoice with `0 < paid_amount < total_amount` |
| `paid` | `paid_amount >= total_amount` |

**Payment Method** (`payments.payment_method`)
`cash`, `bank_transfer`, `card`, `upi`, `cheque`, `other`

**User Roles** (`roles.name`)
`Admin`, `Finance`, `Employee`

## 4. Relationships Summary

- A **role** has many **users** (1:N)
- A **user** can create many **customers**, **invoices**, **payments**, and generate **audit_logs** (1:N each)
- A **customer** has many **invoices** (1:N)
- An **invoice** has many **invoice_items** and **payments** (1:N each, cascade delete)
- A **tax_rate** can be referenced by many **invoice_items** (1:N)

## 5. Derived / Computed Fields

To avoid recalculation drift, the following are persisted and recalculated by the
service layer whenever an invoice or its items/payments change:

- `invoices.subtotal` = Σ `invoice_items.line_subtotal`
- `invoices.tax_amount` = Σ `invoice_items.line_tax_amount`
- `invoices.total_amount` = `subtotal - discount_amount + tax_amount`
- `invoices.outstanding_amount` = `total_amount - paid_amount`
- `invoices.status` auto-transitions to `partially_paid` / `paid` based on `paid_amount` vs `total_amount`

See `database/schema.sql` for the executable DDL.

-- ============================================================================
-- ERP Billing & Invoice Management System — Database Schema (PostgreSQL 15+)
--
-- This file is a reference DDL snapshot. In the running application, schema
-- changes are managed exclusively through Alembic migrations
-- (backend/alembic/versions/). This file is provided for quick local setup
-- and documentation purposes.
-- ============================================================================

-- ── Extensions ───────────────────────────────────────────────────────────
CREATE EXTENSION IF NOT EXISTS pgcrypto;

-- ============================================================================
-- 1. roles
-- ============================================================================
CREATE TABLE roles (
    id          SERIAL PRIMARY KEY,
    name        VARCHAR(50)  NOT NULL UNIQUE,
    description VARCHAR(255)
);

INSERT INTO roles (name, description) VALUES
    ('Admin',    'Full system access, user management, all approvals'),
    ('Finance',  'Manage invoices, approvals, payments, financial reports'),
    ('Employee', 'Create draft invoices, view own records');

-- ============================================================================
-- 2. users
-- ============================================================================
CREATE TABLE users (
    id            SERIAL PRIMARY KEY,
    full_name     VARCHAR(150) NOT NULL,
    email         VARCHAR(150) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    role_id       INTEGER NOT NULL REFERENCES roles(id),
    is_active     BOOLEAN NOT NULL DEFAULT TRUE,
    created_at    TIMESTAMP NOT NULL DEFAULT NOW(),
    updated_at    TIMESTAMP NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_users_role_id ON users(role_id);

-- ============================================================================
-- 3. customers
-- ============================================================================
CREATE TABLE customers (
    id              SERIAL PRIMARY KEY,
    name            VARCHAR(150) NOT NULL,
    email           VARCHAR(150),
    phone           VARCHAR(20),
    gstin           VARCHAR(20),
    billing_address TEXT,
    created_by      INTEGER NOT NULL REFERENCES users(id),
    created_at      TIMESTAMP NOT NULL DEFAULT NOW(),
    updated_at      TIMESTAMP NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_customers_name  ON customers(name);
CREATE INDEX idx_customers_gstin ON customers(gstin);

-- ============================================================================
-- 4. tax_rates
-- ============================================================================
CREATE TABLE tax_rates (
    id           SERIAL PRIMARY KEY,
    name         VARCHAR(50) NOT NULL,
    rate_percent NUMERIC(5,2) NOT NULL CHECK (rate_percent >= 0),
    is_active    BOOLEAN NOT NULL DEFAULT TRUE
);

INSERT INTO tax_rates (name, rate_percent) VALUES
    ('GST 0%',  0.00),
    ('GST 5%',  5.00),
    ('GST 12%', 12.00),
    ('GST 18%', 18.00),
    ('GST 28%', 28.00);

-- ============================================================================
-- 5. invoices
-- ============================================================================
CREATE TABLE invoices (
    id                  SERIAL PRIMARY KEY,
    invoice_number      VARCHAR(50) NOT NULL UNIQUE,
    customer_id         INTEGER NOT NULL REFERENCES customers(id),
    status              VARCHAR(20) NOT NULL DEFAULT 'draft'
                        CHECK (status IN (
                            'draft', 'pending_approval', 'approved',
                            'rejected', 'partially_paid', 'paid'
                        )),
    invoice_date        DATE NOT NULL DEFAULT CURRENT_DATE,
    due_date            DATE,
    subtotal            NUMERIC(14,2) NOT NULL DEFAULT 0,
    discount_amount     NUMERIC(14,2) NOT NULL DEFAULT 0,
    tax_amount          NUMERIC(14,2) NOT NULL DEFAULT 0,
    total_amount        NUMERIC(14,2) NOT NULL DEFAULT 0,
    paid_amount         NUMERIC(14,2) NOT NULL DEFAULT 0,
    outstanding_amount  NUMERIC(14,2) NOT NULL DEFAULT 0,
    notes               TEXT,
    created_by          INTEGER NOT NULL REFERENCES users(id),
    approved_by         INTEGER REFERENCES users(id),
    approved_at         TIMESTAMP,
    created_at          TIMESTAMP NOT NULL DEFAULT NOW(),
    updated_at          TIMESTAMP NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_invoices_customer_id   ON invoices(customer_id);
CREATE INDEX idx_invoices_status        ON invoices(status);
CREATE INDEX idx_invoices_invoice_date  ON invoices(invoice_date);

-- ============================================================================
-- 6. invoice_items
-- ============================================================================
CREATE TABLE invoice_items (
    id                SERIAL PRIMARY KEY,
    invoice_id        INTEGER NOT NULL REFERENCES invoices(id) ON DELETE CASCADE,
    description       VARCHAR(255) NOT NULL,
    quantity          NUMERIC(10,2) NOT NULL DEFAULT 1 CHECK (quantity > 0),
    unit_price        NUMERIC(14,2) NOT NULL CHECK (unit_price >= 0),
    discount_percent  NUMERIC(5,2) NOT NULL DEFAULT 0 CHECK (discount_percent BETWEEN 0 AND 100),
    tax_rate_id       INTEGER REFERENCES tax_rates(id),
    tax_percent       NUMERIC(5,2) NOT NULL DEFAULT 0,
    line_subtotal     NUMERIC(14,2) NOT NULL DEFAULT 0,
    line_tax_amount   NUMERIC(14,2) NOT NULL DEFAULT 0,
    line_total        NUMERIC(14,2) NOT NULL DEFAULT 0
);

CREATE INDEX idx_invoice_items_invoice_id ON invoice_items(invoice_id);

-- ============================================================================
-- 7. payments
-- ============================================================================
CREATE TABLE payments (
    id                SERIAL PRIMARY KEY,
    invoice_id        INTEGER NOT NULL REFERENCES invoices(id) ON DELETE CASCADE,
    amount            NUMERIC(14,2) NOT NULL CHECK (amount > 0),
    payment_date      DATE NOT NULL DEFAULT CURRENT_DATE,
    payment_method    VARCHAR(20) NOT NULL
                      CHECK (payment_method IN ('cash', 'bank_transfer', 'card', 'upi', 'cheque', 'other')),
    reference_number  VARCHAR(100),
    notes             TEXT,
    recorded_by       INTEGER NOT NULL REFERENCES users(id),
    created_at        TIMESTAMP NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_payments_invoice_id ON payments(invoice_id);

-- ============================================================================
-- 8. audit_logs
-- ============================================================================
CREATE TABLE audit_logs (
    id          SERIAL PRIMARY KEY,
    user_id     INTEGER REFERENCES users(id),
    action      VARCHAR(50) NOT NULL,
    entity_type VARCHAR(50),
    entity_id   INTEGER,
    details     JSONB,
    ip_address  VARCHAR(45),
    created_at  TIMESTAMP NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_audit_logs_user_id ON audit_logs(user_id);
CREATE INDEX idx_audit_logs_entity  ON audit_logs(entity_type, entity_id);

-- ============================================================================
-- Trigger: keep updated_at fresh
-- ============================================================================
CREATE OR REPLACE FUNCTION set_updated_at()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trg_users_updated_at
    BEFORE UPDATE ON users
    FOR EACH ROW EXECUTE FUNCTION set_updated_at();

CREATE TRIGGER trg_customers_updated_at
    BEFORE UPDATE ON customers
    FOR EACH ROW EXECUTE FUNCTION set_updated_at();

CREATE TRIGGER trg_invoices_updated_at
    BEFORE UPDATE ON invoices
    FOR EACH ROW EXECUTE FUNCTION set_updated_at();

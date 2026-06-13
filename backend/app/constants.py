"""
Shared constants: roles, invoice statuses, payment methods.
"""


class UserRole:
    ADMIN = "Admin"
    FINANCE = "Finance"
    EMPLOYEE = "Employee"

    ALL = (ADMIN, FINANCE, EMPLOYEE)
    APPROVER_ROLES = (ADMIN, FINANCE)


class InvoiceStatus:
    DRAFT = "draft"
    PENDING_APPROVAL = "pending_approval"
    APPROVED = "approved"
    REJECTED = "rejected"
    PARTIALLY_PAID = "partially_paid"
    PAID = "paid"

    ALL = (DRAFT, PENDING_APPROVAL, APPROVED, REJECTED, PARTIALLY_PAID, PAID)


class PaymentMethod:
    CASH = "cash"
    BANK_TRANSFER = "bank_transfer"
    CARD = "card"
    UPI = "upi"
    CHEQUE = "cheque"
    OTHER = "other"

    ALL = (CASH, BANK_TRANSFER, CARD, UPI, CHEQUE, OTHER)


class AuditAction:
    LOGIN = "LOGIN"
    CREATE_CUSTOMER = "CREATE_CUSTOMER"
    UPDATE_CUSTOMER = "UPDATE_CUSTOMER"
    CREATE_INVOICE = "CREATE_INVOICE"
    UPDATE_INVOICE = "UPDATE_INVOICE"
    DELETE_INVOICE = "DELETE_INVOICE"
    SUBMIT_INVOICE = "SUBMIT_INVOICE"
    APPROVE_INVOICE = "APPROVE_INVOICE"
    REJECT_INVOICE = "REJECT_INVOICE"
    RECORD_PAYMENT = "RECORD_PAYMENT"
    CREATE_USER = "CREATE_USER"
    UPDATE_USER = "UPDATE_USER"

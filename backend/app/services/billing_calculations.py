"""
Billing math: per-line GST/discount calculation and invoice-level totals.

All amounts are rounded to 2 decimal places to avoid floating-point drift.
"""
from decimal import ROUND_HALF_UP, Decimal

from app.models.invoice import Invoice
from app.models.invoice_item import InvoiceItem


def _round2(value) -> Decimal:
    return Decimal(str(value)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def compute_line_amounts(
    *, quantity: float, unit_price: float, discount_percent: float, tax_percent: float
) -> dict[str, Decimal]:
    """
    Compute subtotal/tax/total for a single invoice line.

    line_subtotal = (quantity * unit_price) * (1 - discount_percent / 100)
    line_tax      = line_subtotal * (tax_percent / 100)
    line_total    = line_subtotal + line_tax
    """
    qty = Decimal(str(quantity))
    price = Decimal(str(unit_price))
    discount = Decimal(str(discount_percent)) / Decimal("100")
    tax = Decimal(str(tax_percent)) / Decimal("100")

    gross = qty * price
    line_subtotal = _round2(gross * (Decimal("1") - discount))
    line_tax_amount = _round2(line_subtotal * tax)
    line_total = _round2(line_subtotal + line_tax_amount)

    return {
        "line_subtotal": line_subtotal,
        "line_tax_amount": line_tax_amount,
        "line_total": line_total,
    }


def recalculate_invoice_totals(invoice: Invoice) -> None:
    """
    Recompute invoice.subtotal, tax_amount, total_amount, and
    outstanding_amount from the current invoice.items and paid_amount.

    Mutates `invoice` in place. Caller is responsible for committing.
    """
    subtotal = sum((Decimal(str(item.line_subtotal)) for item in invoice.items), Decimal("0"))
    tax_amount = sum((Decimal(str(item.line_tax_amount)) for item in invoice.items), Decimal("0"))
    discount_amount = Decimal(str(invoice.discount_amount or 0))

    total_amount = _round2(subtotal - discount_amount + tax_amount)
    paid_amount = Decimal(str(invoice.paid_amount or 0))
    outstanding_amount = _round2(total_amount - paid_amount)
    if outstanding_amount < 0:
        outstanding_amount = Decimal("0.00")

    invoice.subtotal = _round2(subtotal)
    invoice.tax_amount = _round2(tax_amount)
    invoice.total_amount = total_amount
    invoice.outstanding_amount = outstanding_amount


def build_invoice_item(data, tax_percent: float) -> InvoiceItem:
    """Build an InvoiceItem ORM object (unsaved) from an InvoiceItemCreate schema."""
    amounts = compute_line_amounts(
        quantity=data.quantity,
        unit_price=data.unit_price,
        discount_percent=data.discount_percent,
        tax_percent=tax_percent,
    )
    return InvoiceItem(
        description=data.description,
        quantity=data.quantity,
        unit_price=data.unit_price,
        discount_percent=data.discount_percent,
        tax_rate_id=data.tax_rate_id,
        tax_percent=tax_percent,
        line_subtotal=amounts["line_subtotal"],
        line_tax_amount=amounts["line_tax_amount"],
        line_total=amounts["line_total"],
    )

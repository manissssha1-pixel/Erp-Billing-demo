"""Pure unit tests for GST/discount math — no database required."""
from decimal import Decimal

from app.models.invoice import Invoice
from app.models.invoice_item import InvoiceItem
from app.services.billing_calculations import compute_line_amounts, recalculate_invoice_totals


def test_compute_line_amounts_applies_discount_then_tax():
    result = compute_line_amounts(quantity=2, unit_price=1000, discount_percent=10, tax_percent=18)

    assert result["line_subtotal"] == Decimal("1800.00")  # (2*1000) * 0.90
    assert result["line_tax_amount"] == Decimal("324.00")  # 1800 * 0.18
    assert result["line_total"] == Decimal("2124.00")


def test_compute_line_amounts_rounds_half_up():
    # 3 * 10.005 = 30.015 -> rounds to 30.02 (ROUND_HALF_UP)
    result = compute_line_amounts(quantity=3, unit_price=10.005, discount_percent=0, tax_percent=0)
    assert result["line_subtotal"] == Decimal("30.02")


def test_recalculate_invoice_totals_combines_items_and_invoice_discount():
    invoice = Invoice(discount_amount=Decimal("10.00"), paid_amount=Decimal("0"))
    invoice.items = [
        InvoiceItem(
            description="Item A",
            quantity=1,
            unit_price=100,
            discount_percent=0,
            tax_percent=18,
            line_subtotal=Decimal("100.00"),
            line_tax_amount=Decimal("18.00"),
            line_total=Decimal("118.00"),
        ),
        InvoiceItem(
            description="Item B",
            quantity=1,
            unit_price=50,
            discount_percent=0,
            tax_percent=0,
            line_subtotal=Decimal("50.00"),
            line_tax_amount=Decimal("0.00"),
            line_total=Decimal("50.00"),
        ),
    ]

    recalculate_invoice_totals(invoice)

    assert invoice.subtotal == Decimal("150.00")
    assert invoice.tax_amount == Decimal("18.00")
    assert invoice.total_amount == Decimal("158.00")  # 150 - 10 + 18
    assert invoice.outstanding_amount == Decimal("158.00")


def test_recalculate_invoice_totals_floors_outstanding_at_zero():
    invoice = Invoice(discount_amount=Decimal("0"), paid_amount=Decimal("500.00"))
    invoice.items = [
        InvoiceItem(
            description="Item A",
            quantity=1,
            unit_price=100,
            discount_percent=0,
            tax_percent=0,
            line_subtotal=Decimal("100.00"),
            line_tax_amount=Decimal("0.00"),
            line_total=Decimal("100.00"),
        ),
    ]

    recalculate_invoice_totals(invoice)

    assert invoice.total_amount == Decimal("100.00")
    assert invoice.outstanding_amount == Decimal("0.00")

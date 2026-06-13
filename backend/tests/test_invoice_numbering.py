"""Unit test for invoice number formatting — no database required."""
from datetime import date
from unittest.mock import patch

from app.services.invoice_numbering import generate_invoice_number


def test_generate_invoice_number_format():
    with patch("app.services.invoice_numbering.count_invoices_for_year", return_value=4):
        number = generate_invoice_number(db=None, invoice_date=date(2026, 3, 1))

    assert number == "INV-2026-0005"


def test_generate_invoice_number_first_of_year():
    with patch("app.services.invoice_numbering.count_invoices_for_year", return_value=0):
        number = generate_invoice_number(db=None, invoice_date=date(2027, 1, 15))

    assert number == "INV-2027-0001"

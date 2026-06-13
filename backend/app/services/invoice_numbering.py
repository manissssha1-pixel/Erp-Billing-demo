"""
Invoice number generation.

Format: INV-{YEAR}-{SEQ:04d}, e.g. INV-2026-0001

The sequence is derived from the count of invoices already created for the
given calendar year (based on invoice_date), so each year restarts at 0001.
"""
from datetime import date

from sqlalchemy.orm import Session

from app.crud.invoice import count_invoices_for_year


def generate_invoice_number(db: Session, invoice_date: date) -> str:
    year = invoice_date.year
    existing_count = count_invoices_for_year(db, year)
    sequence = existing_count + 1
    return f"INV-{year}-{sequence:04d}"

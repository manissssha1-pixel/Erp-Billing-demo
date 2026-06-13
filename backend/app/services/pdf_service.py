"""
Invoice PDF generation using ReportLab.

Produces a simple, print-friendly invoice document: company/customer header,
a line-item table, and a totals summary. Returned as raw PDF bytes so the
router can stream it back with a `application/pdf` content type.
"""
import io

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

from app.models.invoice import Invoice


def generate_invoice_pdf(invoice: Invoice) -> bytes:
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        topMargin=20 * mm,
        bottomMargin=20 * mm,
        leftMargin=18 * mm,
        rightMargin=18 * mm,
        title=f"Invoice {invoice.invoice_number}",
    )
    styles = getSampleStyleSheet()
    elements = []

    elements.append(Paragraph("ERP Billing & Invoice Management System", styles["Title"]))
    elements.append(Paragraph(f"Invoice #{invoice.invoice_number}", styles["Heading2"]))
    elements.append(Spacer(1, 6 * mm))

    customer = invoice.customer
    info_data = [
        ["Bill To:", customer.name],
        ["Email:", customer.email or "-"],
        ["Phone:", customer.phone or "-"],
        ["GSTIN:", customer.gstin or "-"],
        ["Billing Address:", customer.billing_address or "-"],
        ["Invoice Date:", invoice.invoice_date.isoformat()],
        ["Due Date:", invoice.due_date.isoformat() if invoice.due_date else "-"],
        ["Status:", invoice.status.replace("_", " ").title()],
    ]
    info_table = Table(info_data, colWidths=[40 * mm, 120 * mm])
    info_table.setStyle(
        TableStyle(
            [
                ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, -1), 9),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 2),
            ]
        )
    )
    elements.append(info_table)
    elements.append(Spacer(1, 8 * mm))

    item_header = ["#", "Description", "Qty", "Unit Price", "Disc %", "Tax %", "Line Total"]
    item_rows = [item_header]
    for idx, item in enumerate(invoice.items, start=1):
        item_rows.append(
            [
                str(idx),
                item.description,
                f"{float(item.quantity):.2f}",
                f"{float(item.unit_price):.2f}",
                f"{float(item.discount_percent):.2f}",
                f"{float(item.tax_percent):.2f}",
                f"{float(item.line_total):.2f}",
            ]
        )

    items_table = Table(
        item_rows,
        colWidths=[10 * mm, 70 * mm, 18 * mm, 25 * mm, 18 * mm, 18 * mm, 25 * mm],
        repeatRows=1,
    )
    items_table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1f2937")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, -1), 8),
                ("ALIGN", (2, 0), (-1, -1), "RIGHT"),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#d1d5db")),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f9fafb")]),
            ]
        )
    )
    elements.append(items_table)
    elements.append(Spacer(1, 6 * mm))

    totals_data = [
        ["Subtotal:", f"{float(invoice.subtotal):.2f}"],
        ["Discount:", f"-{float(invoice.discount_amount):.2f}"],
        ["Tax:", f"{float(invoice.tax_amount):.2f}"],
        ["Total Amount:", f"{float(invoice.total_amount):.2f}"],
        ["Paid Amount:", f"{float(invoice.paid_amount):.2f}"],
        ["Outstanding Balance:", f"{float(invoice.outstanding_amount):.2f}"],
    ]
    totals_table = Table(totals_data, colWidths=[140 * mm, 26 * mm])
    totals_table.setStyle(
        TableStyle(
            [
                ("ALIGN", (1, 0), (1, -1), "RIGHT"),
                ("FONTNAME", (0, 3), (-1, 3), "Helvetica-Bold"),
                ("FONTNAME", (0, 5), (-1, 5), "Helvetica-Bold"),
                ("LINEABOVE", (0, 3), (-1, 3), 0.5, colors.HexColor("#9ca3af")),
                ("FONTSIZE", (0, 0), (-1, -1), 9),
            ]
        )
    )
    elements.append(totals_table)

    if invoice.notes:
        elements.append(Spacer(1, 8 * mm))
        elements.append(Paragraph("Notes", styles["Heading4"]))
        elements.append(Paragraph(invoice.notes, styles["Normal"]))

    doc.build(elements)
    return buffer.getvalue()

import type { InvoiceItemCreate, TaxRateOut } from "../types";

/**
 * Client-side mirror of the backend rounding/GST calculation in
 * app/services/billing_calculations.py, used only for a live preview while
 * editing an invoice. The authoritative totals are always recomputed by the
 * backend on save.
 */
function round2(value: number): number {
  return Math.round((value + Number.EPSILON) * 100) / 100;
}

export interface LineAmounts {
  tax_percent: number;
  line_subtotal: number;
  line_tax_amount: number;
  line_total: number;
}

export function computeLineAmounts(item: InvoiceItemCreate, taxRates: TaxRateOut[]): LineAmounts {
  const taxPercent = item.tax_rate_id != null ? taxRates.find((rate) => rate.id === item.tax_rate_id)?.rate_percent ?? 0 : 0;
  const discount = (item.discount_percent ?? 0) / 100;
  const gross = item.quantity * item.unit_price;
  const lineSubtotal = round2(gross * (1 - discount));
  const lineTaxAmount = round2(lineSubtotal * (taxPercent / 100));
  const lineTotal = round2(lineSubtotal + lineTaxAmount);

  return { tax_percent: taxPercent, line_subtotal: lineSubtotal, line_tax_amount: lineTaxAmount, line_total: lineTotal };
}

export interface InvoiceTotals {
  subtotal: number;
  tax_amount: number;
  total_amount: number;
}

export function computeInvoiceTotals(items: InvoiceItemCreate[], discountAmount: number, taxRates: TaxRateOut[]): InvoiceTotals {
  let subtotal = 0;
  let taxAmount = 0;

  for (const item of items) {
    const amounts = computeLineAmounts(item, taxRates);
    subtotal += amounts.line_subtotal;
    taxAmount += amounts.line_tax_amount;
  }

  subtotal = round2(subtotal);
  taxAmount = round2(taxAmount);
  const totalAmount = round2(subtotal - (discountAmount || 0) + taxAmount);

  return { subtotal, tax_amount: taxAmount, total_amount: totalAmount };
}

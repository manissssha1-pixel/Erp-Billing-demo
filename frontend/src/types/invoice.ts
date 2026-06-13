export type InvoiceStatus =
  | "draft"
  | "pending_approval"
  | "approved"
  | "rejected"
  | "partially_paid"
  | "paid";

export interface InvoiceItemCreate {
  description: string;
  quantity: number;
  unit_price: number;
  discount_percent?: number;
  tax_rate_id?: number | null;
}

export interface InvoiceItemOut {
  id: number;
  description: string;
  quantity: number;
  unit_price: number;
  discount_percent: number;
  tax_rate_id: number | null;
  tax_percent: number;
  line_subtotal: number;
  line_tax_amount: number;
  line_total: number;
}

export interface InvoiceCreate {
  customer_id: number;
  invoice_date?: string;
  due_date?: string | null;
  discount_amount?: number;
  notes?: string | null;
  items: InvoiceItemCreate[];
}

export type InvoiceUpdate = Partial<InvoiceCreate>;

export interface InvoiceStatusUpdate {
  status: "approved" | "rejected";
  notes?: string | null;
}

export interface InvoiceOut {
  id: number;
  invoice_number: string;
  customer_id: number;
  status: InvoiceStatus;
  invoice_date: string;
  due_date: string | null;
  subtotal: number;
  discount_amount: number;
  tax_amount: number;
  total_amount: number;
  paid_amount: number;
  outstanding_amount: number;
  notes: string | null;
  created_by: number;
  approved_by: number | null;
  approved_at: string | null;
  created_at: string;
  updated_at: string;
  items: InvoiceItemOut[];
}

export interface InvoiceListItem {
  id: number;
  invoice_number: string;
  customer_id: number;
  status: InvoiceStatus;
  invoice_date: string;
  due_date: string | null;
  total_amount: number;
  paid_amount: number;
  outstanding_amount: number;
}

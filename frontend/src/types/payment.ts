export type PaymentMethod = "cash" | "bank_transfer" | "card" | "upi" | "cheque" | "other";

export interface PaymentCreate {
  amount: number;
  payment_date?: string;
  payment_method: PaymentMethod;
  reference_number?: string | null;
  notes?: string | null;
}

export interface PaymentOut {
  id: number;
  invoice_id: number;
  amount: number;
  payment_date: string;
  payment_method: PaymentMethod;
  reference_number: string | null;
  notes: string | null;
  recorded_by: number;
  created_at: string;
}

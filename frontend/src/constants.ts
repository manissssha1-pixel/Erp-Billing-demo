import type { InvoiceStatus, PaymentMethod, Role } from "./types";

export const ROLES: Role[] = ["Admin", "Finance", "Employee"];

export const APPROVER_ROLES: Role[] = ["Admin", "Finance"];

export const INVOICE_STATUSES: InvoiceStatus[] = [
  "draft",
  "pending_approval",
  "approved",
  "rejected",
  "partially_paid",
  "paid",
];

export const INVOICE_STATUS_LABELS: Record<InvoiceStatus, string> = {
  draft: "Draft",
  pending_approval: "Pending Approval",
  approved: "Approved",
  rejected: "Rejected",
  partially_paid: "Partially Paid",
  paid: "Paid",
};

export const INVOICE_STATUS_COLORS: Record<InvoiceStatus, "gray" | "blue" | "green" | "red" | "yellow" | "purple"> = {
  draft: "gray",
  pending_approval: "yellow",
  approved: "blue",
  rejected: "red",
  partially_paid: "purple",
  paid: "green",
};

export const PAYMENT_METHODS: PaymentMethod[] = [
  "cash",
  "bank_transfer",
  "card",
  "upi",
  "cheque",
  "other",
];

export const PAYMENT_METHOD_LABELS: Record<PaymentMethod, string> = {
  cash: "Cash",
  bank_transfer: "Bank Transfer",
  card: "Card",
  upi: "UPI",
  cheque: "Cheque",
  other: "Other",
};

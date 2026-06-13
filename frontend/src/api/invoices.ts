import { apiClient } from "./client";
import type {
  InvoiceCreate,
  InvoiceListItem,
  InvoiceOut,
  InvoiceStatus,
  InvoiceStatusUpdate,
  InvoiceUpdate,
  PaymentCreate,
  PaymentOut,
} from "../types";

export interface InvoiceListParams {
  status?: InvoiceStatus;
  customer_id?: number;
  skip?: number;
  limit?: number;
}

export async function listInvoices(params: InvoiceListParams = {}): Promise<InvoiceListItem[]> {
  const response = await apiClient.get<InvoiceListItem[]>("/invoices/", { params });
  return response.data;
}

export async function getInvoice(id: number): Promise<InvoiceOut> {
  const response = await apiClient.get<InvoiceOut>(`/invoices/${id}`);
  return response.data;
}

export async function createInvoice(data: InvoiceCreate): Promise<InvoiceOut> {
  const response = await apiClient.post<InvoiceOut>("/invoices/", data);
  return response.data;
}

export async function updateInvoice(id: number, data: InvoiceUpdate): Promise<InvoiceOut> {
  const response = await apiClient.put<InvoiceOut>(`/invoices/${id}`, data);
  return response.data;
}

export async function deleteInvoice(id: number): Promise<void> {
  await apiClient.delete(`/invoices/${id}`);
}

export async function submitInvoice(id: number): Promise<InvoiceOut> {
  const response = await apiClient.post<InvoiceOut>(`/invoices/${id}/submit`);
  return response.data;
}

export async function reviewInvoice(id: number, data: InvoiceStatusUpdate): Promise<InvoiceOut> {
  const response = await apiClient.post<InvoiceOut>(`/invoices/${id}/review`, data);
  return response.data;
}

export async function downloadInvoicePdf(id: number): Promise<Blob> {
  const response = await apiClient.get(`/invoices/${id}/pdf`, { responseType: "blob" });
  return response.data;
}

export async function listInvoicePayments(id: number): Promise<PaymentOut[]> {
  const response = await apiClient.get<PaymentOut[]>(`/invoices/${id}/payments`);
  return response.data;
}

export async function recordInvoicePayment(id: number, data: PaymentCreate): Promise<PaymentOut> {
  const response = await apiClient.post<PaymentOut>(`/invoices/${id}/payments`, data);
  return response.data;
}

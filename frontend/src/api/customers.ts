import { apiClient } from "./client";
import type { CustomerCreate, CustomerOut, CustomerUpdate } from "../types";

export async function listCustomers(search?: string): Promise<CustomerOut[]> {
  const response = await apiClient.get<CustomerOut[]>("/customers/", {
    params: search ? { search } : undefined,
  });
  return response.data;
}

export async function getCustomer(id: number): Promise<CustomerOut> {
  const response = await apiClient.get<CustomerOut>(`/customers/${id}`);
  return response.data;
}

export async function createCustomer(data: CustomerCreate): Promise<CustomerOut> {
  const response = await apiClient.post<CustomerOut>("/customers/", data);
  return response.data;
}

export async function updateCustomer(id: number, data: CustomerUpdate): Promise<CustomerOut> {
  const response = await apiClient.put<CustomerOut>(`/customers/${id}`, data);
  return response.data;
}

export async function deleteCustomer(id: number): Promise<void> {
  await apiClient.delete(`/customers/${id}`);
}

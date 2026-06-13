import { apiClient } from "./client";
import type { TaxRateOut } from "../types";

export async function listTaxRates(): Promise<TaxRateOut[]> {
  const response = await apiClient.get<TaxRateOut[]>("/tax-rates/");
  return response.data;
}

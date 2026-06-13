import { apiClient } from "./client";
import type { DashboardSummary, MonthlyRevenuePoint } from "../types";

export async function getDashboardSummary(): Promise<DashboardSummary> {
  const response = await apiClient.get<DashboardSummary>("/dashboard/summary");
  return response.data;
}

export async function getMonthlyRevenue(months = 12): Promise<MonthlyRevenuePoint[]> {
  const response = await apiClient.get<MonthlyRevenuePoint[]>("/dashboard/monthly-revenue", {
    params: { months },
  });
  return response.data;
}

export interface DashboardSummary {
  total_invoices: number;
  total_revenue: number;
  pending_invoices: number;
  paid_invoices: number;
  outstanding_amount: number;
}

export interface MonthlyRevenuePoint {
  month: string;
  revenue: number;
}

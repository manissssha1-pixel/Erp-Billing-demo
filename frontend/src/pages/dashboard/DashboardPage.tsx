import { useQuery } from "@tanstack/react-query";
import {
  Bar,
  BarChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { getDashboardSummary, getMonthlyRevenue } from "../../api/dashboard";
import { Card, Spinner } from "../../components/ui";
import { formatCurrency, formatMonth } from "../../utils/format";

export function DashboardPage() {
  const summaryQuery = useQuery({ queryKey: ["dashboard", "summary"], queryFn: getDashboardSummary });
  const revenueQuery = useQuery({
    queryKey: ["dashboard", "monthly-revenue"],
    queryFn: () => getMonthlyRevenue(12),
  });

  const summary = summaryQuery.data;

  const kpis = [
    { label: "Total Invoices", value: summary ? summary.total_invoices.toLocaleString("en-IN") : "—" },
    { label: "Total Revenue", value: summary ? formatCurrency(summary.total_revenue) : "—" },
    { label: "Pending Invoices", value: summary ? summary.pending_invoices.toLocaleString("en-IN") : "—" },
    { label: "Paid Invoices", value: summary ? summary.paid_invoices.toLocaleString("en-IN") : "—" },
    { label: "Outstanding Amount", value: summary ? formatCurrency(summary.outstanding_amount) : "—" },
  ];

  return (
    <div className="flex flex-col gap-6">
      <div>
        <h1 className="text-2xl font-bold text-gray-900">Dashboard</h1>
        <p className="text-sm text-gray-500">Overview of billing activity and revenue.</p>
      </div>

      {summaryQuery.isLoading ? (
        <Spinner label="Loading summary..." />
      ) : (
        <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-5">
          {kpis.map((kpi) => (
            <Card key={kpi.label} className="text-center">
              <p className="text-sm font-medium text-gray-500">{kpi.label}</p>
              <p className="mt-2 text-2xl font-semibold text-gray-900">{kpi.value}</p>
            </Card>
          ))}
        </div>
      )}

      <Card title="Monthly Revenue">
        {revenueQuery.isLoading ? (
          <Spinner label="Loading chart..." />
        ) : (
          <div className="h-80 w-full">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={revenueQuery.data ?? []}>
                <CartesianGrid strokeDasharray="3 3" vertical={false} />
                <XAxis dataKey="month" tickFormatter={(value: string) => formatMonth(value)} />
                <YAxis tickFormatter={(value: number) => formatCurrency(value)} width={100} />
                <Tooltip
                  formatter={(value: number) => formatCurrency(value)}
                  labelFormatter={(label: string) => formatMonth(label)}
                />
                <Bar dataKey="revenue" fill="#2563eb" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        )}
      </Card>
    </div>
  );
}

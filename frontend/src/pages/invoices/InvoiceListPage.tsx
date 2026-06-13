import { useMemo, useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { useNavigate } from "react-router-dom";
import { listInvoices } from "../../api/invoices";
import { listCustomers } from "../../api/customers";
import { Badge, Button, Card, Select, Spinner, Table, type TableColumn } from "../../components/ui";
import { INVOICE_STATUS_COLORS, INVOICE_STATUS_LABELS, INVOICE_STATUSES } from "../../constants";
import { formatCurrency, formatDate } from "../../utils/format";
import type { InvoiceListItem, InvoiceStatus } from "../../types";

export function InvoiceListPage() {
  const navigate = useNavigate();
  const [status, setStatus] = useState<InvoiceStatus | "">("");
  const [customerId, setCustomerId] = useState<number | "">("");

  const customersQuery = useQuery({ queryKey: ["customers"], queryFn: () => listCustomers() });
  const invoicesQuery = useQuery({
    queryKey: ["invoices", { status, customerId }],
    queryFn: () =>
      listInvoices({
        status: status || undefined,
        customer_id: customerId === "" ? undefined : customerId,
      }),
  });

  const customerNames = useMemo(() => {
    const map = new Map<number, string>();
    for (const customer of customersQuery.data ?? []) {
      map.set(customer.id, customer.name);
    }
    return map;
  }, [customersQuery.data]);

  const columns: TableColumn<InvoiceListItem>[] = [
    { header: "Invoice #", accessor: (row) => row.invoice_number },
    { header: "Customer", accessor: (row) => customerNames.get(row.customer_id) ?? `#${row.customer_id}` },
    {
      header: "Status",
      accessor: (row) => <Badge color={INVOICE_STATUS_COLORS[row.status]}>{INVOICE_STATUS_LABELS[row.status]}</Badge>,
    },
    { header: "Invoice Date", accessor: (row) => formatDate(row.invoice_date) },
    { header: "Due Date", accessor: (row) => formatDate(row.due_date) },
    { header: "Total", accessor: (row) => formatCurrency(row.total_amount), className: "text-right" },
    { header: "Outstanding", accessor: (row) => formatCurrency(row.outstanding_amount), className: "text-right" },
  ];

  return (
    <div className="flex flex-col gap-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Invoices</h1>
          <p className="text-sm text-gray-500">View, create, and manage billing invoices.</p>
        </div>
        <Button onClick={() => navigate("/invoices/new")}>New Invoice</Button>
      </div>

      <Card>
        <div className="mb-4 flex flex-wrap gap-4">
          <Select
            label="Status"
            value={status}
            onChange={(event) => setStatus(event.target.value as InvoiceStatus | "")}
            className="max-w-xs"
          >
            <option value="">All statuses</option>
            {INVOICE_STATUSES.map((value) => (
              <option key={value} value={value}>
                {INVOICE_STATUS_LABELS[value]}
              </option>
            ))}
          </Select>
          <Select
            label="Customer"
            value={customerId}
            onChange={(event) => setCustomerId(event.target.value === "" ? "" : Number(event.target.value))}
            className="max-w-xs"
          >
            <option value="">All customers</option>
            {(customersQuery.data ?? []).map((customer) => (
              <option key={customer.id} value={customer.id}>
                {customer.name}
              </option>
            ))}
          </Select>
        </div>

        {invoicesQuery.isLoading ? (
          <Spinner label="Loading invoices..." />
        ) : (
          <Table
            columns={columns}
            data={invoicesQuery.data ?? []}
            keyExtractor={(row) => row.id}
            emptyMessage="No invoices found."
            onRowClick={(row) => navigate(`/invoices/${row.id}`)}
          />
        )}
      </Card>
    </div>
  );
}

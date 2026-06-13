import { useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { useNavigate, useParams } from "react-router-dom";
import {
  deleteInvoice,
  downloadInvoicePdf,
  getInvoice,
  listInvoicePayments,
  recordInvoicePayment,
  reviewInvoice,
  submitInvoice,
} from "../../api/invoices";
import { getCustomer } from "../../api/customers";
import { getErrorMessage } from "../../api/client";
import { Badge, Button, Card, Spinner, Table, type TableColumn } from "../../components/ui";
import { useAuth } from "../../hooks/useAuth";
import { INVOICE_STATUS_COLORS, INVOICE_STATUS_LABELS, PAYMENT_METHOD_LABELS } from "../../constants";
import { formatCurrency, formatDate, formatDateTime } from "../../utils/format";
import type { InvoiceItemOut, PaymentCreate, PaymentOut } from "../../types";
import { PaymentFormModal } from "./PaymentFormModal";

const EDITABLE_STATUSES = ["draft", "rejected"];

export function InvoiceDetailPage() {
  const { id } = useParams();
  const invoiceId = Number(id);
  const navigate = useNavigate();
  const queryClient = useQueryClient();
  const { user } = useAuth();

  const [isPaymentModalOpen, setIsPaymentModalOpen] = useState(false);
  const [actionError, setActionError] = useState<string | null>(null);
  const [paymentError, setPaymentError] = useState<string | null>(null);

  const invoiceQuery = useQuery({ queryKey: ["invoices", invoiceId], queryFn: () => getInvoice(invoiceId) });
  const invoice = invoiceQuery.data;

  const customerQuery = useQuery({
    queryKey: ["customers", invoice?.customer_id],
    queryFn: () => getCustomer(invoice ? invoice.customer_id : 0),
    enabled: Boolean(invoice),
  });

  const paymentsQuery = useQuery({
    queryKey: ["invoices", invoiceId, "payments"],
    queryFn: () => listInvoicePayments(invoiceId),
    enabled: Boolean(invoice),
  });

  function invalidateInvoice() {
    queryClient.invalidateQueries({ queryKey: ["invoices", invoiceId] });
    queryClient.invalidateQueries({ queryKey: ["invoices"] });
  }

  const submitMutation = useMutation({
    mutationFn: () => submitInvoice(invoiceId),
    onSuccess: () => {
      setActionError(null);
      invalidateInvoice();
    },
    onError: (err) => setActionError(getErrorMessage(err)),
  });

  const reviewMutation = useMutation({
    mutationFn: (status: "approved" | "rejected") => reviewInvoice(invoiceId, { status }),
    onSuccess: () => {
      setActionError(null);
      invalidateInvoice();
    },
    onError: (err) => setActionError(getErrorMessage(err)),
  });

  const deleteMutation = useMutation({
    mutationFn: () => deleteInvoice(invoiceId),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["invoices"] });
      navigate("/invoices");
    },
    onError: (err) => setActionError(getErrorMessage(err)),
  });

  const paymentMutation = useMutation({
    mutationFn: (data: PaymentCreate) => recordInvoicePayment(invoiceId, data),
    onSuccess: () => {
      setPaymentError(null);
      invalidateInvoice();
      queryClient.invalidateQueries({ queryKey: ["invoices", invoiceId, "payments"] });
      setIsPaymentModalOpen(false);
    },
    onError: (err) => setPaymentError(getErrorMessage(err)),
  });

  async function handleDownloadPdf() {
    if (!invoice) return;
    const blob = await downloadInvoicePdf(invoice.id);
    const url = window.URL.createObjectURL(blob);
    const link = document.createElement("a");
    link.href = url;
    link.download = `${invoice.invoice_number}.pdf`;
    document.body.appendChild(link);
    link.click();
    link.remove();
    window.URL.revokeObjectURL(url);
  }

  function handleDelete() {
    if (window.confirm("Delete this draft invoice? This cannot be undone.")) {
      deleteMutation.mutate();
    }
  }

  function handleReject() {
    if (window.confirm("Reject this invoice and send it back to draft for revision?")) {
      reviewMutation.mutate("rejected");
    }
  }

  if (invoiceQuery.isLoading || !invoice) {
    return <Spinner label="Loading invoice..." />;
  }

  const isOwner = invoice.created_by === user?.id;
  const isPrivileged = user?.role === "Admin" || user?.role === "Finance";
  const isAdmin = user?.role === "Admin";

  const canEdit = EDITABLE_STATUSES.includes(invoice.status) && (isOwner || isPrivileged);
  const canSubmit = canEdit;
  const canDelete = invoice.status === "draft" && (isOwner || isAdmin);
  const canReview = invoice.status === "pending_approval" && isPrivileged;
  const canRecordPayment = ["approved", "partially_paid"].includes(invoice.status) && isPrivileged;

  const itemColumns: TableColumn<InvoiceItemOut>[] = [
    { header: "Description", accessor: (row) => row.description },
    { header: "Qty", accessor: (row) => row.quantity, className: "text-right" },
    { header: "Unit Price", accessor: (row) => formatCurrency(row.unit_price), className: "text-right" },
    { header: "Discount %", accessor: (row) => `${row.discount_percent}%`, className: "text-right" },
    { header: "Tax %", accessor: (row) => `${row.tax_percent}%`, className: "text-right" },
    { header: "Line Total", accessor: (row) => formatCurrency(row.line_total), className: "text-right" },
  ];

  const paymentColumns: TableColumn<PaymentOut>[] = [
    { header: "Date", accessor: (row) => formatDate(row.payment_date) },
    { header: "Amount", accessor: (row) => formatCurrency(row.amount), className: "text-right" },
    { header: "Method", accessor: (row) => PAYMENT_METHOD_LABELS[row.payment_method] },
    { header: "Reference", accessor: (row) => row.reference_number ?? "—" },
    { header: "Recorded", accessor: (row) => formatDateTime(row.created_at) },
  ];

  return (
    <div className="flex flex-col gap-6">
      <div className="flex flex-wrap items-start justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">{invoice.invoice_number}</h1>
          <div className="mt-1 flex items-center gap-2">
            <Badge color={INVOICE_STATUS_COLORS[invoice.status]}>{INVOICE_STATUS_LABELS[invoice.status]}</Badge>
            <span className="text-sm text-gray-500">Created {formatDateTime(invoice.created_at)}</span>
          </div>
        </div>
        <div className="flex flex-wrap gap-2">
          <Button variant="secondary" onClick={handleDownloadPdf}>
            Download PDF
          </Button>
          {canEdit && (
            <Button variant="secondary" onClick={() => navigate(`/invoices/${invoice.id}/edit`)}>
              Edit
            </Button>
          )}
          {canSubmit && (
            <Button onClick={() => submitMutation.mutate()} isLoading={submitMutation.isPending}>
              Submit for Approval
            </Button>
          )}
          {canReview && (
            <>
              <Button onClick={() => reviewMutation.mutate("approved")} isLoading={reviewMutation.isPending}>
                Approve
              </Button>
              <Button variant="danger" onClick={handleReject} isLoading={reviewMutation.isPending}>
                Reject
              </Button>
            </>
          )}
          {canRecordPayment && (
            <Button onClick={() => setIsPaymentModalOpen(true)}>Record Payment</Button>
          )}
          {canDelete && (
            <Button variant="danger" onClick={handleDelete} isLoading={deleteMutation.isPending}>
              Delete
            </Button>
          )}
        </div>
      </div>

      {actionError && <p className="text-sm text-red-600">{actionError}</p>}

      <div className="grid grid-cols-1 gap-6 lg:grid-cols-3">
        <Card title="Customer" className="lg:col-span-1">
          {customerQuery.isLoading ? (
            <Spinner label="Loading customer..." />
          ) : customerQuery.data ? (
            <dl className="flex flex-col gap-2 text-sm">
              <div>
                <dt className="font-medium text-gray-500">Name</dt>
                <dd className="text-gray-900">{customerQuery.data.name}</dd>
              </div>
              <div>
                <dt className="font-medium text-gray-500">Email</dt>
                <dd className="text-gray-900">{customerQuery.data.email ?? "—"}</dd>
              </div>
              <div>
                <dt className="font-medium text-gray-500">Phone</dt>
                <dd className="text-gray-900">{customerQuery.data.phone ?? "—"}</dd>
              </div>
              <div>
                <dt className="font-medium text-gray-500">GSTIN</dt>
                <dd className="text-gray-900">{customerQuery.data.gstin ?? "—"}</dd>
              </div>
              <div>
                <dt className="font-medium text-gray-500">Billing Address</dt>
                <dd className="whitespace-pre-line text-gray-900">{customerQuery.data.billing_address ?? "—"}</dd>
              </div>
            </dl>
          ) : null}
        </Card>

        <Card title="Invoice Summary" className="lg:col-span-2">
          <dl className="grid grid-cols-2 gap-4 text-sm sm:grid-cols-3">
            <div>
              <dt className="font-medium text-gray-500">Invoice Date</dt>
              <dd className="text-gray-900">{formatDate(invoice.invoice_date)}</dd>
            </div>
            <div>
              <dt className="font-medium text-gray-500">Due Date</dt>
              <dd className="text-gray-900">{formatDate(invoice.due_date)}</dd>
            </div>
            <div>
              <dt className="font-medium text-gray-500">Subtotal</dt>
              <dd className="text-gray-900">{formatCurrency(invoice.subtotal)}</dd>
            </div>
            <div>
              <dt className="font-medium text-gray-500">Discount</dt>
              <dd className="text-gray-900">{formatCurrency(invoice.discount_amount)}</dd>
            </div>
            <div>
              <dt className="font-medium text-gray-500">Tax</dt>
              <dd className="text-gray-900">{formatCurrency(invoice.tax_amount)}</dd>
            </div>
            <div>
              <dt className="font-medium text-gray-500">Total</dt>
              <dd className="text-base font-semibold text-gray-900">{formatCurrency(invoice.total_amount)}</dd>
            </div>
            <div>
              <dt className="font-medium text-gray-500">Paid</dt>
              <dd className="text-gray-900">{formatCurrency(invoice.paid_amount)}</dd>
            </div>
            <div>
              <dt className="font-medium text-gray-500">Outstanding</dt>
              <dd className="text-gray-900">{formatCurrency(invoice.outstanding_amount)}</dd>
            </div>
            {invoice.notes && (
              <div className="col-span-2 sm:col-span-3">
                <dt className="font-medium text-gray-500">Notes</dt>
                <dd className="whitespace-pre-line text-gray-900">{invoice.notes}</dd>
              </div>
            )}
          </dl>
        </Card>
      </div>

      <Card title="Line Items">
        <Table columns={itemColumns} data={invoice.items} keyExtractor={(row) => row.id} />
      </Card>

      <Card title="Payment History">
        {paymentsQuery.isLoading ? (
          <Spinner label="Loading payments..." />
        ) : (
          <Table
            columns={paymentColumns}
            data={paymentsQuery.data ?? []}
            keyExtractor={(row) => row.id}
            emptyMessage="No payments recorded yet."
          />
        )}
      </Card>

      <PaymentFormModal
        isOpen={isPaymentModalOpen}
        isSaving={paymentMutation.isPending}
        errorMessage={paymentError}
        maxAmount={invoice.outstanding_amount}
        onClose={() => setIsPaymentModalOpen(false)}
        onSubmit={(data) => paymentMutation.mutate(data)}
      />
    </div>
  );
}

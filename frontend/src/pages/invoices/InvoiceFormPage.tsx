import { useEffect, useMemo } from "react";
import { useFieldArray, useForm } from "react-hook-form";
import { useNavigate, useParams } from "react-router-dom";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { createInvoice, getInvoice, updateInvoice } from "../../api/invoices";
import { listCustomers } from "../../api/customers";
import { listTaxRates } from "../../api/taxRates";
import { getErrorMessage } from "../../api/client";
import { Button, Card, Input, Select, Spinner, Textarea } from "../../components/ui";
import { computeInvoiceTotals, computeLineAmounts } from "../../utils/billing";
import { formatCurrency } from "../../utils/format";
import { INVOICE_STATUS_LABELS } from "../../constants";
import type { InvoiceCreate, InvoiceItemCreate } from "../../types";

interface InvoiceFormItem {
  description: string;
  quantity: number;
  unit_price: number;
  discount_percent: number;
  tax_rate_id: number | "";
}

interface InvoiceFormValues {
  customer_id: number | "";
  invoice_date: string;
  due_date: string;
  discount_amount: number;
  notes: string;
  items: InvoiceFormItem[];
}

const EMPTY_ITEM: InvoiceFormItem = {
  description: "",
  quantity: 1,
  unit_price: 0,
  discount_percent: 0,
  tax_rate_id: "",
};

const EMPTY_VALUES: InvoiceFormValues = {
  customer_id: "",
  invoice_date: new Date().toISOString().slice(0, 10),
  due_date: "",
  discount_amount: 0,
  notes: "",
  items: [EMPTY_ITEM],
};

const EDITABLE_STATUSES = ["draft", "rejected"];

function toLineItem(item: InvoiceFormItem): InvoiceItemCreate {
  return {
    description: item.description,
    quantity: Number(item.quantity) || 0,
    unit_price: Number(item.unit_price) || 0,
    discount_percent: Number(item.discount_percent) || 0,
    tax_rate_id: item.tax_rate_id === "" ? null : Number(item.tax_rate_id),
  };
}

export function InvoiceFormPage() {
  const { id } = useParams();
  const isEditMode = Boolean(id);
  const invoiceId = id ? Number(id) : undefined;
  const navigate = useNavigate();
  const queryClient = useQueryClient();

  const customersQuery = useQuery({ queryKey: ["customers"], queryFn: () => listCustomers() });
  const taxRatesQuery = useQuery({ queryKey: ["tax-rates"], queryFn: listTaxRates });
  const invoiceQuery = useQuery({
    queryKey: ["invoices", invoiceId],
    queryFn: () => getInvoice(invoiceId as number),
    enabled: isEditMode,
  });

  const {
    register,
    control,
    handleSubmit,
    reset,
    watch,
    formState: { errors, isSubmitting },
  } = useForm<InvoiceFormValues>({ defaultValues: EMPTY_VALUES });

  const { fields, append, remove } = useFieldArray({ control, name: "items" });

  useEffect(() => {
    if (isEditMode && invoiceQuery.data) {
      const invoice = invoiceQuery.data;
      reset({
        customer_id: invoice.customer_id,
        invoice_date: invoice.invoice_date,
        due_date: invoice.due_date ?? "",
        discount_amount: invoice.discount_amount,
        notes: invoice.notes ?? "",
        items: invoice.items.map((item) => ({
          description: item.description,
          quantity: item.quantity,
          unit_price: item.unit_price,
          discount_percent: item.discount_percent,
          tax_rate_id: item.tax_rate_id ?? "",
        })),
      });
    }
  }, [isEditMode, invoiceQuery.data, reset]);

  const watchedItems = watch("items");
  const watchedDiscount = watch("discount_amount");
  const taxRates = useMemo(() => taxRatesQuery.data ?? [], [taxRatesQuery.data]);

  const totals = useMemo(
    () => computeInvoiceTotals(watchedItems.map(toLineItem), Number(watchedDiscount) || 0, taxRates),
    [watchedItems, watchedDiscount, taxRates],
  );

  const saveMutation = useMutation({
    mutationFn: (payload: InvoiceCreate) =>
      isEditMode ? updateInvoice(invoiceId as number, payload) : createInvoice(payload),
    onSuccess: (invoice) => {
      queryClient.invalidateQueries({ queryKey: ["invoices"] });
      navigate(`/invoices/${invoice.id}`);
    },
  });

  function onSubmit(values: InvoiceFormValues) {
    const payload: InvoiceCreate = {
      customer_id: Number(values.customer_id),
      invoice_date: values.invoice_date || undefined,
      due_date: values.due_date || null,
      discount_amount: Number(values.discount_amount) || 0,
      notes: values.notes || null,
      items: values.items.map(toLineItem),
    };
    saveMutation.mutate(payload);
  }

  if (isEditMode && invoiceQuery.isLoading) {
    return <Spinner label="Loading invoice..." />;
  }

  if (isEditMode && invoiceQuery.data && !EDITABLE_STATUSES.includes(invoiceQuery.data.status)) {
    return (
      <Card>
        <p className="text-sm text-gray-600">
          This invoice can no longer be edited because it is{" "}
          <span className="font-medium">{INVOICE_STATUS_LABELS[invoiceQuery.data.status]}</span>.
        </p>
        <Button className="mt-4" variant="secondary" onClick={() => navigate(`/invoices/${invoiceId}`)}>
          Back to invoice
        </Button>
      </Card>
    );
  }

  return (
    <div className="flex flex-col gap-6">
      <div>
        <h1 className="text-2xl font-bold text-gray-900">{isEditMode ? "Edit Invoice" : "New Invoice"}</h1>
        <p className="text-sm text-gray-500">Fill in customer, line items, and billing details.</p>
      </div>

      <form onSubmit={handleSubmit(onSubmit)} className="flex flex-col gap-6">
        <Card title="Invoice Details">
          <div className="grid grid-cols-1 gap-4 sm:grid-cols-3">
            <Select
              label="Customer"
              error={errors.customer_id?.message}
              {...register("customer_id", { required: "Customer is required" })}
            >
              <option value="">Select a customer</option>
              {(customersQuery.data ?? []).map((customer) => (
                <option key={customer.id} value={customer.id}>
                  {customer.name}
                </option>
              ))}
            </Select>
            <Input label="Invoice Date" type="date" {...register("invoice_date")} />
            <Input label="Due Date" type="date" {...register("due_date")} />
          </div>
          <div className="mt-4">
            <Textarea label="Notes" rows={2} {...register("notes")} />
          </div>
        </Card>

        <Card
          title="Line Items"
          actions={
            <Button type="button" variant="secondary" size="sm" onClick={() => append({ ...EMPTY_ITEM })}>
              Add Item
            </Button>
          }
        >
          <div className="flex flex-col gap-4">
            {fields.map((field, index) => {
              const item = watchedItems[index];
              const amounts = item ? computeLineAmounts(toLineItem(item), taxRates) : null;

              return (
                <div key={field.id} className="rounded-md border border-gray-200 p-3">
                  <div className="grid grid-cols-1 gap-3 sm:grid-cols-6">
                    <div className="sm:col-span-2">
                      <Input
                        label="Description"
                        error={errors.items?.[index]?.description?.message}
                        {...register(`items.${index}.description`, { required: "Required" })}
                      />
                    </div>
                    <Input
                      label="Quantity"
                      type="number"
                      step="0.01"
                      min="0.01"
                      {...register(`items.${index}.quantity`, { required: true, valueAsNumber: true, min: 0.01 })}
                    />
                    <Input
                      label="Unit Price"
                      type="number"
                      step="0.01"
                      min="0"
                      {...register(`items.${index}.unit_price`, { required: true, valueAsNumber: true, min: 0 })}
                    />
                    <Input
                      label="Discount %"
                      type="number"
                      step="0.01"
                      min="0"
                      max="100"
                      {...register(`items.${index}.discount_percent`, { valueAsNumber: true, min: 0, max: 100 })}
                    />
                    <Select label="Tax Rate" {...register(`items.${index}.tax_rate_id`)}>
                      <option value="">No tax</option>
                      {taxRates.map((rate) => (
                        <option key={rate.id} value={rate.id}>
                          {rate.name} ({rate.rate_percent}%)
                        </option>
                      ))}
                    </Select>
                  </div>
                  <div className="mt-3 flex items-center justify-between text-sm text-gray-600">
                    <span>
                      Subtotal: {formatCurrency(amounts?.line_subtotal ?? 0)} · Tax:{" "}
                      {formatCurrency(amounts?.line_tax_amount ?? 0)} · Line Total:{" "}
                      {formatCurrency(amounts?.line_total ?? 0)}
                    </span>
                    <Button type="button" variant="ghost" size="sm" onClick={() => remove(index)} disabled={fields.length === 1}>
                      Remove
                    </Button>
                  </div>
                </div>
              );
            })}
          </div>
        </Card>

        <Card title="Totals">
          <div className="grid grid-cols-1 gap-4 sm:grid-cols-4 sm:items-end">
            <Input
              label="Discount Amount (overall)"
              type="number"
              step="0.01"
              min="0"
              {...register("discount_amount", { valueAsNumber: true, min: 0 })}
            />
            <div className="text-sm text-gray-600 sm:col-span-3 sm:text-right">
              <p>Subtotal: {formatCurrency(totals.subtotal)}</p>
              <p>Tax: {formatCurrency(totals.tax_amount)}</p>
              <p className="text-base font-semibold text-gray-900">Total: {formatCurrency(totals.total_amount)}</p>
            </div>
          </div>
        </Card>

        {saveMutation.isError && <p className="text-sm text-red-600">{getErrorMessage(saveMutation.error)}</p>}

        <div className="flex justify-end gap-2">
          <Button type="button" variant="secondary" onClick={() => navigate(-1)}>
            Cancel
          </Button>
          <Button type="submit" isLoading={isSubmitting || saveMutation.isPending}>
            {isEditMode ? "Save Changes" : "Create Invoice"}
          </Button>
        </div>
      </form>
    </div>
  );
}

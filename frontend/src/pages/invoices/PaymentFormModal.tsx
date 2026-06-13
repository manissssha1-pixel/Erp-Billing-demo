import { useEffect } from "react";
import { useForm } from "react-hook-form";
import { Button, Input, Modal, Select, Textarea } from "../../components/ui";
import { PAYMENT_METHODS, PAYMENT_METHOD_LABELS } from "../../constants";
import type { PaymentCreate } from "../../types";

interface PaymentFormModalProps {
  isOpen: boolean;
  isSaving: boolean;
  errorMessage: string | null;
  maxAmount: number;
  onClose: () => void;
  onSubmit: (data: PaymentCreate) => void;
}

interface PaymentFormValues {
  amount: number;
  payment_date: string;
  payment_method: PaymentCreate["payment_method"];
  reference_number: string;
  notes: string;
}

function defaultValues(): PaymentFormValues {
  return {
    amount: 0,
    payment_date: new Date().toISOString().slice(0, 10),
    payment_method: "bank_transfer",
    reference_number: "",
    notes: "",
  };
}

export function PaymentFormModal({ isOpen, isSaving, errorMessage, maxAmount, onClose, onSubmit }: PaymentFormModalProps) {
  const {
    register,
    handleSubmit,
    reset,
    formState: { errors },
  } = useForm<PaymentFormValues>({ defaultValues: defaultValues() });

  useEffect(() => {
    if (isOpen) {
      reset({ ...defaultValues(), amount: maxAmount });
    }
  }, [isOpen, maxAmount, reset]);

  function submit(values: PaymentFormValues) {
    onSubmit({
      amount: Number(values.amount),
      payment_date: values.payment_date || undefined,
      payment_method: values.payment_method,
      reference_number: values.reference_number || null,
      notes: values.notes || null,
    });
  }

  return (
    <Modal
      title="Record Payment"
      isOpen={isOpen}
      onClose={onClose}
      footer={
        <>
          <Button variant="secondary" onClick={onClose} disabled={isSaving}>
            Cancel
          </Button>
          <Button onClick={handleSubmit(submit)} isLoading={isSaving}>
            Record Payment
          </Button>
        </>
      }
    >
      <form onSubmit={handleSubmit(submit)} className="flex flex-col gap-4">
        <Input
          label={`Amount (outstanding: ${maxAmount.toFixed(2)})`}
          type="number"
          step="0.01"
          min="0.01"
          max={maxAmount}
          error={errors.amount?.message}
          {...register("amount", {
            required: "Amount is required",
            valueAsNumber: true,
            min: { value: 0.01, message: "Amount must be greater than 0" },
            max: { value: maxAmount, message: `Amount cannot exceed ${maxAmount.toFixed(2)}` },
          })}
        />
        <Input label="Payment Date" type="date" {...register("payment_date")} />
        <Select label="Payment Method" {...register("payment_method")}>
          {PAYMENT_METHODS.map((method) => (
            <option key={method} value={method}>
              {PAYMENT_METHOD_LABELS[method]}
            </option>
          ))}
        </Select>
        <Input label="Reference Number" {...register("reference_number")} />
        <Textarea label="Notes" rows={2} {...register("notes")} />
        {errorMessage && <p className="text-sm text-red-600">{errorMessage}</p>}
      </form>
    </Modal>
  );
}

import { useEffect } from "react";
import { useForm } from "react-hook-form";
import { Button, Input, Modal, Textarea } from "../../components/ui";
import type { CustomerCreate, CustomerOut } from "../../types";

interface CustomerFormModalProps {
  isOpen: boolean;
  customer: CustomerOut | null;
  isSaving: boolean;
  errorMessage: string | null;
  onClose: () => void;
  onSubmit: (data: CustomerCreate) => void;
}

const EMPTY_VALUES: CustomerCreate = {
  name: "",
  email: "",
  phone: "",
  gstin: "",
  billing_address: "",
};

export function CustomerFormModal({ isOpen, customer, isSaving, errorMessage, onClose, onSubmit }: CustomerFormModalProps) {
  const {
    register,
    handleSubmit,
    reset,
    formState: { errors },
  } = useForm<CustomerCreate>({ defaultValues: EMPTY_VALUES });

  useEffect(() => {
    if (isOpen) {
      reset(
        customer
          ? {
              name: customer.name,
              email: customer.email ?? "",
              phone: customer.phone ?? "",
              gstin: customer.gstin ?? "",
              billing_address: customer.billing_address ?? "",
            }
          : EMPTY_VALUES,
      );
    }
  }, [isOpen, customer, reset]);

  function submit(data: CustomerCreate) {
    onSubmit({
      ...data,
      email: data.email || null,
      phone: data.phone || null,
      gstin: data.gstin || null,
      billing_address: data.billing_address || null,
    });
  }

  return (
    <Modal
      title={customer ? "Edit Customer" : "New Customer"}
      isOpen={isOpen}
      onClose={onClose}
      footer={
        <>
          <Button variant="secondary" onClick={onClose} disabled={isSaving}>
            Cancel
          </Button>
          <Button onClick={handleSubmit(submit)} isLoading={isSaving}>
            Save
          </Button>
        </>
      }
    >
      <form onSubmit={handleSubmit(submit)} className="flex flex-col gap-4">
        <Input label="Name" error={errors.name?.message} {...register("name", { required: "Name is required" })} />
        <Input label="Email" type="email" {...register("email")} />
        <Input label="Phone" {...register("phone")} />
        <Input label="GSTIN" {...register("gstin")} />
        <Textarea label="Billing Address" rows={3} {...register("billing_address")} />
        {errorMessage && <p className="text-sm text-red-600">{errorMessage}</p>}
      </form>
    </Modal>
  );
}

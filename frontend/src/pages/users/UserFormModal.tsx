import { useEffect } from "react";
import { useForm } from "react-hook-form";
import { Button, Input, Modal, Select } from "../../components/ui";
import { ROLES } from "../../constants";
import type { Role, UserCreate, UserOut, UserUpdate } from "../../types";

interface UserFormModalProps {
  isOpen: boolean;
  user: UserOut | null;
  isSaving: boolean;
  errorMessage: string | null;
  onClose: () => void;
  onCreate: (data: UserCreate) => void;
  onUpdate: (data: UserUpdate) => void;
}

interface UserFormValues {
  full_name: string;
  email: string;
  password: string;
  role: Role;
  is_active: boolean;
}

function defaultValues(user: UserOut | null): UserFormValues {
  return {
    full_name: user?.full_name ?? "",
    email: user?.email ?? "",
    password: "",
    role: user?.role ?? "Employee",
    is_active: user?.is_active ?? true,
  };
}

export function UserFormModal({ isOpen, user, isSaving, errorMessage, onClose, onCreate, onUpdate }: UserFormModalProps) {
  const {
    register,
    handleSubmit,
    reset,
    formState: { errors },
  } = useForm<UserFormValues>({ defaultValues: defaultValues(user) });

  useEffect(() => {
    if (isOpen) {
      reset(defaultValues(user));
    }
  }, [isOpen, user, reset]);

  function submit(values: UserFormValues) {
    if (user) {
      onUpdate({ full_name: values.full_name, role: values.role, is_active: values.is_active });
    } else {
      onCreate({ full_name: values.full_name, email: values.email, password: values.password, role: values.role });
    }
  }

  return (
    <Modal
      title={user ? "Edit User" : "New User"}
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
        <Input
          label="Full Name"
          error={errors.full_name?.message}
          {...register("full_name", { required: "Full name is required" })}
        />
        <Input
          label="Email"
          type="email"
          disabled={Boolean(user)}
          error={errors.email?.message}
          {...register("email", { required: !user && "Email is required" })}
        />
        {!user && (
          <Input
            label="Password"
            type="password"
            error={errors.password?.message}
            {...register("password", { required: "Password is required", minLength: { value: 8, message: "Minimum 8 characters" } })}
          />
        )}
        <Select label="Role" {...register("role")}>
          {ROLES.map((role) => (
            <option key={role} value={role}>
              {role}
            </option>
          ))}
        </Select>
        {user && (
          <label className="flex items-center gap-2 text-sm font-medium text-gray-700">
            <input type="checkbox" className="h-4 w-4 rounded border-gray-300" {...register("is_active")} />
            Active
          </label>
        )}
        {errorMessage && <p className="text-sm text-red-600">{errorMessage}</p>}
      </form>
    </Modal>
  );
}

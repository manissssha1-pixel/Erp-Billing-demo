import { useState, type FormEvent } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { createCustomer, deleteCustomer, listCustomers, updateCustomer } from "../../api/customers";
import { getErrorMessage } from "../../api/client";
import { Button, Card, Input, Spinner, Table, type TableColumn } from "../../components/ui";
import { useAuth } from "../../hooks/useAuth";
import type { CustomerCreate, CustomerOut } from "../../types";
import { CustomerFormModal } from "./CustomerFormModal";

export function CustomersPage() {
  const { user } = useAuth();
  const queryClient = useQueryClient();
  const [search, setSearch] = useState("");
  const [searchInput, setSearchInput] = useState("");
  const [editingCustomer, setEditingCustomer] = useState<CustomerOut | null>(null);
  const [isModalOpen, setIsModalOpen] = useState(false);
  const [formError, setFormError] = useState<string | null>(null);

  const canDelete = user?.role === "Admin" || user?.role === "Finance";

  const customersQuery = useQuery({
    queryKey: ["customers", search],
    queryFn: () => listCustomers(search || undefined),
  });

  const createMutation = useMutation({
    mutationFn: createCustomer,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["customers"] });
      setIsModalOpen(false);
    },
    onError: (err) => setFormError(getErrorMessage(err)),
  });

  const updateMutation = useMutation({
    mutationFn: ({ id, data }: { id: number; data: CustomerCreate }) => updateCustomer(id, data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["customers"] });
      setIsModalOpen(false);
    },
    onError: (err) => setFormError(getErrorMessage(err)),
  });

  const deleteMutation = useMutation({
    mutationFn: deleteCustomer,
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ["customers"] }),
  });

  function openCreateModal() {
    setEditingCustomer(null);
    setFormError(null);
    setIsModalOpen(true);
  }

  function openEditModal(customer: CustomerOut) {
    setEditingCustomer(customer);
    setFormError(null);
    setIsModalOpen(true);
  }

  function handleSubmit(data: CustomerCreate) {
    if (editingCustomer) {
      updateMutation.mutate({ id: editingCustomer.id, data });
    } else {
      createMutation.mutate(data);
    }
  }

  function handleDelete(customer: CustomerOut) {
    if (window.confirm(`Delete customer "${customer.name}"? This cannot be undone.`)) {
      deleteMutation.mutate(customer.id);
    }
  }

  function handleSearchSubmit(event: FormEvent) {
    event.preventDefault();
    setSearch(searchInput.trim());
  }

  const columns: TableColumn<CustomerOut>[] = [
    { header: "Name", accessor: (row) => row.name },
    { header: "Email", accessor: (row) => row.email ?? "—" },
    { header: "Phone", accessor: (row) => row.phone ?? "—" },
    { header: "GSTIN", accessor: (row) => row.gstin ?? "—" },
    {
      header: "Actions",
      accessor: (row) => (
        <div className="flex gap-2">
          <Button variant="secondary" size="sm" onClick={() => openEditModal(row)}>
            Edit
          </Button>
          {canDelete && (
            <Button variant="danger" size="sm" onClick={() => handleDelete(row)} isLoading={deleteMutation.isPending}>
              Delete
            </Button>
          )}
        </div>
      ),
      className: "whitespace-nowrap",
    },
  ];

  return (
    <div className="flex flex-col gap-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Customers</h1>
          <p className="text-sm text-gray-500">Manage customer records used for billing.</p>
        </div>
        <Button onClick={openCreateModal}>New Customer</Button>
      </div>

      <Card>
        <form onSubmit={handleSearchSubmit} className="mb-4 flex gap-2">
          <Input
            placeholder="Search by name, email or phone"
            value={searchInput}
            onChange={(event) => setSearchInput(event.target.value)}
            className="max-w-sm"
          />
          <Button type="submit" variant="secondary">
            Search
          </Button>
        </form>

        {customersQuery.isLoading ? (
          <Spinner label="Loading customers..." />
        ) : (
          <Table columns={columns} data={customersQuery.data ?? []} keyExtractor={(row) => row.id} emptyMessage="No customers found." />
        )}
      </Card>

      <CustomerFormModal
        isOpen={isModalOpen}
        customer={editingCustomer}
        isSaving={createMutation.isPending || updateMutation.isPending}
        errorMessage={formError}
        onClose={() => setIsModalOpen(false)}
        onSubmit={handleSubmit}
      />
    </div>
  );
}

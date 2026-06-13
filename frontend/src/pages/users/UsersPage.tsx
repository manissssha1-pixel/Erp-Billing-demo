import { useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { createUser, listUsers, updateUser } from "../../api/users";
import { getErrorMessage } from "../../api/client";
import { Badge, Button, Card, Spinner, Table, type TableColumn } from "../../components/ui";
import { formatDate } from "../../utils/format";
import type { UserCreate, UserOut, UserUpdate } from "../../types";
import { UserFormModal } from "./UserFormModal";

export function UsersPage() {
  const queryClient = useQueryClient();
  const [editingUser, setEditingUser] = useState<UserOut | null>(null);
  const [isModalOpen, setIsModalOpen] = useState(false);
  const [formError, setFormError] = useState<string | null>(null);

  const usersQuery = useQuery({ queryKey: ["users"], queryFn: () => listUsers() });

  const createMutation = useMutation({
    mutationFn: createUser,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["users"] });
      setIsModalOpen(false);
    },
    onError: (err) => setFormError(getErrorMessage(err)),
  });

  const updateMutation = useMutation({
    mutationFn: ({ id, data }: { id: number; data: UserUpdate }) => updateUser(id, data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["users"] });
      setIsModalOpen(false);
    },
    onError: (err) => setFormError(getErrorMessage(err)),
  });

  function openCreateModal() {
    setEditingUser(null);
    setFormError(null);
    setIsModalOpen(true);
  }

  function openEditModal(user: UserOut) {
    setEditingUser(user);
    setFormError(null);
    setIsModalOpen(true);
  }

  function handleCreate(data: UserCreate) {
    createMutation.mutate(data);
  }

  function handleUpdate(data: UserUpdate) {
    if (editingUser) {
      updateMutation.mutate({ id: editingUser.id, data });
    }
  }

  const columns: TableColumn<UserOut>[] = [
    { header: "Full Name", accessor: (row) => row.full_name },
    { header: "Email", accessor: (row) => row.email },
    { header: "Role", accessor: (row) => row.role },
    {
      header: "Status",
      accessor: (row) => <Badge color={row.is_active ? "green" : "gray"}>{row.is_active ? "Active" : "Inactive"}</Badge>,
    },
    { header: "Created", accessor: (row) => formatDate(row.created_at) },
    {
      header: "Actions",
      accessor: (row) => (
        <Button variant="secondary" size="sm" onClick={() => openEditModal(row)}>
          Edit
        </Button>
      ),
      className: "whitespace-nowrap",
    },
  ];

  return (
    <div className="flex flex-col gap-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Users</h1>
          <p className="text-sm text-gray-500">Manage application users and roles.</p>
        </div>
        <Button onClick={openCreateModal}>New User</Button>
      </div>

      <Card>
        {usersQuery.isLoading ? (
          <Spinner label="Loading users..." />
        ) : (
          <Table columns={columns} data={usersQuery.data ?? []} keyExtractor={(row) => row.id} emptyMessage="No users found." />
        )}
      </Card>

      <UserFormModal
        isOpen={isModalOpen}
        user={editingUser}
        isSaving={createMutation.isPending || updateMutation.isPending}
        errorMessage={formError}
        onClose={() => setIsModalOpen(false)}
        onCreate={handleCreate}
        onUpdate={handleUpdate}
      />
    </div>
  );
}

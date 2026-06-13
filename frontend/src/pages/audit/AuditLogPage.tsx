import { useMemo, useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { listAuditLogs } from "../../api/auditLogs";
import { listUsers } from "../../api/users";
import { Card, Select, Spinner, Table, type TableColumn } from "../../components/ui";
import { formatDateTime } from "../../utils/format";
import type { AuditLogOut } from "../../types";

export function AuditLogPage() {
  const [userId, setUserId] = useState<number | "">("");
  const [entityType, setEntityType] = useState("");

  const usersQuery = useQuery({ queryKey: ["users"], queryFn: () => listUsers() });
  const auditLogsQuery = useQuery({
    queryKey: ["audit-logs", { userId, entityType }],
    queryFn: () =>
      listAuditLogs({
        user_id: userId === "" ? undefined : userId,
        entity_type: entityType || undefined,
      }),
  });

  const userNames = useMemo(() => {
    const map = new Map<number, string>();
    for (const user of usersQuery.data ?? []) {
      map.set(user.id, user.full_name);
    }
    return map;
  }, [usersQuery.data]);

  const entityTypes = useMemo(() => {
    const types = new Set<string>();
    for (const log of auditLogsQuery.data ?? []) {
      if (log.entity_type) types.add(log.entity_type);
    }
    return Array.from(types).sort();
  }, [auditLogsQuery.data]);

  const columns: TableColumn<AuditLogOut>[] = [
    { header: "Date", accessor: (row) => formatDateTime(row.created_at) },
    { header: "User", accessor: (row) => (row.user_id ? userNames.get(row.user_id) ?? `#${row.user_id}` : "System") },
    { header: "Action", accessor: (row) => row.action },
    { header: "Entity", accessor: (row) => (row.entity_type ? `${row.entity_type} #${row.entity_id ?? "—"}` : "—") },
    {
      header: "Details",
      accessor: (row) => (
        <code className="whitespace-pre-wrap text-xs text-gray-600">{row.details ? JSON.stringify(row.details) : "—"}</code>
      ),
    },
    { header: "IP Address", accessor: (row) => row.ip_address ?? "—" },
  ];

  return (
    <div className="flex flex-col gap-6">
      <div>
        <h1 className="text-2xl font-bold text-gray-900">Audit Logs</h1>
        <p className="text-sm text-gray-500">Review system activity and changes made by users.</p>
      </div>

      <Card>
        <div className="mb-4 flex flex-wrap gap-4">
          <Select
            label="User"
            value={userId}
            onChange={(event) => setUserId(event.target.value === "" ? "" : Number(event.target.value))}
            className="max-w-xs"
          >
            <option value="">All users</option>
            {(usersQuery.data ?? []).map((user) => (
              <option key={user.id} value={user.id}>
                {user.full_name}
              </option>
            ))}
          </Select>
          <Select label="Entity Type" value={entityType} onChange={(event) => setEntityType(event.target.value)} className="max-w-xs">
            <option value="">All entities</option>
            {entityTypes.map((type) => (
              <option key={type} value={type}>
                {type}
              </option>
            ))}
          </Select>
        </div>

        {auditLogsQuery.isLoading ? (
          <Spinner label="Loading audit logs..." />
        ) : (
          <Table columns={columns} data={auditLogsQuery.data ?? []} keyExtractor={(row) => row.id} emptyMessage="No audit log entries found." />
        )}
      </Card>
    </div>
  );
}

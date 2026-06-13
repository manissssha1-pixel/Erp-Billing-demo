import { apiClient } from "./client";
import type { AuditLogOut } from "../types";

export interface AuditLogListParams {
  user_id?: number;
  entity_type?: string;
  skip?: number;
  limit?: number;
}

export async function listAuditLogs(params: AuditLogListParams = {}): Promise<AuditLogOut[]> {
  const response = await apiClient.get<AuditLogOut[]>("/audit-logs/", { params });
  return response.data;
}

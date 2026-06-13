import { apiClient } from "./client";
import type { UserCreate, UserOut, UserUpdate } from "../types";

export interface UserListParams {
  skip?: number;
  limit?: number;
}

export async function listUsers(params: UserListParams = {}): Promise<UserOut[]> {
  const response = await apiClient.get<UserOut[]>("/users/", { params });
  return response.data;
}

export async function createUser(data: UserCreate): Promise<UserOut> {
  const response = await apiClient.post<UserOut>("/users/", data);
  return response.data;
}

export async function updateUser(id: number, data: UserUpdate): Promise<UserOut> {
  const response = await apiClient.patch<UserOut>(`/users/${id}`, data);
  return response.data;
}

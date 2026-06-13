import { apiClient } from "./client";
import type { LoginRequest, TokenResponse, UserInfo } from "../types";

export async function login(data: LoginRequest): Promise<TokenResponse> {
  const response = await apiClient.post<TokenResponse>("/auth/login", data);
  return response.data;
}

export async function getMe(): Promise<UserInfo> {
  const response = await apiClient.get<UserInfo>("/auth/me");
  return response.data;
}

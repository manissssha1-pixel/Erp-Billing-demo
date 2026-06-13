export type Role = "Admin" | "Finance" | "Employee";

export interface LoginRequest {
  email: string;
  password: string;
}

export interface UserInfo {
  id: number;
  full_name: string;
  email: string;
  role: Role;
}

export interface TokenResponse {
  access_token: string;
  token_type: string;
  user: UserInfo;
}

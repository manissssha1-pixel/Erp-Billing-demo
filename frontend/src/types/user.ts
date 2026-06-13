import type { Role } from "./auth";

export interface UserOut {
  id: number;
  full_name: string;
  email: string;
  role: Role;
  is_active: boolean;
  created_at: string;
}

export interface UserCreate {
  full_name: string;
  email: string;
  password: string;
  role: Role;
}

export interface UserUpdate {
  full_name?: string;
  role?: Role;
  is_active?: boolean;
}

import axios, { type AxiosError } from "axios";

export const TOKEN_STORAGE_KEY = "erp_token";
export const USER_STORAGE_KEY = "erp_user";

// Vite's dev server proxies /api/* to the backend (see vite.config.ts). In
// production, set VITE_API_URL to the full backend base URL (e.g.
// https://api.example.com/api/v1).
const baseURL = import.meta.env.VITE_API_URL || "/api/v1";

export const apiClient = axios.create({ baseURL });

apiClient.interceptors.request.use((config) => {
  const token = localStorage.getItem(TOKEN_STORAGE_KEY);
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

apiClient.interceptors.response.use(
  (response) => response,
  (error: AxiosError) => {
    if (error.response?.status === 401) {
      localStorage.removeItem(TOKEN_STORAGE_KEY);
      localStorage.removeItem(USER_STORAGE_KEY);
      window.dispatchEvent(new Event("auth:unauthorized"));
    }
    return Promise.reject(error);
  },
);

/** Extracts a human-readable message from a FastAPI error response. */
export function getErrorMessage(error: unknown, fallback = "Something went wrong"): string {
  if (axios.isAxiosError(error)) {
    const detail = (error.response?.data as { detail?: unknown } | undefined)?.detail;
    if (typeof detail === "string") return detail;
    if (Array.isArray(detail)) {
      return detail
        .map((item) => (typeof item === "object" && item && "msg" in item ? String(item.msg) : String(item)))
        .join(", ");
    }
    if (error.message) return error.message;
  }
  return fallback;
}

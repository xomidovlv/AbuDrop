import { getToken, setToken } from "../lib/session";
import { ApiError } from "./client";

const BASE = import.meta.env.VITE_API_BASE ?? "";

export type Method = "GET" | "POST" | "PUT" | "PATCH" | "DELETE";

// Authorized JSON request. Clears the session on 401 so the UI can ask the user to log in again.
export async function authedJson<T>(method: Method, path: string, body?: unknown): Promise<T> {
  const token = getToken();
  if (!token) throw new ApiError("Kirish talab qilinadi", 401);
  let res: Response;
  try {
    res = await fetch(`${BASE}${path}`, {
      method,
      headers: {
        Authorization: `Bearer ${token}`,
        ...(body !== undefined ? { "Content-Type": "application/json" } : {}),
      },
      body: body !== undefined ? JSON.stringify(body) : undefined,
    });
  } catch {
    throw new ApiError("Tarmoqqa ulanib bo'lmadi", null);
  }
  if (res.status === 401) {
    setToken(null);
    throw new ApiError("Sessiya tugadi. Qaytadan kiring.", 401);
  }
  if (res.status === 204) return undefined as T;
  const data = await res.json().catch(() => ({}));
  if (!res.ok) {
    const detail = typeof data?.detail === "string" ? data.detail : "Server xatosi yuz berdi";
    throw new ApiError(detail, res.status);
  }
  return data as T;
}

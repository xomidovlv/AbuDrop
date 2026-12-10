import type { Categories, Skin, SkinPage, SkinQuery } from "./types";

export class ApiError extends Error {
  status: number | null;
  constructor(message: string, status: number | null) {
    super(message);
    this.status = status;
  }
}

const BASE = import.meta.env.VITE_API_BASE ?? "";

async function getJson<T>(path: string, params: Record<string, string | number | boolean | undefined>): Promise<T> {
  const url = new URL(`${BASE}${path}`, window.location.origin);
  Object.entries(params).forEach(([k, v]) => {
    if (v !== undefined && v !== "" && v !== null) url.searchParams.set(k, String(v));
  });
  let res: Response;
  try {
    res = await fetch(url.toString(), { headers: { Accept: "application/json" } });
  } catch {
    throw new ApiError("Tarmoqqa ulanib bo'lmadi", null);
  }
  if (!res.ok) {
    throw new ApiError(res.status === 404 ? "Topilmadi" : "Server xatosi yuz berdi", res.status);
  }
  return (await res.json()) as T;
}

export function fetchSkins(q: SkinQuery): Promise<SkinPage> {
  const isSearch = !!q.q && q.q.trim().length >= 2;
  return getJson<SkinPage>(isSearch ? "/api/skins/search" : "/api/skins", {
    q: isSearch ? q.q!.trim() : undefined,
    category: q.category,
    wear: q.wear,
    rarity: q.rarity,
    stattrak: q.stattrak,
    sort: q.sort ?? "name_asc",
    page: q.page ?? 1,
    page_size: q.page_size ?? 24,
  });
}

export function fetchCategories(): Promise<Categories> {
  return getJson<Categories>("/api/skins/categories", {});
}

export async function fetchSkin(id: number): Promise<Skin> {
  const body = await getJson<{ skin: Skin }>(`/api/skins/${id}`, {});
  return body.skin;
}

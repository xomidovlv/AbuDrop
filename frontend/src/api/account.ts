import { authedJson } from "./authed";
import { ApiError } from "./client";
import { getToken, setToken } from "../lib/session";

const BASE = import.meta.env.VITE_API_BASE ?? "";

export interface UserOut {
  id: number;
  telegram_id: number;
  username: string | null;
  first_name: string | null;
  last_name: string | null;
  is_dev_account: boolean;
}

export interface SteamStatus {
  linked: boolean;
  steam_id64: string | null;
  username: string | null;
  avatar: string | null;
  profile_url: string | null;
  linked_at: string | null;
  has_trade_url: boolean;
}

export interface MeOut {
  user: UserOut;
  steam: SteamStatus;
  new_skins_notifications: boolean;
}

export interface AuthConfig {
  telegram_auth: boolean;
  dev_mock_auth: boolean;
}

export interface InventoryItem {
  asset_id: string;
  class_id: string | null;
  instance_id: string | null;
  amount: number;
  name: string | null;
  market_hash_name: string | null;
  weapon: string | null;
  exterior: string | null;
  float_value: number | null;
  icon_url: string | null;
  inspect_link: string | null;
  tradable: boolean | null;
  marketable: boolean | null;
  rarity: string | null;
  rarity_color: string | null;
  item_type: string | null;
  name_color: string | null;
  tags: string[];
}

export interface InventoryOut {
  status: "ok" | "empty" | "private" | "rate_limited" | "unavailable";
  message: string;
  items: InventoryItem[];
  item_count: number;
  cached: boolean;
  fetched_at: number | null;
  total_inventory_count: number | null;
}

export interface TradeUrlOut {
  has_trade_url: boolean;
  masked: string | null;
  url: string | null;
}

export interface FavoriteItem {
  skin_id: number;
  name: string;
  weapon: string | null;
  wear: string | null;
  rarity: string | null;
  image: string | null;
  is_demo: boolean;
}

export async function getAuthConfig(): Promise<AuthConfig> {
  const res = await fetch(`${BASE}/api/auth/config`);
  if (!res.ok) throw new ApiError("Auth konfiguratsiyasini olib bo'lmadi", res.status);
  return res.json();
}

export async function loginWithTelegram(initData: string): Promise<{ token: string; user: UserOut }> {
  const res = await fetch(`${BASE}/api/auth/telegram`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ init_data: initData }),
  });
  const data = await res.json().catch(() => ({}));
  if (!res.ok) throw new ApiError(data?.detail ?? "Kirish amalga oshmadi", res.status);
  setToken(data.token);
  return data;
}

export async function loginDev(telegramId: number, username: string): Promise<{ token: string; user: UserOut }> {
  const res = await fetch(`${BASE}/api/auth/dev`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ telegram_id: telegramId, username }),
  });
  const data = await res.json().catch(() => ({}));
  if (!res.ok) throw new ApiError(data?.detail ?? "Dev kirish amalga oshmadi", res.status);
  setToken(data.token);
  return data;
}

export const hasSession = () => !!getToken();
export const logout = () => setToken(null);

export const fetchMe = () => authedJson<MeOut>("GET", "/api/me");
export const startSteamLink = () => authedJson<{ url: string }>("POST", "/api/steam/link/start");
export const unlinkSteam = () => authedJson<MeOut>("DELETE", "/api/steam/link");
export const fetchTradeUrl = (reveal = false) =>
  authedJson<TradeUrlOut>("GET", `/api/steam/trade-url${reveal ? "?reveal=true" : ""}`);
export const saveTradeUrl = (tradeUrl: string) => authedJson<TradeUrlOut>("PUT", "/api/steam/trade-url", { trade_url: tradeUrl });
export const deleteTradeUrl = () => authedJson<void>("DELETE", "/api/steam/trade-url");
export const fetchInventory = () => authedJson<InventoryOut>("GET", "/api/steam/inventory");
export const refreshInventory = () => authedJson<InventoryOut>("POST", "/api/steam/inventory/refresh");
export const fetchFavorites = () => authedJson<{ items: FavoriteItem[]; total: number }>("GET", "/api/favorites");
export const addFavorite = (skinId: number) => authedJson<FavoriteItem>("POST", `/api/favorites/${skinId}`);
export const removeFavorite = (skinId: number) => authedJson<void>("DELETE", `/api/favorites/${skinId}`);
export const setNewSkinsNotifications = (enabled: boolean) =>
  authedJson<{ new_skins: boolean }>("PUT", "/api/notifications/preferences", { new_skins: enabled });

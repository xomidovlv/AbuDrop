import { authedJson } from "./authed";

export interface AdminMe {
  user_id: number;
  telegram_id: number;
  role: "super_admin" | "admin" | "moderator" | "support" | "accountant";
  role_label: string;
  permissions: string[];
}
export interface AdminUser {
  id: number; telegram_id: number; username: string | null; first_name: string | null; last_name: string | null;
  is_blocked: boolean; blocked_reason: string | null; blocked_at: string | null; blocked_by_user_id: number | null;
  last_login_at: string | null; created_at: string;
  phone_verified: boolean; registered_at: string | null; phone_number: string | null;
}
export interface UserPage { items: AdminUser[]; total: number; page: number; pages: number }
export interface AdminRow {
  id: number; user_id: number; telegram_id: number; username: string | null; first_name: string | null;
  role: string; role_label: string; is_active: boolean; created_at: string;
}
export interface AuditRow {
  id: number; action: string; actor_user_id: number | null; target_user_id: number | null;
  reason: string | null; details: string | null; created_at: string;
}
export interface BroadcastButton { text: string; url: string }
export interface Broadcast {
  id: number; text: string; image_url: string | null; buttons: BroadcastButton[]; status: string;
  total_recipients: number; sent_count: number; failed_count: number;
  created_at: string; started_at: string | null; finished_at: string | null;
}

export const adminMe = () => authedJson<AdminMe>("GET", "/api/admin/me");
export const listUsers = (q: string, status: string, page: number) =>
  authedJson<UserPage>("GET", `/api/admin/users?${new URLSearchParams({ q, status, page: String(page), page_size: "20" })}`);
export const blockUser = (id: number, reason: string) =>
  authedJson<AdminUser>("POST", `/api/admin/users/${id}/block`, { reason });
export const unblockUser = (id: number) => authedJson<AdminUser>("POST", `/api/admin/users/${id}/unblock`);
export const listAdmins = () => authedJson<AdminRow[]>("GET", "/api/admin/admins");
export const addAdmin = (telegramId: number, role: string) =>
  authedJson<AdminRow>("POST", "/api/admin/admins", { telegram_id: telegramId, role });
export const patchAdmin = (id: number, body: { role?: string; is_active?: boolean }) =>
  authedJson<AdminRow>("PATCH", `/api/admin/admins/${id}`, body);
export const listAudit = (offset = 0) => authedJson<{ items: AuditRow[]; total: number }>("GET", `/api/admin/audit?offset=${offset}&limit=30`);
export const listBroadcasts = () => authedJson<Broadcast[]>("GET", "/api/admin/broadcasts");
export const draftBroadcast = (body: { text: string; image_url: string | null; buttons: BroadcastButton[] }) =>
  authedJson<Broadcast>("POST", "/api/admin/broadcasts", body);
export const sendBroadcast = (id: number) => authedJson<Broadcast>("POST", `/api/admin/broadcasts/${id}/send`, { confirm: true });


export interface AdminStats {
  total_users: number;
  active_users: number;
  blocked_users: number;
  steam_accounts: number;
  phone_verified_users: number;
  total_skins: number;
  total_favorites: number;
  total_broadcasts: number;
  total_admins: number;
}
export interface SteamAccountRow {
  id: number;
  telegram_id: number;
  username: string | null;
  first_name: string | null;
  steam_id64: string;
  steam_username: string | null;
  steam_avatar: string | null;
  steam_linked_at: string | null;
  has_trade_url: boolean;
  inventory_last_synced_at: string | null;
}
export interface SystemStatus {
  backend: { status: string; env: string };
  database: { status: string };
  redis: { configured: boolean };
  telegram_bot: { configured: boolean };
  catalog: { provider: string; skins_count: number };
  steam_api: { configured: boolean };
  pricing: {
    provider: string;
    configured: boolean;
    status: string;
    items_count: number;
    price_synced_at: string | null;
    fx_provider: string;
    fx_rate_uzs: number | null;
    fx_synced_at: string | null;
    last_attempt_at: string | null;
    last_error: string | null;
  };
  inventory: {
    linked_accounts: number;
    synced_accounts: number;
    cache_configured: boolean;
  };
}

export const fetchAdminStats = () => authedJson<AdminStats>("GET", "/api/admin/stats");
export interface AdminAnalytics {
  range: "today" | "7d" | "30d" | "all";
  tracked: {
    new_users: number;
    steam_linked_users: number;
    favorites: number;
    orders: number;
    completed_orders: number;
    commission_revenue: string;
  };
  not_tracked: string[];
  series: Array<{ date: string; new_users: number; active_logins: number; orders: number }>;
}
export const fetchAdminAnalytics = (range: "today" | "7d" | "30d" | "all") =>
  authedJson<AdminAnalytics>("GET", `/api/admin/analytics?range_key=${range}`);
export const fetchSteamAccounts = (limit = 50, offset = 0) =>
  authedJson<{ total: number; items: SteamAccountRow[] }>("GET", `/api/admin/steam-accounts?limit=${limit}&offset=${offset}`);
export const fetchSystemStatus = () => authedJson<SystemStatus>("GET", "/api/admin/system");

export interface AdminCatalogPage {
  items: import("../api/types").Skin[];
  total: number;
  page: number;
  pages: number;
}
export const listAdminCatalog = (q: string, page = 1) =>
  authedJson<AdminCatalogPage>("GET", `/api/admin/catalog/skins?${new URLSearchParams({ q, page: String(page), page_size: "20" })}`);
export const patchAdminCatalogSkin = (skinId: number, body: { name?: string; is_visible?: boolean; is_featured?: boolean; is_new?: boolean }) =>
  authedJson<import("../api/types").Skin>("PATCH", `/api/admin/catalog/skins/${skinId}`, body);
export const archiveAdminCatalogSkin = (skinId: number) =>
  authedJson<{ archived: boolean; skin_id: number }>("DELETE", `/api/admin/catalog/skins/${skinId}`);

export interface AdminOrder {
  id: number;
  listing_id: number;
  buyer_user_id: number;
  buyer_telegram_id: number | null;
  seller_user_id: number;
  seller_telegram_id: number | null;
  skin_id: number;
  skin_name: string | null;
  gross_amount: string;
  currency: string;
  status: string;
  admin_note: string | null;
  refund_reason: string | null;
  trade_confirmed_at: string | null;
  idempotency_key: string;
  created_at: string;
  updated_at: string;
  transactions?: Array<{
    id: number;
    provider: string;
    provider_tx_id: string | null;
    amount: string;
    currency: string;
    status: string;
    verified_at: string | null;
    created_at: string;
  }>;
}
export const listAdminOrders = (q: string, status: string, page = 1) =>
  authedJson<{ items: AdminOrder[]; total: number; page: number; pages: number }>(
    "GET",
    `/api/admin/orders?${new URLSearchParams({ q, status, page: String(page), page_size: "25" })}`,
  );
export const getAdminOrder = (orderId: number) =>
  authedJson<AdminOrder>("GET", `/api/admin/orders/${orderId}`);
export const changeAdminOrderStatus = (
  orderId: number,
  body: { status: string; admin_note?: string | null; refund_reason?: string | null; trade_confirmed?: boolean },
) => authedJson<AdminOrder>("PATCH", `/api/admin/orders/${orderId}/status`, body);

export interface AdminSeller {
  user_id: number;
  telegram_id: number;
  username: string | null;
  first_name: string | null;
  is_blocked: boolean;
  listings_count: number;
  completed_orders: number;
  cancelled_orders: number;
  available_amount: string;
  pending_amount: string;
}
export const listAdminSellers = (page = 1) =>
  authedJson<{ items: AdminSeller[]; total: number; page: number; pages: number }>(
    "GET",
    `/api/admin/sellers?page=${page}&page_size=25`,
  );
export const suspendAdminSeller = (sellerId: number, reason: string) =>
  authedJson<{ suspended: boolean; seller_user_id: number }>(
    "POST",
    `/api/admin/sellers/${sellerId}/suspend`,
    { reason },
  );

export interface WalletBalanceRow {
  user_id: number;
  currency: string;
  available_amount: string;
  pending_amount: string;
  updated_at: string;
}
export const fetchWalletBalances = () =>
  authedJson<{ items: WalletBalanceRow[]; total_available: string; total_pending: string }>("GET", "/api/admin/finance/balances");
export const fetchWalletLedger = (userId?: number, page = 1) =>
  authedJson<{ items: Array<Record<string, unknown>>; total: number; page: number; pages: number }>(
    "GET",
    `/api/admin/finance/ledger?${new URLSearchParams({ page: String(page), page_size: "50", ...(userId ? { user_id: String(userId) } : {}) })}`,
  );
export const adjustWallet = (body: { user_id: number; amount: string; currency: string; idempotency_key: string; note: string; order_id?: number }) =>
  authedJson<Record<string, unknown>>("POST", "/api/admin/finance/adjust", body);

export interface PromotionRow {
  id: number;
  code: string;
  kind: "percent" | "fixed";
  value: string;
  minimum_amount: string | null;
  usage_limit: number | null;
  used_count: number;
  starts_at: string | null;
  ends_at: string | null;
  is_active: boolean;
}
export const fetchPromotions = () => authedJson<PromotionRow[]>("GET", "/api/admin/promotions");
export const createPromotion = (body: { code: string; kind: "percent" | "fixed"; value: string; minimum_amount: string | null; usage_limit: number | null; is_active: boolean }) =>
  authedJson<Record<string, unknown>>("POST", "/api/admin/promotions", body);
export const fetchReferrals = () =>
  authedJson<{ items: Array<{ code: string; user_id: number; reward_amount: string; is_active: boolean; uses: number; rewarded: number }> }>("GET", "/api/admin/referrals");
export const fetchSupportTickets = (status = "") =>
  authedJson<{ items: Array<{ id: number; user_id: number; category: string; subject: string; priority: string; status: string; assigned_admin_id: number | null; created_at: string; updated_at: string }> }>(
    "GET",
    `/api/admin/support/tickets${status ? `?status=${encodeURIComponent(status)}` : ""}`,
  );
export const patchSupportTicket = (ticketId: number, body: { status: "open" | "in_progress" | "resolved" | "closed"; assigned_admin_id: number | null }) =>
  authedJson<Record<string, unknown>>("PATCH", `/api/admin/support/tickets/${ticketId}`, body);
export const fetchErrorEvents = (unresolvedOnly = false) =>
  authedJson<{ items: Array<{ id: number; service: string; error_type: string; message: string; request_id: string | null; http_status: number | null; frequency: number; resolved: boolean; created_at: string; resolved_at: string | null }> }>(
    "GET",
    `/api/admin/errors?unresolved_only=${unresolvedOnly}`,
  );
export const resolveErrorEvent = (errorId: number) =>
  authedJson<{ id: number; resolved: boolean }>("POST", `/api/admin/errors/${errorId}/resolve`);


export interface CommissionSettingsOut {
  commission_rate: string;
  enabled: boolean;
  min_commission: string | null;
  max_commission: string | null;
  updated_at: string;
}
export interface RevenueOverview {
  currency: string;
  total_revenue: string;
  daily_revenue: string;
  weekly_revenue: string;
  monthly_revenue: string;
  total_volume: string;
  orders: { completed: number; pending: number; cancelled: number; refunded: number };
  trading_enabled: boolean;
}

export const fetchCommissionSettings = () => authedJson<CommissionSettingsOut>("GET", "/api/admin/revenue/settings");
export const updateCommissionSettings = (body: {
  commission_rate: string;
  enabled: boolean;
  min_commission: string | null;
  max_commission: string | null;
}) => authedJson<CommissionSettingsOut>("PUT", "/api/admin/revenue/settings", body);
export const fetchRevenueOverview = () => authedJson<RevenueOverview>("GET", "/api/admin/revenue/overview");

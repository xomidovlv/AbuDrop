import { useEffect, useState } from "react";
import {
  RiAdminLine,
  RiBarChartBoxLine,
  RiBroadcastLine,
  RiCloseLine,
  RiDashboardLine,
  RiFolderLine,
  RiHistoryLine,
  RiMenuLine,
  RiMoneyDollarCircleLine,
  RiServerLine,
  RiSettings3Line,
  RiSidebarFoldLine,
  RiSidebarUnfoldLine,
  RiSteamFill,
  RiStore2Line,
  RiUserLine,
} from "@remixicon/react";
import { adminMe, type AdminMe } from "../api/admin";
import { ApiError } from "../api/client";
import { RequireAuth } from "../components/RequireAuth";
import { useAuth } from "../context/AuthContext";
import { AdminManagementSection } from "./admin/AdminManagementSection";
import { AnalyticsSection } from "./admin/AnalyticsSection";
import { AuditLogsSection } from "./admin/AuditLogsSection";
import { BroadcastSection, Notice } from "./admin/BroadcastSection";
import { CatalogSection } from "./admin/CatalogSection";
import { DashboardOverviewSection } from "./admin/DashboardOverviewSection";
import { RevenueSection } from "./admin/RevenueSection";
import { SteamAccountsSection } from "./admin/SteamAccountsSection";
import { SystemStatusSection } from "./admin/SystemStatusSection";
import { UserManagementSection } from "./admin/UserManagementSection";
import { OrdersSection, SellersSection } from "./admin/MarketplaceSection";
import {
  ErrorCenterSection,
  FinanceSection,
  PromotionsSection,
  ReferralsSection,
  SupportSection,
} from "./admin/OperationsSections";

type NavKey =
  | "dashboard"
  | "analytics"
  | "revenue"
  | "users"
  | "admins"
  | "broadcast"
  | "catalog"
  | "categories"
  | "steam"
  | "audit"
  | "providers"
  | "settings"
  | "orders"
  | "sellers"
  | "finance"
  | "promotions"
  | "referrals"
  | "support"
  | "errors";

export default function Admin() {
  return (
    <RequireAuth>
      <AdminInner />
    </RequireAuth>
  );
}

function AdminInner() {
  const { me } = useAuth();
  const [role, setRole] = useState<AdminMe | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [active, setActive] = useState<NavKey>("dashboard");
  const [collapsed, setCollapsed] = useState(false);
  const [drawerOpen, setDrawerOpen] = useState(false);

  useEffect(() => {
    adminMe()
      .then(setRole)
      .catch((e) =>
        setError(
          e instanceof ApiError && e.status === 403
            ? "Bu sahifaga kirish huquqi yo'q."
            : "Admin ma'lumotini yuklab bo'lmadi."
        )
      );
  }, []);

  if (error) {
    return (
      <div className="mx-auto max-w-2xl px-4 pb-28 pt-6">
        <Notice text={error} />
      </div>
    );
  }
  if (!role) {
    return (
      <div className="mx-auto max-w-4xl px-4 pb-28 pt-6">
        <div className="skeleton h-48 rounded-2xl" />
      </div>
    );
  }

  const has = (p: string) => role.permissions.includes(p);

  const groups: {
    title: string;
    items: { key: NavKey; label: string; icon: typeof RiDashboardLine; show: boolean }[];
  }[] = [
    {
      title: "ASOSIY",
      items: [
        { key: "dashboard", label: "Dashboard", icon: RiDashboardLine, show: has("users:view") },
        { key: "analytics", label: "Analitika", icon: RiBarChartBoxLine, show: has("users:view") },
        { key: "revenue", label: "Daromad va Komissiya", icon: RiMoneyDollarCircleLine, show: has("users:view") },
      ],
    },
    {
      title: "BOSHQARUV",
      items: [
        { key: "users", label: "Foydalanuvchilar", icon: RiUserLine, show: has("users:view") },
        { key: "admins", label: "Adminlar", icon: RiAdminLine, show: has("admins:view") },
        { key: "broadcast", label: "Xabarlar", icon: RiBroadcastLine, show: has("broadcast:send") },
        { key: "catalog", label: "Skin katalogi", icon: RiStore2Line, show: true },
        { key: "categories", label: "Kategoriyalar", icon: RiFolderLine, show: true },
        { key: "orders", label: "Buyurtmalar", icon: RiStore2Line, show: has("orders:view") },
        { key: "sellers", label: "Sotuvchilar", icon: RiUserLine, show: has("orders:view") },
        { key: "finance", label: "Moliya va Ledger", icon: RiMoneyDollarCircleLine, show: has("finance:view") },
        { key: "promotions", label: "Promolar", icon: RiFolderLine, show: has("settings:view") },
        { key: "referrals", label: "Referallar", icon: RiUserLine, show: has("settings:view") },
        { key: "support", label: "Support", icon: RiBroadcastLine, show: has("orders:manage") },
      ],
    },
    {
      title: "TIZIM",
      items: [
        { key: "steam", label: "Steam hisoblar", icon: RiSteamFill, show: has("users:view") },
        { key: "audit", label: "Audit jurnali", icon: RiHistoryLine, show: has("audit:view") },
        { key: "providers", label: "API Provayderlar", icon: RiServerLine, show: has("users:view") },
        { key: "settings", label: "Sozlamalar", icon: RiSettings3Line, show: has("admins:manage") },
        { key: "errors", label: "Error Center", icon: RiServerLine, show: has("security:view") },
      ],
    },
  ];

  const selectNav = (k: NavKey) => {
    setActive(k);
    setDrawerOpen(false);
  };

  const sidebarContent = (isMobile: boolean) => (
    <div className="flex h-full flex-col justify-between bg-[#10121A] p-3">
      <div className="space-y-5">
        <div className="flex items-center justify-between px-2 pt-1">
          {(!collapsed || isMobile) && (
            <span className="chrome-text text-base font-black tracking-widest">ABUDROP</span>
          )}
          {isMobile ? (
            <button onClick={() => setDrawerOpen(false)} className="rounded-lg p-1.5 text-[#92929D] hover:text-white">
              <RiCloseLine size={20} />
            </button>
          ) : (
            <button onClick={() => setCollapsed((c) => !c)} className="rounded-lg p-1.5 text-[#92929D] hover:text-white">
              {collapsed ? <RiSidebarUnfoldLine size={18} /> : <RiSidebarFoldLine size={18} />}
            </button>
          )}
        </div>

        <nav className="space-y-4">
          {groups.map((g) => {
            const visible = g.items.filter((i) => i.show);
            if (visible.length === 0) return null;
            return (
              <div key={g.title} className="space-y-1">
                {(!collapsed || isMobile) && (
                  <p className="px-2.5 text-[10px] font-semibold tracking-wider text-[#92929D]">{g.title}</p>
                )}
                {visible.map(({ key, label, icon: Icon }) => {
                  const isAct = active === key;
                  return (
                    <button
                      key={key}
                      onClick={() => selectNav(key)}
                      title={label}
                      className={`flex w-full items-center gap-2.5 rounded-xl px-2.5 py-2 text-xs font-medium transition ${
                        isAct
                          ? "bg-[#8B5CF6]/20 text-[#A855F7] border border-[#8B5CF6]/40"
                          : "text-[#92929D] hover:bg-white/5 hover:text-[#F8FAFC]"
                      }`}
                    >
                      <Icon size={18} className="shrink-0" />
                      {(!collapsed || isMobile) && <span className="truncate">{label}</span>}
                    </button>
                  );
                })}
              </div>
            );
          })}
        </nav>
      </div>

      <div className="mt-4 rounded-xl border border-white/10 bg-[#171B26] p-2.5">
        <div className="flex items-center gap-2.5">
          <div className="flex h-8 w-8 shrink-0 items-center justify-center rounded-lg bg-purple/20 text-xs font-bold text-purple">
            {(me?.user.first_name ?? "A").slice(0, 1).toUpperCase()}
          </div>
          {(!collapsed || isMobile) && (
            <div className="min-w-0">
              <p className="truncate text-xs font-semibold text-[#F8FAFC]">{me?.user.first_name ?? "Admin"}</p>
              <p className="truncate text-[10px] text-[#A855F7]">{role.role_label}</p>
            </div>
          )}
        </div>
      </div>
    </div>
  );

  return (
    <div className="min-h-screen bg-[#090A0F] pb-24 text-[#F8FAFC] lg:flex lg:pb-8">
      {/* Desktop Sidebar */}
      <aside className={`hidden shrink-0 border-r border-white/10 transition-all duration-200 lg:block ${collapsed ? "w-16" : "w-60"}`}>
        {sidebarContent(false)}
      </aside>

      {/* Mobile Drawer */}
      {drawerOpen && (
        <div className="fixed inset-0 z-50 flex lg:hidden">
          <div className="w-64 border-r border-white/10 bg-[#10121A]">{sidebarContent(true)}</div>
          <div className="flex-1 bg-black/60" onClick={() => setDrawerOpen(false)} />
        </div>
      )}

      {/* Main Content */}
      <main className="min-w-0 flex-1 px-4 pt-4 sm:px-6 lg:py-6">
        <header className="mb-5 flex items-center justify-between gap-3">
          <div className="flex items-center gap-2.5">
            <button
              onClick={() => setDrawerOpen(true)}
              className="rounded-xl border border-white/10 bg-[#171B26] p-2 text-[#F8FAFC] lg:hidden"
              aria-label="Menyu"
            >
              <RiMenuLine size={20} />
            </button>
            <div>
              <h1 className="text-lg font-bold tracking-tight sm:text-xl">Admin panel</h1>
              <p className="text-xs text-[#92929D]">{role.role_label} · ABUDROP</p>
            </div>
          </div>
        </header>

        {active === "dashboard" && <DashboardOverviewSection />}
        {active === "analytics" && <AnalyticsSection canBroadcast={has("broadcast:send")} />}
        {active === "revenue" && <RevenueSection isSuper={has("admins:manage")} />}
        {active === "users" && <UserManagementSection canBlock={has("users:block")} />}
        {active === "admins" && <AdminManagementSection isSuper={has("admins:manage")} selfUserId={role.user_id} />}
        {active === "broadcast" && <BroadcastSection can={has("broadcast:send")} />}
        {active === "catalog" && <CatalogSection mode="skins" />}
        {active === "categories" && <CatalogSection mode="categories" />}
        {active === "steam" && <SteamAccountsSection />}
        {active === "audit" && <AuditLogsSection />}
        {active === "providers" && <SystemStatusSection mode="providers" />}
        {active === "settings" && <SystemStatusSection mode="settings" />}
        {active === "orders" && <OrdersSection canManage={has("orders:manage")} />}
        {active === "sellers" && <SellersSection canSuspend={has("users:block")} />}
        {active === "finance" && <FinanceSection canManage={has("finance:manage")} />}
        {active === "promotions" && <PromotionsSection />}
        {active === "referrals" && <ReferralsSection />}
        {active === "support" && <SupportSection />}
        {active === "errors" && <ErrorCenterSection />}
      </main>
    </div>
  );
}

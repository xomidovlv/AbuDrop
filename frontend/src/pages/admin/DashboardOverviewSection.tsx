import { useEffect, useState } from "react";
import {
  RiAdminLine,
  RiBroadcastLine,
  RiForbidLine,
  RiHeart3Line,
  RiPhoneLine,
  RiSteamFill,
  RiStore2Line,
  RiUserFollowLine,
  RiUserLine,
} from "@remixicon/react";
import { fetchAdminStats, type AdminStats } from "../../api/admin";
import { ApiError } from "../../api/client";

export function DashboardOverviewSection() {
  const [stats, setStats] = useState<AdminStats | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    fetchAdminStats()
      .then(setStats)
      .catch((e) => setError(e instanceof ApiError ? e.message : "Statistikani yuklab bo'lmadi"));
  }, []);

  if (error) {
    return <div className="rounded-2xl border border-red-500/30 bg-red-500/10 p-4 text-sm text-red-300">{error}</div>;
  }

  if (!stats) {
    return (
      <div className="grid grid-cols-2 gap-3 sm:grid-cols-4">
        {Array.from({ length: 8 }).map((_, i) => (
          <div key={i} className="skeleton h-24 rounded-2xl" />
        ))}
      </div>
    );
  }

  const cards = [
    { label: "Jami foydalanuvchilar", value: stats.total_users, icon: RiUserLine, color: "text-purple" },
    { label: "Faol foydalanuvchilar", value: stats.active_users, icon: RiUserFollowLine, color: "text-emerald-400" },
    { label: "Bloklanganlar", value: stats.blocked_users, icon: RiForbidLine, color: "text-red-400" },
    { label: "Telefon tasdiqlangan", value: stats.phone_verified_users, icon: RiPhoneLine, color: "text-sky-400" },
    { label: "Steam hisoblar", value: stats.steam_accounts, icon: RiSteamFill, color: "text-indigo-300" },
    { label: "Katalog skinlari", value: stats.total_skins, icon: RiStore2Line, color: "text-amber-400" },
    { label: "Sevimlilar", value: stats.total_favorites, icon: RiHeart3Line, color: "text-pink-400" },
    { label: "Yuborilgan xabarlar", value: stats.total_broadcasts, icon: RiBroadcastLine, color: "text-emerald-400" },
    { label: "Faol adminlar", value: stats.total_admins, icon: RiAdminLine, color: "text-purple" },
  ];

  return (
    <div className="space-y-5">
      <div className="grid grid-cols-2 gap-3 sm:grid-cols-3 lg:grid-cols-4">
        {cards.map(({ label, value, icon: Icon, color }) => (
          <div
            key={label}
            className="rounded-2xl border border-white/10 bg-[#171B26] p-4 transition hover:border-purple/40"
          >
            <div className="flex items-center justify-between">
              <span className="text-xs text-[#92929D]">{label}</span>
              <Icon size={18} className={color} />
            </div>
            <p className="mt-2 text-2xl font-bold text-[#F8FAFC]">{value.toLocaleString("uz-UZ")}</p>
          </div>
        ))}
      </div>
    </div>
  );
}

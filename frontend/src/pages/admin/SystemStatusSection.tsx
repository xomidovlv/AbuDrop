import { useEffect, useState } from "react";
import { RiServerLine, RiSettings3Line } from "@remixicon/react";
import { fetchSystemStatus, type SystemStatus } from "../../api/admin";

export function SystemStatusSection({ mode = "providers" }: { mode?: "providers" | "settings" }) {
  const [sys, setSys] = useState<SystemStatus | null>(null);

  useEffect(() => {
    fetchSystemStatus().then(setSys).catch(() => {});
  }, []);

  if (!sys) return <div className="skeleton h-48 rounded-2xl" />;

  const items = [
    { name: "Backend (FastAPI)", ok: sys.backend.status === "online", detail: `Muhit: ${sys.backend.env}` },
    { name: "PostgreSQL baza", ok: sys.database.status === "online", detail: sys.database.status },
    { name: "Redis", ok: sys.redis.configured, detail: sys.redis.configured ? "Sozlangan" : "Sozlanmagan" },
    { name: "Telegram Bot", ok: sys.telegram_bot.configured, detail: sys.telegram_bot.configured ? "Token sozlangan" : "Sozlanmagan" },
    { name: "Katalog (ByMykel)", ok: sys.catalog.skins_count > 0, detail: `${sys.catalog.skins_count.toLocaleString("uz-UZ")} ta skin` },
    { name: "Steam Web API", ok: sys.steam_api.configured, detail: sys.steam_api.configured ? "Kalit sozlangan" : "Sozlanmagan" },
    {
      name: "Narxlar (Skinport)",
      ok: sys.pricing.status === "online" || sys.pricing.status === "cache",
      detail: `${sys.pricing.items_count.toLocaleString("uz-UZ")} narx; ${sys.pricing.status}${sys.pricing.last_error ? ` — ${sys.pricing.last_error}` : ""}`,
    },
    {
      name: "UZS kursi (CBU)",
      ok: sys.pricing.fx_rate_uzs != null,
      detail: sys.pricing.fx_rate_uzs != null
        ? `1 USD = ${sys.pricing.fx_rate_uzs.toLocaleString("uz-UZ", { maximumFractionDigits: 2 })} UZS`
        : "Kurs olinmadi",
    },
    {
      name: "Steam Inventar",
      ok: sys.inventory.synced_accounts > 0,
      detail: `${sys.inventory.linked_accounts.toLocaleString("uz-UZ")} ulangan · ${sys.inventory.synced_accounts.toLocaleString("uz-UZ")} sinxronlangan · Cache: ${sys.inventory.cache_configured ? "Redis" : "Xotira"}`,
    },
  ];

  return (
    <div className="space-y-4">
      <div className="flex items-center gap-2">
        {mode === "providers" ? <RiServerLine size={18} className="text-purple" /> : <RiSettings3Line size={18} className="text-purple" />}
        <h2 className="text-base font-bold text-[#F8FAFC]">
          {mode === "providers" ? "API Provayderlar holati" : "Tizim sozlamalari"}
        </h2>
      </div>
      <div className="grid gap-3 sm:grid-cols-2">
        {items.map((it) => (
          <div key={it.name} className="flex items-center justify-between rounded-2xl border border-white/10 bg-[#171B26] p-4">
            <div>
              <p className="text-sm font-semibold text-[#F8FAFC]">{it.name}</p>
              <p className="text-xs text-[#92929D]">{it.detail}</p>
            </div>
            <span
              className={`rounded-lg px-2.5 py-1 text-xs font-medium ${
                it.ok ? "bg-emerald-500/15 text-emerald-400" : "bg-amber-500/15 text-amber-300"
              }`}
            >
              {it.ok ? "Faol" : "Sozlanmagan"}
            </span>
          </div>
        ))}
      </div>
    </div>
  );
}

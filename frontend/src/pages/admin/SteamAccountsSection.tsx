import { useEffect, useState } from "react";
import { RiSteamFill } from "@remixicon/react";
import { fetchSteamAccounts, type SteamAccountRow } from "../../api/admin";

export function SteamAccountsSection() {
  const [items, setItems] = useState<SteamAccountRow[]>([]);
  const [total, setTotal] = useState(0);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchSteamAccounts()
      .then((r) => { setItems(r.items); setTotal(r.total); })
      .catch(() => {})
      .finally(() => setLoading(false));
  }, []);

  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between">
        <div className="flex items-center gap-2">
          <RiSteamFill size={18} className="text-sky-400" />
          <h2 className="text-base font-bold text-[#F8FAFC]">Steam hisoblar ({total})</h2>
        </div>
      </div>

      {loading ? (
        <div className="skeleton h-40 rounded-2xl" />
      ) : items.length === 0 ? (
        <div className="rounded-2xl border border-white/10 bg-[#171B26] p-6 text-center text-sm text-[#92929D]">
          Hozircha ulangan Steam hisoblar yo'q.
        </div>
      ) : (
        <div className="grid gap-3 sm:grid-cols-2">
          {items.map((u) => (
            <div key={u.id} className="flex items-center gap-3 rounded-2xl border border-white/10 bg-[#171B26] p-4">
              {u.steam_avatar ? (
                <img src={u.steam_avatar} alt="" className="h-11 w-11 rounded-xl object-cover" />
              ) : (
                <div className="flex h-11 w-11 items-center justify-center rounded-xl bg-white/5">
                  <RiSteamFill size={20} className="text-sky-400" />
                </div>
              )}
              <div className="min-w-0 flex-1">
                <p className="truncate text-sm font-semibold text-[#F8FAFC]">{u.steam_username ?? "Steam foydalanuvchi"}</p>
                <p className="truncate font-mono text-[11px] text-[#92929D]">{u.steam_id64}</p>
                <p className="text-[11px] text-gray-400">
                  TG: {u.username ? `@${u.username}` : `ID ${u.telegram_id}`} · Trade URL:{" "}
                  <span className={u.has_trade_url ? "text-emerald-400" : "text-gray-500"}>
                    {u.has_trade_url ? "Saqlangan" : "Yo'q"}
                  </span>
                </p>
                <p className="text-[11px] text-gray-500">
                  Inventar sinxroni: {u.inventory_last_synced_at ? new Date(u.inventory_last_synced_at).toLocaleString("uz-UZ") : "Hali sinxronlanmagan"}
                </p>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}

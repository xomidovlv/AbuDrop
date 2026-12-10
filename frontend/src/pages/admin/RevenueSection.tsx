import { useEffect, useState } from "react";
import { RiMoneyDollarCircleLine, RiPercentLine } from "@remixicon/react";
import {
  fetchCommissionSettings,
  fetchRevenueOverview,
  updateCommissionSettings,
  type RevenueOverview,
} from "../../api/admin";
import { ApiError } from "../../api/client";

export function RevenueSection({ isSuper }: { isSuper: boolean }) {
  const [overview, setOverview] = useState<RevenueOverview | null>(null);
  const [rate, setRate] = useState("5.00");
  const [enabled, setEnabled] = useState(true);
  const [minCap, setMinCap] = useState("");
  const [maxCap, setMaxCap] = useState("");
  const [msg, setMsg] = useState<{ ok: boolean; text: string } | null>(null);
  const [busy, setBusy] = useState(false);

  useEffect(() => {
    fetchRevenueOverview().then(setOverview).catch(() => {});
    fetchCommissionSettings()
      .then((s) => {
        setRate(s.commission_rate);
        setEnabled(s.enabled);
        setMinCap(s.min_commission ?? "");
        setMaxCap(s.max_commission ?? "");
      })
      .catch(() => {});
  }, []);

  const save = async (e: React.FormEvent) => {
    e.preventDefault();
    setBusy(true);
    setMsg(null);
    try {
      const updated = await updateCommissionSettings({
        commission_rate: rate.trim() || "5.00",
        enabled,
        min_commission: minCap.trim() || null,
        max_commission: maxCap.trim() || null,
      });
      setRate(updated.commission_rate);
      setMsg({ ok: true, text: "Komissiya sozlamalari saqlandi va audit jurnaliga yozildi." });
    } catch (e) {
      setMsg({ ok: false, text: e instanceof ApiError ? e.message : "Saqlashda xatolik" });
    } finally {
      setBusy(false);
    }
  };

  return (
    <div className="space-y-5">
      <div className="flex items-center justify-between">
        <div className="flex items-center gap-2">
          <RiMoneyDollarCircleLine size={20} className="text-emerald-400" />
          <h2 className="text-base font-bold text-[#F8FAFC]">Daromad va Komissiya</h2>
        </div>
        {overview && !overview.trading_enabled && (
          <span className="rounded-lg bg-amber-500/15 px-2.5 py-1 text-[11px] text-amber-300">
            Savdo va to'lovlar hali yoqilmagan
          </span>
        )}
      </div>

      {overview && (
        <div className="grid grid-cols-2 gap-3 sm:grid-cols-4">
          <Stat label="Jami daromad" value={`$${overview.total_revenue}`} />
          <Stat label="Bugungi" value={`$${overview.daily_revenue}`} />
          <Stat label="Haftalik" value={`$${overview.weekly_revenue}`} />
          <Stat label="Oylik" value={`$${overview.monthly_revenue}`} />
          <Stat label="Jami aylanma" value={`$${overview.total_volume}`} />
          <Stat label="Yakunlangan" value={overview.orders.completed} />
          <Stat label="Kutilmoqda" value={overview.orders.pending} />
          <Stat label="Bekor/Qaytarilgan" value={overview.orders.cancelled + overview.orders.refunded} />
        </div>
      )}

      <form onSubmit={save} className="space-y-3 rounded-2xl border border-white/10 bg-[#171B26] p-4">
        <div className="flex items-center gap-2 text-sm font-semibold text-[#F8FAFC]">
          <RiPercentLine size={16} className="text-purple" />
          <span>Komissiya sozlamalari</span>
        </div>
        <label className="flex items-center justify-between text-xs text-gray-300">
          <span>Platforma komissiyasini yoqish</span>
          <input type="checkbox" checked={enabled} disabled={!isSuper} onChange={(e) => setEnabled(e.target.checked)} />
        </label>
        <div className="grid gap-3 sm:grid-cols-3">
          <div>
            <label className="text-[11px] text-[#92929D]">Komissiya (%)</label>
            <input value={rate} disabled={!isSuper} onChange={(e) => setRate(e.target.value)} className="field mt-1" />
          </div>
          <div>
            <label className="text-[11px] text-[#92929D]">Min komissiya ($)</label>
            <input value={minCap} disabled={!isSuper} onChange={(e) => setMinCap(e.target.value)} placeholder="Ixtiyoriy" className="field mt-1" />
          </div>
          <div>
            <label className="text-[11px] text-[#92929D]">Max komissiya ($)</label>
            <input value={maxCap} disabled={!isSuper} onChange={(e) => setMaxCap(e.target.value)} placeholder="Ixtiyoriy" className="field mt-1" />
          </div>
        </div>
        {isSuper ? (
          <button type="submit" disabled={busy} className="btn-primary sm:w-auto sm:px-5">
            Saqlash
          </button>
        ) : (
          <p className="text-xs text-[#92929D]">Komissiya sozlamalarini faqat Super Admin o'zgartira oladi.</p>
        )}
        {msg && <p className={`text-xs ${msg.ok ? "text-emerald-300" : "text-red-300"}`}>{msg.text}</p>}
      </form>
    </div>
  );
}

function Stat({ label, value }: { label: string; value: string | number }) {
  return (
    <div className="rounded-2xl border border-white/10 bg-[#171B26] p-3.5">
      <p className="text-[11px] text-[#92929D]">{label}</p>
      <p className="mt-1 text-lg font-bold text-[#F8FAFC]">{value}</p>
    </div>
  );
}

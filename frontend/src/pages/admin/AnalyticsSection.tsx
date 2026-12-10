import { useEffect, useState } from "react";
import { RiBarChartBoxLine, RiBroadcastLine, RiUserAddLine } from "@remixicon/react";
import { fetchAdminAnalytics, listBroadcasts, type AdminAnalytics, type Broadcast } from "../../api/admin";

type Range = "today" | "7d" | "30d" | "all";

export function AnalyticsSection({ canBroadcast }: { canBroadcast: boolean }) {
  const [range, setRange] = useState<Range>("all");
  const [analytics, setAnalytics] = useState<AdminAnalytics | null>(null);
  const [broadcasts, setBroadcasts] = useState<Broadcast[]>([]);

  useEffect(() => {
    fetchAdminAnalytics(range).then(setAnalytics).catch(() => {});
    if (canBroadcast) {
      listBroadcasts().then(setBroadcasts).catch(() => {});
    }
  }, [range, canBroadcast]);

  const completed = broadcasts.filter((b) => b.status === "completed");
  const totalSent = completed.reduce((acc, b) => acc + b.sent_count, 0);
  const totalFailed = completed.reduce((acc, b) => acc + b.failed_count, 0);

  return (
    <div className="space-y-5">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <h2 className="text-base font-bold text-[#F8FAFC]">Analitika</h2>
        <div className="flex gap-1 rounded-xl border border-white/10 bg-[#10121A] p-1">
          {([
            ["today", "Bugun"],
            ["7d", "7 kun"],
            ["30d", "30 kun"],
            ["all", "Barcha vaqt"],
          ] as [Range, string][]).map(([k, label]) => (
            <button
              key={k}
              onClick={() => setRange(k)}
              className={`rounded-lg px-2.5 py-1 text-xs transition ${
                range === k ? "bg-[#8B5CF6] text-white" : "text-[#92929D] hover:text-white"
              }`}
            >
              {label}
            </button>
          ))}
        </div>
      </div>

      <div className="grid gap-4 md:grid-cols-2">
        <div className="rounded-2xl border border-white/10 bg-[#171B26] p-5">
          <div className="flex items-center gap-2 text-sm font-semibold text-[#F8FAFC]">
            <RiUserAddLine size={18} className="text-purple" />
            <span>Foydalanuvchilar o'sishi ({range})</span>
          </div>
          {analytics ? (
            <div className="mt-4 space-y-2 text-xs text-[#92929D]">
              <p>Yangi ro'yxatdan o'tganlar: <strong className="text-white">{analytics.tracked.new_users}</strong></p>
              <p>Steam ulangan: <strong className="text-sky-400">{analytics.tracked.steam_linked_users}</strong></p>
              <p>Sevimlilar: <strong className="text-pink-400">{analytics.tracked.favorites}</strong></p>
              <p>Buyurtmalar: <strong className="text-white">{analytics.tracked.orders}</strong></p>
              <p>Komissiya daromadi: <strong className="text-emerald-400">${analytics.tracked.commission_revenue}</strong></p>
              <p className="pt-2 text-[11px] text-gray-500">
                Kuzatilmaydigan ko'rsatkichlar: market visitlar, skin views, conversion.
              </p>
            </div>
          ) : (
            <div className="skeleton mt-4 h-24 rounded-xl" />
          )}
        </div>

        <div className="rounded-2xl border border-white/10 bg-[#171B26] p-5">
          <div className="flex items-center gap-2 text-sm font-semibold text-[#F8FAFC]">
            <RiBroadcastLine size={18} className="text-emerald-400" />
            <span>Xabar yuborish statistikasi</span>
          </div>
          {canBroadcast ? (
            completed.length > 0 ? (
              <div className="mt-4 space-y-2 text-xs text-[#92929D]">
                <p>Yakunlangan kampaniyalar: <strong className="text-white">{completed.length}</strong></p>
                <p>Muvaffaqiyatli yetkazildi: <strong className="text-emerald-400">{totalSent}</strong></p>
                <p>Xatoliklar: <strong className="text-red-400">{totalFailed}</strong></p>
              </div>
            ) : (
              <div className="mt-4 flex items-center gap-2 text-xs text-[#92929D]">
                <RiBarChartBoxLine size={16} />
                <span>Hozircha yakunlangan xabarlar yo'q.</span>
              </div>
            )
          ) : (
            <p className="mt-4 text-xs text-[#92929D]">Sizda xabar statistikasini ko'rish huquqi yo'q.</p>
          )}
        </div>
      </div>
    </div>
  );
}

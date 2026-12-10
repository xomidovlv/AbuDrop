import { useEffect, useState } from "react";
import { Link, useSearchParams } from "react-router-dom";
import {
  RiArchiveLine,
  RiCheckDoubleLine,
  RiDeleteBin6Line,
  RiExternalLinkLine,
  RiHeart3Line,
  RiLink,
  RiLinkUnlink,
  RiLogoutBoxRLine,
  RiNotification3Line,
  RiShieldCheckLine,
  RiShieldUserLine,
  RiSteamFill,
  RiTelegramFill,
} from "@remixicon/react";
import {
  deleteTradeUrl,
  fetchFavorites,
  fetchInventory,
  fetchTradeUrl,
  saveTradeUrl,
  setNewSkinsNotifications,
  startSteamLink,
  unlinkSteam,
} from "../api/account";
import { adminMe, type AdminMe } from "../api/admin";
import { ApiError } from "../api/client";
import { RequireAuth } from "../components/RequireAuth";
import { useAuth } from "../context/AuthContext";

const STEAM_ERRORS: Record<string, string> = {
  state: "Ulash so'rovi eskirgan yoki yaroqsiz. Qaytadan urinib ko'ring.",
  user: "Foydalanuvchi topilmadi.",
  openid: "Steam javobi yaroqsiz.",
  signature: "Steam imzosini tasdiqlab bo'lmadi.",
  steam_unreachable: "Steam bilan bog'lanib bo'lmadi. Keyinroq urinib ko'ring.",
  already_linked: "Bu Steam hisobi boshqa ABUDROP hisobiga ulangan.",
};

export default function Profile() {
  return (
    <RequireAuth>
      <ProfileInner />
    </RequireAuth>
  );
}

function ProfileInner() {
  const { me, refresh, signOut } = useAuth();
  const [params, setParams] = useSearchParams();
  const [banner, setBanner] = useState<{ ok: boolean; text: string } | null>(null);
  const [busy, setBusy] = useState(false);
  const [admin, setAdmin] = useState<AdminMe | null>(null);
  const [favCount, setFavCount] = useState<number | null>(null);
  const [invCount, setInvCount] = useState<number | null>(null);
  const [invStatus, setInvStatus] = useState<"ok" | "private" | "unavailable" | null>(null);
  const [showTrade, setShowTrade] = useState(false);

  useEffect(() => {
    const s = params.get("steam");
    if (s === "linked") {
      setBanner({ ok: true, text: "Steam hisobingiz muvaffaqiyatli ulandi." });
      refresh();
    } else if (s === "error") {
      setBanner({ ok: false, text: STEAM_ERRORS[params.get("reason") ?? ""] ?? "Steam ulanishida xatolik." });
    }
    if (s) setParams({}, { replace: true });
  }, []);

  useEffect(() => {
    adminMe().then(setAdmin).catch(() => setAdmin(null));
    fetchFavorites().then((r) => setFavCount(r.items.length)).catch(() => setFavCount(null));
    if (me?.steam.linked) {
      fetchInventory()
        .then((r) => {
          if (r.status === "ok" || r.status === "empty") {
            setInvCount(r.item_count);
            setInvStatus("ok");
          } else if (r.status === "private") {
            setInvCount(null);
            setInvStatus("private");
          } else {
            setInvCount(null);
            setInvStatus("unavailable");
          }
        })
        .catch(() => {
          setInvCount(null);
          setInvStatus("unavailable");
        });
    } else {
      setInvCount(null);
      setInvStatus(null);
    }
  }, [me?.steam.linked]);

  if (!me) return null;
  const steam = me.steam;
  const tg = me.user;
  const displayName = [tg.first_name, tg.last_name].filter(Boolean).join(" ") || "ABUDROP O'yinchisi";
  const initials = displayName.slice(0, 2).toUpperCase();

  const connect = async () => {
    setBusy(true);
    try {
      const { url } = await startSteamLink();
      window.location.href = url;
    } catch (e) {
      setBanner({ ok: false, text: e instanceof ApiError ? e.message : "Ulanishni boshlab bo'lmadi" });
      setBusy(false);
    }
  };

  const disconnect = async () => {
    if (!confirm("Steam hisobini uzmoqchimisiz? Trade URL ham o'chiriladi.")) return;
    setBusy(true);
    try {
      await unlinkSteam();
      await refresh();
      setBanner({ ok: true, text: "Steam hisobi uzildi." });
    } catch (e) {
      setBanner({ ok: false, text: e instanceof ApiError ? e.message : "Uzib bo'lmadi" });
    } finally {
      setBusy(false);
    }
  };

  return (
    <div className="mx-auto max-w-xl space-y-4 px-4 pb-28 pt-5">
      {banner && (
        <div
          className={`rounded-xl border px-3 py-2.5 text-xs ${
            banner.ok ? "border-emerald-500/30 bg-emerald-500/10 text-emerald-200" : "border-red-500/30 bg-red-500/10 text-red-200"
          }`}
        >
          {banner.text}
        </div>
      )}

      {/* 1. Gaming Player Identity Card */}
      <section className="relative overflow-hidden rounded-3xl border border-purple/40 bg-gradient-to-br from-surface via-card to-purple/25 p-5 shadow-glow">
        <div className="pointer-events-none absolute -right-12 -top-12 h-36 w-36 rounded-full bg-purple/25 blur-3xl" />

        <div className="relative z-10 flex flex-col items-center text-center">
          <div className="relative">
            {steam.avatar ? (
              <img
                src={steam.avatar}
                alt={steam.username ?? displayName}
                className="h-24 w-24 rounded-3xl border-2 border-purple/60 object-cover shadow-glow-sm"
              />
            ) : (
              <div className="flex h-24 w-24 items-center justify-center rounded-3xl border-2 border-purple/60 bg-gradient-to-br from-purple/30 to-indigo/30 shadow-glow-sm">
                <span className="chrome-text text-2xl font-black">{initials}</span>
              </div>
            )}
            <span className="absolute -bottom-1.5 -right-1.5 flex h-7 w-7 items-center justify-center rounded-xl border border-white/20 bg-bg text-purple shadow-sm">
              <RiShieldCheckLine size={16} />
            </span>
          </div>

          <h1 className="mt-3 chrome-text text-xl font-black tracking-tight">{displayName}</h1>
          <div className="mt-1 flex flex-wrap items-center justify-center gap-2 text-xs text-gray-300">
            {tg.username && <span>@{tg.username}</span>}
            <span className="rounded-md border border-white/10 bg-white/5 px-2 py-0.5 text-[11px] font-mono text-gray-300">
              ID #{tg.id}
            </span>
            <span className="rounded-md border border-emerald-500/30 bg-emerald-500/15 px-2 py-0.5 text-[11px] font-medium text-emerald-300">
              Faol hisob
            </span>
          </div>

          {steam.linked && (
            <div className="mt-3 inline-flex items-center gap-2 rounded-xl border border-white/10 bg-black/30 px-3 py-1.5 text-xs">
              <RiSteamFill size={15} className="text-sky-400" />
              <span className="font-medium text-white">{steam.username ?? "Steam ulangan"}</span>
              <span className="text-[10px] font-mono text-gray-400">{steam.steam_id64}</span>
            </div>
          )}
        </div>

        {/* 2. Player Statistics (4 blocks, real data only) */}
        <div className="relative z-10 mt-5 grid grid-cols-4 gap-2">
          <StatBlock label="Sevimlilar" value={favCount ?? "—"} />
          <StatBlock label="Inventar" value={invCount ?? "—"} />
          <StatBlock label="Steam" value={steam.linked ? "Bor" : "Yo'q"} accent={steam.linked} />
          <StatBlock label="Trade URL" value={steam.has_trade_url ? "Bor" : "Yo'q"} accent={steam.has_trade_url} />
        </div>
      </section>

      {/* 3. Account Status Bars */}
      <section className="y2k-card space-y-2.5 p-4">
        <h2 className="text-xs font-semibold uppercase tracking-wider text-gray-400">Hisob holati</h2>
        <StatusBar
          icon={<RiTelegramFill size={16} className="text-sky-400" />}
          label="Telegram hisobi"
          value="Ulangan"
          ok={true}
        />
        <StatusBar
          icon={<RiSteamFill size={16} className="text-indigo-300" />}
          label="Steam hisobi"
          value={steam.linked ? "Ulangan" : "Ulanmagan"}
          ok={steam.linked}
        />
        <StatusBar
          icon={<RiArchiveLine size={16} className="text-purple" />}
          label="Inventar ko'rinishi"
          value={
            !steam.linked
              ? "Steam ulanmagan"
              : invStatus === "ok"
              ? "Ochiq (Public)"
              : invStatus === "private"
              ? "Yopiq (Private)"
              : "Mavjud emas"
          }
          ok={invStatus === "ok"}
        />
        <StatusBar
          icon={<RiCheckDoubleLine size={16} className="text-emerald-400" />}
          label="Trade URL"
          value={steam.has_trade_url ? "Saqlangan" : "Sozlanmagan"}
          ok={steam.has_trade_url}
        />
      </section>

      {/* 4. Profile Actions */}
      <section className="grid grid-cols-2 gap-2.5">
        <Link to="/inventory" className="y2k-card flex items-center gap-2.5 p-3.5 text-sm font-medium transition hover:border-purple/50">
          <RiArchiveLine size={18} className="text-purple" />
          <span>Mening inventarim</span>
        </Link>
        <Link to="/favorites" className="y2k-card flex items-center gap-2.5 p-3.5 text-sm font-medium transition hover:border-purple/50">
          <RiHeart3Line size={18} className="text-pink-400" />
          <span>Sevimlilar</span>
        </Link>
        {steam.linked && steam.profile_url ? (
          <a
            href={steam.profile_url}
            target="_blank"
            rel="noreferrer"
            className="y2k-card flex items-center gap-2.5 p-3.5 text-sm font-medium transition hover:border-purple/50"
          >
            <RiExternalLinkLine size={18} className="text-sky-400" />
            <span>Steam Profil</span>
          </a>
        ) : (
          <button
            onClick={connect}
            disabled={busy}
            className="y2k-card flex items-center gap-2.5 p-3.5 text-left text-sm font-medium text-purple transition hover:border-purple/50 disabled:opacity-50"
          >
            <RiLink size={18} />
            <span>Steam ulash</span>
          </button>
        )}
        <button
          onClick={() => setShowTrade((v) => !v)}
          className="y2k-card flex items-center gap-2.5 p-3.5 text-left text-sm font-medium transition hover:border-purple/50"
        >
          <RiShieldCheckLine size={18} className="text-emerald-400" />
          <span>Trade URL sozlash</span>
        </button>
      </section>

      {showTrade && (
        <TradeUrlSection hasTradeUrl={steam.has_trade_url} steamLinked={steam.linked} onChanged={refresh} />
      )}

      <NotificationsSection enabled={me.new_skins_notifications} onChanged={refresh} />

      {admin && (
        <Link
          to="/admin"
          className="flex items-center justify-center gap-2 rounded-2xl border border-purple/40 bg-purple/15 py-3 text-sm font-semibold text-purple transition hover:bg-purple/20"
        >
          <RiShieldUserLine size={18} />
          <span>Admin panel ({admin.role_label})</span>
        </Link>
      )}

      <div className="flex gap-2">
        {steam.linked && (
          <button
            onClick={disconnect}
            disabled={busy}
            className="flex flex-1 items-center justify-center gap-1.5 rounded-xl border border-red-500/30 bg-red-500/10 py-2.5 text-xs font-medium text-red-300"
          >
            <RiLinkUnlink size={15} />
            <span>Steam hisobini uzish</span>
          </button>
        )}
        <button
          onClick={signOut}
          className="flex flex-1 items-center justify-center gap-1.5 rounded-xl border border-white/10 bg-card py-2.5 text-xs font-medium text-gray-300"
        >
          <RiLogoutBoxRLine size={15} />
          <span>Chiqish</span>
        </button>
      </div>
    </div>
  );
}

function StatBlock({ label, value, accent }: { label: string; value: string | number; accent?: boolean }) {
  return (
    <div className="rounded-2xl border border-white/10 bg-black/30 p-2.5 text-center">
      <p className="text-[10px] text-gray-400">{label}</p>
      <p className={`mt-0.5 text-sm font-bold ${accent ? "text-emerald-400" : "text-white"}`}>{value}</p>
    </div>
  );
}

function StatusBar({ icon, label, value, ok }: { icon: React.ReactNode; label: string; value: string; ok: boolean }) {
  return (
    <div className="flex items-center justify-between rounded-xl border border-white/5 bg-bg/60 px-3 py-2 text-xs">
      <div className="flex items-center gap-2 text-gray-300">
        {icon}
        <span>{label}</span>
      </div>
      <span className={`font-medium ${ok ? "text-emerald-400" : "text-gray-400"}`}>{value}</span>
    </div>
  );
}

function TradeUrlSection({
  hasTradeUrl,
  steamLinked,
  onChanged,
}: {
  hasTradeUrl: boolean;
  steamLinked: boolean;
  onChanged: () => Promise<void>;
}) {
  const [value, setValue] = useState("");
  const [masked, setMasked] = useState<string | null>(null);
  const [msg, setMsg] = useState<string | null>(null);
  const [err, setErr] = useState<string | null>(null);

  useEffect(() => {
    if (!hasTradeUrl) { setMasked(null); return; }
    fetchTradeUrl().then((r) => setMasked(r.masked)).catch(() => setMasked(null));
  }, [hasTradeUrl]);

  const save = async (e: React.FormEvent) => {
    e.preventDefault();
    setErr(null); setMsg(null);
    try {
      const r = await saveTradeUrl(value.trim());
      setMasked(r.masked);
      setValue("");
      setMsg("Trade URL shifrlangan holda saqlandi.");
      await onChanged();
    } catch (e) {
      setErr(e instanceof ApiError ? e.message : "Saqlashda xatolik");
    }
  };

  const remove = async () => {
    setErr(null); setMsg(null);
    await deleteTradeUrl();
    setMasked(null);
    setMsg("Trade URL o'chirildi.");
    await onChanged();
  };

  return (
    <section className="y2k-card space-y-3 p-4">
      <div className="flex items-center justify-between">
        <h2 className="text-sm font-semibold text-white">Steam Trade Link</h2>
        <a
          href="https://steamcommunity.com/id/me/tradeoffers/privacy"
          target="_blank"
          rel="noreferrer"
          className="text-xs text-purple hover:underline"
        >
          Steam’dan olish ↗
        </a>
      </div>
      <p className="text-xs text-gray-400">
        Trade URL shifrlangan holda saqlanadi va boshqa foydalanuvchilarga ko'rsatilmaydi.
      </p>
      {!steamLinked && (
        <p className="text-xs text-amber-300">Trade URL saqlash uchun avval Steam hisobingizni ulang.</p>
      )}
      {masked && (
        <div className="flex items-center justify-between rounded-xl border border-white/10 bg-bg px-3 py-2 text-xs">
          <span className="truncate font-mono text-gray-300">{masked}</span>
          <button onClick={remove} className="ml-2 text-red-400 hover:text-red-300" title="O'chirish">
            <RiDeleteBin6Line size={15} />
          </button>
        </div>
      )}
      <form onSubmit={save} className="flex gap-2">
        <input
          value={value}
          onChange={(e) => setValue(e.target.value)}
          placeholder="https://steamcommunity.com/tradeoffer/new/?partner=..."
          className="field"
          disabled={!steamLinked}
        />
        <button type="submit" disabled={!steamLinked || !value.trim()} className="btn-primary w-auto px-4">
          Saqlash
        </button>
      </form>
      {msg && <p className="text-xs text-emerald-300">{msg}</p>}
      {err && <p className="text-xs text-red-300">{err}</p>}
    </section>
  );
}

function NotificationsSection({ enabled, onChanged }: { enabled: boolean; onChanged: () => Promise<void> }) {
  const [busy, setBusy] = useState(false);
  const [err, setErr] = useState<string | null>(null);
  const toggle = async () => {
    setBusy(true); setErr(null);
    try { await setNewSkinsNotifications(!enabled); await onChanged(); }
    catch (e) { setErr(e instanceof ApiError ? e.message : "Saqlashda xatolik"); }
    finally { setBusy(false); }
  };
  return (
    <section className="y2k-card p-4">
      <div className="flex items-center gap-2 text-sm font-semibold text-white">
        <RiNotification3Line size={16} className="text-purple" />
        <h2>Bildirishnomalar</h2>
      </div>
      <label className="mt-3 flex items-center justify-between gap-3 text-sm text-gray-200">
        <span>Yangi skinlar haqida Telegram xabari</span>
        <input type="checkbox" checked={enabled} disabled={busy} onChange={toggle} />
      </label>
      {err && <p className="mt-2 text-xs text-red-300">{err}</p>}
    </section>
  );
}

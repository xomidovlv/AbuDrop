import { useEffect, useState } from "react";
import { blockUser, listUsers, unblockUser, type AdminUser } from "../../api/admin";
import { ApiError } from "../../api/client";
import { ConfirmDialog } from "../../components/ConfirmDialog";

type Status = "all" | "active" | "blocked";

export function UserManagementSection({ canBlock }: { canBlock: boolean }) {
  const [q, setQ] = useState("");
  const [status, setStatus] = useState<Status>("all");
  const [page, setPage] = useState(1);
  const [rows, setRows] = useState<AdminUser[]>([]);
  const [pages, setPages] = useState(1);
  const [total, setTotal] = useState(0);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [blocking, setBlocking] = useState<AdminUser | null>(null);
  const [reason, setReason] = useState("");
  const [unblocking, setUnblocking] = useState<AdminUser | null>(null);
  const [busy, setBusy] = useState(false);
  const [msg, setMsg] = useState<{ ok: boolean; text: string } | null>(null);

  const load = () => {
    setLoading(true); setError(null);
    listUsers(q.trim(), status, page)
      .then((r) => { setRows(r.items); setPages(r.pages); setTotal(r.total); })
      .catch((e) => setError(e instanceof ApiError ? e.message : "Yuklab bo'lmadi"))
      .finally(() => setLoading(false));
  };
  useEffect(() => { const t = setTimeout(load, 250); return () => clearTimeout(t); }, [q, status, page]);
  useEffect(() => setPage(1), [q, status]);

  const doBlock = async () => {
    if (!blocking) return;
    setBusy(true);
    try {
      await blockUser(blocking.id, reason.trim());
      setMsg({ ok: true, text: "Foydalanuvchi bloklandi. Barcha sessiyalari bekor qilindi." });
      setBlocking(null); setReason(""); load();
    } catch (e) { setMsg({ ok: false, text: e instanceof ApiError ? e.message : "Bloklab bo'lmadi" }); }
    finally { setBusy(false); }
  };

  const doUnblock = async () => {
    if (!unblocking) return;
    setBusy(true);
    try { await unblockUser(unblocking.id); setMsg({ ok: true, text: "Blok olib tashlandi." }); setUnblocking(null); load(); }
    catch (e) { setMsg({ ok: false, text: e instanceof ApiError ? e.message : "Xatolik" }); }
    finally { setBusy(false); }
  };

  return (
    <div className="space-y-4">
      <div className="space-y-2">
        <input value={q} onChange={(e) => setQ(e.target.value)} placeholder="Telegram ID, @username, ism yoki telefon" className="field" />
        <div className="flex gap-2">
          {(["all", "active", "blocked"] as Status[]).map((s) => (
            <button key={s} onClick={() => setStatus(s)}
                    className={`rounded-lg px-3 py-1.5 text-xs ${status === s ? "bg-purple" : "bg-card text-gray-300"}`}>
              {s === "all" ? "Barchasi" : s === "active" ? "Faol" : "Bloklangan"}
            </button>
          ))}
          <span className="ml-auto self-center text-xs text-gray-500">Jami: {total}</span>
        </div>
      </div>

      {msg && <p className={`text-sm ${msg.ok ? "text-emerald-300" : "text-red-300"}`}>{msg.text}</p>}
      {error && <p className="text-sm text-red-300">{error}</p>}
      {loading && <div className="h-20 animate-pulse rounded-2xl bg-card" />}

      <div className="space-y-2">
        {rows.map((u) => (
          <div key={u.id} className="rounded-2xl bg-card p-4">
            <div className="flex items-start justify-between gap-2">
              <div className="min-w-0">
                <p className="truncate font-medium">{[u.first_name, u.last_name].filter(Boolean).join(" ") || "Nomsiz"}</p>
                <p className="text-xs text-gray-400">{u.username ? `@${u.username} · ` : ""}ID {u.telegram_id}</p>
                <p className="text-xs text-gray-400">
                  Telefon:{" "}
                  {u.phone_verified ? (
                    <span className="text-emerald-300">{u.phone_number ?? "Tasdiqlangan"}</span>
                  ) : (
                    <span className="text-gray-500">Tasdiqlanmagan</span>
                  )}
                </p>
                <p className="text-[11px] text-gray-500">Oxirgi kirish: {u.last_login_at ? new Date(u.last_login_at).toLocaleString("uz-UZ") : "—"}</p>
              </div>
              {u.is_blocked ? <span className="rounded-md bg-red-500/15 px-2 py-0.5 text-[11px] text-red-300">Bloklangan</span>
                : <span className="rounded-md bg-emerald-500/15 px-2 py-0.5 text-[11px] text-emerald-300">Faol</span>}
            </div>
            {u.is_blocked && (
              <div className="mt-2 rounded-lg bg-bg p-2 text-xs text-gray-300">
                <p>Sabab: {u.blocked_reason}</p>
                <p className="text-gray-500">Vaqt: {u.blocked_at ? new Date(u.blocked_at).toLocaleString("uz-UZ") : "—"} · Admin ID: {u.blocked_by_user_id ?? "—"}</p>
              </div>
            )}
            {canBlock && (
              <div className="mt-3">
                {u.is_blocked
                  ? <button onClick={() => setUnblocking(u)} className="rounded-lg border border-emerald-500/30 px-3 py-1.5 text-xs text-emerald-300">Blokdan chiqarish</button>
                  : <button onClick={() => { setBlocking(u); setReason(""); }} className="rounded-lg border border-red-500/30 px-3 py-1.5 text-xs text-red-300">Bloklash</button>}
              </div>
            )}
          </div>
        ))}
        {!loading && rows.length === 0 && <p className="text-center text-sm text-gray-500">Foydalanuvchi topilmadi.</p>}
      </div>

      {pages > 1 && (
        <div className="flex items-center justify-between text-sm">
          <button disabled={page <= 1} onClick={() => setPage(page - 1)} className="btn-page">← Oldingi</button>
          <span className="text-gray-400">{page} / {pages}</span>
          <button disabled={page >= pages} onClick={() => setPage(page + 1)} className="btn-page">Keyingi →</button>
        </div>
      )}

      {blocking && (
        <div className="fixed inset-0 z-40 flex items-end justify-center bg-black/70 p-4 sm:items-center" role="dialog" aria-modal="true">
          <div className="w-full max-w-md rounded-2xl border border-white/10 bg-card p-5 space-y-3">
            <h3 className="font-bold">Foydalanuvchini bloklash</h3>
            <p className="text-sm text-gray-300">ID {blocking.telegram_id}. Blok bo'lsa, ilova va API'dan foydalana olmaydi, sessiyalari bekor qilinadi.</p>
            <textarea value={reason} onChange={(e) => setReason(e.target.value)} rows={3} maxLength={300}
                      placeholder="Blok sababi (kamida 3 belgi) — majburiy" className="field" />
            <div className="flex gap-2">
              <button onClick={() => setBlocking(null)} disabled={busy} className="flex-1 rounded-xl border border-white/10 py-2.5 text-sm">Bekor qilish</button>
              <button onClick={doBlock} disabled={busy || reason.trim().length < 3} className="flex-1 rounded-xl bg-red-500 py-2.5 text-sm font-medium disabled:opacity-40">
                {busy ? "Kuting…" : "Bloklash"}
              </button>
            </div>
          </div>
        </div>
      )}

      {unblocking && (
        <ConfirmDialog title="Blokdan chiqarasizmi?" busy={busy} body={`ID ${unblocking.telegram_id} qayta kirishi mumkin bo'ladi.`}
          confirmLabel="Ha, chiqarish" onConfirm={doUnblock} onCancel={() => setUnblocking(null)} />
      )}
    </div>
  );
}

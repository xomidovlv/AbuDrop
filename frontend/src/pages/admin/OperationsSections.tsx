import { useEffect, useState } from "react";
import {
  adjustWallet,
  createPromotion,
  fetchErrorEvents,
  fetchPromotions,
  fetchReferrals,
  fetchSupportTickets,
  fetchWalletBalances,
  fetchWalletLedger,
  patchSupportTicket,
  resolveErrorEvent,
  type PromotionRow,
  type WalletBalanceRow,
} from "../../api/admin";
import { ApiError } from "../../api/client";

export function FinanceSection({ canManage }: { canManage: boolean }) {
  const [balances, setBalances] = useState<WalletBalanceRow[]>([]);
  const [totalAvailable, setTotalAvailable] = useState("0.00");
  const [totalPending, setTotalPending] = useState("0.00");
  const [ledger, setLedger] = useState<Array<Record<string, unknown>>>([]);
  const [userId, setUserId] = useState("");
  const [amount, setAmount] = useState("");
  const [note, setNote] = useState("");
  const [message, setMessage] = useState<{ ok: boolean; text: string } | null>(null);

  const reload = () => {
    fetchWalletBalances().then((r) => { setBalances(r.items); setTotalAvailable(r.total_available); setTotalPending(r.total_pending); }).catch(() => {});
    fetchWalletLedger(userId ? Number(userId) : undefined).then((r) => setLedger(r.items)).catch(() => {});
  };
  useEffect(() => { reload(); }, []);

  const adjust = async () => {
    setMessage(null);
    if (!userId || !amount || !note.trim()) { setMessage({ ok: false, text: "Foydalanuvchi, summa va izohni kiriting." }); return; }
    try {
      await adjustWallet({
        user_id: Number(userId),
        amount,
        currency: "USD",
        idempotency_key: `admin-${crypto.randomUUID()}`,
        note: note.trim(),
      });
      setMessage({ ok: true, text: "Moliya ledgerga yozildi." });
      setAmount(""); setNote(""); reload();
    } catch (e) {
      setMessage({ ok: false, text: e instanceof ApiError ? e.message : "Adjustments bajarilmadi" });
    }
  };

  return (
    <div className="space-y-4">
      <div className="grid grid-cols-2 gap-3">
        <Stat label="Jami mavjud" value={`$${totalAvailable}`} />
        <Stat label="Jami kutilmoqda" value={`$${totalPending}`} />
      </div>
      {canManage && (
        <section className="rounded-2xl border border-white/10 bg-card p-4 space-y-3">
          <h2 className="font-semibold">Qo‘lda balans adjustments</h2>
          <p className="text-xs text-amber-300">Faqat tasdiqlangan moliyaviy sabab bilan qiling. Har bir amal audit va idempotency key bilan yoziladi.</p>
          <div className="grid gap-2 sm:grid-cols-3">
            <input value={userId} onChange={(e) => setUserId(e.target.value)} inputMode="numeric" placeholder="User ID" className="field" />
            <input value={amount} onChange={(e) => setAmount(e.target.value)} placeholder="Summani kiriting" className="field" />
            <input value={note} onChange={(e) => setNote(e.target.value)} placeholder="Izoh" className="field" />
          </div>
          <button onClick={adjust} className="btn-primary">Ledgerga yozish</button>
        </section>
      )}
      {message && <p className={message.ok ? "text-sm text-emerald-300" : "text-sm text-red-300"}>{message.text}</p>}
      <div className="grid gap-3 sm:grid-cols-2">
        {balances.map((row) => (
          <button key={row.user_id} onClick={() => { setUserId(String(row.user_id)); fetchWalletLedger(row.user_id).then((r) => setLedger(r.items)).catch(() => {}); }} className="rounded-2xl border border-white/10 bg-card p-4 text-left">
            <p className="text-xs text-gray-400">User ID {row.user_id}</p>
            <p className="mt-1 font-semibold">${row.available_amount} mavjud</p>
            <p className="mt-1 text-xs text-amber-300">${row.pending_amount} kutilmoqda</p>
          </button>
        ))}
      </div>
      <section className="overflow-x-auto rounded-2xl border border-white/10 bg-card">
        <table className="w-full text-left text-xs">
          <thead className="border-b border-white/10 text-gray-400"><tr><th className="p-3">Vaqt</th><th className="p-3">Tur</th><th className="p-3">Summa</th><th className="p-3">Balance</th></tr></thead>
          <tbody>{ledger.map((row) => (
            <tr key={String(row.id)} className="border-b border-white/5">
              <td className="p-3 text-gray-400">{row.created_at ? new Date(String(row.created_at)).toLocaleString("uz-UZ") : "—"}</td>
              <td className="p-3">{String(row.entry_type)}</td>
              <td className="p-3">${String(row.amount)}</td>
              <td className="p-3">${String(row.balance_after)}</td>
            </tr>
          ))}</tbody>
        </table>
        {ledger.length === 0 && <p className="p-5 text-center text-sm text-gray-500">Ledger yozuvi yo'q.</p>}
      </section>
    </div>
  );
}

export function PromotionsSection() {
  const [rows, setRows] = useState<PromotionRow[]>([]);
  const [code, setCode] = useState("");
  const [kind, setKind] = useState<"percent" | "fixed">("percent");
  const [value, setValue] = useState("");
  const [message, setMessage] = useState("");

  const reload = () => fetchPromotions().then(setRows).catch(() => {});
  useEffect(() => { reload(); }, []);
  const create = async () => {
    setMessage("");
    try { await createPromotion({ code: code.trim(), kind, value, minimum_amount: null, usage_limit: null, is_active: true }); setCode(""); setValue(""); reload(); setMessage("Promo kod yaratildi."); }
    catch (e) { setMessage(e instanceof ApiError ? e.message : "Promo kod yaratilmadi"); }
  };
  return (
    <div className="space-y-4">
      <section className="rounded-2xl border border-white/10 bg-card p-4 space-y-3">
        <h2 className="font-semibold">Yangi promo kod</h2>
        <div className="grid gap-2 sm:grid-cols-[1fr_120px_120px_auto]">
          <input value={code} onChange={(e) => setCode(e.target.value)} placeholder="ABUDROP10" className="field" />
          <select value={kind} onChange={(e) => setKind(e.target.value as "percent" | "fixed")} className="field"><option value="percent">Foiz</option><option value="fixed">Fixed USD</option></select>
          <input value={value} onChange={(e) => setValue(e.target.value)} placeholder="Qiymat" className="field" />
          <button onClick={create} className="btn-primary">Yaratish</button>
        </div>
        {message && <p className="text-xs text-gray-300">{message}</p>}
      </section>
      <div className="grid gap-3 sm:grid-cols-2">{rows.map((row) => (
        <div key={row.id} className="rounded-2xl border border-white/10 bg-card p-4">
          <div className="flex items-center justify-between"><b>{row.code}</b><span className={row.is_active ? "text-emerald-300 text-xs" : "text-gray-500 text-xs"}>{row.is_active ? "Faol" : "Nofaol"}</span></div>
          <p className="mt-2 text-xs text-gray-400">{row.kind === "percent" ? `${row.value}%` : `$${row.value}`} · Ishlatildi: {row.used_count}</p>
        </div>
      ))}</div>
    </div>
  );
}

export function ReferralsSection() {
  const [items, setItems] = useState<Array<{ code: string; user_id: number; reward_amount: string; is_active: boolean; uses: number; rewarded: number }>>([]);
  useEffect(() => { fetchReferrals().then((r) => setItems(r.items)).catch(() => {}); }, []);
  return (
    <div className="grid gap-3 sm:grid-cols-2">
      {items.length === 0 ? <p className="text-sm text-gray-500">Referal ma'lumotlari yo'q.</p> : items.map((row) => (
        <div key={row.code} className="rounded-2xl border border-white/10 bg-card p-4">
          <p className="font-semibold">{row.code}</p>
          <p className="mt-2 text-xs text-gray-400">User ID: {row.user_id} · Takliflar: {row.uses} · Mukofot berilgan: {row.rewarded}</p>
        </div>
      ))}
    </div>
  );
}

export function SupportSection() {
  const [status, setStatus] = useState("");
  const [items, setItems] = useState<Array<{ id: number; user_id: number; category: string; subject: string; priority: string; status: string; assigned_admin_id: number | null; created_at: string; updated_at: string }>>([]);
  useEffect(() => { fetchSupportTickets(status).then((r) => setItems(r.items)).catch(() => {}); }, [status]);
  const update = (id: number, next: "open" | "in_progress" | "resolved" | "closed") =>
    patchSupportTicket(id, { status: next, assigned_admin_id: null }).then(() => fetchSupportTickets(status).then((r) => setItems(r.items))).catch(() => {});
  return (
    <div className="space-y-3">
      <select value={status} onChange={(e) => setStatus(e.target.value)} className="field"><option value="">Barchasi</option><option value="open">Open</option><option value="in_progress">In progress</option><option value="resolved">Resolved</option><option value="closed">Closed</option></select>
      {items.map((ticket) => (
        <div key={ticket.id} className="rounded-2xl border border-white/10 bg-card p-4">
          <div className="flex items-center justify-between"><b>#{ticket.id} {ticket.subject}</b><span className="text-xs text-gray-400">{ticket.priority}</span></div>
          <p className="mt-1 text-xs text-gray-400">User {ticket.user_id} · {ticket.category} · {new Date(ticket.created_at).toLocaleString("uz-UZ")}</p>
          <select value={ticket.status} onChange={(e) => update(ticket.id, e.target.value as "open" | "in_progress" | "resolved" | "closed")} className="field mt-3 !py-1.5 !text-xs">
            <option value="open">Open</option><option value="in_progress">In progress</option><option value="resolved">Resolved</option><option value="closed">Closed</option>
          </select>
        </div>
      ))}
      {items.length === 0 && <p className="text-sm text-gray-500">Support ticketlar yo'q.</p>}
    </div>
  );
}

export function ErrorCenterSection() {
  const [onlyUnresolved, setOnlyUnresolved] = useState(false);
  const [items, setItems] = useState<Array<{ id: number; service: string; error_type: string; message: string; request_id: string | null; http_status: number | null; frequency: number; resolved: boolean; created_at: string }>>([]);
  const reload = () => fetchErrorEvents(onlyUnresolved).then((r) => setItems(r.items)).catch(() => {});
  useEffect(() => { reload(); }, [onlyUnresolved]);
  return (
    <div className="space-y-3">
      <label className="flex items-center gap-2 text-xs text-gray-300"><input type="checkbox" checked={onlyUnresolved} onChange={(e) => setOnlyUnresolved(e.target.checked)} />Faqat hal qilinmagan</label>
      {items.map((row) => (
        <div key={row.id} className="rounded-2xl border border-white/10 bg-card p-4">
          <div className="flex items-start justify-between gap-3"><div><p className="font-semibold">{row.service}: {row.error_type}</p><p className="mt-1 break-all text-xs text-red-300">{row.message}</p></div><span className="text-xs text-gray-400">×{row.frequency}</span></div>
          <p className="mt-2 text-[11px] text-gray-500">{row.request_id ? `Request ${row.request_id}` : "Request ID yo'q"} · HTTP {row.http_status ?? "—"}</p>
          {!row.resolved && <button onClick={() => resolveErrorEvent(row.id).then(reload)} className="mt-3 rounded-lg border border-emerald-500/30 px-3 py-1.5 text-xs text-emerald-300">Hal qilindi</button>}
        </div>
      ))}
      {items.length === 0 && <p className="text-sm text-gray-500">Error eventlar yo'q.</p>}
    </div>
  );
}

function Stat({ label, value }: { label: string; value: string }) {
  return <div className="rounded-2xl border border-white/10 bg-card p-4"><p className="text-xs text-gray-400">{label}</p><p className="mt-1 text-xl font-bold">{value}</p></div>;
}

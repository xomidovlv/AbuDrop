import { useEffect, useState } from "react";
import {
  changeAdminOrderStatus,
  getAdminOrder,
  listAdminOrders,
  listAdminSellers,
  suspendAdminSeller,
  type AdminOrder,
  type AdminSeller,
} from "../../api/admin";
import { ApiError } from "../../api/client";

const STATUS_LABELS: Record<string, string> = {
  pending: "Kutilmoqda",
  paid: "To'langan",
  processing: "Jarayonda",
  completed: "Yakunlangan",
  cancelled: "Bekor qilingan",
  refund_pending: "Qaytarish kutilmoqda",
  refunded: "Qaytarilgan",
  failed: "Xato",
};

export function OrdersSection({ canManage }: { canManage: boolean }) {
  const [q, setQ] = useState("");
  const [status, setStatus] = useState("");
  const [page, setPage] = useState(1);
  const [rows, setRows] = useState<AdminOrder[]>([]);
  const [total, setTotal] = useState(0);
  const [pages, setPages] = useState(1);
  const [selected, setSelected] = useState<AdminOrder | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [nextStatus, setNextStatus] = useState("");
  const [note, setNote] = useState("");
  const [refundReason, setRefundReason] = useState("");
  const [tradeConfirmed, setTradeConfirmed] = useState(false);
  const [busy, setBusy] = useState(false);

  const load = () => {
    setLoading(true); setError(null);
    listAdminOrders(q.trim(), status, page)
      .then((r) => { setRows(r.items); setTotal(r.total); setPages(r.pages); })
      .catch((e) => setError(e instanceof ApiError ? e.message : "Buyurtmalarni yuklab bo'lmadi"))
      .finally(() => setLoading(false));
  };

  useEffect(() => { const timer = setTimeout(load, 250); return () => clearTimeout(timer); }, [q, status, page]);

  const openOrder = (order: AdminOrder) => {
    getAdminOrder(order.id)
      .then((full) => { setSelected(full); setNote(full.admin_note ?? ""); setRefundReason(full.refund_reason ?? ""); setNextStatus(""); setTradeConfirmed(false); })
      .catch((e) => setError(e instanceof ApiError ? e.message : "Buyurtma ma'lumotini yuklab bo'lmadi"));
  };

  const saveStatus = async () => {
    if (!selected || !nextStatus) return;
    setBusy(true); setError(null);
    try {
      await changeAdminOrderStatus(selected.id, {
        status: nextStatus,
        admin_note: note.trim() || null,
        refund_reason: refundReason.trim() || null,
        trade_confirmed: tradeConfirmed,
      });
      setSelected(null); load();
    } catch (e) {
      setError(e instanceof ApiError ? e.message : "Status yangilanmadi");
    } finally {
      setBusy(false);
    }
  };

  return (
    <div className="space-y-4">
      <div className="flex flex-wrap gap-2">
        <input value={q} onChange={(e) => { setQ(e.target.value); setPage(1); }} placeholder="Order ID yoki idempotency key" className="field min-w-52 flex-1" />
        <select value={status} onChange={(e) => { setStatus(e.target.value); setPage(1); }} className="field">
          <option value="">Barcha statuslar</option>
          {Object.entries(STATUS_LABELS).map(([value, label]) => <option key={value} value={value}>{label}</option>)}
        </select>
        <span className="self-center text-xs text-gray-500">Jami: {total}</span>
      </div>
      {error && <p className="text-sm text-red-300">{error}</p>}
      {loading ? <div className="skeleton h-40 rounded-2xl" /> : (
        <div className="overflow-x-auto rounded-2xl border border-white/10 bg-[#171B26]">
          <table className="w-full text-left text-xs">
            <thead className="border-b border-white/10 text-[#92929D]">
              <tr>
                <th className="p-3">Order</th>
                <th className="p-3">Skin</th>
                <th className="p-3">Suma</th>
                <th className="p-3">Status</th>
                <th className="p-3">Sana</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-white/5">
              {rows.map((order) => (
                <tr key={order.id} className="cursor-pointer hover:bg-white/5" onClick={() => openOrder(order)}>
                  <td className="p-3 font-mono text-gray-300">#{order.id}</td>
                  <td className="p-3">{order.skin_name ?? "—"}</td>
                  <td className="p-3">${order.gross_amount}</td>
                  <td className="p-3"><StatusBadge status={order.status} /></td>
                  <td className="p-3 text-gray-400">{new Date(order.created_at).toLocaleString("uz-UZ")}</td>
                </tr>
              ))}
            </tbody>
          </table>
          {rows.length === 0 && <p className="p-6 text-center text-sm text-gray-500">Buyurtmalar topilmadi.</p>}
        </div>
      )}
      {pages > 1 && (
        <div className="flex items-center justify-between text-sm">
          <button disabled={page <= 1} onClick={() => setPage(page - 1)} className="btn-page">← Oldingi</button>
          <span className="text-gray-400">{page} / {pages}</span>
          <button disabled={page >= pages} onClick={() => setPage(page + 1)} className="btn-page">Keyingi →</button>
        </div>
      )}
      {selected && (
        <div className="fixed inset-0 z-40 flex items-end justify-center bg-black/70 p-4 sm:items-center" role="dialog" aria-modal="true">
          <div className="max-h-[90vh] w-full max-w-lg overflow-y-auto rounded-2xl border border-white/10 bg-card p-5">
            <div className="flex items-center justify-between">
              <h3 className="font-bold">Buyurtma #{selected.id}</h3>
              <button onClick={() => setSelected(null)} className="text-gray-400">✕</button>
            </div>
            <dl className="mt-4 grid grid-cols-2 gap-2 text-sm">
              <Info label="Skin" value={selected.skin_name} />
              <Info label="Suma" value={`$${selected.gross_amount}`} />
              <Info label="Buyer" value={selected.buyer_telegram_id ? `TG ${selected.buyer_telegram_id}` : `User ${selected.buyer_user_id}`} />
              <Info label="Seller" value={selected.seller_telegram_id ? `TG ${selected.seller_telegram_id}` : `User ${selected.seller_user_id}`} />
              <Info label="Status" value={STATUS_LABELS[selected.status] ?? selected.status} />
              <Info label="Trade" value={selected.trade_confirmed_at ? new Date(selected.trade_confirmed_at).toLocaleString("uz-UZ") : "Tasdiqlanmagan"} />
            </dl>
            {selected.transactions && selected.transactions.length > 0 && (
              <div className="mt-4 space-y-2">
                <p className="text-xs font-semibold text-gray-300">To‘lov tranzaksiyalari</p>
                {selected.transactions.map((tx) => (
                  <div key={tx.id} className="rounded-xl bg-bg p-3 text-xs">
                    <p>{tx.provider}: {tx.provider_tx_id ?? "Provider ID yo'q"} · {tx.status}</p>
                    <p className="mt-1 text-gray-400">${tx.amount} · {tx.verified_at ? "Tasdiqlangan" : "Tasdiqlanmagan"}</p>
                  </div>
                ))}
              </div>
            )}
            {canManage && (
              <div className="mt-4 space-y-3">
                <select value={nextStatus} onChange={(e) => setNextStatus(e.target.value)} className="field">
                  <option value="">Yangi status tanlang</option>
                  {Object.entries(STATUS_LABELS).map(([value, label]) => <option key={value} value={value}>{label}</option>)}
                </select>
                <textarea value={note} onChange={(e) => setNote(e.target.value)} placeholder="Admin izohi" className="field min-h-20" />
                {nextStatus === "refund_pending" || nextStatus === "refunded" ? (
                  <textarea value={refundReason} onChange={(e) => setRefundReason(e.target.value)} placeholder="Refund sababi" className="field min-h-20" />
                ) : null}
                {nextStatus === "completed" && (
                  <label className="flex items-center gap-2 text-xs text-gray-300">
                    <input type="checkbox" checked={tradeConfirmed} onChange={(e) => setTradeConfirmed(e.target.checked)} />
                    Steam trade tasdiqlangan
                  </label>
                )}
                <button disabled={busy || !nextStatus} onClick={saveStatus} className="btn-primary w-full">
                  {busy ? "Saqlanmoqda..." : "Statusni saqlash"}
                </button>
              </div>
            )}
          </div>
        </div>
      )}
    </div>
  );
}

export function SellersSection({ canSuspend }: { canSuspend: boolean }) {
  const [rows, setRows] = useState<AdminSeller[]>([]);
  const [page, setPage] = useState(1);
  const [pages, setPages] = useState(1);
  const [total, setTotal] = useState(0);
  const [selected, setSelected] = useState<AdminSeller | null>(null);
  const [reason, setReason] = useState("");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const load = () => listAdminSellers(page)
    .then((r) => { setRows(r.items); setPages(r.pages); setTotal(r.total); })
    .catch((e) => setError(e instanceof ApiError ? e.message : "Sotuvchilarni yuklab bo'lmadi"));
  useEffect(() => { load(); }, [page]);

  const suspend = async () => {
    if (!selected) return;
    setBusy(true); setError(null);
    try { await suspendAdminSeller(selected.user_id, reason.trim()); setSelected(null); setReason(""); load(); }
    catch (e) { setError(e instanceof ApiError ? e.message : "Sotuvchini bloklab bo'lmadi"); }
    finally { setBusy(false); }
  };

  return (
    <div className="space-y-4">
      <p className="text-xs text-gray-500">Jami sotuvchi: {total}</p>
      {error && <p className="text-sm text-red-300">{error}</p>}
      <div className="grid gap-3 sm:grid-cols-2">
        {rows.map((seller) => (
          <div key={seller.user_id} className="rounded-2xl border border-white/10 bg-[#171B26] p-4">
            <div className="flex items-start justify-between">
              <div>
                <p className="font-semibold">{seller.first_name ?? "Sotuvchi"}{seller.username ? ` @${seller.username}` : ""}</p>
                <p className="text-xs text-gray-400">Telegram ID: {seller.telegram_id}</p>
              </div>
              <span className={`text-[11px] ${seller.is_blocked ? "text-red-300" : "text-emerald-300"}`}>{seller.is_blocked ? "Bloklangan" : "Faol"}</span>
            </div>
            <div className="mt-3 grid grid-cols-2 gap-2 text-xs">
              <Info label="Listinglar" value={String(seller.listings_count)} />
              <Info label="Yakunlangan" value={String(seller.completed_orders)} />
              <Info label="Bekor" value={String(seller.cancelled_orders)} />
              <Info label="Balance" value={`$${seller.available_amount}`} />
            </div>
            {canSuspend && !seller.is_blocked && (
              <button onClick={() => { setSelected(seller); setReason(""); }} className="mt-3 rounded-lg border border-red-500/30 px-3 py-1.5 text-xs text-red-300">
                Sotuvchini to'xtatish
              </button>
            )}
          </div>
        ))}
      </div>
      {pages > 1 && (
        <div className="flex items-center justify-between text-sm">
          <button disabled={page <= 1} onClick={() => setPage(page - 1)} className="btn-page">← Oldingi</button>
          <span className="text-gray-400">{page} / {pages}</span>
          <button disabled={page >= pages} onClick={() => setPage(page + 1)} className="btn-page">Keyingi →</button>
        </div>
      )}
      {selected && (
        <div className="fixed inset-0 z-40 flex items-end justify-center bg-black/70 p-4 sm:items-center" role="dialog" aria-modal="true">
          <div className="w-full max-w-md rounded-2xl border border-white/10 bg-card p-5">
            <h3 className="font-bold">Sotuvchini to'xtatish</h3>
            <p className="mt-2 text-sm text-gray-300">Sotuvchi bloklanadi, sessiyalari bekor qilinadi va auditga yoziladi.</p>
            <textarea value={reason} onChange={(e) => setReason(e.target.value)} minLength={3} maxLength={300}
                      placeholder="To'xtatish sababi (kamida 3 belgi)" className="field mt-3 min-h-20" />
            <div className="mt-4 flex gap-2">
              <button onClick={() => setSelected(null)} disabled={busy} className="flex-1 rounded-xl border border-white/10 py-2.5 text-sm">Bekor qilish</button>
              <button onClick={suspend} disabled={busy || reason.trim().length < 3} className="flex-1 rounded-xl bg-red-500 py-2.5 text-sm disabled:opacity-40">
                {busy ? "Kuting..." : "Bloklash"}
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

function StatusBadge({ status }: { status: string }) {
  const danger = status === "cancelled" || status === "failed";
  const ok = status === "completed";
  return (
    <span className={`rounded-md px-2 py-0.5 ${danger ? "bg-red-500/15 text-red-300" : ok ? "bg-emerald-500/15 text-emerald-300" : "bg-white/5 text-gray-300"}`}>
      {STATUS_LABELS[status] ?? status}
    </span>
  );
}

function Info({ label, value }: { label: string; value: string | null }) {
  return (
    <div className="rounded-xl bg-bg p-2">
      <dt className="text-[10px] text-gray-400">{label}</dt>
      <dd className="break-all text-xs font-medium">{value ?? "—"}</dd>
    </div>
  );
}

import { useEffect, useState } from "react";
import { addAdmin, listAdmins, patchAdmin, type AdminRow } from "../../api/admin";
import { ApiError } from "../../api/client";
import { ConfirmDialog } from "../../components/ConfirmDialog";
import { Notice } from "./BroadcastSection";

const ROLES = [
  { value: "super_admin", label: "Super Admin" },
  { value: "admin", label: "Admin" },
  { value: "moderator", label: "Moderator" },
  { value: "support", label: "Support" },
  { value: "accountant", label: "Accountant" },
];

export function AdminManagementSection({ isSuper, selfUserId }: { isSuper: boolean; selfUserId: number }) {
  const [rows, setRows] = useState<AdminRow[]>([]);
  const [telegramId, setTelegramId] = useState("");
  const [role, setRole] = useState("admin");
  const [msg, setMsg] = useState<{ ok: boolean; text: string } | null>(null);
  const [pending, setPending] = useState<{ row: AdminRow; patch: { is_active?: boolean } } | null>(null);
  const [busy, setBusy] = useState(false);

  const reload = () => listAdmins().then(setRows).catch((e) => setMsg({ ok: false, text: e instanceof ApiError ? e.message : "Yuklab bo'lmadi" }));
  useEffect(() => { reload(); }, []);

  const run = async (fn: () => Promise<unknown>, ok: string) => {
    setBusy(true); setMsg(null);
    try { await fn(); setMsg({ ok: true, text: ok }); await reload(); }
    catch (e) { setMsg({ ok: false, text: e instanceof ApiError ? e.message : "Xatolik" }); }
    finally { setBusy(false); }
  };

  return (
    <div className="space-y-5">
      {isSuper ? (
        <section className="rounded-2xl bg-card p-5 space-y-3">
          <h2 className="font-semibold">Admin qo'shish</h2>
          <p className="text-xs text-gray-400">Foydalanuvchining Telegram ID raqamini kiriting. U hali kirmagan bo'lsa ham qo'shish mumkin.</p>
          <div className="grid grid-cols-[1fr_auto] gap-2">
            <input inputMode="numeric" value={telegramId} onChange={(e) => setTelegramId(e.target.value.replace(/\D/g, ""))}
                   placeholder="Telegram ID" className="field" />
            <select value={role} onChange={(e) => setRole(e.target.value)} className="field">
              {ROLES.map((r) => <option key={r.value} value={r.value}>{r.label}</option>)}
            </select>
          </div>
          <button disabled={busy || !telegramId} onClick={() => run(async () => { await addAdmin(Number(telegramId), role); setTelegramId(""); }, "Admin qo'shildi.")}
                  className="btn-primary">Qo'shish</button>
        </section>
      ) : (
        <Notice text="Adminlarni boshqarish faqat Super Admin uchun. Ro'yxatni ko'rishingiz mumkin." />
      )}

      {msg && <p className={`text-sm ${msg.ok ? "text-emerald-300" : "text-red-300"}`}>{msg.text}</p>}

      <section className="space-y-2">
        <h2 className="font-semibold">Adminlar ro'yxati</h2>
        {rows.map((r) => {
          const self = r.user_id === selfUserId;
          return (
            <div key={r.id} className="rounded-2xl bg-card p-4">
              <div className="flex items-start justify-between gap-2">
                <div className="min-w-0">
                  <p className="truncate font-medium">{[r.first_name, r.username ? `@${r.username}` : null].filter(Boolean).join(" ") || `ID ${r.telegram_id}`}</p>
                  <p className="text-xs text-gray-400">Telegram ID: {r.telegram_id}{self ? " · siz" : ""}</p>
                </div>
                <span className={`shrink-0 rounded-md px-2 py-0.5 text-[11px] ${r.is_active ? "bg-emerald-500/15 text-emerald-300" : "bg-white/10 text-gray-400"}`}>
                  {r.is_active ? "Faol" : "Nofaol"}
                </span>
              </div>
              {isSuper && !self && (
                <div className="mt-3 flex flex-wrap items-center gap-2">
                  <select value={r.role} disabled={busy}
                          onChange={(e) => run(() => patchAdmin(r.id, { role: e.target.value }), "Rol yangilandi.")}
                          className="field !py-1.5 !text-xs">
                    {ROLES.map((x) => <option key={x.value} value={x.value}>{x.label}</option>)}
                  </select>
                  <button disabled={busy} onClick={() => setPending({ row: r, patch: { is_active: !r.is_active } })}
                          className={`rounded-lg px-3 py-1.5 text-xs ${r.is_active ? "border border-red-500/30 text-red-300" : "border border-emerald-500/30 text-emerald-300"}`}>
                    {r.is_active ? "Nofaollashtirish" : "Faollashtirish"}
                  </button>
                </div>
              )}
              {!isSuper || self ? <p className="mt-2 text-xs text-gray-500">{r.role_label}</p> : <p className="mt-2 text-xs text-gray-500">{r.role_label}</p>}
            </div>
          );
        })}
      </section>

      {pending && (
        <ConfirmDialog danger busy={busy} title="Adminni nofaollashtirasizmi?"
          body={`Telegram ID ${pending.row.telegram_id} admin huquqlaridan mahrum bo'ladi. Oxirgi Super Admin bo'lsa, server buni rad etadi.`}
          confirmLabel="Ha, nofaollashtirish"
          onCancel={() => setPending(null)}
          onConfirm={() => run(() => patchAdmin(pending.row.id, pending.patch), "Admin nofaollashtirildi.").then(() => setPending(null))} />
      )}
    </div>
  );
}

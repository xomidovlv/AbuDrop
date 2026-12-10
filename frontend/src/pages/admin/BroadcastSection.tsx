import { useEffect, useState } from "react";
import { draftBroadcast, listBroadcasts, sendBroadcast, type Broadcast, type BroadcastButton } from "../../api/admin";
import { ApiError } from "../../api/client";
import { ConfirmDialog } from "../../components/ConfirmDialog";

export function BroadcastSection({ can }: { can: boolean }) {
  const [text, setText] = useState("");
  const [image, setImage] = useState("");
  const [buttons, setButtons] = useState<BroadcastButton[]>([]);
  const [draft, setDraft] = useState<Broadcast | null>(null);
  const [history, setHistory] = useState<Broadcast[]>([]);
  const [confirming, setConfirming] = useState(false);
  const [busy, setBusy] = useState(false);
  const [msg, setMsg] = useState<{ ok: boolean; text: string } | null>(null);

  const reload = () => listBroadcasts().then(setHistory).catch(() => {});
  useEffect(() => { reload(); const t = setInterval(reload, 5000); return () => clearInterval(t); }, []);

  const prepare = async () => {
    setBusy(true); setMsg(null);
    try {
      setDraft(await draftBroadcast({ text, image_url: image.trim() || null, buttons }));
    } catch (e) { setMsg({ ok: false, text: e instanceof ApiError ? e.message : "Xatolik" }); }
    finally { setBusy(false); }
  };

  const send = async () => {
    if (!draft) return;
    setBusy(true);
    try {
      await sendBroadcast(draft.id);
      setMsg({ ok: true, text: "Yuborish boshlandi. Natijalar tarixda ko'rinadi." });
      setDraft(null); setText(""); setImage(""); setButtons([]); setConfirming(false);
      reload();
    } catch (e) {
      setMsg({ ok: false, text: e instanceof ApiError ? e.message : "Yuborib bo'lmadi" });
      setConfirming(false);
    } finally { setBusy(false); }
  };

  if (!can) return <Notice text="Xabar yuborish huquqi sizda yo'q." />;

  return (
    <div className="space-y-5">
      <section className="rounded-2xl bg-card p-5 space-y-3">
        <h2 className="font-semibold">Yangi xabar</h2>
        <textarea value={text} onChange={(e) => setText(e.target.value)} rows={5} maxLength={4096}
                  placeholder="Xabar matni" className="field" />
        <input value={image} onChange={(e) => setImage(e.target.value)} placeholder="Rasm havolasi (https://…) — ixtiyoriy" className="field" />
        <div className="space-y-2">
          {buttons.map((b, i) => (
            <div key={i} className="grid grid-cols-[1fr_1.5fr_auto] gap-2">
              <input value={b.text} onChange={(e) => setButtons(buttons.map((x, j) => j === i ? { ...x, text: e.target.value } : x))} placeholder="Tugma matni" className="field" />
              <input value={b.url} onChange={(e) => setButtons(buttons.map((x, j) => j === i ? { ...x, url: e.target.value } : x))} placeholder="https://…" className="field" />
              <button onClick={() => setButtons(buttons.filter((_, j) => j !== i))} className="rounded-xl px-3 text-red-300">✕</button>
            </div>
          ))}
          {buttons.length < 5 && (
            <button onClick={() => setButtons([...buttons, { text: "", url: "https://" }])} className="text-sm text-purple">+ Tugma qo'shish</button>
          )}
        </div>
        <button onClick={prepare} disabled={busy || !text.trim()} className="btn-primary">Oldindan ko'rish va tekshirish</button>
        {msg && <p className={`text-sm ${msg.ok ? "text-emerald-300" : "text-red-300"}`}>{msg.text}</p>}
      </section>

      {draft && (
        <section className="rounded-2xl border border-purple/40 bg-card p-5 space-y-3">
          <h2 className="font-semibold">Tasdiqlash</h2>
          <div className="rounded-xl bg-bg p-4 text-sm whitespace-pre-wrap">{draft.text}</div>
          {draft.buttons.length > 0 && (
            <div className="flex flex-wrap gap-2">{draft.buttons.map((b, i) => <span key={i} className="rounded-lg bg-indigo/20 px-3 py-1 text-xs">{b.text}</span>)}</div>
          )}
          <p className="text-sm text-gray-300">Qabul qiluvchilar soni: <b>{draft.total_recipients}</b></p>
          <p className="text-xs text-gray-500">Xabar partiyalab (25 tadan) yuboriladi. Yuborilgandan keyin bekor qilib bo'lmaydi.</p>
          <div className="flex gap-2">
            <button onClick={() => setDraft(null)} className="flex-1 rounded-xl border border-white/10 py-2.5 text-sm">Tahrirlash</button>
            <button onClick={() => setConfirming(true)} className="flex-1 btn-primary">Yuborish</button>
          </div>
        </section>
      )}

      {confirming && draft && (
        <ConfirmDialog title="Xabarni yuborasizmi?" busy={busy}
          body={`${draft.total_recipients} ta foydalanuvchiga yuboriladi. Bu amalni qaytarib bo'lmaydi.`}
          confirmLabel="Ha, yuborish" onConfirm={send} onCancel={() => setConfirming(false)} />
      )}

      <section className="space-y-2">
        <h2 className="font-semibold">Tarix</h2>
        {history.length === 0 && <p className="text-sm text-gray-500">Hozircha xabarlar yo'q.</p>}
        {history.map((b) => (
          <div key={b.id} className="rounded-2xl bg-card p-4 text-sm">
            <div className="flex items-center justify-between">
              <span className="text-xs text-gray-400">{new Date(b.created_at).toLocaleString("uz-UZ")}</span>
              <StatusBadge status={b.status} />
            </div>
            <p className="mt-2 line-clamp-2">{b.text}</p>
            <div className="mt-2 grid grid-cols-3 gap-2 text-center text-xs">
              <Stat label="Jami" value={b.total_recipients} />
              <Stat label="Yetkazildi" value={b.sent_count} tone="ok" />
              <Stat label="Xato" value={b.failed_count} tone="bad" />
            </div>
          </div>
        ))}
      </section>
    </div>
  );
}

export function Notice({ text }: { text: string }) {
  return <div className="rounded-2xl bg-card p-6 text-center text-sm text-gray-400">{text}</div>;
}

function StatusBadge({ status }: { status: string }) {
  const map: Record<string, [string, string]> = {
    draft: ["Qoralama", "bg-white/10 text-gray-300"],
    sending: ["Yuborilmoqda", "bg-indigo/20 text-indigo-200"],
    completed: ["Yakunlangan", "bg-emerald-500/15 text-emerald-300"],
    failed: ["Muvaffaqiyatsiz", "bg-red-500/15 text-red-300"],
  };
  const [label, cls] = map[status] ?? [status, ""];
  return <span className={`rounded-md px-2 py-0.5 text-[11px] ${cls}`}>{label}</span>;
}

function Stat({ label, value, tone }: { label: string; value: number; tone?: "ok" | "bad" }) {
  const cls = tone === "ok" ? "text-emerald-300" : tone === "bad" ? "text-red-300" : "text-white";
  return <div className="rounded-lg bg-bg py-2"><div className={`text-base font-semibold ${cls}`}>{value}</div><div className="text-[10px] text-gray-500">{label}</div></div>;
}

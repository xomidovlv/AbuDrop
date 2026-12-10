export function ConfirmDialog({ title, body, confirmLabel, danger, onConfirm, onCancel, busy }: {
  title: string; body: string; confirmLabel: string; danger?: boolean;
  onConfirm: () => void; onCancel: () => void; busy?: boolean;
}) {
  return (
    <div className="fixed inset-0 z-40 flex items-end justify-center bg-black/70 p-4 sm:items-center" role="dialog" aria-modal="true">
      <div className="w-full max-w-md rounded-2xl border border-white/10 bg-card p-5">
        <h3 className="font-bold">{title}</h3>
        <p className="mt-2 text-sm text-gray-300">{body}</p>
        <div className="mt-5 flex gap-2">
          <button onClick={onCancel} disabled={busy} className="flex-1 rounded-xl border border-white/10 py-2.5 text-sm">Bekor qilish</button>
          <button onClick={onConfirm} disabled={busy}
                  className={`flex-1 rounded-xl py-2.5 text-sm font-medium disabled:opacity-50 ${danger ? "bg-red-500" : "bg-purple"}`}>
            {busy ? "Kuting…" : confirmLabel}
          </button>
        </div>
      </div>
    </div>
  );
}

import { useEffect, useState } from "react";
import { RiHistoryLine } from "@remixicon/react";
import { listAudit, type AuditRow } from "../../api/admin";

export function AuditLogsSection() {
  const [rows, setRows] = useState<AuditRow[]>([]);
  const [total, setTotal] = useState(0);
  const [actionFilter, setActionFilter] = useState("");
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    listAudit(0)
      .then((r) => { setRows(r.items); setTotal(r.total); })
      .catch(() => {})
      .finally(() => setLoading(false));
  }, []);

  const filtered = actionFilter
    ? rows.filter((r) => r.action.toLowerCase().includes(actionFilter.toLowerCase()))
    : rows;

  return (
    <div className="space-y-4">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <div className="flex items-center gap-2">
          <RiHistoryLine size={18} className="text-purple" />
          <h2 className="text-base font-bold text-[#F8FAFC]">Audit jurnali ({total})</h2>
        </div>
        <input
          value={actionFilter}
          onChange={(e) => setActionFilter(e.target.value)}
          placeholder="Amal bo'yicha filtr (masalan: block)..."
          className="field w-full sm:w-64"
        />
      </div>

      {loading ? (
        <div className="skeleton h-40 rounded-2xl" />
      ) : filtered.length === 0 ? (
        <div className="rounded-2xl border border-white/10 bg-[#171B26] p-6 text-center text-sm text-[#92929D]">
          Audit yozuvlari topilmadi.
        </div>
      ) : (
        <div className="space-y-2">
          {filtered.map((r) => (
            <div key={r.id} className="rounded-2xl border border-white/10 bg-[#171B26] p-3.5 text-xs">
              <div className="flex items-center justify-between gap-2">
                <span className="rounded-md bg-purple/15 px-2 py-0.5 font-mono text-[11px] text-purple">{r.action}</span>
                <span className="text-[#92929D]">{new Date(r.created_at).toLocaleString("uz-UZ")}</span>
              </div>
              <p className="mt-1.5 text-gray-300">
                Admin ID: {r.actor_user_id ?? "—"} · Maqsad ID: {r.target_user_id ?? "—"}
              </p>
              {r.reason && <p className="mt-1 text-[#92929D]">Sabab: {r.reason}</p>}
            </div>
          ))}
        </div>
      )}
    </div>
  );
}

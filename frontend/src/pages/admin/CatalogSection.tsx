import { useEffect, useState } from "react";
import { RiSearchLine, RiStore2Line } from "@remixicon/react";
import { fetchCategories } from "../../api/client";
import { listAdminCatalog, patchAdminCatalogSkin, type AdminCatalogPage } from "../../api/admin";
import type { Categories } from "../../api/types";

export function CatalogSection({ mode = "skins" }: { mode?: "skins" | "categories" }) {
  const [q, setQ] = useState("");
  const [page, setPage] = useState(1);
  const [data, setData] = useState<AdminCatalogPage | null>(null);
  const [cats, setCats] = useState<Categories | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchCategories().then(setCats).catch(() => {});
  }, []);

  useEffect(() => {
    if (mode !== "skins") { setLoading(false); return; }
    setLoading(true);
    listAdminCatalog(q.trim(), page)
      .then(setData)
      .catch(() => {})
      .finally(() => setLoading(false));
  }, [q, page, mode]);

  if (mode === "categories") {
    return (
      <div className="space-y-4">
        <h2 className="text-base font-bold text-[#F8FAFC]">Kategoriyalar</h2>
        {!cats ? (
          <div className="skeleton h-32 rounded-2xl" />
        ) : (
          <div className="grid grid-cols-2 gap-3 sm:grid-cols-3">
            {cats.categories.map((c) => (
              <div key={c.value} className="rounded-2xl border border-white/10 bg-[#171B26] p-4">
                <p className="font-semibold text-[#F8FAFC]">{c.value}</p>
                <p className="mt-1 text-xs text-[#92929D]">{c.count.toLocaleString("uz-UZ")} ta skin</p>
              </div>
            ))}
          </div>
        )}
      </div>
    );
  }

  return (
    <div className="space-y-4">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div className="flex items-center gap-2">
          <RiStore2Line size={18} className="text-purple" />
          <h2 className="text-base font-bold text-[#F8FAFC]">Skinlar katalogi</h2>
        </div>
      </div>

      <div className="relative">
        <RiSearchLine size={16} className="absolute left-3 top-3 text-[#92929D]" />
        <input
          value={q}
          onChange={(e) => { setQ(e.target.value); setPage(1); }}
          placeholder="Skin yoki qurol nomi..."
          className="field pl-9"
        />
      </div>

      {loading ? (
        <div className="skeleton h-48 rounded-2xl" />
      ) : data ? (
        <>
          <div className="overflow-x-auto rounded-2xl border border-white/10 bg-[#171B26]">
            <table className="w-full text-left text-xs">
              <thead className="border-b border-white/10 text-[#92929D]">
                <tr>
                  <th className="p-3">Skin</th>
                  <th className="p-3">Qurol</th>
                  <th className="p-3">Holat</th>
                  <th className="p-3">Noyoblik</th>
                  <th className="p-3">Narx</th>
                  <th className="p-3">Holat</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-white/5">
                {data.items.map((s) => (
                  <tr key={s.id} className="hover:bg-white/5">
                    <td className="p-3 font-medium text-[#F8FAFC]">{s.name}</td>
                    <td className="p-3 text-[#92929D]">{s.weapon ?? "—"}</td>
                    <td className="p-3 text-[#92929D]">{s.wear ?? "—"}</td>
                    <td className="p-3 text-[#92929D]">{s.rarity ?? "—"}</td>
                    <td className="p-3 font-semibold text-emerald-400">
                      {s.price_usd != null ? `$${s.price_usd.toFixed(2)}` : "—"}
                    </td>
                    <td className="p-3">
                      <div className="flex min-w-40 flex-wrap gap-1">
                        <button
                          onClick={() => patchAdminCatalogSkin(s.id, { is_visible: !s.is_visible }).then((next) =>
                            setData((cur) => cur ? { ...cur, items: cur.items.map((x) => x.id === s.id ? next : x) } : cur)
                          )}
                          className={`rounded-md px-2 py-1 ${s.is_visible ? "bg-emerald-500/15 text-emerald-300" : "bg-red-500/15 text-red-300"}`}
                        >
                          {s.is_visible ? "Faol" : "Arxiv"}
                        </button>
                        <button
                          onClick={() => patchAdminCatalogSkin(s.id, { is_featured: !s.is_featured }).then((next) =>
                            setData((cur) => cur ? { ...cur, items: cur.items.map((x) => x.id === s.id ? next : x) } : cur)
                          )}
                          className={`rounded-md px-2 py-1 ${s.is_featured ? "bg-purple/20 text-purple" : "bg-white/5 text-gray-400"}`}
                        >
                          Featured
                        </button>
                        <button
                          onClick={() => patchAdminCatalogSkin(s.id, { is_new: !s.is_new }).then((next) =>
                            setData((cur) => cur ? { ...cur, items: cur.items.map((x) => x.id === s.id ? next : x) } : cur)
                          )}
                          className={`rounded-md px-2 py-1 ${s.is_new ? "bg-sky-500/15 text-sky-300" : "bg-white/5 text-gray-400"}`}
                        >
                          New
                        </button>
                      </div>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          <div className="flex items-center justify-between text-xs text-[#92929D]">
            <button disabled={page <= 1} onClick={() => setPage((p) => p - 1)} className="btn-page">Oldingi</button>
            <span>{page} / {data.pages} ({data.total.toLocaleString("uz-UZ")} ta)</span>
            <button disabled={page >= data.pages} onClick={() => setPage((p) => p + 1)} className="btn-page">Keyingi</button>
          </div>
        </>
      ) : null}
    </div>
  );
}

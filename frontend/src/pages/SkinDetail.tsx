import { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";
import { fetchSkin } from "../api/client";
import type { Skin } from "../api/types";
import { EmptyBox, ErrorBox } from "../components/States";
import { SkinDetailSkeleton } from "../components/Skeletons";
import { FavoriteButton } from "../components/FavoriteButton";

export default function SkinDetail() {
  const { id } = useParams();
  const [skin, setSkin] = useState<Skin | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const num = Number(id);
    if (!Number.isInteger(num)) { setError("Noto'g'ri ID"); setLoading(false); return; }
    setLoading(true);
    setError(null);
    fetchSkin(num)
      .then(setSkin)
      .catch((e: Error) => setError(e.message))
      .finally(() => setLoading(false));
  }, [id]);

  return (
    <div className="mx-auto max-w-xl px-4 pb-28 pt-5">
      <Link to="/market" className="text-sm text-purple">← Marketga qaytish</Link>
      {loading && <SkinDetailSkeleton />}
      {error && <div className="mt-4"><ErrorBox message={error} /></div>}
      {!loading && !error && !skin && <div className="mt-4"><EmptyBox title="Skin topilmadi" /></div>}
      {skin && (
        <div className="mt-4 space-y-4">
          {skin.is_demo && (
            <div className="rounded-xl border border-amber-500/30 bg-amber-500/10 px-3 py-2 text-xs text-amber-200">
              DEMO ma'lumot. Bu haqiqiy skin emas.
            </div>
          )}
          <div className="flex h-64 items-center justify-center rounded-2xl bg-card">
            {skin.image ? (
              <img src={skin.image} alt={skin.name} className="max-h-full max-w-full object-contain" />
            ) : (
              <span className="text-sm text-gray-500">Rasm mavjud emas</span>
            )}
          </div>
          <div>
            <p className="text-xs uppercase tracking-wide text-gray-400">{skin.weapon ?? "Noma'lum qurol"}</p>
            <h1 className="text-xl font-bold">{skin.name}</h1>
          </div>
          <dl className="grid grid-cols-2 gap-2 text-sm">
            <Row label="Kategoriya" value={skin.category} />
            <Row label="Holat" value={skin.wear} />
            <Row label="Noyoblik" value={skin.rarity} />
            <Row label="Pattern" value={skin.pattern} />
            <Row label="Float oralig'i" value={skin.min_float != null && skin.max_float != null ? `${skin.min_float} – ${skin.max_float}` : null} />
            <Row label="Paint index" value={skin.paint_index} />
            <Row label="StatTrak™" value={skin.stattrak ? "Ha" : "Yo'q"} />
            <Row
              label="Narx"
              value={
                skin.price_usd != null
                  ? `$${skin.price_usd.toFixed(2)}${skin.price_uzs != null ? ` / ${skin.price_uzs.toLocaleString("uz-UZ", { maximumFractionDigits: 0 })} UZS` : ""}`
                  : "Ma'lumot yo'q"
              }
            />
          </dl>
          {skin.price_usd == null && (
            <p className="text-xs text-gray-500">
              Ushbu skin uchun hozircha Skinport narxi topilmadi.
            </p>
          )}
          <div className="grid grid-cols-2 gap-2">
            <FavoriteButton skinId={skin.id} initial={false} />
            <button className="rounded-xl bg-gradient-to-r from-purple to-indigo py-3 text-sm opacity-50" disabled>
              Tez orada
            </button>
          </div>
        </div>
      )}
    </div>
  );
}

function Row({ label, value }: { label: string; value: string | null }) {
  return (
    <div className="rounded-xl bg-card p-3">
      <dt className="text-[11px] text-gray-400">{label}</dt>
      <dd className="mt-0.5 font-medium">{value ?? "—"}</dd>
    </div>
  );
}

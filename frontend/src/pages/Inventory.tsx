import { useEffect, useMemo, useState } from "react";
import { Link } from "react-router-dom";
import { fetchInventory, refreshInventory, type InventoryItem, type InventoryOut } from "../api/account";
import { ApiError } from "../api/client";
import { useAuth } from "../context/AuthContext";
import { RequireAuth } from "../components/RequireAuth";
import { EmptyBox, ErrorBox, LoadingGrid } from "../components/States";

export default function Inventory() {
  return <RequireAuth><InventoryInner /></RequireAuth>;
}

function InventoryInner() {
  const { me } = useAuth();
  const [data, setData] = useState<InventoryOut | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [q, setQ] = useState("");
  const [weapon, setWeapon] = useState("");
  const [exterior, setExterior] = useState("");
  const [open, setOpen] = useState<InventoryItem | null>(null);
  const [cooldownMsg, setCooldownMsg] = useState<string | null>(null);

  const load = (refresh: boolean) => {
    setLoading(true); setError(null); setCooldownMsg(null);
    (refresh ? refreshInventory() : fetchInventory())
      .then(setData)
      .catch((e) => {
        if (e instanceof ApiError && e.status === 429) setCooldownMsg(e.message);
        else setError(e instanceof ApiError ? e.message : "Inventarni yuklab bo'lmadi");
      })
      .finally(() => setLoading(false));
  };

  useEffect(() => { if (me?.steam.linked) load(false); else setLoading(false); }, [me?.steam.linked]);

  const weapons = useMemo(() => uniq(data?.items.map((i) => i.weapon)), [data]);
  const exteriors = useMemo(() => uniq(data?.items.map((i) => i.exterior)), [data]);
  const items = useMemo(() => (data?.items ?? []).filter((i) => {
    const hay = `${i.name ?? ""} ${i.market_hash_name ?? ""} ${i.weapon ?? ""}`.toLowerCase();
    return (!q || hay.includes(q.toLowerCase())) && (!weapon || i.weapon === weapon) && (!exterior || i.exterior === exterior);
  }), [data, q, weapon, exterior]);

  if (!me?.steam.linked) {
    return (
      <div className="mx-auto max-w-xl space-y-4 px-4 pb-28 pt-5">
        <h1 className="text-xl font-bold">Mening inventarim</h1>
        <EmptyBox title="Steam ulanmagan" hint="Inventarni ko'rish uchun avval Steam hisobingizni ulang." />
        <Link to="/profile" className="block rounded-xl bg-purple py-3 text-center text-sm">Profilga o'tish</Link>
      </div>
    );
  }

  const isPrivate = data?.status === "private";

  return (
    <div className="mx-auto max-w-xl space-y-4 px-4 pb-28 pt-5">
      <header className="flex items-center justify-between">
        <h1 className="text-xl font-bold">Mening inventarim</h1>
        <span className="text-xs text-gray-400">
          {data && data.status === "ok"
            ? `${(data.total_inventory_count ?? data.item_count).toLocaleString("uz-UZ")} ta`
            : ""}
        </span>
      </header>

      {data?.cached && <div className="rounded-xl bg-indigo/10 px-3 py-2 text-xs text-indigo-200">Keshdagi ma'lumot. Yangilash uchun tugmani bosing.</div>}

      <div className="flex items-center gap-2">
        <button onClick={() => load(true)} disabled={loading} className="rounded-xl bg-purple px-4 py-2 text-sm disabled:opacity-40">
          Yangilash
        </button>
        {cooldownMsg && <span className="text-xs text-amber-300">{cooldownMsg}</span>}
      </div>

      {loading && <LoadingGrid />}
      {error && <ErrorBox message={error} onRetry={() => load(false)} />}

      {!loading && data && data.status !== "ok" && (
        <div className={`rounded-2xl border p-5 text-sm ${isPrivate ? "border-amber-500/30 bg-amber-500/10 text-amber-100" : "border-white/10 bg-card text-gray-300"}`}>
          {data.message}
        </div>
      )}

      {!loading && data?.status === "ok" && (
        <>
          <input type="search" value={q} onChange={(e) => setQ(e.target.value)} placeholder="Qidirish"
                 className="w-full rounded-xl border border-white/10 bg-card px-4 py-3 text-sm outline-none focus:border-purple" />
          <div className="grid grid-cols-2 gap-2">
            <select value={weapon} onChange={(e) => setWeapon(e.target.value)} className="select">
              <option value="">Barcha qurollar</option>
              {weapons.map((w) => <option key={w} value={w}>{w}</option>)}
            </select>
            <select value={exterior} onChange={(e) => setExterior(e.target.value)} className="select">
              <option value="">Barcha holatlar</option>
              {exteriors.map((x) => <option key={x} value={x}>{x}</option>)}
            </select>
          </div>
          {items.length === 0 ? (
            <EmptyBox title="Filtr bo'yicha hech narsa topilmadi" />
          ) : (
            <div className="grid grid-cols-2 gap-3 sm:grid-cols-3">
              {items.map((i) => (
                <button key={i.asset_id} onClick={() => setOpen(i)} className="flex flex-col rounded-2xl border border-white/5 bg-card p-3 text-left">
                  <div className="flex h-24 items-center justify-center">
                    {i.icon_url ? <img src={`https://community.akamai.steamstatic.com/economy/image/${i.icon_url}/160fx`} alt={i.name ?? ""} loading="lazy" className="max-h-full object-contain" /> : <span className="text-xs text-gray-500">Rasm yo'q</span>}
                  </div>
                  <p className="mt-2 text-[11px] uppercase text-gray-400">{i.weapon ?? "Noma'lum"}</p>
                  <p className="line-clamp-2 text-sm font-semibold">{i.name ?? "Nomsiz item"}</p>
                  {i.exterior && <p className="mt-1 text-[11px] text-gray-400">{i.exterior}</p>}
                  {i.rarity && (
                    <p className="mt-1 text-[11px]" style={{ color: i.rarity_color ? `#${i.rarity_color}` : undefined }}>
                      {i.rarity}
                    </p>
                  )}
                  <p className="mt-1 text-[10px] text-gray-400">
                    {i.tradable ? "Savdo: mumkin" : i.tradable === false ? "Savdo: mumkin emas" : "Savdo: noma'lum"}
                    {" · "}
                    {i.marketable ? "Bozor: mumkin" : i.marketable === false ? "Bozor: mumkin emas" : "Bozor: noma'lum"}
                  </p>
                </button>
              ))}
            </div>
          )}
        </>
      )}

      {open && <ItemModal item={open} onClose={() => setOpen(null)} />}
    </div>
  );
}

function ItemModal({ item, onClose }: { item: InventoryItem; onClose: () => void }) {
  return (
    <div className="fixed inset-0 z-30 flex items-end bg-black/60 sm:items-center" onClick={onClose}>
      <div className="max-h-[85vh] w-full overflow-y-auto rounded-t-2xl bg-card p-5 sm:mx-auto sm:max-w-md sm:rounded-2xl" onClick={(e) => e.stopPropagation()}>
        <div className="flex justify-between">
          <h2 className="font-bold">{item.name ?? "Nomsiz item"}</h2>
          <button onClick={onClose} className="text-gray-400">✕</button>
        </div>
        <dl className="mt-4 grid grid-cols-2 gap-2 text-sm">
          <Field label="Qurol" value={item.weapon} />
          <Field label="Holat" value={item.exterior} />
          <Field label="Rarity" value={item.rarity} />
          <Field label="Soni" value={String(item.amount)} />
          <Field label="Float" value={item.float_value != null ? String(item.float_value) : "Mavjud emas (public endpoint)"} />
          <Field label="Asset ID" value={item.asset_id} />
          <Field label="Class ID" value={item.class_id} />
          <Field label="Instance ID" value={item.instance_id} />
          <Field label="Savdo qilish mumkin" value={item.tradable == null ? null : item.tradable ? "Ha" : "Yo'q"} />
          <Field label="Bozorda sotiladi" value={item.marketable == null ? null : item.marketable ? "Ha" : "Yo'q"} />
          <Field label="Turi" value={item.item_type} />
        </dl>
        {item.inspect_link && (
          <a href={item.inspect_link} className="mt-4 block rounded-xl border border-white/10 py-2 text-center text-sm">Inspect havolasi</a>
        )}
        <p className="mt-3 text-xs text-gray-500">Narx ma'lumoti mavjud emas.</p>
      </div>
    </div>
  );
}

function Field({ label, value }: { label: string; value: string | null }) {
  return (
    <div className="rounded-xl bg-bg p-2">
      <dt className="text-[10px] text-gray-400">{label}</dt>
      <dd className="break-all text-xs font-medium">{value ?? "—"}</dd>
    </div>
  );
}

function uniq(values: (string | null | undefined)[] | undefined): string[] {
  return Array.from(new Set((values ?? []).filter((v): v is string => !!v))).sort();
}

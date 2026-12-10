import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { fetchFavorites, removeFavorite, type FavoriteItem } from "../api/account";
import { ApiError } from "../api/client";
import { RequireAuth } from "../components/RequireAuth";
import { EmptyBox, ErrorBox, LoadingGrid } from "../components/States";

export default function Favorites() {
  return <RequireAuth><FavoritesInner /></RequireAuth>;
}

function FavoritesInner() {
  const [items, setItems] = useState<FavoriteItem[] | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState<number | null>(null);

  const load = () => {
    setError(null);
    fetchFavorites().then((r) => setItems(r.items)).catch((e) => setError(e instanceof ApiError ? e.message : "Yuklab bo'lmadi"));
  };
  useEffect(load, []);

  const remove = async (id: number) => {
    setBusy(id);
    try {
      await removeFavorite(id);
      setItems((prev) => (prev ?? []).filter((f) => f.skin_id !== id));
    } catch (e) { setError(e instanceof ApiError ? e.message : "O'chirib bo'lmadi"); }
    finally { setBusy(null); }
  };

  return (
    <div className="mx-auto max-w-xl space-y-4 px-4 pb-28 pt-5">
      <h1 className="text-xl font-bold">Sevimlilar</h1>
      {!items && !error && <LoadingGrid />}
      {error && <ErrorBox message={error} onRetry={load} />}
      {items && items.length === 0 && <EmptyBox title="Sevimlilar ro'yxati bo'sh" hint="Market yoki skin sahifasidan qo'shing." />}
      {items && items.length > 0 && (
        <ul className="space-y-2">
          {items.map((f) => (
            <li key={f.skin_id} className="flex items-center gap-3 rounded-2xl bg-card p-3">
              <Link to={`/skin/${f.skin_id}`} className="flex min-w-0 flex-1 items-center gap-3">
                {f.image ? <img src={f.image} alt="" className="h-12 w-16 object-contain" /> : <div className="h-12 w-16 rounded-lg bg-white/5" />}
                <div className="min-w-0">
                  <p className="text-[11px] text-gray-400">{f.weapon ?? ""}</p>
                  <p className="truncate text-sm font-semibold">{f.name}</p>
                  {f.is_demo && <span className="text-[10px] text-amber-300">DEMO</span>}
                </div>
              </Link>
              <button onClick={() => remove(f.skin_id)} disabled={busy === f.skin_id} className="text-xs text-red-300 disabled:opacity-40">O'chirish</button>
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}

import { useEffect, useMemo, useState } from "react";
import { fetchCategories, fetchSkins } from "../api/client";
import type { Categories, Skin, SkinPage } from "../api/types";
import { Filters, EMPTY_FILTERS, type FilterState } from "../components/Filters";
import { SkinCard } from "../components/SkinCard";
import { EmptyBox, ErrorBox, LoadingGrid, OfflineBanner } from "../components/States";
import { loadCache, saveCache } from "../lib/cache";
import { useDebounced } from "../lib/useDebounced";

const PAGE_SIZE = 24;

export default function Market() {
  const [filters, setFilters] = useState<FilterState>(EMPTY_FILTERS);
  const [page, setPage] = useState(1);
  const [facets, setFacets] = useState<Categories | null>(null);
  const [data, setData] = useState<SkinPage | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [offlineSavedAt, setOfflineSavedAt] = useState<number | null>(null);
  const [reloadTick, setReloadTick] = useState(0);

  const debouncedQ = useDebounced(filters.q, 300);
  const query = useMemo(
    () => ({
      q: debouncedQ,
      category: filters.category || undefined,
      wear: filters.wear || undefined,
      rarity: filters.rarity || undefined,
      stattrak: filters.stattrak || undefined,
      sort: filters.sort,
      page,
      page_size: PAGE_SIZE,
    }),
    [debouncedQ, filters, page]
  );
  const cacheKey = JSON.stringify(query);

  // Reset to page 1 whenever a filter (not the page) changes.
  useEffect(() => {
    setPage(1);
  }, [debouncedQ, filters.category, filters.wear, filters.rarity, filters.stattrak, filters.sort]);

  useEffect(() => {
    fetchCategories()
      .then((c) => { setFacets(c); saveCache("categories", c); })
      .catch(() => setFacets(loadCache<Categories>("categories")?.data ?? null));
  }, []);

  useEffect(() => {
    let cancelled = false;
    setLoading(true);
    setError(null);
    fetchSkins(query)
      .then((res) => {
        if (cancelled) return;
        setData(res);
        setOfflineSavedAt(null);
        saveCache(`skins:${cacheKey}`, res);
      })
      .catch((e: Error) => {
        if (cancelled) return;
        const cached = loadCache<SkinPage>(`skins:${cacheKey}`);
        if (cached) {
          setData(cached.data);
          setOfflineSavedAt(cached.savedAt);
        } else {
          setData(null);
          setError(e.message);
        }
      })
      .finally(() => { if (!cancelled) setLoading(false); });
    return () => { cancelled = true; };
  }, [cacheKey, reloadTick]);

  const items: Skin[] = data?.items ?? [];
  const isDemo = data?.source.mode === "demo";

  return (
    <div className="mx-auto max-w-xl px-4 pb-28 pt-5">
      <header className="mb-4 flex items-center justify-between">
        <h1 className="text-xl font-bold">Market</h1>
        <span className="text-xs text-gray-400">{data ? `${data.total} ta skin` : ""}</span>
      </header>

      {isDemo && (
        <div className="mb-3 rounded-xl border border-amber-500/30 bg-amber-500/10 px-3 py-2 text-xs text-amber-200">
          Bu DEMO ma'lumot. Haqiqiy katalog hali yuklanmagan.
        </div>
      )}
      {offlineSavedAt && <OfflineBanner savedAt={offlineSavedAt} />}

      <Filters value={filters} onChange={setFilters} facets={facets} />

      <div className="mt-4">
        {loading && !data && <LoadingGrid />}
        {error && !data && <ErrorBox message={error} onRetry={() => setReloadTick((t) => t + 1)} />}
        {!error && data && items.length === 0 && (
          <EmptyBox title="Hech narsa topilmadi" hint="Filtrlarni o'zgartirib ko'ring." />
        )}
        {data && items.length > 0 && (
          <>
            <div className={`grid grid-cols-2 gap-3 sm:grid-cols-3 ${loading ? "opacity-60" : ""}`}>
              {items.map((s) => <SkinCard key={s.id} skin={s} />)}
            </div>
            <div className="mt-5 flex items-center justify-between text-sm">
              <button disabled={page <= 1} onClick={() => setPage((p) => p - 1)} className="btn-page">← Oldingi</button>
              <span className="text-gray-400">{page} / {data.pages}</span>
              <button disabled={page >= data.pages} onClick={() => setPage((p) => p + 1)} className="btn-page">Keyingi →</button>
            </div>
          </>
        )}
      </div>
    </div>
  );
}

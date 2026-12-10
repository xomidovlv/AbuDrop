import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { fetchCategories, fetchSkins } from "../api/client";
import type { Categories, Skin } from "../api/types";
import { SkinCard } from "../components/SkinCard";
import { HomeSkeleton } from "../components/Skeletons";

const QUICK_LINKS = [
  { to: "/market", label: "Market", icon: "🎮" },
  { to: "/favorites", label: "Sevimlilar", icon: "⭐" },
  { to: "/inventory", label: "Inventar", icon: "🎒" },
  { to: "/profile", label: "Steam Profil", icon: "👤" },
];

export default function Home() {
  const [featured, setFeatured] = useState<Skin[]>([]);
  const [recent, setRecent] = useState<Skin[]>([]);
  const [categories, setCategories] = useState<Categories | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    let active = true;
    Promise.all([
      fetchSkins({ page: 1, page_size: 10, sort: "rarity_asc" }),
      fetchSkins({ page: 2, page_size: 8, sort: "name_asc" }),
      fetchCategories(),
    ])
      .then(([featPage, recPage, cats]) => {
        if (!active) return;
        setFeatured(featPage.items);
        setRecent(recPage.items);
        setCategories(cats);
      })
      .catch(() => {})
      .finally(() => { if (active) setLoading(false); });
    return () => { active = false; };
  }, []);

  if (loading) return <HomeSkeleton />;

  return (
    <div className="mx-auto max-w-2xl space-y-7 px-4 pb-28 pt-5">
      {/* Hero Section */}
      <section className="relative overflow-hidden rounded-3xl border border-purple/30 bg-gradient-to-br from-surface via-card to-purple/20 p-6 shadow-glow">
        <div className="pointer-events-none absolute -right-10 -top-10 h-40 w-40 rounded-full bg-purple/25 blur-3xl" />
        <div className="relative z-10">
          <div className="inline-flex items-center gap-1.5 rounded-full border border-white/15 bg-white/5 px-2.5 py-1 text-[10px] font-semibold uppercase tracking-[0.2em] text-chrome">
            <span>✦</span> ABUDROP CS2 MARKETPLACE
          </div>
          <h1 className="mt-3 chrome-text text-3xl font-black tracking-tight sm:text-4xl">
            CS2 Skinlar Olami
          </h1>
          <p className="mt-2 max-w-md text-sm text-gray-300">
            Minglab CS2 skinlari, jonli bozor narxlari va Steam inventaringiz bitta qulay Mini App’da.
          </p>
          <div className="mt-5 flex flex-wrap gap-3">
            <Link
              to="/market"
              className="inline-flex items-center gap-2 rounded-xl bg-gradient-to-r from-purple to-indigo px-5 py-2.5 text-sm font-semibold shadow-glow-sm transition hover:opacity-95 active:scale-[0.98]"
            >
              Marketni ko'rish →
            </Link>
            <Link
              to="/profile"
              className="inline-flex items-center gap-2 rounded-xl border border-white/15 bg-white/5 px-4 py-2.5 text-sm font-medium text-gray-200 transition hover:border-purple/40"
            >
              Steam ulash
            </Link>
          </div>
        </div>
      </section>

      {/* Quick Access */}
      <section className="grid grid-cols-4 gap-2">
        {QUICK_LINKS.map((item) => (
          <Link
            key={item.to}
            to={item.to}
            className="flex flex-col items-center justify-center gap-1.5 rounded-2xl border border-white/10 bg-card/80 py-3 text-center transition hover:border-purple/40 active:scale-95"
          >
            <span className="text-lg">{item.icon}</span>
            <span className="text-[11px] font-medium text-gray-200">{item.label}</span>
          </Link>
        ))}
      </section>

      {/* Featured Skins */}
      {featured.length > 0 && (
        <section className="space-y-3">
          <div className="flex items-center justify-between">
            <h2 className="text-base font-bold tracking-tight">Tanlangan skinlar</h2>
            <Link to="/market" className="text-xs font-medium text-purple hover:underline">
              Barchasi →
            </Link>
          </div>
          <div className="flex snap-x snap-mandatory gap-3 overflow-x-auto pb-2">
            {featured.map((skin) => (
              <div key={skin.id} className="w-44 shrink-0 snap-start">
                <SkinCard skin={skin} />
              </div>
            ))}
          </div>
        </section>
      )}

      {/* Popular Categories / Collections */}
      {categories && categories.categories.length > 0 && (
        <section className="space-y-3">
          <h2 className="text-base font-bold tracking-tight">Kategoriyalar</h2>
          <div className="flex gap-2.5 overflow-x-auto pb-2">
            {categories.categories.map((cat) => (
              <Link
                key={cat.value}
                to={`/market?category=${encodeURIComponent(cat.value)}`}
                className="shrink-0 rounded-2xl border border-white/10 bg-card px-4 py-3 transition hover:border-purple/50"
              >
                <p className="text-sm font-semibold text-white">{cat.value}</p>
                <p className="mt-0.5 text-[11px] text-gray-400">{cat.count} ta skin</p>
              </Link>
            ))}
          </div>
        </section>
      )}

      {/* Recently Added */}
      {recent.length > 0 && (
        <section className="space-y-3">
          <div className="flex items-center justify-between">
            <h2 className="text-base font-bold tracking-tight">So'nggi qo'shilganlar</h2>
            <Link to="/market" className="text-xs font-medium text-purple hover:underline">
              Barchasini ko'rish →
            </Link>
          </div>
          <div className="grid grid-cols-2 gap-3 sm:grid-cols-3">
            {recent.slice(0, 6).map((skin) => (
              <SkinCard key={skin.id} skin={skin} />
            ))}
          </div>
        </section>
      )}
    </div>
  );
}

import { AnimatePresence, motion } from "framer-motion";
import { useCategoryFilter, filterOptions } from "../hooks/useCategoryFilter";
import { useFavorites } from "../hooks/useFavorites";
import SkinCard from "./SkinCard";
import type { Skin } from "../types";
import SectionHeading from "./SectionHeading";

export default function MarketPreview() {
  const { active, setActive, items } = useCategoryFilter();
  const { toggle, has } = useFavorites();

  return (
    <section id="market" aria-labelledby="market-title" className="relative py-24 md:py-28">
      <div className="mx-auto max-w-7xl px-5 lg:px-8">
        <SectionHeading
          id="market-title"
          eyebrow="Market"
          title="Eng mashhur skinlar"
          description="CS2 olamidagi mashhur skinlarni bir joyda kashf eting."
        />

        <div role="group" aria-label="Kategoriya filtri" className="mt-10 flex gap-2 overflow-x-auto pb-2 [scrollbar-width:none]">
          {filterOptions.map((f) => {
            const on = active === f.value;
            return (
              <button
                key={f.value}
                type="button"
                aria-pressed={on}
                onClick={() => setActive(f.value)}
                className={`focus-ring min-h-11 shrink-0 rounded-full border px-5 text-sm font-medium transition ${
                  on
                    ? "border-accent/60 bg-accent/15 text-white shadow-[0_0_20px_-6px_rgba(139,92,246,0.7)]"
                    : "border-white/10 text-muted hover:border-white/20 hover:text-white"
                }`}
              >
                {f.label}
              </button>
            );
          })}
        </div>

        <motion.ul layout className="mt-8 grid grid-cols-1 gap-5 sm:grid-cols-2 lg:grid-cols-4">
          <AnimatePresence mode="popLayout">
            {items.map((skin: Skin) => (
              <li key={skin.id} className="contents">
                <SkinCard skin={skin} favorite={has(skin.id)} onToggleFavorite={toggle} />
              </li>
            ))}
          </AnimatePresence>
        </motion.ul>

        <p className="mt-6 text-center text-xs text-muted">Narxlar namunaviy ma'lumot bo'lib, haqiqiy bozor narxlari emas.</p>

        <div className="mt-10 flex justify-center">
          <button
            type="button"
            disabled
            aria-disabled="true"
            className="focus-ring min-h-12 cursor-not-allowed rounded-xl border border-white/10 bg-card px-7 font-medium text-muted"
          >
            Barcha skinlarni ko'rish — tez orada
          </button>
        </div>
      </div>
    </section>
  );
}

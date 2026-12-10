import { motion } from "framer-motion";
import { knives } from "../data/skins";
import ProductVisual from "./ProductVisual";
import SectionHeading from "./SectionHeading";

export default function FeaturedKnives() {
  return (
    <section aria-labelledby="knives-title" className="relative py-24 md:py-28">
      <div className="pointer-events-none absolute left-1/2 top-1/2 h-[400px] w-[700px] -translate-x-1/2 -translate-y-1/2 rounded-full bg-accent2/10 blur-[120px]" aria-hidden="true" />
      <div className="relative mx-auto max-w-7xl px-5 lg:px-8">
        <SectionHeading id="knives-title" eyebrow="Pichoqlar" title="Noyob pichoqlar. O'ziga xos uslub." />

        <ul className="mt-14 grid gap-6 md:grid-cols-3">
          {knives.map((k, i) => (
            <motion.li
              key={k.id}
              initial={{ opacity: 0, y: 30 }}
              whileInView={{ opacity: 1, y: 0 }}
              viewport={{ once: true, margin: "-60px" }}
              transition={{ duration: 0.6, delay: i * 0.1 }}
              className="group relative overflow-hidden rounded-3xl border border-white/[0.08] bg-gradient-to-b from-card to-bg2 transition duration-500 hover:-translate-y-1 hover:border-accent/40 hover:shadow-[0_30px_60px_-25px_rgba(139,92,246,0.55)]"
            >
              <div className="absolute inset-x-0 top-0 h-px bg-gradient-to-r from-transparent via-accent/70 to-transparent" aria-hidden="true" />
              <div className="relative aspect-[5/4] p-8">
                <ProductVisual
                  src={k.image || undefined}
                  alt={`${k.weapon} | ${k.skinName}`}
                  label={k.weapon}
                  className="transition-transform duration-700 group-hover:scale-110"
                />
              </div>
              <div className="flex items-end justify-between gap-4 border-t border-white/[0.06] p-6">
                <div>
                  <p className="text-xs uppercase tracking-wider text-muted">{k.weapon}</p>
                  <h3 className="font-display text-xl font-semibold">{k.skinName}</h3>
                </div>
                <p className="text-right text-sm text-muted">
                  <span className="block font-medium text-white">{k.condition}</span>
                  Namunaviy
                </p>
              </div>
            </motion.li>
          ))}
        </ul>
      </div>
    </section>
  );
}

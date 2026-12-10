import { motion } from "framer-motion";
import { ArrowUpRight } from "lucide-react";
import { categories } from "../data/categories";
import SectionHeading from "./SectionHeading";

export default function Categories() {
  return (
    <section id="kategoriyalar" aria-labelledby="categories-title" className="relative py-24 md:py-28">
      <div className="mx-auto max-w-7xl px-5 lg:px-8">
        <SectionHeading id="categories-title" eyebrow="Kategoriyalar" title="Sevimli kategoriyangizni tanlang" />

        <ul className="mt-14 grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-5">
          {categories.map((c, i) => (
            <motion.li
              key={c.id}
              initial={{ opacity: 0, y: 24 }}
              whileInView={{ opacity: 1, y: 0 }}
              viewport={{ once: true }}
              transition={{ duration: 0.5, delay: i * 0.07 }}
            >
              <a
                href="#market"
                className="focus-ring group flex h-full flex-col rounded-2xl border border-white/[0.08] bg-card p-6 transition duration-300 hover:-translate-y-1 hover:border-accent/50 hover:bg-gradient-to-b hover:from-accent/10 hover:to-card"
              >
                <div className="mb-8 grid h-14 w-14 place-items-center rounded-xl bg-accent/10 font-display text-lg font-bold text-accent transition group-hover:bg-accent group-hover:text-white">
                  {String(i + 1).padStart(2, "0")}
                </div>
                <h3 className="font-display text-lg font-semibold">{c.name}</h3>
                <p className="mt-2 flex-1 text-sm leading-relaxed text-muted">{c.description}</p>
                <span className="mt-6 inline-flex items-center gap-1 text-sm font-medium text-accent">
                  Ko'rish
                  <ArrowUpRight size={16} className="transition group-hover:translate-x-0.5 group-hover:-translate-y-0.5" />
                </span>
              </a>
            </motion.li>
          ))}
        </ul>
      </div>
    </section>
  );
}

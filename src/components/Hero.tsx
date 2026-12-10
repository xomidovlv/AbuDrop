import { motion, useReducedMotion } from "framer-motion";
import { ArrowRight, ShieldCheck } from "lucide-react";
import ProductVisual from "./ProductVisual";

const floaters = [
  { title: "AWP | Asiimov", label: "AWP", className: "left-0 top-6 w-40 md:w-48", delay: 0.2 },
  { title: "AK-47 | Redline", label: "AK-47", className: "right-0 bottom-4 w-44 md:w-52", delay: 0.4 },
];

export default function Hero() {
  const reduce = useReducedMotion();

  return (
    <section id="bosh" aria-labelledby="hero-title" className="relative overflow-hidden pt-32 pb-20 md:pt-40 md:pb-28">
      <div className="pointer-events-none absolute inset-0 grid-bg" aria-hidden="true" />
      <div className="pointer-events-none absolute left-1/2 top-0 h-[520px] w-[820px] -translate-x-1/2 rounded-full bg-accent/20 blur-[120px]" aria-hidden="true" />

      <div className="relative mx-auto grid max-w-7xl items-center gap-12 px-5 lg:grid-cols-2 lg:gap-8 lg:px-8">
        <motion.div initial={{ opacity: 0, y: 24 }} animate={{ opacity: 1, y: 0 }} transition={{ duration: 0.7, ease: "easeOut" }}>
          <span className="inline-flex items-center gap-2 rounded-full border border-accent/30 bg-accent/10 px-3.5 py-1.5 text-xs font-semibold tracking-wider text-accent">
            <span className="h-1.5 w-1.5 rounded-full bg-accent shadow-[0_0_8px_#8B5CF6]" />
            YANGI AVLOD CS2 MARKETPLACE
          </span>

          <h1 id="hero-title" className="mt-6 font-display text-4xl font-bold leading-[1.08] tracking-tight sm:text-5xl lg:text-6xl">
            CS2 skinlar olamiga <span className="text-gradient">yangi daraja.</span>
          </h1>

          <p className="mt-6 max-w-xl text-base leading-relaxed text-muted md:text-lg">
            Sevimli CS2 skinlaringizni kashf eting. Noyob pichoqlar, mashhur qurollar va ko'plab imkoniyatlar — barchasi bitta platformada.
          </p>

          <div className="mt-9 flex flex-col gap-3 sm:flex-row">
            <a
              href="#market"
              className="focus-ring group inline-flex min-h-12 items-center justify-center gap-2 rounded-xl bg-gradient-to-r from-accent to-accent2 px-6 font-medium shadow-[0_0_32px_-6px_rgba(139,92,246,0.8)] transition hover:-translate-y-0.5 hover:brightness-110"
            >
              Marketni ko'rish
              <ArrowRight size={18} className="transition group-hover:translate-x-1" />
            </a>
            <a
              href="#afzalliklar"
              className="focus-ring inline-flex min-h-12 items-center justify-center rounded-xl border border-white/10 bg-white/[0.02] px-6 font-medium transition hover:-translate-y-0.5 hover:border-accent/40 hover:bg-white/[0.05]"
            >
              Batafsil ma'lumot
            </a>
          </div>

          <p className="mt-8 flex items-center gap-2 text-sm text-muted">
            <ShieldCheck size={16} className="text-accent" aria-hidden="true" />
            CS2 ishqibozlari uchun yaratilgan platforma.
          </p>
        </motion.div>

        <div className="relative mx-auto aspect-square w-full max-w-[540px]">
          <div className="absolute inset-[12%] rounded-full bg-accent/25 blur-[90px]" aria-hidden="true" />
          <motion.div
            className="absolute inset-x-[12%] top-[8%] bottom-[18%] glass rounded-[2rem] glow"
            initial={{ opacity: 0, scale: 0.94 }}
            animate={{ opacity: 1, scale: 1 }}
            transition={{ duration: 0.9, delay: 0.1 }}
          >
            <motion.div
              className="h-full w-full p-6"
              animate={reduce ? undefined : { y: [0, -12, 0] }}
              transition={{ duration: 6, repeat: Infinity, ease: "easeInOut" }}
            >
              <ProductVisual alt="Butterfly Knife | Fade" label="Butterfly Knife | Fade" loading="eager" />
            </motion.div>
          </motion.div>

          {floaters.map((f) => (
            <motion.div
              key={f.title}
              className={`absolute glass aspect-[4/3] rounded-2xl p-3 ${f.className}`}
              initial={{ opacity: 0, y: 30 }}
              animate={reduce ? { opacity: 1 } : { opacity: 1, y: [0, -10, 0] }}
              transition={
                reduce
                  ? { duration: 0.5 }
                  : { opacity: { duration: 0.6, delay: f.delay }, y: { duration: 5, repeat: Infinity, ease: "easeInOut", delay: f.delay } }
              }
            >
              <ProductVisual alt={f.title} label={f.label} />
            </motion.div>
          ))}
        </div>
      </div>
    </section>
  );
}

import { motion } from "framer-motion";

export default function CTA() {
  return (
    <section aria-labelledby="cta-title" className="relative px-5 py-24 lg:px-8">
      <div className="relative mx-auto max-w-6xl overflow-hidden rounded-[2rem] border border-white/[0.08] bg-gradient-to-br from-accent2/25 via-bg2 to-accent/20 px-6 py-20 text-center md:px-16">
        <div className="pointer-events-none absolute inset-0 grid-bg opacity-60" aria-hidden="true" />
        <div className="pointer-events-none absolute -left-24 top-1/2 h-72 w-72 -translate-y-1/2 rounded-full bg-accent/30 blur-[100px]" aria-hidden="true" />
        <div className="pointer-events-none absolute -right-24 top-1/2 h-72 w-72 -translate-y-1/2 rounded-full bg-accent2/30 blur-[100px]" aria-hidden="true" />

        <motion.div initial={{ opacity: 0, y: 24 }} whileInView={{ opacity: 1, y: 0 }} viewport={{ once: true }} transition={{ duration: 0.6 }} className="relative">
          <h2 id="cta-title" className="mx-auto max-w-2xl font-display text-3xl font-bold tracking-tight md:text-5xl">
            CS2 skinlar olamiga qo'shilishga tayyormisiz?
          </h2>
          <p className="mx-auto mt-5 max-w-xl text-muted md:text-lg">ABUDROP bilan yangi imkoniyatlarni kashf eting.</p>
          <button
            type="button"
            disabled
            aria-disabled="true"
            className="focus-ring mt-10 min-h-12 cursor-not-allowed rounded-xl bg-white px-10 py-3.5 font-semibold text-bg opacity-90"
          >
            Tez orada
          </button>
        </motion.div>
      </div>
    </section>
  );
}

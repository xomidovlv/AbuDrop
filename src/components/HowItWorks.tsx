import { motion } from "framer-motion";
import SectionHeading from "./SectionHeading";

const steps = [
  { n: "01", title: "Skinlarni kashf eting", text: "O'zingiz yoqtirgan CS2 skinlarini toping." },
  { n: "02", title: "Tanlovingizni amalga oshiring", text: "Skinlar bilan tanishing va o'zingizga mosini tanlang." },
  { n: "03", title: "Yangi imkoniyatlardan foydalaning", text: "Marketplace imkoniyatlaridan foydalanishga tayyor bo'ling." },
];

export default function HowItWorks() {
  return (
    <section aria-labelledby="how-title" className="relative py-24 md:py-28">
      <div className="mx-auto max-w-7xl px-5 lg:px-8">
        <SectionHeading id="how-title" eyebrow="Jarayon" title="ABUDROP qanday ishlaydi?" />

        <ol className="relative mt-16 grid gap-10 md:grid-cols-3 md:gap-6">
          <div className="absolute left-[16.66%] right-[16.66%] top-7 hidden h-px bg-gradient-to-r from-accent/0 via-accent/60 to-accent/0 md:block" aria-hidden="true" />
          {steps.map((s, i) => (
            <motion.li
              key={s.n}
              initial={{ opacity: 0, y: 24 }}
              whileInView={{ opacity: 1, y: 0 }}
              viewport={{ once: true }}
              transition={{ duration: 0.5, delay: i * 0.12 }}
              className="relative flex flex-col items-start text-left md:items-center md:text-center"
            >
              <div className="relative z-10 grid h-14 w-14 place-items-center rounded-2xl border border-accent/40 bg-bg font-display text-lg font-bold text-accent shadow-[0_0_24px_-6px_rgba(139,92,246,0.7)]">
                {s.n}
              </div>
              <h3 className="mt-6 font-display text-xl font-semibold">{s.title}</h3>
              <p className="mt-2 max-w-xs text-sm leading-relaxed text-muted">{s.text}</p>
            </motion.li>
          ))}
        </ol>
      </div>
    </section>
  );
}

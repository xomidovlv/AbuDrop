import { motion } from "framer-motion";
import { Database, Plug, Zap } from "lucide-react";
import SectionHeading from "./SectionHeading";

const points = [
  { icon: Database, title: "Ma'lumotlar qatlami", text: "Bozor ma'lumotlari uchun alohida, almashtiriladigan qatlam." },
  { icon: Plug, title: "Rejalashtirilgan integratsiya", text: "Lis-Skins ma'lumot hamkori sifatida rejalashtirilgan." },
  { icon: Zap, title: "Tez interfeys", text: "Yengil va tezkor zamonaviy frontend tajribasi." },
];

export default function Technology() {
  return (
    <section aria-labelledby="tech-title" className="relative py-24 md:py-28">
      <div className="mx-auto grid max-w-7xl gap-12 px-5 lg:grid-cols-2 lg:items-center lg:px-8">
        <SectionHeading
          id="tech-title"
          eyebrow="Texnologiya"
          align="left"
          title="Zamonaviy texnologiyalar. Yangi imkoniyatlar."
          description="ABUDROP CS2 skinlar bozori bilan bog'liq ma'lumotlarni qulay va zamonaviy interfeysda taqdim etish uchun yaratilmoqda."
        />
        <ul className="grid gap-4">
          {points.map(({ icon: Icon, title, text }, i) => (
            <motion.li
              key={title}
              initial={{ opacity: 0, x: 24 }}
              whileInView={{ opacity: 1, x: 0 }}
              viewport={{ once: true }}
              transition={{ duration: 0.5, delay: i * 0.1 }}
              className="flex items-start gap-4 rounded-2xl border border-white/[0.08] bg-card p-5"
            >
              <div className="grid h-11 w-11 shrink-0 place-items-center rounded-xl bg-accent/10 text-accent">
                <Icon size={20} aria-hidden="true" />
              </div>
              <div>
                <h3 className="font-display font-semibold">{title}</h3>
                <p className="mt-1 text-sm leading-relaxed text-muted">{text}</p>
              </div>
            </motion.li>
          ))}
        </ul>
      </div>
    </section>
  );
}

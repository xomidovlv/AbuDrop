import { motion } from "framer-motion";
import { LayoutGrid, Layers, LineChart, Languages, type LucideIcon } from "lucide-react";
import SectionHeading from "./SectionHeading";

const features: { icon: LucideIcon; title: string; text: string }[] = [
  { icon: LayoutGrid, title: "Qulay interfeys", text: "Kerakli skinlarni tez va oson toping." },
  { icon: Layers, title: "Keng tanlov", text: "Turli xil CS2 skinlari bilan tanishing." },
  { icon: LineChart, title: "Narxlar haqida ma'lumot", text: "Skin qiymatlarini kuzatish imkoniyatlari." },
  { icon: Languages, title: "O'zbek tilida", text: "O'zbek foydalanuvchilari uchun qulay platforma." },
];

export default function Features() {
  return (
    <section id="afzalliklar" aria-labelledby="features-title" className="relative py-24 md:py-28">
      <div className="mx-auto max-w-7xl px-5 lg:px-8">
        <SectionHeading id="features-title" eyebrow="Afzalliklar" title="Nima uchun ABUDROP?" description="Skinlar olamida qulaylik va zamonaviy tajriba." />

        <ul className="mt-14 grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
          {features.map(({ icon: Icon, title, text }, i) => (
            <motion.li
              key={title}
              initial={{ opacity: 0, y: 24 }}
              whileInView={{ opacity: 1, y: 0 }}
              viewport={{ once: true }}
              transition={{ duration: 0.5, delay: i * 0.08 }}
              className="group rounded-2xl border border-white/[0.08] bg-card p-7 transition duration-300 hover:border-accent/40 hover:bg-bg2"
            >
              <div className="mb-6 grid h-12 w-12 place-items-center rounded-xl bg-gradient-to-br from-accent/25 to-accent2/10 text-accent transition group-hover:scale-105">
                <Icon size={22} aria-hidden="true" />
              </div>
              <h3 className="font-display text-lg font-semibold">{title}</h3>
              <p className="mt-2 text-sm leading-relaxed text-muted">{text}</p>
            </motion.li>
          ))}
        </ul>
      </div>
    </section>
  );
}

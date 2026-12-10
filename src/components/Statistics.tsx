import { motion } from "framer-motion";
import { useCountUp } from "../hooks/useCountUp";

const stats = [
  { value: 10000, suffix: "+", label: "Skinlar" },
  { value: 5000, suffix: "+", label: "Foydalanuvchilar" },
  { value: 100, suffix: "+", label: "Skin kategoriyalari" },
  { value: 24, suffix: "/7", label: "Platforma" },
];

interface StatProps {
  value: number;
  suffix: string;
  label: string;
}

function Stat({ value, suffix, label }: StatProps) {
  const { ref, value: n } = useCountUp<HTMLDivElement>(value);
  return (
    <div ref={ref} className="text-center">
      <p className="font-display text-4xl font-bold tabular-nums md:text-5xl">
        <span className="text-gradient">{n.toLocaleString("en-US")}</span>
        <span className="text-accent">{suffix}</span>
      </p>
      <p className="mt-2 text-sm text-muted">{label}</p>
    </div>
  );
}

export default function Statistics() {
  return (
    <section aria-labelledby="stats-title" className="relative py-20">
      <h2 id="stats-title" className="sr-only">Statistika</h2>
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        whileInView={{ opacity: 1, y: 0 }}
        viewport={{ once: true }}
        transition={{ duration: 0.6 }}
        className="glass mx-auto max-w-6xl rounded-3xl px-6 py-12 md:px-12"
      >
        <div className="grid grid-cols-2 gap-10 lg:grid-cols-4">
          {stats.map((s) => (
            <Stat key={s.label} value={s.value} suffix={s.suffix} label={s.label} />
          ))}
        </div>
        <p className="mt-10 text-center text-xs text-muted">Ko'rsatilgan raqamlar namunaviy (illyustrativ) ko'rsatkichlar bo'lib, tasdiqlangan biznes ma'lumotlari emas.</p>
      </motion.div>
    </section>
  );
}

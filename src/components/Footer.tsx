import Logo from "./Logo";

/** Replace these with real URLs once the channels exist. */
const SOCIAL_PLACEHOLDER = "#";

const nav = [
  { href: "#bosh", label: "Bosh sahifa" },
  { href: "#market", label: "Market" },
  { href: "#kategoriyalar", label: "Kategoriyalar" },
  { href: "#biz-haqimizda", label: "Biz haqimizda" },
  { href: "#faq", label: "FAQ" },
];

const social = ["Telegram", "Instagram", "Discord"];
const legal = ["Maxfiylik siyosati", "Foydalanish shartlari"];

export default function Footer() {
  return (
    <footer id="biz-haqimizda" className="relative border-t border-white/[0.08] bg-bg2/50">
      <div className="mx-auto grid max-w-7xl gap-12 px-5 py-16 md:grid-cols-2 lg:grid-cols-4 lg:px-8">
        <div className="lg:col-span-1">
          <Logo />
          <p className="mt-4 max-w-xs text-sm leading-relaxed text-muted">CS2 skinlar ishqibozlari uchun yaratilgan zamonaviy marketplace.</p>
        </div>

        <nav aria-label="Footer navigatsiyasi">
          <h2 className="text-sm font-semibold">Navigatsiya</h2>
          <ul className="mt-4 space-y-2.5 text-sm text-muted">
            {nav.map((l) => (
              <li key={l.href}>
                <a href={l.href} className="focus-ring rounded hover:text-white">{l.label}</a>
              </li>
            ))}
          </ul>
        </nav>

        <div>
          <h2 className="text-sm font-semibold">Ijtimoiy tarmoqlar</h2>
          <ul className="mt-4 space-y-2.5 text-sm text-muted">
            {social.map((s) => (
              <li key={s}>
                <a href={SOCIAL_PLACEHOLDER} aria-label={`${s} (tez orada)`} className="focus-ring rounded hover:text-white">{s}</a>
              </li>
            ))}
          </ul>
        </div>

        <div>
          <h2 className="text-sm font-semibold">Huquqiy</h2>
          <ul className="mt-4 space-y-2.5 text-sm text-muted">
            {legal.map((s) => (
              <li key={s}>
                <a href={SOCIAL_PLACEHOLDER} className="focus-ring rounded hover:text-white">{s}</a>
              </li>
            ))}
          </ul>
        </div>
      </div>
      <div className="border-t border-white/[0.06]">
        <p className="mx-auto max-w-7xl px-5 py-6 text-center text-xs text-muted lg:px-8">© 2026 ABUDROP. Barcha huquqlar himoyalangan.</p>
      </div>
    </footer>
  );
}

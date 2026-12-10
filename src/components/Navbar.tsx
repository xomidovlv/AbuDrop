import { useEffect, useState } from "react";
import { AnimatePresence, motion } from "framer-motion";
import { Menu, X } from "lucide-react";
import Logo from "./Logo";

const links = [
  { href: "#bosh", label: "Bosh sahifa" },
  { href: "#market", label: "Market" },
  { href: "#kategoriyalar", label: "Kategoriyalar" },
  { href: "#afzalliklar", label: "Afzalliklar" },
  { href: "#faq", label: "FAQ" },
];

export default function Navbar() {
  const [scrolled, setScrolled] = useState(false);
  const [open, setOpen] = useState(false);
  const [active, setActive] = useState("#bosh");
  const [soon, setSoon] = useState<string | null>(null);

  useEffect(() => {
    const onScroll = () => setScrolled(window.scrollY > 16);
    onScroll();
    window.addEventListener("scroll", onScroll, { passive: true });
    return () => window.removeEventListener("scroll", onScroll);
  }, []);

  // Active section tracking
  useEffect(() => {
    const observer = new IntersectionObserver(
      (entries) => {
        entries.forEach((e) => {
          if (e.isIntersecting) setActive(`#${e.target.id}`);
        });
      },
      { rootMargin: "-45% 0px -50% 0px" },
    );
    links.forEach((l) => {
      const el = document.querySelector(l.href);
      if (el) observer.observe(el);
    });
    return () => observer.disconnect();
  }, []);

  useEffect(() => {
    if (!soon) return;
    const t = setTimeout(() => setSoon(null), 2200);
    return () => clearTimeout(t);
  }, [soon]);

  const close = () => setOpen(false);

  return (
    <header
      className={`fixed inset-x-0 top-0 z-50 transition-all duration-300 ${
        scrolled ? "bg-bg/70 backdrop-blur-xl border-b border-white/[0.08]" : "bg-transparent border-b border-transparent"
      }`}
    >
      <nav aria-label="Asosiy navigatsiya" className="mx-auto flex max-w-7xl items-center justify-between px-5 py-4 lg:px-8">
        <a href="#bosh" aria-label="ABUDROP bosh sahifa" className="focus-ring">
          <Logo />
        </a>

        <ul className="hidden items-center gap-1 lg:flex">
          {links.map((l) => {
            const isActive = active === l.href;
            return (
              <li key={l.href}>
                <a
                  href={l.href}
                  aria-current={isActive ? "location" : undefined}
                  className={`focus-ring relative block rounded-lg px-4 py-2 text-sm transition-colors ${
                    isActive ? "text-white" : "text-muted hover:text-white"
                  }`}
                >
                  {l.label}
                  {isActive && (
                    <motion.span
                      layoutId="nav-active"
                      className="absolute inset-x-3 -bottom-0.5 h-px bg-gradient-to-r from-accent to-accent2"
                    />
                  )}
                </a>
              </li>
            );
          })}
        </ul>

        <div className="hidden items-center gap-3 lg:flex">
          <button
            type="button"
            onClick={() => setSoon("Kirish tez orada")}
            className="focus-ring rounded-lg px-4 py-2 text-sm text-muted transition hover:text-white"
          >
            Kirish
          </button>
          <button
            type="button"
            onClick={() => setSoon("Ro'yxatdan o'tish tez orada")}
            className="focus-ring rounded-lg bg-gradient-to-r from-accent to-accent2 px-4 py-2 text-sm font-medium shadow-[0_0_24px_-6px_rgba(139,92,246,0.8)] transition hover:brightness-110"
          >
            Ro'yxatdan o'tish
          </button>
        </div>

        <button
          type="button"
          onClick={() => setOpen((v: boolean) => !v)}
          aria-expanded={open}
          aria-controls="mobile-menu"
          aria-label={open ? "Menyuni yopish" : "Menyuni ochish"}
          className="focus-ring grid h-11 w-11 place-items-center rounded-lg border border-white/[0.08] bg-card/60 lg:hidden"
        >
          {open ? <X size={20} /> : <Menu size={20} />}
        </button>
      </nav>

      <AnimatePresence>
        {open && (
          <motion.div
            id="mobile-menu"
            initial={{ opacity: 0, y: -8 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: -8 }}
            transition={{ duration: 0.2 }}
            className="glass mx-4 mb-4 rounded-2xl p-3 lg:hidden"
          >
            <ul className="flex flex-col">
              {links.map((l) => (
                <li key={l.href}>
                  <a
                    href={l.href}
                    onClick={close}
                    className="focus-ring block rounded-xl px-4 py-3 text-base text-muted hover:bg-white/5 hover:text-white"
                  >
                    {l.label}
                  </a>
                </li>
              ))}
            </ul>
            <div className="mt-3 grid grid-cols-2 gap-2 border-t border-white/[0.08] pt-3">
              <button type="button" onClick={() => setSoon("Kirish tez orada")} className="focus-ring min-h-11 rounded-xl border border-white/10 text-sm">
                Kirish
              </button>
              <button type="button" onClick={() => setSoon("Ro'yxatdan o'tish tez orada")} className="focus-ring min-h-11 rounded-xl bg-gradient-to-r from-accent to-accent2 text-sm font-medium">
                Ro'yxatdan o'tish
              </button>
            </div>
          </motion.div>
        )}
      </AnimatePresence>

      <AnimatePresence>
        {soon && (
          <motion.div
            role="status"
            initial={{ opacity: 0, y: 12 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: 12 }}
            className="glass fixed bottom-6 left-1/2 z-[60] -translate-x-1/2 rounded-xl px-5 py-3 text-sm"
          >
            {soon}
          </motion.div>
        )}
      </AnimatePresence>
    </header>
  );
}

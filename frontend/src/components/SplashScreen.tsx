import { useEffect, useState } from "react";

const SPLASH_KEY = "abudrop_splash_shown";

export function SplashScreen() {
  const [visible, setVisible] = useState(() => !sessionStorage.getItem(SPLASH_KEY));
  const [fading, setFading] = useState(false);

  useEffect(() => {
    if (!visible) return;
    sessionStorage.setItem(SPLASH_KEY, "1");
    const t1 = setTimeout(() => setFading(true), 900);
    const t2 = setTimeout(() => setVisible(false), 1250);
    return () => {
      clearTimeout(t1);
      clearTimeout(t2);
    };
  }, [visible]);

  if (!visible) return null;

  return (
    <div
      className={`fixed inset-0 z-50 flex flex-col items-center justify-center bg-bg transition-opacity duration-300 ${
        fading ? "opacity-0 pointer-events-none" : "opacity-100"
      }`}
    >
      <div className="relative flex items-center justify-center">
        <div className="absolute h-36 w-36 rounded-full border border-purple/30 animate-spin-slow" />
        <div className="absolute h-28 w-28 rounded-full border border-white/10" />
        <div className="flex h-20 w-20 items-center justify-center rounded-2xl border border-purple/40 bg-gradient-to-br from-purple/25 to-indigo/20 shadow-glow">
          <span className="chrome-text text-2xl font-black tracking-tighter">AD</span>
        </div>
      </div>
      <h1 className="mt-6 chrome-text text-2xl font-black tracking-[0.25em]">ABUDROP</h1>
      <p className="mt-1 text-[11px] uppercase tracking-[0.2em] text-purple/80">CS2 Skin Marketplace</p>
      <div className="mt-6 h-1 w-28 overflow-hidden rounded-full bg-white/10">
        <div className="skeleton h-full w-full rounded-full" />
      </div>
    </div>
  );
}

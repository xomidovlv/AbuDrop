import { Link } from "react-router-dom";
import type { Skin } from "../api/types";
import { getRarityColor } from "../lib/rarity";

export function SkinCard({ skin }: { skin: Skin }) {
  const rarityColor = getRarityColor(skin.rarity, skin.rarity_color);

  return (
    <Link
      to={`/skin/${skin.id}`}
      className="group flex h-full flex-col overflow-hidden rounded-2xl border border-white/10 bg-card/90 transition duration-200 hover:-translate-y-0.5 hover:border-purple/50 hover:shadow-glow-sm active:scale-[0.98]"
    >
      <div
        className="relative flex h-40 items-center justify-center overflow-hidden bg-gradient-to-b from-black/40 to-surface/80 p-3"
        style={{ borderBottom: `2px solid ${rarityColor}` }}
      >
        <div
          className="pointer-events-none absolute inset-0 opacity-20 transition-opacity group-hover:opacity-35"
          style={{ background: `radial-gradient(circle at 50% 60%, ${rarityColor}, transparent 70%)` }}
        />
        {skin.image ? (
          <img
            src={skin.image}
            alt={skin.name}
            loading="lazy"
            className="relative z-10 max-h-full max-w-full object-contain transition duration-300 group-hover:scale-105"
          />
        ) : (
          <span className="text-xs text-gray-500">Rasm yo'q</span>
        )}
        {skin.is_demo && (
          <span className="absolute left-2 top-2 z-10 rounded-md bg-amber-500/90 px-1.5 py-0.5 text-[10px] font-bold text-black">
            DEMO
          </span>
        )}
        {skin.stattrak && (
          <span className="absolute right-2 top-2 z-10 rounded-md bg-orange-500/20 border border-orange-500/40 px-1.5 py-0.5 text-[10px] font-semibold text-orange-300">
            ST™
          </span>
        )}
      </div>

      <div className="flex flex-1 flex-col gap-1.5 p-3">
        <div className="flex items-center justify-between gap-1">
          <p className="truncate text-[11px] font-medium uppercase tracking-wider text-gray-400">
            {skin.weapon ?? "Qurol"}
          </p>
          {skin.rarity && (
            <span
              className="h-2 w-2 shrink-0 rounded-full"
              style={{ backgroundColor: rarityColor }}
              title={skin.rarity}
            />
          )}
        </div>

        <p className="line-clamp-2 min-h-[2.5rem] text-sm font-semibold leading-snug text-white">
          {skin.name}
        </p>

        <div className="mt-auto flex flex-wrap items-center gap-1 pt-1">
          {skin.wear && (
            <span className="rounded-md border border-white/10 bg-white/5 px-1.5 py-0.5 text-[10px] text-gray-300">
              {skin.wear}
            </span>
          )}
        </div>

        <div className="pt-1">
          {skin.price_usd != null ? (
            <div>
              <p className="text-sm font-bold text-emerald-400">${skin.price_usd.toFixed(2)}</p>
              {skin.price_uzs != null && (
                <p className="text-xs text-gray-300">{skin.price_uzs.toLocaleString("uz-UZ", { maximumFractionDigits: 0 })} UZS</p>
              )}
            </div>
          ) : (
            <p className="text-[11px] text-gray-500">Narx mavjud emas</p>
          )}
        </div>
      </div>
    </Link>
  );
}

import { memo } from "react";
import { motion } from "framer-motion";
import { Heart, ArrowUpRight } from "lucide-react";
import type { Skin } from "../types";
import ProductVisual from "./ProductVisual";

interface Props {
  skin: Skin;
  favorite: boolean;
  onToggleFavorite: (id: string) => void;
}

const priceFmt = new Intl.NumberFormat("uz-UZ");

function SkinCardBase({ skin, favorite, onToggleFavorite }: Props) {
  const title = `${skin.weapon} | ${skin.skinName}`;
  return (
    <motion.article
      layout
      initial={{ opacity: 0, y: 16 }}
      animate={{ opacity: 1, y: 0 }}
      exit={{ opacity: 0, scale: 0.96 }}
      transition={{ duration: 0.35 }}
      whileHover={{ y: -6 }}
      className="group relative flex flex-col overflow-hidden rounded-2xl border border-white/[0.08] bg-card transition-shadow duration-300 hover:border-accent/40 hover:shadow-[0_20px_50px_-20px_rgba(139,92,246,0.5)]"
    >
      <div className="relative aspect-[4/3] bg-gradient-to-b from-bg2 to-card p-4">
        {skin.badge && (
          <span className="absolute left-3 top-3 z-10 rounded-full bg-accent/15 px-2.5 py-1 text-[11px] font-medium text-accent">
            {skin.badge}
          </span>
        )}
        <button
          type="button"
          onClick={() => onToggleFavorite(skin.id)}
          aria-pressed={favorite}
          aria-label={favorite ? `${title} sevimlilardan olib tashlash` : `${title} sevimlilarga qo'shish`}
          className="focus-ring absolute right-3 top-3 z-10 grid h-9 w-9 place-items-center rounded-full border border-white/10 bg-bg/60 backdrop-blur transition hover:border-accent/50"
        >
          <Heart size={16} className={favorite ? "fill-accent text-accent" : "text-muted"} />
        </button>
        <ProductVisual
          src={skin.image || undefined}
          alt={title}
          label={skin.weapon}
          className="transition-transform duration-500 group-hover:scale-105"
        />
      </div>

      <div className="flex flex-1 flex-col gap-3 p-5">
        <div>
          <p className="text-xs uppercase tracking-wider text-muted">{skin.weapon}</p>
          <h3 className="font-display text-lg font-semibold leading-snug">{skin.skinName}</h3>
        </div>

        <dl className="grid grid-cols-2 gap-2 text-xs">
          <div className="rounded-lg bg-bg2 px-3 py-2">
            <dt className="text-muted">Holat</dt>
            <dd className="mt-0.5 font-medium">{skin.condition}</dd>
          </div>
          <div className="rounded-lg bg-bg2 px-3 py-2">
            <dt className="text-muted">Float</dt>
            <dd className="mt-0.5 font-mono font-medium">{skin.float.toFixed(4)}</dd>
          </div>
        </dl>

        <div className="mt-auto flex items-end justify-between gap-3 pt-2">
          <div>
            <p className="text-[11px] text-muted">Namunaviy narx</p>
            <p className="font-display text-lg font-bold">
              {priceFmt.format(skin.priceUzs)} <span className="text-sm font-medium text-muted">so'm</span>
            </p>
          </div>
        </div>

        <button
          type="button"
          className="focus-ring mt-1 flex min-h-11 items-center justify-center gap-1.5 rounded-xl border border-white/10 text-sm font-medium transition hover:border-accent/50 hover:bg-accent/10"
        >
          Batafsil ko'rish
          <ArrowUpRight size={16} />
        </button>
      </div>
    </motion.article>
  );
}

const SkinCard = memo(SkinCardBase);
export default SkinCard;

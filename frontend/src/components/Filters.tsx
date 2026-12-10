import type { Categories, SortKey } from "../api/types";

export interface FilterState {
  q: string;
  category: string;
  wear: string;
  rarity: string;
  stattrak: boolean;
  sort: SortKey;
}

export const EMPTY_FILTERS: FilterState = {
  q: "", category: "", wear: "", rarity: "", stattrak: false, sort: "name_asc",
};

const SORTS: { value: SortKey; label: string }[] = [
  { value: "name_asc", label: "Nomi: A → Z" },
  { value: "name_desc", label: "Nomi: Z → A" },
  { value: "weapon_asc", label: "Qurol bo'yicha" },
  { value: "wear_asc", label: "Holat bo'yicha" },
  { value: "rarity_asc", label: "Noyoblik bo'yicha" },
];

interface Props {
  value: FilterState;
  onChange: (next: FilterState) => void;
  facets: Categories | null;
}

export function Filters({ value, onChange, facets }: Props) {
  const set = (patch: Partial<FilterState>) => onChange({ ...value, ...patch });
  const active = JSON.stringify(value) !== JSON.stringify(EMPTY_FILTERS);

  return (
    <div className="space-y-3">
      <input
        type="search"
        value={value.q}
        onChange={(e) => set({ q: e.target.value })}
        placeholder="Skin yoki qurol nomi bo'yicha qidirish"
        className="w-full rounded-xl border border-white/10 bg-card px-4 py-3 text-sm outline-none focus:border-purple"
      />
      <div className="grid grid-cols-2 gap-2">
        <select value={value.category} onChange={(e) => set({ category: e.target.value })} className="select">
          <option value="">Barcha kategoriyalar</option>
          {facets?.categories.map((f) => <option key={f.value} value={f.value}>{f.value} ({f.count})</option>)}
        </select>
        <select value={value.wear} onChange={(e) => set({ wear: e.target.value })} className="select">
          <option value="">Barcha holatlar</option>
          {facets?.wears.map((f) => <option key={f.value} value={f.value}>{f.value} ({f.count})</option>)}
        </select>
        <select value={value.rarity} onChange={(e) => set({ rarity: e.target.value })} className="select">
          <option value="">Barcha noyoblik</option>
          {facets?.rarities.map((f) => <option key={f.value} value={f.value}>{f.value} ({f.count})</option>)}
        </select>
        <select value={value.sort} onChange={(e) => set({ sort: e.target.value as SortKey })} className="select">
          {SORTS.map((s) => <option key={s.value} value={s.value}>{s.label}</option>)}
        </select>
      </div>
      <div className="flex items-center justify-between">
        <label className="flex items-center gap-2 text-sm text-gray-300">
          <input type="checkbox" checked={value.stattrak} onChange={(e) => set({ stattrak: e.target.checked })} />
          Faqat StatTrak™
        </label>
        {active && (
          <button onClick={() => onChange(EMPTY_FILTERS)} className="text-sm text-purple">
            Filtrlarni tozalash
          </button>
        )}
      </div>
    </div>
  );
}

import { useMemo, useState } from "react";
import { skins } from "../data/skins";
import type { Skin, SkinCategoryKey } from "../types";

export type FilterValue = "all" | SkinCategoryKey;

export const filterOptions: { value: FilterValue; label: string }[] = [
  { value: "all", label: "Barchasi" },
  { value: "knife", label: "Pichoqlar" },
  { value: "rifle", label: "Miltiqlar" },
  { value: "sniper", label: "Snayperlar" },
  { value: "pistol", label: "Pistoletlar" },
  { value: "gloves", label: "Qo'lqoplar" },
];

/** Frontend-only filtering over local sample data. */
export function useCategoryFilter() {
  const [active, setActive] = useState<FilterValue>("all");
  const items = useMemo<Skin[]>(
    () => (active === "all" ? skins : skins.filter((s) => s.category === active)),
    [active],
  );
  return { active, setActive, items };
}

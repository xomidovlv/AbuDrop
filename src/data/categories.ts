import type { SkinCategory } from "../types";

export const categories: SkinCategory[] = [
  { id: "pichoqlar", name: "Pichoqlar", description: "Noyob va eng qimmat CS2 pichoqlari.", filterKey: "knife" },
  { id: "miltiqlar", name: "Miltiqlar", description: "AK-47, M4 va boshqa mashhur miltiqlar.", filterKey: "rifle" },
  { id: "snayperlar", name: "Snayperlar", description: "AWP va boshqa aniq otish qurollari.", filterKey: "sniper" },
  { id: "pistoletlar", name: "Pistoletlar", description: "Glock, USP-S va boshqa pistoletlar.", filterKey: "pistol" },
  { id: "qolqoplar", name: "Qo'lqoplar", description: "Noyob qo'lqop skinlari.", filterKey: "gloves" },
];

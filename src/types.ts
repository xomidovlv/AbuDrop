export type SkinCategoryKey = "knife" | "rifle" | "sniper" | "pistol" | "gloves";

export interface SkinCategory {
  id: string;
  name: string;
  description: string;
  filterKey: SkinCategoryKey;
}

export interface Skin {
  id: string;
  weapon: string;
  skinName: string;
  category: SkinCategoryKey;
  condition: string;
  float: number;
  priceUzs: number;
  image?: string;
  badge?: string;
}

export interface FaqItem {
  question: string;
  answer: string;
}

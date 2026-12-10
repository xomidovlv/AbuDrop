// Mirrors backend app/schemas.py
export interface SourceInfo {
  provider: string;
  mode: "live" | "demo";
  synced_at: string | null;
  prices_available: boolean;
  pricing_provider: string | null;
  pricing_synced_at: string | null;
  fx_provider: string | null;
  fx_synced_at: string | null;
}

export interface Skin {
  id: number;
  provider: string;
  source_id: string;
  name: string;
  weapon: string | null;
  category: string | null;
  pattern: string | null;
  wear: string | null;
  stattrak: boolean;
  souvenir: boolean;
  rarity: string | null;
  rarity_color: string | null;
  paint_index: string | null;
  min_float: number | null;
  max_float: number | null;
  image: string | null;
  description: string | null;
  is_demo: boolean;
  is_visible: boolean;
  is_featured: boolean;
  is_new: boolean;
  price_usd: number | null;
  price_uzs: number | null;
  market_hash_name: string | null;
  price_provider: string | null;
  price_synced_at: string | null;
}

export interface SkinPage {
  items: Skin[];
  total: number;
  page: number;
  page_size: number;
  pages: number;
  source: SourceInfo;
}

export interface FacetValue {
  value: string;
  count: number;
}

export interface Categories {
  categories: FacetValue[];
  weapons: FacetValue[];
  wears: FacetValue[];
  rarities: FacetValue[];
  source: SourceInfo;
}

export type SortKey = "name_asc" | "name_desc" | "weapon_asc" | "wear_asc" | "rarity_asc";

export interface SkinQuery {
  q?: string;
  category?: string;
  wear?: string;
  rarity?: string;
  stattrak?: boolean;
  sort?: SortKey;
  page?: number;
  page_size?: number;
}

const CS2_RARITY_COLORS: Record<string, string> = {
  "consumer grade": "#B0C3D9",
  "industrial grade": "#5E98D9",
  "mil-spec": "#4B69FF",
  "mil-spec grade": "#4B69FF",
  "restricted": "#8847FF",
  "classified": "#D32CE6",
  "covert": "#EB4B4B",
  "contraband": "#E4AE39",
};

export function getRarityColor(rarity: string | null, fallback?: string | null): string {
  if (rarity) {
    const key = rarity.trim().toLowerCase();
    for (const [k, color] of Object.entries(CS2_RARITY_COLORS)) {
      if (key.includes(k)) return color;
    }
  }
  return fallback || "#8B5CF6";
}

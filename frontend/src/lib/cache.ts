// Last-good-response cache for offline viewing. Stores catalog data only, never user secrets.
const PREFIX = "abudrop.cache.v1:";

export interface Cached<T> {
  data: T;
  savedAt: number;
}

export function saveCache<T>(key: string, data: T): void {
  try {
    const entry: Cached<T> = { data, savedAt: Date.now() };
    localStorage.setItem(PREFIX + key, JSON.stringify(entry));
  } catch {
    // Storage full or disabled: caching is best-effort.
  }
}

export function loadCache<T>(key: string): Cached<T> | null {
  try {
    const raw = localStorage.getItem(PREFIX + key);
    return raw ? (JSON.parse(raw) as Cached<T>) : null;
  } catch {
    return null;
  }
}

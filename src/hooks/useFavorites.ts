import { useCallback, useState } from "react";

/** Local-only favorites (in-memory, no persistence, no backend). */
export function useFavorites() {
  const [ids, setIds] = useState<Set<string>>(new Set());
  const toggle = useCallback((id: string) => {
    setIds((prev: Set<string>) => {
      const next = new Set(prev);
      if (next.has(id)) next.delete(id);
      else next.add(id);
      return next;
    });
  }, []);
  return { toggle, has: (id: string) => ids.has(id) };
}

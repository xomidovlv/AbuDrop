import { useState } from "react";
import { addFavorite, removeFavorite } from "../api/account";
import { ApiError } from "../api/client";
import { useAuth } from "../context/AuthContext";

export function FavoriteButton({ skinId, initial }: { skinId: number; initial: boolean }) {
  const { status } = useAuth();
  const [on, setOn] = useState(initial);
  const [busy, setBusy] = useState(false);
  const [err, setErr] = useState<string | null>(null);

  if (status !== "authed") {
    return <p className="text-xs text-gray-500">Sevimlilarga qo'shish uchun Telegram ichida oching.</p>;
  }

  const toggle = async () => {
    setBusy(true); setErr(null);
    try {
      if (on) await removeFavorite(skinId); else await addFavorite(skinId);
      setOn(!on);
    } catch (e) {
      setErr(e instanceof ApiError ? e.message : "Saqlashda xatolik");
    } finally { setBusy(false); }
  };

  return (
    <div>
      <button onClick={toggle} disabled={busy} className="w-full rounded-xl border border-white/10 bg-card py-3 text-sm disabled:opacity-50">
        {on ? "★ Sevimlilardan olib tashlash" : "☆ Sevimlilarga qo'shish"}
      </button>
      {err && <p className="mt-1 text-xs text-red-300">{err}</p>}
    </div>
  );
}

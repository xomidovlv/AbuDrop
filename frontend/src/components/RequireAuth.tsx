import type { ReactNode } from "react";
import { useAuth } from "../context/AuthContext";
import { ErrorBox } from "./States";

export function RequireAuth({ children }: { children: ReactNode }) {
  const { status, config, error, devLogin, refresh } = useAuth();

  if (status === "loading") {
    return <div className="mx-auto max-w-xl px-4 pt-8"><div className="h-40 animate-pulse rounded-2xl bg-card" /></div>;
  }
  if (status === "authed") return <>{children}</>;

  return (
    <div className="mx-auto max-w-xl space-y-4 px-4 pb-28 pt-8">
      <h1 className="text-xl font-bold">Kirish</h1>
      {status === "error" && error && <ErrorBox message={error} onRetry={refresh} />}
      <div className="rounded-2xl bg-card p-5 text-sm text-gray-300">
        Bu bo'lim uchun ABUDROP'ni Telegram ichida oching. Telegram tashqarisida kirish mumkin emas.
      </div>
      {config?.dev_mock_auth && (
        <div className="rounded-2xl border border-amber-500/30 bg-amber-500/10 p-5">
          <p className="text-xs text-amber-200">
            DEV REJIM: bu Telegram autentifikatsiyasi emas. Faqat mahalliy test uchun.
          </p>
          <button onClick={devLogin} className="mt-3 rounded-xl bg-amber-500 px-4 py-2 text-sm font-medium text-black">
            Dev hisob bilan kirish
          </button>
        </div>
      )}
    </div>
  );
}

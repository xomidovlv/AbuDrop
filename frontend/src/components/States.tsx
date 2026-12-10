export function LoadingGrid() {
  return (
    <div className="grid grid-cols-2 gap-3 sm:grid-cols-3">
      {Array.from({ length: 6 }).map((_, i) => (
        <div key={i} className="h-56 animate-pulse rounded-2xl bg-card" />
      ))}
    </div>
  );
}

export function ErrorBox({ message, onRetry }: { message: string; onRetry?: () => void }) {
  return (
    <div role="alert" className="rounded-2xl border border-red-500/30 bg-card p-5 text-center">
      <p className="text-sm text-red-300">{message}</p>
      {onRetry && (
        <button onClick={onRetry} className="mt-3 rounded-xl bg-purple px-4 py-2 text-sm font-medium">
          Qayta urinish
        </button>
      )}
    </div>
  );
}

export function EmptyBox({ title, hint }: { title: string; hint?: string }) {
  return (
    <div className="rounded-2xl bg-card p-8 text-center">
      <p className="font-medium">{title}</p>
      {hint && <p className="mt-1 text-sm text-gray-400">{hint}</p>}
    </div>
  );
}

export function OfflineBanner({ savedAt }: { savedAt: number }) {
  return (
    <div className="mb-3 rounded-xl border border-indigo/30 bg-indigo/10 px-3 py-2 text-xs text-indigo-200">
      Oflayn rejim: saqlangan ma'lumot ({new Date(savedAt).toLocaleString("uz-UZ")})
    </div>
  );
}

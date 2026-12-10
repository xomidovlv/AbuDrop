export function SkinCardSkeleton() {
  return (
    <div className="flex h-full flex-col overflow-hidden rounded-2xl border border-white/5 bg-card">
      <div className="skeleton h-40 w-full" />
      <div className="flex flex-1 flex-col gap-2 p-3">
        <div className="skeleton h-3 w-16 rounded" />
        <div className="skeleton h-4 w-full rounded" />
        <div className="skeleton h-4 w-2/3 rounded" />
        <div className="mt-auto flex gap-1.5 pt-2">
          <div className="skeleton h-5 w-16 rounded-md" />
          <div className="skeleton h-5 w-12 rounded-md" />
        </div>
      </div>
    </div>
  );
}

export function HomeSkeleton() {
  return (
    <div className="mx-auto max-w-2xl space-y-6 px-4 pb-28 pt-5">
      <div className="skeleton h-44 w-full rounded-3xl" />
      <div className="grid grid-cols-4 gap-2">
        {[0, 1, 2, 3].map((i) => <div key={i} className="skeleton h-16 rounded-2xl" />)}
      </div>
      <div className="flex gap-3 overflow-hidden">
        {[0, 1, 2].map((i) => <div key={i} className="w-44 shrink-0"><SkinCardSkeleton /></div>)}
      </div>
    </div>
  );
}

export function SkinDetailSkeleton() {
  return (
    <div className="mx-auto max-w-xl space-y-4 px-4 pb-28 pt-5">
      <div className="skeleton h-5 w-32 rounded" />
      <div className="skeleton h-64 w-full rounded-2xl" />
      <div className="skeleton h-7 w-3/4 rounded" />
      <div className="grid grid-cols-2 gap-2">
        {[0, 1, 2, 3, 4, 5].map((i) => <div key={i} className="skeleton h-16 rounded-xl" />)}
      </div>
    </div>
  );
}

export function ProfileSkeleton() {
  return (
    <div className="mx-auto max-w-xl space-y-4 px-4 pb-28 pt-5">
      <div className="skeleton h-28 w-full rounded-2xl" />
      <div className="grid grid-cols-3 gap-2">
        {[0, 1, 2].map((i) => <div key={i} className="skeleton h-20 rounded-2xl" />)}
      </div>
      <div className="skeleton h-32 w-full rounded-2xl" />
      <div className="skeleton h-36 w-full rounded-2xl" />
    </div>
  );
}

export function InventorySkeleton() {
  return (
    <div className="grid grid-cols-2 gap-3 sm:grid-cols-3">
      {Array.from({ length: 6 }).map((_, i) => <SkinCardSkeleton key={i} />)}
    </div>
  );
}

export function FavoritesSkeleton() {
  return (
    <div className="grid grid-cols-2 gap-3 sm:grid-cols-3">
      {Array.from({ length: 4 }).map((_, i) => <SkinCardSkeleton key={i} />)}
    </div>
  );
}

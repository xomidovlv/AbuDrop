export default function ComingSoon({ title }: { title: string }) {
  return (
    <div className="mx-auto max-w-xl px-4 pb-28 pt-5">
      <h1 className="text-xl font-bold">{title}</h1>
      <div className="mt-4 rounded-2xl bg-card p-8 text-center text-sm text-gray-400">Tez orada</div>
    </div>
  );
}

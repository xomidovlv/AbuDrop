export default function Logo({ className = "" }: { className?: string }) {
  return (
    <span className={`inline-flex items-center gap-2 font-display text-xl font-bold tracking-tight ${className}`}>
      <span
        aria-hidden="true"
        className="grid h-8 w-8 place-items-center rounded-lg bg-gradient-to-br from-accent to-accent2 shadow-[0_0_20px_-4px_rgba(139,92,246,0.7)]"
      >
        <svg viewBox="0 0 24 24" className="h-4 w-4" fill="none" stroke="white" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round">
          <path d="M5 4h8a5 5 0 0 1 0 10H5z" />
          <path d="M5 14l8 6" />
        </svg>
      </span>
      <span>
        ABU<span className="text-gradient">DROP</span>
      </span>
    </span>
  );
}

/**
 * Renders a skin's render image when one is provided; otherwise a styled
 * placeholder. No external images are referenced, so the page works offline
 * and nothing is presented as a real product photo.
 */
interface Props {
  src?: string;
  alt: string;
  label: string;
  className?: string;
  loading?: "lazy" | "eager";
}

export default function ProductVisual({ src, alt, label, className = "", loading = "lazy" }: Props) {
  if (src) {
    return <img src={src} alt={alt} loading={loading} decoding="async" className={`h-full w-full object-contain ${className}`} />;
  }
  return (
    <div role="img" aria-label={alt} className={`relative grid h-full w-full place-items-center overflow-hidden ${className}`}>
      <div className="absolute inset-0 bg-[radial-gradient(circle_at_50%_40%,rgba(139,92,246,0.35),transparent_65%)]" />
      <div className="absolute inset-x-6 bottom-4 h-px bg-gradient-to-r from-transparent via-accent/60 to-transparent" />
      <span className="relative font-display text-center text-sm font-medium text-white/60">{label}</span>
    </div>
  );
}

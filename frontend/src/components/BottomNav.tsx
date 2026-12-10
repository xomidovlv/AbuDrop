import {
  RiHeart3Fill,
  RiHeart3Line,
  RiHome4Fill,
  RiHome4Line,
  RiStore2Fill,
  RiStore2Line,
  RiUser3Fill,
  RiUser3Line,
} from "@remixicon/react";
import { NavLink } from "react-router-dom";

const LINKS = [
  { to: "/", label: "Bosh sahifa", Line: RiHome4Line, Fill: RiHome4Fill },
  { to: "/market", label: "Market", Line: RiStore2Line, Fill: RiStore2Fill },
  { to: "/favorites", label: "Sevimlilar", Line: RiHeart3Line, Fill: RiHeart3Fill },
  { to: "/profile", label: "Profil", Line: RiUser3Line, Fill: RiUser3Fill },
];

export function BottomNav() {
  return (
    <nav className="fixed inset-x-0 bottom-0 z-40 border-t border-white/10 bg-bg/95 backdrop-blur-md pb-[env(safe-area-inset-bottom)]">
      <div className="mx-auto grid max-w-xl grid-cols-4">
        {LINKS.map(({ to, label, Line, Fill }) => (
          <NavLink
            key={to}
            to={to}
            end={to === "/"}
            className={({ isActive }) =>
              `relative flex flex-col items-center justify-center gap-1 py-2.5 transition-colors duration-200 ${
                isActive ? "text-[#A855F7]" : "text-[#92929D] hover:text-gray-200"
              }`
            }
          >
            {({ isActive }) => (
              <>
                {isActive && (
                  <span className="absolute top-0 h-0.5 w-8 rounded-full bg-[#A855F7] shadow-glow-sm" />
                )}
                {isActive ? <Fill size={22} /> : <Line size={22} />}
                <span className="text-[11px] font-medium leading-none">{label}</span>
              </>
            )}
          </NavLink>
        ))}
      </div>
    </nav>
  );
}

/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        bg: "#07080D",
        surface: "#121520",
        card: "#171B26",
        purple: "#8B5CF6",
        indigo: "#6366F1",
        chrome: "#CBD5E1",
      },
      boxShadow: {
        glow: "0 0 24px -4px rgba(139, 92, 246, 0.35)",
        "glow-sm": "0 0 12px -2px rgba(139, 92, 246, 0.3)",
      },
      animation: {
        "spin-slow": "spin 14s linear infinite",
      },
    },
  },
  plugins: [],
};

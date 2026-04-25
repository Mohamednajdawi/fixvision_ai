/** @type {import('tailwindcss').Config} */
export default {
  darkMode: ["class"],
  content: ["./index.html", "./src/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        lab: {
          void: "#030812",
          deep: "#060d19",
          dark: "#0a1628",
          card: "#0d1e38",
          "card-hover": "#102446",
          border: "#1a3a5c",
          "border-bright": "#1e4976",
          muted: "#4a6b8a",
          text: "#cfe0f0",
          "text-dim": "#7a9bb5",
        },
        cyan: {
          glow: "#00d4ff",
          DEFAULT: "#06b6d4",
          400: "#22d3ee",
          500: "#06b6d4",
        },
        bio: {
          green: "#34d399",
          "green-dim": "#10b981",
        },
        signal: {
          found: "#34d399",
          similar: "#f59e0b",
          exact: "#ef4444",
        },
      },
      fontFamily: {
        mono: ["JetBrains Mono", "Fira Code", "monospace"],
        sans: ["Inter", "system-ui", "sans-serif"],
      },
      backgroundImage: {
        "grid-pattern":
          "linear-gradient(rgba(0,212,255,0.03) 1px, transparent 1px), linear-gradient(90deg, rgba(0,212,255,0.03) 1px, transparent 1px)",
        "radial-glow":
          "radial-gradient(ellipse 80% 50% at 50% -20%, rgba(0,212,255,0.12), transparent)",
      },
      backgroundSize: {
        grid: "40px 40px",
      },
      boxShadow: {
        glow: "0 0 20px rgba(0,212,255,0.15), 0 0 40px rgba(0,212,255,0.05)",
        "glow-green": "0 0 20px rgba(52,211,153,0.15)",
        "glow-amber": "0 0 20px rgba(245,158,11,0.15)",
        card: "0 1px 3px rgba(0,0,0,0.4), 0 0 0 1px rgba(26,58,92,0.6)",
      },
      keyframes: {
        pulse_glow: {
          "0%, 100%": { opacity: "1" },
          "50%": { opacity: "0.5" },
        },
        spin_slow: {
          from: { transform: "rotate(0deg)" },
          to: { transform: "rotate(360deg)" },
        },
        fade_up: {
          from: { opacity: "0", transform: "translateY(12px)" },
          to: { opacity: "1", transform: "translateY(0)" },
        },
      },
      animation: {
        pulse_glow: "pulse_glow 2s ease-in-out infinite",
        spin_slow: "spin_slow 8s linear infinite",
        fade_up: "fade_up 0.4s ease-out",
      },
    },
  },
  plugins: [],
};

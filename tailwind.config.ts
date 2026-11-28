import type { Config } from "tailwindcss";

export default {
  content: [
    "./pages/**/*.{js,ts,jsx,tsx,mdx}",
    "./components/**/*.{js,ts,jsx,tsx,mdx}",
    "./app/**/*.{js,ts,jsx,tsx,mdx}",
  ],
  theme: {
    extend: {
      colors: {
        background: "#070D1E",
        surface: "#0A142D",
        card: "#0D1B3E",
        "card-border": "#1A2E66",
        cyan: {
          electric: "#00E5FF",
          glow: "#00B4D8",
        },
        turquoise: {
          neon: "#00FFC2",
        },
        navy: {
          dark: "#070D1E",
          sidebar: "#0A142D",
          card: "#0D1B3E",
          border: "#162B55",
          accent: "#2979FF",
        },
      },
      fontFamily: {
        sans: ["Inter", "-apple-system", "BlinkMacSystemFont", "sans-serif"],
      },
    },
  },
  plugins: [],
} satisfies Config;

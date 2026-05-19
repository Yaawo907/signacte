import type { Config } from "tailwindcss";

const config: Config = {
  content: ["./index.html", "./src/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        navy: {
          50:  "#e8eaf6",
          100: "#c5cae9",
          500: "#3949ab",
          700: "#283593",
          900: "#1a237e",
        },
        gold: {
          400: "#ffd700",
          500: "#f9a825",
          600: "#e65100",
        },
      },
      fontFamily: {
        sans: ["Inter", "system-ui", "sans-serif"],
      },
    },
  },
  plugins: [],
};

export default config;

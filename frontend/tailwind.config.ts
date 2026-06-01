import type { Config } from "tailwindcss";

const config: Config = {
  content: ["./index.html", "./src/**/*.{ts,tsx}"],
  important: "#root",
  corePlugins: {
    preflight: false,
  },
  theme: {
    extend: {
      colors: {
        background: "#0f1419",
        card: "rgba(30, 41, 59, 0.8)",
        primary: "#3b82f6",
        success: "#10b981",
        danger: "#ef4444",
        text: "#f1f5f9",
        "text-secondary": "#94a3b8",
      },
    },
  },
  plugins: [],
};

export default config;

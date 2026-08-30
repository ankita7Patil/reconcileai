/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        ink: "#101828",
        muted: "#667085",
        line: "#e4e7ec",
        panel: "#ffffff",
        mint: "#0f766e",
        amber: "#b45309",
        rose: "#be123c"
      },
      boxShadow: {
        soft: "0 16px 45px rgba(15,23,42,0.08)"
      }
    }
  },
  plugins: []
};

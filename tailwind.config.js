/** @type {import('tailwindcss').Config} */
// Design tokens Pustaka Hukum AI.
// Palet inti: #6B41C7 (ungu), #B3EF2B (lime), #73FAEC (cyan), #1E1E2A (dasar gelap), broken white.
export default {
  content: ["./index.html", "./src/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        base: {
          DEFAULT: "#1E1E2A",
          deepest: "#12121A",
          raised: "#2A2A3A",
        },
        brand: {
          DEFAULT: "#6B41C7",
          tint: "#B79CF0",
          subtle: "#E9E0FA",
          shade: "#4A2C8F",
          deep: "#2E1C5C",
        },
        lime: {
          DEFAULT: "#B3EF2B",
          tint: "#D6F77F",
          shade: "#7FA81A",
        },
        aqua: {
          DEFAULT: "#73FAEC",
          tint: "#BDFCF5",
          shade: "#3DBFB2",
        },
        danger: {
          DEFAULT: "#FF8A8A",
          subtle: "rgba(255, 138, 138, 0.14)",
        },
        ink: {
          DEFAULT: "#F5F3EE", // broken white
          soft: "rgba(245, 243, 238, 0.64)",
          muted: "rgba(245, 243, 238, 0.40)",
        },
        glass: {
          fill: "rgba(255, 255, 255, 0.06)",
          hover: "rgba(255, 255, 255, 0.10)",
          border: "rgba(255, 255, 255, 0.14)",
          highlight: "rgba(255, 255, 255, 0.18)",
        },
      },
      fontFamily: {
        sans: [
          '"Google Sans Flex"',
          '"Google Sans"',
          '"Product Sans"',
          "Inter",
          "system-ui",
          "sans-serif",
        ],
      },
      borderRadius: {
        glass: "24px",
      },
      boxShadow: {
        glass: "0 20px 40px rgba(0, 0, 0, 0.35), inset 0 1px 0 rgba(255, 255, 255, 0.12)",
        "glass-focus": "0 24px 48px rgba(107, 65, 199, 0.25), inset 0 1px 0 rgba(255, 255, 255, 0.16)",
        "lime-glow": "0 0 24px rgba(179, 239, 43, 0.45)",
      },
      backdropBlur: {
        glass: "24px",
      },
    },
  },
  plugins: [],
};

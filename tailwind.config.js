// filepath: c:\Users\TEST\legal-agent\tailwind.config.js
export default {
  content: ["./index.html", "./src/**/*.{js,jsx}"],
  theme: {
    extend: {
      colors: {
        navy: "#0b1220",
        slate: {
          900: "#0f1724",
          800: "#1f2937"
        },
        gold: "#D4AF37"
      },
      borderRadius: {
        sm: "6px"
      },
      fontFamily: {
        authority: ["Merriweather", "serif"],
        utility: ["Inter", "ui-sans-serif", "system-ui"]
      }
    }
  },
  plugins: []
}
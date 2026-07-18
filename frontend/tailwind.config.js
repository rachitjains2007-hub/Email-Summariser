module.exports = {
  content: [
    "./app/**/*.{js,jsx}",
    "./components/**/*.{js,jsx}",
  ],
  theme: {
    extend: {
      colors: {
        ink: "#1c2321",
        kraft: "#efe6d3",
        kraftdark: "#ddd0b2",
        stamp: "#a63a36",
        sorted: "#3f6b52",
        seal: "#b8933f",
        slate: {
          850: "#232b28",
        },
      },
      fontFamily: {
        display: ["Fraunces", "serif"],
        body: ["Inter", "sans-serif"],
        mono: ["IBM Plex Mono", "monospace"],
      },
    },
  },
  plugins: [],
};

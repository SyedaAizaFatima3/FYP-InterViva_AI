import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

export default defineConfig({
  plugins: [react()],
  build: { rollupOptions: { output: { manualChunks: { charts: ["recharts"], vendor: ["react", "react-dom", "react-router-dom", "axios"] } } } },
  server: { port: 5173, strictPort: false },
  test: { environment: "jsdom", environmentOptions: { jsdom: { url: "http://localhost:5173/" } }, globals: true, setupFiles: "./src/test-setup.js", testTimeout: 30000 },
});

import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

export default defineConfig({
  plugins: [react()],
  server: {
    // In development, the page calls /api/... and Vite forwards it to FastAPI.
    // The browser sees one origin, so there are no CORS problems locally.
    proxy: { "/api": "http://localhost:8000" },
  },
});

import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";
import tailwindcss from "@tailwindcss/vite";
import { vercelApi } from "./e2e/vercel-api.js";

export default defineConfig({
  // E2E_API=1: the end-to-end test also needs the /api functions (e2e/vercel-api.js)
  plugins: [react(), tailwindcss(), ...(process.env.E2E_API === "1" ? [vercelApi()] : [])],
  server: {
    host: "0.0.0.0",
    port: 3000,
    strictPort: true,
    hmr: {
      port: 3000,
    },
  },
});

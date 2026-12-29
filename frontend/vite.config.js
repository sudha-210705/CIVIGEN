import react from "@vitejs/plugin-react";
import { defineConfig } from "vitest/config";

export default defineConfig({
  plugins: [react()],
  // The backend allows only this address, so do not move to another port silently.
  server: { port: 5173, strictPort: true },
  test: { environment: "jsdom", globals: true, setupFiles: "./src/test-setup.js" },
});

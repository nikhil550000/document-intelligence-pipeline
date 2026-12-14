import react from "@vitejs/plugin-react";
import { defineConfig } from "vite";

// The browser sees one address for the page and the API, so the API needs no CORS.
const api = { "/v1": "http://127.0.0.1:8000" };

// Scripts, the PDF reader's worker and requests only from the page's own address,
// so a script injected into the page cannot load more or send the key elsewhere.
// The development server's live reload needs an inline script, so it is sent only
// with the built files.
const contentSecurityPolicy = [
  "default-src 'self'",
  "script-src 'self'",
  "worker-src 'self'",
  "connect-src 'self'",
  "img-src 'self' data: blob:",
  "style-src 'self' 'unsafe-inline'",
  "object-src 'none'",
  "base-uri 'none'",
  "frame-ancestors 'none'",
].join("; ");

export default defineConfig({
  plugins: [react()],
  server: { proxy: api },
  preview: {
    proxy: api,
    headers: { "Content-Security-Policy": contentSecurityPolicy },
  },
});

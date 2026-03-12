import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

export default defineConfig({
  plugins: [react()],
  server: {
    host: 'localhost',      // be explicit on Windows
    port: 5173,
    strictPort: true,       // avoid random ports
    hmr: {
      protocol: 'ws',       // ensure plain ws (not wss)
      host: 'localhost',
      port: 5173
    },
    proxy: {
      // REST API → FastAPI
      '/api': {
        target: 'http://localhost:8000',
        changeOrigin: true,
        secure: false,
        // If your backend **does not** use WebSocket under /api,
        // keep ws=false (default). Only set ws: true if you really have WS here.
      },

      // WebSocket endpoint → FastAPI (if you actually use ws here)
      '/ws': {
        target: 'ws://localhost:8000',
        ws: true,           // <— important for WS upgrades
        changeOrigin: true,
        secure: false
      },
    },

    // Windows/OneDrive sometimes needs polling for file changes
    watch: {
      usePolling: true,
      interval: 1000,
    },
  },
})
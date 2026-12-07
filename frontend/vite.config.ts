import { defineConfig, loadEnv } from 'vite'
import type { ProxyOptions } from 'vite'
import react from '@vitejs/plugin-react'
import tailwindcss from '@tailwindcss/vite'

export default defineConfig(({ mode }) => {
  const env = loadEnv(mode, process.cwd(), '')
  const target = env.VITE_PROXY_TARGET || 'http://localhost:8080'

  // Same-origin proxy: the browser talks to Vite (5173) and Vite forwards /api to Spring Boot.
  // No CORS configuration is needed on the backend. The Origin header is removed because Spring
  // would otherwise treat proxied POST requests as cross-origin and answer 403 "Invalid CORS request".
  const apiProxy: Record<string, ProxyOptions> = {
    '/api': {
      target,
      changeOrigin: true,
      configure: (proxy) => {
        proxy.on('proxyReq', (proxyReq) => {
          proxyReq.removeHeader('origin')
        })
      },
    },
  }

  return {
    plugins: [react(), tailwindcss()],
    server: { port: 5173, strictPort: true, proxy: apiProxy },
    preview: { port: 5173, proxy: apiProxy },
    build: {
      rollupOptions: {
        output: {
          manualChunks: {
            react: ['react', 'react-dom', 'react-router-dom'],
            charts: ['recharts'],
          },
        },
      },
    },
  }
})

import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'
import { VitePWA } from 'vite-plugin-pwa'

// Aplicación web progresiva (RNF06). Los íconos y la instalación se completan en HU20.
export default defineConfig({
  plugins: [
    react(),
    VitePWA({
      registerType: 'autoUpdate',
      manifest: {
        name: 'Plataforma de orientación alimentaria',
        short_name: 'Orientación alimentaria',
        description: 'Planes de alimentación con precios de los mercados de Lima',
        lang: 'es-PE',
        theme_color: '#2f6b3a',
        background_color: '#ffffff',
        display: 'standalone',
        start_url: '/',
      },
    }),
  ],
  server: {
    // En desarrollo, /api se redirige al backend (uvicorn en el puerto 8000)
    proxy: {
      '/api': 'http://localhost:8000',
    },
  },
})

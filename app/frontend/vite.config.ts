import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'
import { VitePWA } from 'vite-plugin-pwa'

// Aplicación web progresiva instalable (RNF06, HU20). Íconos: scripts/generar_iconos.py
export default defineConfig({
  plugins: [
    react(),
    VitePWA({
      registerType: 'autoUpdate',
      includeAssets: ['favicon.png', 'apple-touch-icon.png'],
      // Recordatorios Web Push (HU14)
      workbox: { importScripts: ['push-sw.js'], globPatterns: ['**/*.{js,css,html,png,woff2}'] },
      manifest: {
        id: '/',
        scope: '/',
        orientation: 'portrait',
        icons: [
          { src: '/icono-192.png', sizes: '192x192', type: 'image/png' },
          { src: '/icono-512.png', sizes: '512x512', type: 'image/png' },
          { src: '/icono-maskable-512.png', sizes: '512x512', type: 'image/png', purpose: 'maskable' },
        ],
        name: 'Plataforma de orientación alimentaria',
        short_name: 'Orientación alimentaria',
        description: 'Planes de alimentación con precios de los mercados de Lima',
        lang: 'es-PE',
        theme_color: '#2d6a4f',
        background_color: '#f6f1e8',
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

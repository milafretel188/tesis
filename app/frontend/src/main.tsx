import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import '@fontsource-variable/fraunces'
import '@fontsource-variable/plus-jakarta-sans'
import './index.css'
import App from './App.tsx'

// Halo del fondo: sigue al puntero (solo con mouse; ver body::before en index.css)
if (window.matchMedia('(hover: hover)').matches) {
  let pendiente = false
  window.addEventListener('pointermove', (e) => {
    if (pendiente) return
    pendiente = true
    requestAnimationFrame(() => {
      document.documentElement.style.setProperty('--px', `${e.clientX}px`)
      document.documentElement.style.setProperty('--py', `${e.clientY}px`)
      pendiente = false
    })
  }, { passive: true })
}

createRoot(document.getElementById('root')!).render(
  <StrictMode>
    <App />
  </StrictMode>,
)

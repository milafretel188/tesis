// HU14: suscripción del dispositivo a los recordatorios (Web Push). El service worker lo registra la
// aplicación instalable (vite-plugin-pwa); el manejo de las notificaciones está en public/push-sw.js.
import { api } from './api'

export type EstadoPush = 'sin-soporte' | 'sin-servidor' | 'bloqueado' | 'activo' | 'inactivo'

function claveABytes(base64: string): Uint8Array<ArrayBuffer> {
  const relleno = '='.repeat((4 - (base64.length % 4)) % 4)
  const binario = atob((base64 + relleno).replace(/-/g, '+').replace(/_/g, '/'))
  const bytes = new Uint8Array(new ArrayBuffer(binario.length))
  for (let i = 0; i < binario.length; i++) bytes[i] = binario.charCodeAt(i)
  return bytes
}

async function registro(): Promise<ServiceWorkerRegistration | null> {
  if (!('serviceWorker' in navigator) || !('PushManager' in window) || !('Notification' in window)) return null
  const existente = await navigator.serviceWorker.getRegistration()
  if (existente) return existente
  // En la primera visita el service worker puede estar registrándose todavía
  const espera = new Promise<null>((resolver) => setTimeout(() => resolver(null), 3000))
  return Promise.race([navigator.serviceWorker.ready, espera])
}

export async function estadoPush(disponibleEnServidor: boolean): Promise<EstadoPush> {
  const reg = await registro()
  if (!reg) return 'sin-soporte'
  if (!disponibleEnServidor) return 'sin-servidor'
  if (Notification.permission === 'denied') return 'bloqueado'
  return (await reg.pushManager.getSubscription()) ? 'activo' : 'inactivo'
}

export async function activarPush(clavePublica: string): Promise<EstadoPush> {
  const reg = await registro()
  if (!reg) return 'sin-soporte'
  if ((await Notification.requestPermission()) !== 'granted') return 'bloqueado'
  const suscripcion = await reg.pushManager.subscribe({ userVisibleOnly: true, applicationServerKey: claveABytes(clavePublica) })
  const datos = suscripcion.toJSON()
  await api('/recordatorios/suscripcion', {
    metodo: 'POST',
    cuerpo: { endpoint: datos.endpoint, p256dh: datos.keys?.p256dh, auth: datos.keys?.auth },
  })
  return 'activo'
}

export async function desactivarPush(): Promise<EstadoPush> {
  const reg = await registro()
  const suscripcion = await reg?.pushManager.getSubscription()
  if (suscripcion) {
    await api(`/recordatorios/suscripcion?endpoint=${encodeURIComponent(suscripcion.endpoint)}`, { metodo: 'DELETE' })
    await suscripcion.unsubscribe()
  }
  return 'inactivo'
}

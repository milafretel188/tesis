// HU14: muestra los recordatorios Web Push y abre la aplicación al tocarlos.
// Se importa desde el service worker que genera vite-plugin-pwa (vite.config.ts, workbox.importScripts).
self.addEventListener('push', (evento) => {
  let datos = {}
  try {
    datos = evento.data ? evento.data.json() : {}
  } catch {
    datos = { cuerpo: evento.data ? evento.data.text() : '' }
  }
  evento.waitUntil(
    self.registration.showNotification(datos.titulo || 'Orientación alimentaria', {
      body: datos.cuerpo || '',
      tag: datos.etiqueta,
      icon: '/icono-192.png',
      badge: '/icono-192.png',
      lang: 'es-PE',
      data: { url: datos.url || '/hoy' },
    }),
  )
})

self.addEventListener('notificationclick', (evento) => {
  evento.notification.close()
  const url = (evento.notification.data && evento.notification.data.url) || '/hoy'
  evento.waitUntil(
    self.clients.matchAll({ type: 'window', includeUncontrolled: true }).then((ventanas) => {
      for (const ventana of ventanas) {
        if ('focus' in ventana) {
          ventana.navigate(url)
          return ventana.focus()
        }
      }
      return self.clients.openWindow(url)
    }),
  )
})

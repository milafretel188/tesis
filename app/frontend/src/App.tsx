import { useEffect, useState } from 'react'

type Salud = { estado: string; version: string }

// Pantalla provisional del sprint 0: comprueba la conexión con la API.
function App() {
  const [salud, setSalud] = useState<Salud | null>(null)
  const [error, setError] = useState(false)

  useEffect(() => {
    fetch('/api/salud')
      .then((r) => (r.ok ? r.json() : Promise.reject(r.status)))
      .then(setSalud)
      .catch(() => setError(true))
  }, [])

  return (
    <main className="contenedor">
      <h1>Orientación alimentaria</h1>
      <p>Planes de alimentación con los precios de los mercados de Lima.</p>
      <p className="estado">
        {salud && `API conectada (versión ${salud.version})`}
        {error && 'No se pudo conectar con la API.'}
        {!salud && !error && 'Conectando…'}
      </p>
    </main>
  )
}

export default App

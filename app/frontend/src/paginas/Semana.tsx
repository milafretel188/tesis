// HU16: resumen de la semana anterior (qué cambió y por qué), meta gradual y pregunta sobre las dificultades.
// HU18: alertas por pérdida de peso rápida.
import { HeartPulse, Sparkles } from 'lucide-react'
import { useCallback, useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { api, fechaCorta, soles, type Alerta, type ResumenSemana } from '../api'

export function ResumenSemanal() {
  const [datos, setDatos] = useState<ResumenSemana | null>(null)
  const [error, setError] = useState('')

  useEffect(() => {
    api<ResumenSemana>('/habitos/semana').then(setDatos).catch(() => {})
  }, [])

  async function responder(dificultad: string) {
    if (!datos?.recalibracion) return
    try {
      const r = await api<ResumenSemana['recalibracion']>(`/habitos/recalibraciones/${datos.recalibracion.id}/dificultad`,
        { metodo: 'PUT', cuerpo: { dificultad } })
      setDatos({ ...datos, recalibracion: r })
    } catch (e) {
      setError((e as Error).message)
    }
  }

  if (!datos) return null
  const r = datos.recalibracion
  return (
    <section className="tarjeta">
      <span className="ceja">Meta de esta semana</span>
      <p className="sugerencia con-icono calida"><Sparkles size={22} /><span>{datos.meta_gradual}</span></p>
      {r && (
        <details open={r.regla === 'preguntar' && !r.dificultad}>
          <summary>Cómo le fue en la semana {r.semana} ({fechaCorta(r.desde)}–{fechaCorta(r.hasta)})</summary>
          <p>{r.mensaje}</p>
          {r.alzas.length > 0 && (
            <ul className="macros">
              {r.alzas.map((a) => (
                <li key={a.alimento_id}>
                  <span>
                    {a.alimento}: +{Math.round(a.alza * 100)}{'\u00a0'}% ({soles(a.precio_ahora)} el kilo)
                    {a.sustitutos.length > 0 && <><br /><small>Alternativa: {a.sustitutos.map((s) => s.alimento).join(' o ')}</small></>}
                  </span>
                </li>
              ))}
            </ul>
          )}
          {r.regla === 'preguntar' && !r.dificultad && (
            <div className="vinculo">
              <p className="nota">¿Qué le dificultó cumplir su plan?</p>
              <div className="acciones">
                {Object.entries(datos.dificultades).map(([clave, texto]) => (
                  <button key={clave} className="secundario chico" onClick={() => responder(clave)}>{texto}</button>
                ))}
              </div>
            </div>
          )}
          {r.consejo && <p className="sugerencia">{r.consejo}</p>}
          {error && <p className="error">{error}</p>}
        </details>
      )}
    </section>
  )
}

export function AlertasSalud({ nueva }: { nueva: Alerta | null }) {
  const [alertas, setAlertas] = useState<Alerta[]>([])

  const cargar = useCallback(() => {
    api<Alerta[]>('/habitos/alertas').then(setAlertas).catch(() => {})
  }, [])
  useEffect(cargar, [cargar, nueva])

  async function leida(id: number) {
    await api(`/habitos/alertas/${id}/leida`, { metodo: 'POST' }).catch(() => {})
    cargar()
  }

  return (
    <>
      {alertas.map((a) => (
        <section key={a.id} className="tarjeta alerta-salud" role="alert">
          <h3><HeartPulse size={20} />Cuide su ritmo de pérdida de peso</h3>
          <p>{a.mensaje}</p>
          <p className="nota">Para aplicar la nueva meta, genere su plan de nuevo.</p>
          <div className="acciones">
            <Link to="/plan" className="boton">Ir a mi plan</Link>
            <button className="secundario" onClick={() => leida(a.id)}>Entendido</button>
          </div>
        </section>
      ))}
    </>
  )
}

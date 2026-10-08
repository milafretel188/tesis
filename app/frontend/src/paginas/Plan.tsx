// HU09: plan semanal dentro del presupuesto. HU10: lista de compras y mercado sugerido.
import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { api, ErrorApi, soles } from '../api'

type ComidaPlan = { tipo_comida: string; preparacion_id: number; preparacion: string; tamano: number; energia_kcal: number; costo: number }
type DiaPlan = { dia: number; fecha: string; nombre: string; energia_kcal: number; costo: number; comidas: ComidaPlan[] }
type DatosPlan = {
  id: number
  meta_kcal: number
  presupuesto_diario: number
  costo_semanal: number
  variedad_relajada: boolean
  dias: DiaPlan[]
  mensaje?: string | null
}

const COMIDAS: Record<string, string> = { desayuno: 'Desayuno', almuerzo: 'Almuerzo', cena: 'Cena', refrigerio: 'Refrigerio' }
const TAMANOS: Record<string, string> = { '0.75': '¾ porción', '1': '1 porción', '1.25': '1¼ porciones', '1.5': '1½ porciones' }

export function Plan() {
  const [plan, setPlan] = useState<DatosPlan | null>(null)
  const [cargando, setCargando] = useState(true)
  const [generando, setGenerando] = useState(false)
  const [dia, setDia] = useState(0)
  const [aviso, setAviso] = useState('')

  useEffect(() => {
    api<DatosPlan>('/planes/actual')
      .then(setPlan)
      .catch((e) => { if (!(e instanceof ErrorApi && e.estado === 404)) setAviso(e.message) })
      .finally(() => setCargando(false))
  }, [])

  async function generar() {
    setGenerando(true)
    setAviso('')
    try {
      const nuevo = await api<DatosPlan>('/planes', { metodo: 'POST' })
      setPlan(nuevo)
      setDia(0)
      if (nuevo.mensaje) setAviso(nuevo.mensaje)
    } catch (err) {
      setAviso((err as Error).message)
    } finally {
      setGenerando(false)
    }
  }

  if (cargando) return <p className="nota">Cargando…</p>

  const actual = plan?.dias[dia]
  return (
    <section className="tarjeta">
      <h2>Mi plan semanal</h2>
      {aviso && <p className="aviso-texto" role="status">{aviso}</p>}
      {!plan && <p>Genere un plan de comidas peruanas para los próximos 7 días, ajustado a su meta y a su presupuesto.</p>}
      {plan && actual && (
        <>
          <p className="nota">
            Meta: {plan.meta_kcal} kcal al día · Presupuesto: {soles(plan.presupuesto_diario)} al día · Semana: {soles(plan.costo_semanal)}
          </p>
          <div className="dias" role="tablist">
            {plan.dias.map((d) => (
              <button key={d.dia} role="tab" aria-selected={d.dia === dia} className={d.dia === dia ? '' : 'secundario'}
                onClick={() => setDia(d.dia)}>
                {d.nombre.slice(0, 3)}<br /><small>{d.fecha.slice(8, 10)}</small>
              </button>
            ))}
          </div>
          <ul className="lista">
            {actual.comidas.map((c) => (
              <li key={c.tipo_comida}>
                <Link to={`/recetas/${c.preparacion_id}`}>
                  <span className="detalle">{COMIDAS[c.tipo_comida]} · {TAMANOS[String(c.tamano)] ?? `${c.tamano} porciones`}</span>
                  <span className="titulo">{c.preparacion}</span>
                  <span className="detalle">{c.energia_kcal} kcal · {soles(c.costo)}</span>
                </Link>
              </li>
            ))}
          </ul>
          <dl className="cifras">
            <div><dt>Energía del día</dt><dd>{actual.energia_kcal} kcal</dd></div>
            <div><dt>Costo del día</dt><dd>{soles(actual.costo)}</dd></div>
          </dl>
          <Link to="/compras" className="boton">Ver lista de compras</Link>
        </>
      )}
      <button className={plan ? 'secundario' : ''} onClick={generar} disabled={generando}>
        {generando ? 'Armando su plan…' : plan ? 'Generar un plan nuevo' : 'Generar mi plan'}
      </button>
    </section>
  )
}

type Grupo = { lugar: string; costo: number; items: { alimento: string; cantidad_kg: number; costo: number | null }[] }
type Compras = {
  lugar_sugerido: string
  costo_zona: number
  ahorro_estimado: number
  mercados_evaluados: { mercado: string; distancia_km: number; costo_total: number; ahorro: number }[]
  grupos: Grupo[]
  sin_precio: string[]
}

const kg = (n: number) => (n < 1 ? `${Math.round(n * 1000)} g` : `${n.toFixed(2).replace('.', ',')} kg`)

export function ListaCompras() {
  const [c, setC] = useState<Compras | null>(null)
  const [error, setError] = useState('')

  useEffect(() => {
    api<Compras>('/planes/actual/compras').then(setC).catch((e) => setError(e.message))
  }, [])

  if (error) return <section className="tarjeta aviso"><p>{error}</p><Link to="/plan">Ir a mi plan</Link></section>
  if (!c) return <p className="nota">Calculando…</p>

  const enZona = c.lugar_sugerido === 'Mercado de su zona'
  return (
    <section className="tarjeta">
      <Link to="/plan" className="volver">← Mi plan</Link>
      <h2>Lista de compras de la semana</h2>
      <p className="sugerencia">
        {enZona
          ? <>Le conviene comprar todo en el <strong>mercado de su zona</strong>.</>
          : <>Le conviene ir al <strong>{c.lugar_sugerido}</strong>: ahorraría hasta <strong>{soles(c.ahorro_estimado)}</strong> esta semana, ya descontado el traslado.</>}
      </p>
      {c.grupos.map((g) => (
        <div key={g.lugar}>
          <h3>{g.lugar} · {soles(g.costo)}</h3>
          <ul className="macros">
            {g.items.map((i) => (
              <li key={i.alimento}><span>{i.alimento} · {kg(i.cantidad_kg)}</span><span>{i.costo !== null ? soles(i.costo) : '—'}</span></li>
            ))}
          </ul>
        </div>
      ))}
      {c.sin_precio.length > 0 && <p className="aviso-texto">Sin precio vigente: {c.sin_precio.join(', ')}.</p>}
      {c.mercados_evaluados.length > 0 && (
        <details>
          <summary>Cómo se calculó</summary>
          <p className="nota">Comprar todo en su zona costaría {soles(c.costo_zona)}. Comparación con los mercados mayoristas (incluye el traslado):</p>
          <ul className="macros">
            {c.mercados_evaluados.map((m) => (
              <li key={m.mercado}><span>{m.mercado} ({m.distancia_km.toFixed(1).replace('.', ',')} km)</span><span>{soles(m.costo_total)}</span></li>
            ))}
          </ul>
          <p className="nota">El precio mayorista es el de venta por volumen; al comprar para un hogar puede ser algo mayor, por eso el ahorro mostrado es un máximo estimado. Precios del SISAP (MIDAGRI).</p>
        </details>
      )}
    </section>
  )
}

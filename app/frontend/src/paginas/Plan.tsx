// HU09: plan semanal dentro del presupuesto. HU10: lista de compras y mercado sugerido. HU11: cambiar un plato.
// HU16: al generar el plan de una semana nueva se muestra la recalibración. HU17: alzas de precio en las compras.
import { ArrowLeft, Flame, Info, RefreshCw, ShoppingBasket, Store, TrendingUp, Wallet, X } from 'lucide-react'
import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { api, COMIDAS, ErrorApi, soles, type Alza } from '../api'
import { BurbujaComida } from '../iconos'

type ComidaPlan = { id: number; tipo_comida: string; preparacion_id: number; preparacion: string; tamano: number; energia_kcal: number; costo: number }
type DiaPlan = { dia: number; fecha: string; nombre: string; energia_kcal: number; costo: number; comidas: ComidaPlan[] }
type DatosPlan = {
  id: number
  meta_kcal: number
  presupuesto_diario: number
  costo_semanal: number
  variedad_relajada: boolean
  simplificado: boolean
  terminado: boolean
  dias: DiaPlan[]
  mensaje?: string | null
  otros_dias_con_el_plato?: string[]
  recalibracion?: string | null
}
type Alternativa = { preparacion_id: number; preparacion: string; tamano: number; energia_kcal: number; costo: number; costo_dia: number }
// 1531 -> «1 531», con espacio de no separación como en la tesis
const miles = (n: number) => Math.round(n).toString().replace(/\B(?=(\d{3})+(?!\d))/g, ' ')
const TAMANOS: Record<string, string> ={ '0.75': '¾ porción', '1': '1 porción', '1.25': '1¼ porciones', '1.5': '1½ porciones' }

export function Plan() {
  const [plan, setPlan] = useState<DatosPlan | null>(null)
  const [cargando, setCargando] = useState(true)
  const [generando, setGenerando] = useState(false)
  const [dia, setDia] = useState(0)
  const [aviso, setAviso] = useState('')
  const [recalibracion, setRecalibracion] = useState('')
  const [cambiando, setCambiando] = useState<number | null>(null)
  const [alternativas, setAlternativas] = useState<Alternativa[] | null>(null)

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
      setRecalibracion(nuevo.recalibracion ?? '')
      if (nuevo.mensaje) setAviso(nuevo.mensaje)
    } catch (err) {
      setAviso((err as Error).message)
      const detalle = err instanceof ErrorApi ? (err.detalle as { recalibracion?: string } | undefined) : undefined
      if (detalle?.recalibracion) setRecalibracion(detalle.recalibracion)
    } finally {
      setGenerando(false)
    }
  }

  async function verAlternativas(comida: ComidaPlan) {
    if (cambiando === comida.id) {
      setCambiando(null)
      return
    }
    setCambiando(comida.id)
    setAlternativas(null)
    try {
      setAlternativas(await api<Alternativa[]>(`/planes/actual/comidas/${comida.id}/alternativas`))
    } catch (err) {
      setAviso((err as Error).message)
      setCambiando(null)
    }
  }

  async function elegir(comida: ComidaPlan, alt: Alternativa) {
    try {
      const nuevo = await api<DatosPlan>(`/planes/actual/comidas/${comida.id}`, { metodo: 'PUT', cuerpo: { preparacion_id: alt.preparacion_id } })
      setPlan(nuevo)
      setCambiando(null)
      const otros = nuevo.otros_dias_con_el_plato ?? []
      setAviso(`Listo: ${alt.preparacion}. No volveremos a proponerle «${comida.preparacion}».` +
        (otros.length ? ` Todavía aparece el ${otros.join(' y el ')}; puede cambiarlo allí.` : ''))
    } catch (err) {
      setAviso((err as Error).message)
    }
  }

  if (cargando) return <p className="nota">Cargando…</p>

  const actual = plan?.dias[dia]
  return (
    <section className="tarjeta">
      <div className="cabecera-tarjeta">
        <div>
          <span className="ceja">Comidas peruanas · 7 días</span>
          <h2>Mi plan semanal</h2>
        </div>
      </div>
      {recalibracion && <p className="sugerencia con-icono" role="status"><Info size={20} /><span><strong>Su semana anterior.</strong> {recalibracion}</span></p>}
      {aviso && <p className="aviso-texto" role="status">{aviso}</p>}
      {plan?.terminado && (
        <div className="sugerencia">
          <p>Su semana terminó. Genere el plan de esta semana: se ajustará según lo que pudo cumplir.</p>
          <button onClick={generar} disabled={generando}>{generando ? 'Armando su plan…' : 'Generar el plan de esta semana'}</button>
        </div>
      )}
      {!plan && <p>Genere un plan de comidas peruanas para los próximos 7 días, ajustado a su meta y a su presupuesto.</p>}
      {plan && actual && (
        <>
          {plan.simplificado && <p className="nota">Plan simplificado: menos platos distintos y recetas más sencillas.</p>}
          <div className="etiquetas">
            <span className="etiqueta verde"><Flame />Meta {miles(plan.meta_kcal)} kcal/día</span>
            <span className="etiqueta terracota"><Wallet />Presupuesto {soles(plan.presupuesto_diario)}/día</span>
            <span className="etiqueta">Semana {soles(plan.costo_semanal)}</span>
          </div>
          <div className="dias" role="tablist">
            {plan.dias.map((d) => (
              <button key={d.dia} role="tab" aria-selected={d.dia === dia} className={d.dia === dia ? '' : 'secundario'}
                onClick={() => { setDia(d.dia); setCambiando(null) }}>
                {d.nombre.slice(0, 3)}<strong>{Number(d.fecha.slice(8, 10))}</strong>
              </button>
            ))}
          </div>
          <ul className="lista">
            {actual.comidas.map((c) => (
              <li key={c.tipo_comida}>
                <div className="item">
                  <BurbujaComida tipo={c.tipo_comida} />
                  <Link to={`/recetas/${c.preparacion_id}`} className="cuerpo">
                    <span className="detalle">{COMIDAS[c.tipo_comida]} · {TAMANOS[String(c.tamano)] ?? `${c.tamano} porciones`}</span>
                    <span className="titulo">{c.preparacion}</span>
                    <span className="etiquetas">
                      <span className="etiqueta">{c.energia_kcal} kcal</span>
                      <span className="etiqueta">{soles(c.costo)}</span>
                    </span>
                  </Link>
                  <button className="secundario chico" aria-expanded={cambiando === c.id} onClick={() => verAlternativas(c)}
                    aria-label={cambiando === c.id ? 'Cerrar' : `Cambiar ${c.preparacion}`} title="Cambiar este plato">
                    {cambiando === c.id ? <X /> : <><RefreshCw /><span className="solo-ancho">Cambiar</span></>}
                  </button>
                </div>
                {cambiando === c.id && (
                  <div className="alternativas">
                    {alternativas === null && <p className="nota">Buscando platos equivalentes…</p>}
                    {alternativas?.length === 0 && (
                      <p className="nota">No hay otro plato que mantenga su energía y su presupuesto de este día.</p>
                    )}
                    {alternativas && alternativas.length > 0 && (
                      <>
                        <p className="nota">Platos con energía parecida que mantienen el día dentro de su presupuesto:</p>
                        <ul className="lista compacta">
                          {alternativas.map((a) => (
                            <li key={a.preparacion_id} className="fila-lista">
                              <span>
                                <span className="titulo">{a.preparacion}</span>
                                <span className="detalle">{TAMANOS[String(a.tamano)] ?? `${a.tamano} porciones`} · {a.energia_kcal} kcal · {soles(a.costo)}</span>
                              </span>
                              <button className="chico" onClick={() => elegir(c, a)}>Elegir</button>
                            </li>
                          ))}
                        </ul>
                      </>
                    )}
                  </div>
                )}
              </li>
            ))}
          </ul>
          <dl className="cifras">
            <div><dt>Energía del día</dt><dd>{actual.energia_kcal} kcal</dd></div>
            <div><dt>Costo del día</dt><dd>{soles(actual.costo)}</dd></div>
          </dl>
          <Link to="/compras" className="boton"><ShoppingBasket />Ver lista de compras</Link>
        </>
      )}
      <button className={plan ? 'secundario' : ''} onClick={generar} disabled={generando} hidden={plan?.terminado}>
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
  alzas: Alza[]
}

const kg = (n: number) => (n < 0.001 ? 'menos de 1 g' : n < 1 ? `${Math.round(n * 1000)} g` : `${n.toFixed(2).replace('.', ',')} kg`)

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
      <Link to="/plan" className="volver"><ArrowLeft />Mi plan</Link>
      <div>
        <span className="ceja">Según su distrito y los precios del SISAP</span>
        <h2>Lista de compras de la semana</h2>
      </div>
      <p className="sugerencia con-icono">
        <Store size={22} />
        <span>
          {enZona
            ? <>Le conviene comprar todo en el <strong>mercado de su zona</strong>.</>
            : <>Le conviene ir al <strong>{c.lugar_sugerido}</strong>: ahorraría hasta <strong>{soles(c.ahorro_estimado)}</strong> esta semana, ya descontado el traslado.</>}
        </span>
      </p>
      {c.grupos.map((g) => (
        <div key={g.lugar} className="grupo-compras">
          <h3><span><ShoppingBasket size={19} />{g.lugar}</span><span>{soles(g.costo)}</span></h3>
          <ul className="macros">
            {g.items.map((i) => (
              <li key={i.alimento}><span>{i.alimento} · {kg(i.cantidad_kg)}</span><span>{i.costo !== null ? soles(i.costo) : '—'}</span></li>
            ))}
          </ul>
        </div>
      ))}
      {c.alzas.length > 0 && (
        <div className="sugerencia calida">
          <h3 className="titulo-seccion"><TrendingUp size={19} />Subieron de precio esta semana</h3>
          <ul className="macros">
            {c.alzas.map((a) => (
              <li key={a.alimento_id}>
                <span>
                  <strong>{a.alimento}</strong>: {soles(a.precio_antes)} → {soles(a.precio_ahora)} el kilo (+{Math.round(a.alza * 100)}{'\u00a0'}%)
                  {a.sustitutos.length > 0 && <><br /><small>Puede reemplazarlo por {a.sustitutos.map((s) => `${s.alimento} (${soles(s.precio_kg)})`).join(' o ')}.</small></>}
                </span>
              </li>
            ))}
          </ul>
        </div>
      )}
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

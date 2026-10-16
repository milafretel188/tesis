// HU15: evolución del peso, porcentaje de comidas cumplidas por semana, racha, nivel y logros.
import { Award, CalendarCheck, Flame, Scale, Sprout, Star } from 'lucide-react'
import { useEffect, useState } from 'react'
import { api, decimal, fechaCorta, type Progreso as DatosProgreso } from '../api'

export function Progreso() {
  const [p, setP] = useState<DatosProgreso | null>(null)
  const [error, setError] = useState('')

  useEffect(() => {
    api<DatosProgreso>('/habitos/progreso').then(setP).catch((e) => setError(e.message))
  }, [])

  if (error) return <p className="error">{error}</p>
  if (!p) return <p className="nota">Cargando…</p>

  const obtenidos = p.logros.filter((l) => l.obtenido_en).length
  return (
    <>
      <section className="tarjeta">
        <div>
          <span className="ceja">Formación del hábito</span>
          <h2>Mi progreso</h2>
        </div>
        <dl className="cifras">
          <div><dt className="titulo-seccion"><Flame size={14} color="var(--terracota)" />Racha actual</dt><dd>{p.racha} {p.racha === 1 ? 'día' : 'días'}</dd></div>
          <div><dt className="titulo-seccion"><CalendarCheck size={14} />Días con registro</dt><dd>{p.dias_con_registro}</dd></div>
        </dl>
        <div className="sugerencia">
          <p className="titulo-seccion"><Sprout size={20} /><span>Nivel {p.nivel.numero}: <strong>{p.nivel.nombre}</strong></span></p>
          {p.nivel.siguiente && (
            <>
              <div className="barra-nivel" role="img" aria-label={`Avance hacia «${p.nivel.siguiente}»`}>
                <div style={{ width: `${Math.round((100 * p.dias_con_registro) / (p.dias_con_registro + p.nivel.faltan_dias || 1))}%` }} />
              </div>
              <p className="nota">Le faltan {p.nivel.faltan_dias} {p.nivel.faltan_dias === 1 ? 'día' : 'días'} con registro para llegar a «{p.nivel.siguiente}».</p>
            </>
          )}
        </div>
        <p className="nota">
          Un día sin registro por semana no corta su racha: omitir un día aislado no impide formar un hábito.
          {!p.registro_hoy && p.racha > 0 && ' Registre hoy alguna comida para mantenerla.'}
        </p>
      </section>

      <section className="tarjeta">
        <h3 className="titulo-seccion"><CalendarCheck size={20} />Comidas cumplidas por semana</h3>
        {p.semanas.length === 0 && <p className="nota">Aparecerán cuando tenga un plan y registre sus comidas.</p>}
        <ul className="barras">
          {p.semanas.map((s) => {
            const pct = s.adherencia === null ? 0 : Math.round(s.adherencia * 100)
            return (
              <li key={s.semana}>
                <div className="fila-lista">
                  <span className="detalle">Semana {s.semana}{s.completa ? '' : ' (en curso)'} · {fechaCorta(s.desde)}–{fechaCorta(s.hasta)}</span>
                  <span className="detalle">{pct}{'\u00a0'}%</span>
                </div>
                <div className="barra" role="img" aria-label={`${pct} %`}>
                  <div style={{ width: `${pct}%` }} className={pct >= 80 ? 'alta' : pct >= 50 ? 'media' : 'baja'} />
                </div>
                <span className="detalle">{s.cumplidas} de {s.planificadas} comidas</span>
              </li>
            )
          })}
        </ul>
      </section>

      <section className="tarjeta">
        <h3 className="titulo-seccion"><Scale size={20} />Mi peso</h3>
        <GraficoPeso pesos={p.pesos} />
      </section>

      <section className="tarjeta">
        <h3 className="titulo-seccion"><Award size={20} />Logros ({obtenidos} de {p.logros.length})</h3>
        <ul className="logros">
          {p.logros.map((l) => (
            <li key={l.codigo} className={l.obtenido_en ? 'obtenido' : ''}>
              <span className="medalla" aria-hidden="true"><Star /></span>
              <div>
                <span className="titulo">{l.nombre}</span>
                <span className="detalle">{l.descripcion}{l.obtenido_en && ` (${fechaCorta(l.obtenido_en)})`}</span>
              </div>
            </li>
          ))}
        </ul>
      </section>
    </>
  )
}

function GraficoPeso({ pesos }: { pesos: { fecha: string; peso_kg: number }[] }) {
  if (pesos.length === 0) return <p className="nota">Aún no hay registros de peso.</p>
  const primero = pesos[0]
  const ultimo = pesos[pesos.length - 1]
  const cambio = ultimo.peso_kg - primero.peso_kg
  if (pesos.length < 2) {
    return <p className="nota">Peso inicial: {decimal(primero.peso_kg)} kg ({fechaCorta(primero.fecha)}). Registre su peso cada semana para ver su evolución.</p>
  }
  const [ancho, alto, m] = [320, 140, 28]
  const valores = pesos.map((x) => x.peso_kg)
  const [min, max] = [Math.min(...valores) - 0.5, Math.max(...valores) + 0.5]
  const tiempos = pesos.map((x) => new Date(`${x.fecha}T12:00:00`).getTime())
  const [t0, t1] = [tiempos[0], tiempos[tiempos.length - 1]]
  const x = (t: number) => m + ((t - t0) / (t1 - t0 || 1)) * (ancho - 2 * m)
  const y = (v: number) => alto - m + 8 - ((v - min) / (max - min)) * (alto - 2 * m)
  const puntos = pesos.map((p, i) => `${x(tiempos[i])},${y(p.peso_kg)}`).join(' ')
  return (
    <>
      <svg viewBox={`0 0 ${ancho} ${alto}`} className="grafico" role="img"
        aria-label={`Peso de ${decimal(primero.peso_kg)} a ${decimal(ultimo.peso_kg)} kg`}>
        <defs>
          <linearGradient id="relleno-peso" x1="0" y1="0" x2="0" y2="1">
            <stop offset="0%" stopColor="#84b496" stopOpacity="0.35" />
            <stop offset="100%" stopColor="#84b496" stopOpacity="0" />
          </linearGradient>
        </defs>
        <polygon points={`${x(t0)},${alto - m + 8} ${puntos} ${x(t1)},${alto - m + 8}`} fill="url(#relleno-peso)" />
        <polyline points={puntos} fill="none" stroke="var(--verde)" strokeWidth="2.5" strokeLinejoin="round" strokeLinecap="round" />
        {pesos.map((p, i) => (
          <g key={p.fecha}>
            <circle cx={x(tiempos[i])} cy={y(p.peso_kg)} r="4.5" fill="#fff" stroke="var(--verde)" strokeWidth="2.5" />
            {(i === 0 || i === pesos.length - 1) && (
              <text x={x(tiempos[i])} y={y(p.peso_kg) - 9} textAnchor="middle" fontSize="11" fill="currentColor">{decimal(p.peso_kg)}</text>
            )}
          </g>
        ))}
        <text x={m} y={alto - 4} fontSize="10" fill="var(--gris)">{fechaCorta(primero.fecha)}</text>
        <text x={ancho - m} y={alto - 4} fontSize="10" fill="var(--gris)" textAnchor="end">{fechaCorta(ultimo.fecha)}</text>
      </svg>
      <p className="nota">
        {cambio < 0 ? `Ha bajado ${decimal(-cambio)} kg` : cambio > 0 ? `Ha subido ${decimal(cambio)} kg` : 'Su peso se mantiene'} desde el {fechaCorta(primero.fecha)}.
      </p>
    </>
  )
}

// HU08: catálogo de preparaciones con receta, porciones, nutrientes y costo actualizado.
import { ArrowLeft, ChevronRight, Clock3, Flame, Wallet } from 'lucide-react'
import { useEffect, useState } from 'react'
import { Link, useParams } from 'react-router-dom'
import { api, decimal, soles, type PreparacionDetalle, type PreparacionResumen } from '../api'
import { BurbujaComida } from '../iconos'

const TIPOS: [string, string][] = [
  ['desayuno', 'Desayuno'],
  ['almuerzo', 'Almuerzo'],
  ['cena', 'Cena'],
  ['refrigerio', 'Refrigerio'],
]

export function Recetas() {
  const [tipo, setTipo] = useState('almuerzo')
  const [lista, setLista] = useState<PreparacionResumen[] | null>(null)
  const [error, setError] = useState('')

  useEffect(() => {
    setLista(null)
    api<PreparacionResumen[]>(`/preparaciones?tipo=${tipo}`).then(setLista).catch((e) => setError(e.message))
  }, [tipo])

  return (
    <section className="tarjeta">
      <div>
        <span className="ceja">Catálogo de preparaciones peruanas</span>
        <h2>Recetas</h2>
      </div>
      <div className="pestanas" role="tablist">
        {TIPOS.map(([valor, texto]) => (
          <button key={valor} role="tab" aria-selected={tipo === valor} className={tipo === valor ? '' : 'secundario'}
            onClick={() => setTipo(valor)}>{texto}</button>
        ))}
      </div>
      {error && <p className="error">{error}</p>}
      {!lista && !error && <p className="nota">Cargando…</p>}
      {lista && lista.length === 0 && (
        <p className="nota">Aún no hay recetas de este tipo. El catálogo lo carga el equipo con la revisión del nutricionista.</p>
      )}
      <ul className="lista">
        {lista?.map((p) => (
          <li key={p.id}>
            <Link to={`/recetas/${p.id}`} className="item">
              <BurbujaComida tipo={tipo} />
              <span className="cuerpo">
                <span className="titulo">{p.nombre}</span>
                <span className="etiquetas">
                  <span className="etiqueta"><Flame />{p.energia_kcal} kcal</span>
                  <span className="etiqueta"><Wallet />{p.costo_porcion !== null ? `${soles(p.costo_porcion)} por porción` : 'precio pendiente'}</span>
                </span>
              </span>
              <ChevronRight className="flecha" />
            </Link>
          </li>
        ))}
      </ul>
    </section>
  )
}

export function Receta() {
  const { id } = useParams()
  const [p, setP] = useState<PreparacionDetalle | null>(null)
  const [error, setError] = useState('')

  useEffect(() => {
    api<PreparacionDetalle>(`/preparaciones/${id}`).then(setP).catch((e) => setError(e.message))
  }, [id])

  if (error) return <section className="tarjeta aviso"><p>{error}</p></section>
  if (!p) return <p className="nota">Cargando…</p>

  return (
    <section className="tarjeta">
      <Link to="/recetas" className="volver"><ArrowLeft />Recetas</Link>
      <div>
        <span className="ceja">Receta para 1 porción{p.tiempo_min ? ` · ${p.tiempo_min} min` : ''}</span>
        <h2>{p.nombre}</h2>
      </div>
      <dl className="cifras">
        <div><dt>Energía</dt><dd>{p.energia_kcal} kcal</dd></div>
        <div><dt>Costo por porción</dt><dd>{p.costo_porcion !== null ? soles(p.costo_porcion) : 'pendiente'}</dd></div>
        <div><dt>Proteínas</dt><dd>{decimal(p.proteinas_g)} g</dd></div>
        <div><dt>Grasas</dt><dd>{decimal(p.grasas_g)} g</dd></div>
        <div><dt>Carbohidratos</dt><dd>{decimal(p.carbohidratos_g)} g</dd></div>
        <div><dt>Frutas y verduras</dt><dd>{decimal(p.porciones_fruta_verdura)} porciones</dd></div>
      </dl>
      <h3>Ingredientes</h3>
      <ul className="macros">
        {p.ingredientes.map((i) => (
          <li key={i.alimento}>
            <span>{i.alimento} · {Math.round(i.cantidad_g)} g</span>
            <span>{i.costo !== null ? soles(i.costo) : '—'}</span>
          </li>
        ))}
      </ul>
      {p.sin_precio.length > 0 && <p className="aviso-texto">Sin precio vigente: {p.sin_precio.join(', ')}.</p>}
      <h3 className="titulo-seccion"><Clock3 size={19} />Preparación</h3>
      <ol className="pasos">{p.pasos.map((paso) => <li key={paso}>{paso}</li>)}</ol>
      <p className="nota">Precios del SISAP (MIDAGRI), mercados de Lima.</p>
    </section>
  )
}

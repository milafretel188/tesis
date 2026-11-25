// HU07: estado de la extracción de precios. HU06: vincular productos del SISAP con las Tablas.
// HU19: indicadores y exportación anonimizada (solo investigador).
import { Database, Download, Link2, RefreshCw } from 'lucide-react'
import { useCallback, useEffect, useState, type FormEvent } from 'react'
import { api, descargar, soles, type Alimento, type EstadoPrecios, type Indicadores, type ProductoSinVinculo, type Usuario } from '../api'

const fechaHora = (iso: string) =>
  new Date(iso).toLocaleString('es-PE', { dateStyle: 'short', timeStyle: 'short', timeZone: 'America/Lima' })

export function Admin({ usuario }: { usuario: Usuario }) {
  const [estado, setEstado] = useState<EstadoPrecios | null>(null)
  const [pendientes, setPendientes] = useState<ProductoSinVinculo[]>([])
  const [mensaje, setMensaje] = useState('')

  const cargar = useCallback(() => {
    api<EstadoPrecios>('/admin/estado-precios').then(setEstado).catch((e) => setMensaje(e.message))
    api<ProductoSinVinculo[]>('/admin/productos-sin-vinculo').then(setPendientes).catch(() => {})
  }, [])
  useEffect(cargar, [cargar])

  async function actualizar() {
    const r = await api<{ mensaje: string }>('/admin/precios/actualizar', { metodo: 'POST' })
    setMensaje(r.mensaje)
  }

  return (
    <>
      {usuario.rol === 'investigador' && <DatosEstudio />}
      <section className="tarjeta">
        <div>
          <span className="ceja">Administración · HU05 y HU07</span>
          <h2>Precios del SISAP</h2>
        </div>
        {estado?.alerta && <p className="aviso-texto" role="alert">{estado.alerta}</p>}
        <p>Última fecha con precios: <strong>{estado?.ultima_fecha ?? '—'}</strong></p>
        {usuario.rol === 'admin' && <button onClick={actualizar}><RefreshCw />Actualizar ahora</button>}
        {mensaje && <p className="nota">{mensaje}</p>}
        <h3>Últimas extracciones</h3>
        <div className="tabla">
          <table>
            <thead><tr><th>Inicio</th><th>Estado</th><th>Nuevos</th><th>Errores</th></tr></thead>
            <tbody>
              {estado?.corridas.map((c) => (
                <tr key={c.id}>
                  <td>{fechaHora(c.inicio)}</td>
                  <td><span className={`chip-estado estado-${c.estado.replace(' ', '-')}`}>{c.estado}</span></td>
                  <td>{c.registros_nuevos}</td>
                  <td>{c.errores ?? ''}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>
      <section className="tarjeta">
        <h3 className="titulo-seccion"><Link2 size={20} />Productos sin vincular ({pendientes.length})</h3>
        <p className="nota">Asigne a cada producto del SISAP el alimento de las Tablas peruanas de composición.</p>
        <ul className="lista compacta">
          {pendientes.slice(0, 50).map((p) => (
            <Vinculo key={p.producto} producto={p} puedeEditar={usuario.rol === 'admin'} alGuardar={cargar} />
          ))}
        </ul>
      </section>
    </>
  )
}

function Vinculo({ producto, puedeEditar, alGuardar }: { producto: ProductoSinVinculo; puedeEditar: boolean; alGuardar: () => void }) {
  const [abierto, setAbierto] = useState(false)
  const [busqueda, setBusqueda] = useState('')
  const [opciones, setOpciones] = useState<Alimento[]>([])
  const [codigo, setCodigo] = useState('')
  const [kg, setKg] = useState('1')
  const [error, setError] = useState('')

  useEffect(() => {
    if (!abierto) return
    const id = setTimeout(() => api<Alimento[]>(`/admin/alimentos?q=${encodeURIComponent(busqueda)}`).then(setOpciones), 250)
    return () => clearTimeout(id)
  }, [busqueda, abierto])

  async function guardar(e: FormEvent) {
    e.preventDefault()
    try {
      await api('/admin/equivalencias', {
        metodo: 'PUT',
        cuerpo: { producto_sisap: producto.producto, alimento_codigo: codigo, kg_por_unidad: Number(kg.replace(',', '.')) },
      })
      alGuardar()
    } catch (err) {
      setError((err as Error).message)
    }
  }

  return (
    <li>
      <div className="fila-lista">
        <span>
          <span className="titulo">{producto.producto}</span>
          <span className="detalle">{soles(producto.ultimo_precio)}{producto.unidad ? ` / ${producto.unidad}` : ''} · {producto.fuentes.join(', ')}</span>
        </span>
        {puedeEditar && !abierto && <button className="secundario chico" onClick={() => setAbierto(true)}><Link2 />Vincular</button>}
      </div>
      {abierto && (
        <form className="vinculo" onSubmit={guardar}>
          <input placeholder="Buscar alimento" value={busqueda} onChange={(e) => setBusqueda(e.target.value)} />
          <select required value={codigo} onChange={(e) => setCodigo(e.target.value)}>
            <option value="" disabled>{opciones.length ? 'Elija el alimento' : 'Sin resultados'}</option>
            {opciones.map((a) => <option key={a.codigo} value={a.codigo}>{a.nombre} ({a.codigo})</option>)}
          </select>
          <label>Kg por unidad de venta<input value={kg} onChange={(e) => setKg(e.target.value)} inputMode="decimal" /></label>
          {error && <p className="error">{error}</p>}
          <button disabled={!codigo}>Guardar</button>
        </form>
      )}
    </li>
  )
}

const porcentaje = (v: number | null) => (v === null ? '—' : `${v.toFixed(1).replace('.', ',')}\u00a0%`)

function DatosEstudio() {
  const [ind, setInd] = useState<Indicadores | null>(null)
  const [error, setError] = useState('')
  useEffect(() => {
    api<Indicadores>('/investigacion/indicadores').then(setInd).catch((e) => setError(e.message))
  }, [])

  async function exportar() {
    setError('')
    try {
      await descargar('/investigacion/exportacion.csv', `datos_estudio_${new Date().toISOString().slice(0, 10)}.csv`)
    } catch (e) {
      setError((e as Error).message)
    }
  }

  return (
    <section className="tarjeta">
      <div className="cabecera-tarjeta">
        <div>
          <span className="ceja">Investigación · HU19</span>
          <h2>Datos del estudio</h2>
        </div>
        <span className="burbuja"><Database /></span>
      </div>
      {error && <p className="error" role="alert">{error}</p>}
      {ind && (
        <>
          <p className="nota">
            {ind.participantes} {ind.participantes === 1 ? 'participante' : 'participantes'} con plan de {ind.usuarios_registrados} {ind.usuarios_registrados === 1 ? 'registrado' : 'registrados'} · {ind.planes_generados} {ind.planes_generados === 1 ? 'plan' : 'planes'} · hasta la semana {ind.semana_maxima}
          </p>
          <dl className="cifras indicadores">
            <div><dt>X1.1 Planes que cumplen los requerimientos</dt><dd>{porcentaje(ind.x1_1)}</dd></div>
            <div><dt>X2.1 Planes dentro del presupuesto</dt><dd>{porcentaje(ind.x1_2)}</dd></div>
            <div><dt>Costo diario promedio de los planes</dt><dd>{ind.x1_3 === null ? '—' : soles(ind.x1_3)}</dd></div>
            <div><dt>X3.1 Adherencia al plan (comidas cumplidas)</dt><dd>{porcentaje(ind.x2_1)}</dd></div>
            <div><dt>Activos en la semana 2 (final)</dt><dd>{ind.x2_2 === null ? 'Aún nadie llega' : porcentaje(ind.x2_2)}</dd></div>
          </dl>
          {ind.alertas.length > 0 && (
            <>
              <h3>Alertas por pérdida rápida</h3>
              <p className="nota">Participantes que recibieron la recomendación de consultar a un profesional.</p>
              <ul className="macros">
                {ind.alertas.map((a) => <li key={`${a.codigo}-${a.fecha}`}><span>{a.codigo}</span><span>{a.fecha}</span></li>)}
              </ul>
            </>
          )}
        </>
      )}
      <button onClick={exportar}><Download />Descargar datos anonimizados (CSV)</button>
      <p className="nota">Una fila por participante y semana, con su código; sin correo ni datos personales.</p>
    </section>
  )
}

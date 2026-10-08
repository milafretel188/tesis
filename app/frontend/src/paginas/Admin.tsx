// HU07: estado de la extracción de precios. HU06: vincular productos del SISAP con las Tablas.
import { useCallback, useEffect, useState, type FormEvent } from 'react'
import { api, soles, type Alimento, type EstadoPrecios, type ProductoSinVinculo, type Usuario } from '../api'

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
      <section className="tarjeta">
        <h2>Precios del SISAP</h2>
        {estado?.alerta && <p className="aviso-texto" role="alert">{estado.alerta}</p>}
        <p>Última fecha con precios: <strong>{estado?.ultima_fecha ?? '—'}</strong></p>
        {usuario.rol === 'admin' && <button onClick={actualizar}>Actualizar ahora</button>}
        {mensaje && <p className="nota">{mensaje}</p>}
        <h3>Últimas extracciones</h3>
        <div className="tabla">
          <table>
            <thead><tr><th>Inicio</th><th>Estado</th><th>Nuevos</th><th>Errores</th></tr></thead>
            <tbody>
              {estado?.corridas.map((c) => (
                <tr key={c.id}>
                  <td>{fechaHora(c.inicio)}</td>
                  <td className={`estado-${c.estado.replace(' ', '-')}`}>{c.estado}</td>
                  <td>{c.registros_nuevos}</td>
                  <td>{c.errores ?? ''}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>
      <section className="tarjeta">
        <h2>Productos sin vincular ({pendientes.length})</h2>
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
        {puedeEditar && !abierto && <button className="secundario chico" onClick={() => setAbierto(true)}>Vincular</button>}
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

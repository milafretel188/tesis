// HU12: plan «si [momento], entonces [comida]» de cada comida. HU14: recordatorios en ese momento.
import { Bell, BellOff, Send } from 'lucide-react'
import { useEffect, useState } from 'react'
import { api, COMIDAS, type Momento } from '../api'
import { BurbujaComida } from '../iconos'
import { activarPush, desactivarPush, estadoPush, type EstadoPush } from '../push'

const OTRO = '__otro__'
type Fila = { tipo_comida: string; opcion: string; texto: string; hora: string; recordatorio: boolean }
type Configuracion = { disponible: boolean; clave_publica: string | null; dispositivos: number }

export function Rutina() {
  const [opciones, setOpciones] = useState<Record<string, string[]>>({})
  const [filas, setFilas] = useState<Fila[]>([])
  const [mensaje, setMensaje] = useState('')
  const [error, setError] = useState('')
  const [guardando, setGuardando] = useState(false)

  useEffect(() => {
    api<{ opciones: Record<string, string[]>; momentos: Momento[] }>('/habitos/momentos')
      .then(({ opciones, momentos }) => {
        setOpciones(opciones)
        setFilas(momentos.map((m) => {
          const propia = m.momento !== null && !opciones[m.tipo_comida].includes(m.momento)
          return {
            tipo_comida: m.tipo_comida,
            opcion: m.momento === null ? '' : propia ? OTRO : m.momento,
            texto: propia ? m.momento ?? '' : '',
            hora: m.hora,
            recordatorio: m.definido ? m.recordatorio : true,
          }
        }))
      })
      .catch((e) => setError(e.message))
  }, [])

  const cambiar = (i: number, cambios: Partial<Fila>) => setFilas((fs) => fs.map((f, k) => (k === i ? { ...f, ...cambios } : f)))

  async function guardar(e: React.FormEvent) {
    e.preventDefault()
    setGuardando(true)
    setMensaje('')
    setError('')
    try {
      const datos = filas
        .filter((f) => f.opcion && (f.opcion !== OTRO || f.texto.trim()))
        .map((f) => ({ tipo_comida: f.tipo_comida, momento: f.opcion === OTRO ? f.texto.trim() : f.opcion, hora: f.hora, recordatorio: f.recordatorio }))
      const r = await api<{ logros_nuevos: string[] }>('/habitos/momentos', { metodo: 'PUT', cuerpo: datos })
      setMensaje(`Rutina guardada.${r.logros_nuevos.length ? ` ¡Nuevo logro: ${r.logros_nuevos.join(', ')}!` : ''}`)
    } catch (err) {
      setError((err as Error).message)
    } finally {
      setGuardando(false)
    }
  }

  return (
    <>
      <form className="tarjeta" onSubmit={guardar}>
        <div>
          <span className="ceja">Planificación «si–entonces»</span>
          <h2>Mi rutina</h2>
        </div>
        <p className="nota">
          Elija en qué momento de su día hará cada comida. Unir la comida a algo que ya hace todos los días ayuda a que se vuelva costumbre.
        </p>
        {filas.map((f, i) => (
          <fieldset key={f.tipo_comida} className="momento">
            <legend><BurbujaComida tipo={f.tipo_comida} />{COMIDAS[f.tipo_comida]}</legend>
            <label>
              Si…
              <select value={f.opcion} onChange={(e) => cambiar(i, { opcion: e.target.value })}>
                <option value="">Elegir un momento</option>
                {(opciones[f.tipo_comida] ?? []).map((o) => <option key={o} value={o}>{o}</option>)}
                <option value={OTRO}>Otro momento (escribirlo)</option>
              </select>
            </label>
            {f.opcion === OTRO && (
              <label>
                Mi momento
                <input value={f.texto} maxLength={120} placeholder="Por ejemplo: al volver de recoger a mi hija"
                  onChange={(e) => cambiar(i, { texto: e.target.value })} />
              </label>
            )}
            <p className="nota">…entonces como mi {COMIDAS[f.tipo_comida].toLowerCase()} del plan.</p>
            <div className="fila">
              <label>
                Hora aproximada
                <input type="time" value={f.hora} required onChange={(e) => cambiar(i, { hora: e.target.value })} />
              </label>
              <label className="casilla alineada">
                <input type="checkbox" checked={f.recordatorio} onChange={(e) => cambiar(i, { recordatorio: e.target.checked })} />
                Recordármelo
              </label>
            </div>
          </fieldset>
        ))}
        {error && <p className="error" role="alert">{error}</p>}
        {mensaje && <p className="estado-ok" role="status">{mensaje}</p>}
        <button type="submit" disabled={guardando || filas.length === 0}>{guardando ? 'Guardando…' : 'Guardar mi rutina'}</button>
      </form>
      <Notificaciones />
    </>
  )
}

const TEXTO_ESTADO: Record<EstadoPush, string> = {
  'sin-soporte': 'Este navegador no permite notificaciones. En iPhone, primero agregue la aplicación a la pantalla de inicio (Compartir → Agregar a inicio) y ábrala desde allí.',
  'sin-servidor': 'Las notificaciones aún no están disponibles. Mientras tanto, verá sus comidas del día en la pantalla «Hoy».',
  bloqueado: 'Las notificaciones están bloqueadas para este sitio. Puede permitirlas en la configuración del navegador.',
  activo: 'Los recordatorios están activos en este dispositivo.',
  inactivo: 'Los recordatorios están desactivados en este dispositivo.',
}

function Notificaciones() {
  const [config, setConfig] = useState<Configuracion | null>(null)
  const [estado, setEstado] = useState<EstadoPush | null>(null)
  const [aviso, setAviso] = useState('')
  const [ocupado, setOcupado] = useState(false)

  useEffect(() => {
    api<Configuracion>('/recordatorios/configuracion')
      .then(async (c) => {
        setConfig(c)
        setEstado(await estadoPush(c.disponible))
      })
      .catch((e) => setAviso(e.message))
  }, [])

  async function accion(f: () => Promise<EstadoPush>) {
    setOcupado(true)
    setAviso('')
    try {
      setEstado(await f())
    } catch (e) {
      setAviso((e as Error).message)
    } finally {
      setOcupado(false)
    }
  }

  async function probar() {
    setAviso('')
    try {
      await api('/recordatorios/prueba', { metodo: 'POST' })
      setAviso('Notificación de prueba enviada.')
    } catch (e) {
      setAviso((e as Error).message)
    }
  }

  return (
    <section className="tarjeta">
      <h3 className="titulo-seccion"><Bell size={20} />Recordatorios en este dispositivo</h3>
      {estado && <p className="nota">{TEXTO_ESTADO[estado]}</p>}
      {estado === 'inactivo' && config?.clave_publica && (
        <button disabled={ocupado} onClick={() => accion(() => activarPush(config.clave_publica!))}><Bell />Activar recordatorios</button>
      )}
      {estado === 'activo' && (
        <div className="acciones">
          <button className="secundario" disabled={ocupado} onClick={probar}><Send />Enviar una prueba</button>
          <button className="secundario" disabled={ocupado} onClick={() => accion(desactivarPush)}><BellOff />Desactivar</button>
        </div>
      )}
      {aviso && <p className="nota" role="status">{aviso}</p>}
    </section>
  )
}

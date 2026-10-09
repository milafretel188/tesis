// HU13: registro de un toque de las comidas y del peso semanal, con la frase «si-entonces» de HU12,
// la racha (HU15) y el mensaje de reenganche (HU14).
import { useCallback, useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { api, COMIDAS, decimal, ErrorApi, fechaCorta, fechaLarga, type Alerta, type DiaHoy, type EstadoPeso, type Hoy as DatosHoy } from '../api'
import { AlertasSalud, ResumenSemanal } from './Semana'

type Respuesta = { racha: number; logros_nuevos: string[] }

// La frase completa (con el plato) va en el recordatorio; aquí el plato ya se ve como título
const siEntonces = (momento: string, tipo: string) =>
  `Si ${momento.charAt(0).toLowerCase()}${momento.slice(1)}, entonces ${COMIDAS[tipo].toLowerCase()}.`

export function Hoy() {
  const [datos, setDatos] = useState<DatosHoy | null>(null)
  const [error, setError] = useState('')
  const [ocupado, setOcupado] = useState('')
  const [logros, setLogros] = useState<string[]>([])
  const [alertaNueva, setAlertaNueva] = useState<Alerta | null>(null)

  const cargar = useCallback(() => {
    api<DatosHoy>('/habitos/hoy').then(setDatos).catch((e) => setError(e.message))
  }, [])
  useEffect(cargar, [cargar])

  async function marcar(fecha: string, tipo: string, cumplida: boolean) {
    setOcupado(`${fecha}-${tipo}`)
    setError('')
    try {
      if (cumplida) {
        await api(`/habitos/registros/${fecha}/${tipo}`, { metodo: 'DELETE' })
      } else {
        const r = await api<Respuesta>('/habitos/registros', { metodo: 'POST', cuerpo: { fecha, tipo_comida: tipo } })
        if (r.logros_nuevos.length) setLogros(r.logros_nuevos)
      }
      cargar()
    } catch (e) {
      setError((e as Error).message)
    } finally {
      setOcupado('')
    }
  }

  if (!datos) return error ? <p className="error">{error}</p> : <p className="nota">Cargando…</p>

  const [hoy, ayer] = [datos.dias.find((d) => d.etiqueta === 'Hoy'), datos.dias.find((d) => d.etiqueta === 'Ayer')]
  return (
    <>
      <AlertasSalud nueva={alertaNueva} />
      {logros.length > 0 && (
        <section className="tarjeta logro-nuevo" role="status">
          <p><strong>¡Nuevo logro!</strong> {logros.join(' · ')}</p>
          <div className="acciones">
            <Link to="/progreso" className="boton">Ver mis logros</Link>
            <button className="secundario" onClick={() => setLogros([])}>Cerrar</button>
          </div>
        </section>
      )}
      {datos.reenganche && (
        <section className="tarjeta aviso" role="status">
          <h3>¿Retomamos?</h3>
          <p>{datos.reenganche}</p>
        </section>
      )}
      <section className="tarjeta">
        <div className="fila-lista">
          <h2>Hoy</h2>
          <Link to="/progreso" className="racha" aria-label={`Racha de ${datos.racha} días`}>
            <strong>{datos.racha}</strong> {datos.racha === 1 ? 'día' : 'días'} de racha
          </Link>
        </div>
        <p className="nota primera-mayuscula">{fechaLarga(datos.fecha)}</p>
        {error && <p className="error" role="alert">{error}</p>}
        {!hoy && (
          <p>No tiene un plan para hoy. <Link to="/plan">Genere su plan de esta semana</Link>.</p>
        )}
        {hoy && !datos.rutina_definida && (
          <p className="sugerencia">
            Asocie cada comida a un momento de su día para que se vuelva costumbre. <Link to="/rutina">Definir mi rutina</Link>
          </p>
        )}
        {hoy && <ListaComidas dia={hoy} ocupado={ocupado} marcar={marcar} />}
      </section>
      <ResumenSemanal />
      {ayer && ayer.cumplidas < ayer.planificadas && (
        <section className="tarjeta">
          <details>
            <summary>¿Olvidó registrar algo de ayer? ({ayer.cumplidas} de {ayer.planificadas})</summary>
            <ListaComidas dia={ayer} ocupado={ocupado} marcar={marcar} />
          </details>
        </section>
      )}
      <PesoSemanal estado={datos.peso} alGuardar={(l, alerta) => { if (l.length) setLogros(l); setAlertaNueva(alerta); cargar() }} />
    </>
  )
}

function ListaComidas({ dia, ocupado, marcar }: {
  dia: DiaHoy
  ocupado: string
  marcar: (fecha: string, tipo: string, cumplida: boolean) => void
}) {
  return (
    <ul className="lista registro">
      {dia.comidas.map((c) => {
        const clave = `${dia.fecha}-${c.tipo_comida}`
        return (
          <li key={c.tipo_comida} className={c.cumplida ? 'cumplida' : ''}>
            <div>
              <span className="detalle">{c.hora} · {COMIDAS[c.tipo_comida]}</span>
              <Link to={`/recetas/${c.preparacion_id}`} className="titulo">{c.preparacion}</Link>
              {c.momento && <span className="detalle si-entonces">{siEntonces(c.momento, c.tipo_comida)}</span>}
            </div>
            {c.cumplida ? (
              c.puede_deshacer ? (
                <button className="marca-hecho hecho" disabled={ocupado === clave} aria-pressed="true"
                  aria-label={`${COMIDAS[c.tipo_comida]} cumplido. Tocar para deshacer`} onClick={() => marcar(dia.fecha, c.tipo_comida, true)}>
                  ✓
                </button>
              ) : <span className="marca-hecho hecho" aria-label="Cumplido">✓</span>
            ) : (
              <button className="marca-hecho" disabled={ocupado === clave} aria-pressed="false"
                aria-label={`Marcar ${COMIDAS[c.tipo_comida].toLowerCase()} como cumplido`} onClick={() => marcar(dia.fecha, c.tipo_comida, false)}>
                Hecho
              </button>
            )}
          </li>
        )
      })}
    </ul>
  )
}

function PesoSemanal({ estado, alGuardar }: { estado: EstadoPeso; alGuardar: (logros: string[], alerta: Alerta | null) => void }) {
  const [peso, setPeso] = useState('')
  const [confirmar, setConfirmar] = useState('')
  const [error, setError] = useState('')

  async function guardar(confirmado: boolean) {
    setError('')
    try {
      const r = await api<{ logros_nuevos: string[]; alerta: Alerta | null }>('/habitos/peso', {
        metodo: 'POST', cuerpo: { peso_kg: Number(peso.replace(',', '.')), confirmar: confirmado },
      })
      setPeso('')
      setConfirmar('')
      alGuardar(r.logros_nuevos, r.alerta)
    } catch (e) {
      if (e instanceof ErrorApi && e.estado === 409) setConfirmar(e.message)
      else setError((e as Error).message)
    }
  }

  if (!estado.toca_registrar) {
    return (
      <p className="nota centrada">
        Peso registrado: {estado.ultimo_kg !== null ? `${decimal(estado.ultimo_kg)} kg` : '—'}
        {estado.fecha && ` (${fechaCorta(estado.fecha)})`}. Próximo registro: {fechaCorta(estado.proximo)}.
      </p>
    )
  }
  return (
    <section className="tarjeta">
      <h3>Peso de esta semana</h3>
      <p className="nota">Pésese en ayunas, sin zapatos y a la misma hora que la vez anterior.</p>
      <form className="fila-lista" onSubmit={(e) => { e.preventDefault(); guardar(false) }}>
        <label className="crece">
          <span className="oculto">Peso en kilos</span>
          <input inputMode="decimal" placeholder="Peso en kg" value={peso} required pattern="\d{2,3}([.,]\d)?"
            onChange={(e) => { setPeso(e.target.value); setConfirmar('') }} />
        </label>
        <button type="submit">Guardar</button>
      </form>
      {confirmar && (
        <div className="sugerencia" role="alert">
          <p>{confirmar}</p>
          <div className="acciones">
            <button onClick={() => guardar(true)}>Sí, es correcto</button>
            <button className="secundario" onClick={() => setConfirmar('')}>Corregir</button>
          </div>
        </div>
      )}
      {error && <p className="error" role="alert">{error}</p>}
    </section>
  )
}

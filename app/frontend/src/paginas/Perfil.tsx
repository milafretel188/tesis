// HU03: perfil y presupuesto diario.
import { useEffect, useState, type FormEvent } from 'react'
import { useNavigate } from 'react-router-dom'
import { api, ErrorApi, type Perfil as DatosPerfil } from '../api'

const NIVELES: [string, string][] = [
  ['sedentario', 'Sedentario: paso la mayor parte del día sentado(a)'],
  ['ligero', 'Ligero: camino o hago tareas de pie parte del día'],
  ['activo', 'Activo: trabajo físico o ejercicio casi todos los días'],
  ['vigoroso', 'Vigoroso: trabajo físico intenso o entrenamiento diario'],
]

const VACIO: DatosPerfil = {
  edad: 0, sexo: 'F', peso_kg: 0, talla_cm: 0, nivel_actividad: 'sedentario', distrito: '',
  presupuesto_diario: 0, preferencias: [], alergias: [],
}

const lista = (texto: string) => texto.split(',').map((t) => t.trim()).filter(Boolean)

export function Perfil() {
  const navegar = useNavigate()
  const [p, setP] = useState<DatosPerfil>(VACIO)
  const [distritos, setDistritos] = useState<string[]>([])
  const [alergias, setAlergias] = useState('')
  const [preferencias, setPreferencias] = useState('')
  const [error, setError] = useState('')
  const [aviso, setAviso] = useState<string | null>(null)

  useEffect(() => {
    api<string[]>('/distritos').then(setDistritos)
    api<DatosPerfil>('/perfil')
      .then((r) => {
        setP(r)
        setAlergias(r.alergias.join(', '))
        setPreferencias(r.preferencias.join(', '))
      })
      .catch((e) => { if (!(e instanceof ErrorApi && e.estado === 404)) setError(e.message) })
  }, [])

  const num = (campo: keyof DatosPerfil) => (e: { target: { value: string } }) =>
    setP({ ...p, [campo]: e.target.value === '' ? 0 : Number(e.target.value) })

  async function enviar(e: FormEvent) {
    e.preventDefault()
    setError('')
    try {
      const r = await api<DatosPerfil>('/perfil', {
        metodo: 'PUT',
        cuerpo: { ...p, alergias: lista(alergias), preferencias: lista(preferencias) },
      })
      if (r.aviso_imc) setAviso(r.aviso_imc)
      else navegar('/meta')
    } catch (err) {
      setError((err as Error).message)
    }
  }

  return (
    <form className="tarjeta" onSubmit={enviar}>
      <div>
        <span className="ceja">Perfil y presupuesto</span>
        <h2>Mis datos</h2>
      </div>
      <CodigoParticipante />
      <div className="fila">
        <label>Edad<input type="number" min={18} max={59} required value={p.edad || ''} onChange={num('edad')} /></label>
        <label>Sexo
          <select value={p.sexo} onChange={(e) => setP({ ...p, sexo: e.target.value as 'M' | 'F' })}>
            <option value="F">Mujer</option>
            <option value="M">Hombre</option>
          </select>
        </label>
      </div>
      <div className="fila">
        <label>Peso (kg)<input type="number" step="0.1" min={35} max={250} required value={p.peso_kg || ''} onChange={num('peso_kg')} /></label>
        <label>Talla (cm)<input type="number" step="0.5" min={130} max={210} required value={p.talla_cm || ''} onChange={num('talla_cm')} /></label>
      </div>
      <label>Nivel de actividad habitual
        <select value={p.nivel_actividad} onChange={(e) => setP({ ...p, nivel_actividad: e.target.value })}>
          {NIVELES.map(([valor, texto]) => <option key={valor} value={valor}>{texto}</option>)}
        </select>
      </label>
      <label>Distrito donde vive
        <select required value={p.distrito} onChange={(e) => setP({ ...p, distrito: e.target.value })}>
          <option value="" disabled>Elija su distrito</option>
          {distritos.map((d) => <option key={d}>{d}</option>)}
        </select>
      </label>
      <label>Presupuesto diario para comida (S/)
        <input type="number" step="0.5" min={3} max={200} required value={p.presupuesto_diario || ''} onChange={num('presupuesto_diario')} />
      </label>
      <label>Alergias o alimentos que no puede comer (separados por comas)
        <input value={alergias} onChange={(e) => setAlergias(e.target.value)} placeholder="Ej.: maní, mariscos" />
      </label>
      <label>Alimentos que no le gustan (separados por comas)
        <input value={preferencias} onChange={(e) => setPreferencias(e.target.value)} placeholder="Ej.: hígado, betarraga" />
      </label>
      {aviso && <p className="aviso-texto" role="status">{aviso}</p>}
      {error && <p className="error" role="alert">{error}</p>}
      <button>{aviso ? 'Guardar de nuevo' : 'Guardar'}</button>
      {aviso && <button type="button" className="secundario" onClick={() => navegar('/meta')}>Continuar de todos modos</button>}
    </form>
  )
}

// HU19: código con el que el equipo identifica sus datos sin su nombre ni su correo
function CodigoParticipante() {
  const [codigo, setCodigo] = useState('')
  useEffect(() => {
    api<{ codigo: string }>('/auth/yo').then((u) => setCodigo(u.codigo)).catch(() => {})
  }, [])
  if (!codigo) return null
  return <p className="sugerencia">Su código de participante es <strong>{codigo}</strong>. Anótelo: lo usará en el cuestionario del estudio.</p>
}

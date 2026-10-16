// HU02: cribado inicial (SCOFF y condiciones clínicas). Si no es apto, no se genera el plan.
import { useState, type FormEvent } from 'react'
import { useNavigate } from 'react-router-dom'
import { api, type Cribado as ResultadoCribado } from '../api'

// Traducción de trabajo de los ítems del SCOFF (Morgan et al., 1999).
// Pendiente: reemplazar por la versión validada en español que se adjunte en el Anexo 4 de la tesis.
const PREGUNTAS_SCOFF = [
  '¿Se provoca el vómito porque se siente incómodamente lleno(a)?',
  '¿Le preocupa haber perdido el control sobre cuánto come?',
  '¿Ha perdido más de 6 kg en los últimos tres meses?',
  '¿Cree que está gordo(a) aunque otras personas le digan que está demasiado delgado(a)?',
  '¿Diría que la comida domina su vida?',
]

const CONDICIONES: [string, string][] = [
  ['embarazo_lactancia', 'Estoy embarazada o dando de lactar'],
  ['enfermedad_dieta_terapeutica', 'Tengo una enfermedad que requiere una dieta indicada por un profesional (por ejemplo, diabetes con insulina o enfermedad renal)'],
  ['tratamiento_bajar_peso', 'Recibo un tratamiento con medicamentos o cirugía para bajar de peso'],
  ['marcapasos_o_implante', 'Tengo marcapasos u otro dispositivo electrónico implantado'],
  ['otro_programa_peso', 'Participo en otro programa para bajar de peso'],
]

export function Cribado() {
  const navegar = useNavigate()
  const [scoff, setScoff] = useState<(boolean | null)[]>(Array(5).fill(null))
  const [condiciones, setCondiciones] = useState<Record<string, boolean>>({})
  const [resultado, setResultado] = useState<ResultadoCribado | null>(null)
  const [error, setError] = useState('')

  const completo = scoff.every((r) => r !== null)

  async function enviar(e: FormEvent) {
    e.preventDefault()
    setError('')
    try {
      const cuerpo = Object.fromEntries(CONDICIONES.map(([campo]) => [campo, condiciones[campo] ?? false]))
      const r = await api<ResultadoCribado>('/cribado', { metodo: 'POST', cuerpo: { scoff, ...cuerpo } })
      setResultado(r)
      if (r.apto) navegar('/perfil')
    } catch (err) {
      setError((err as Error).message)
    }
  }

  if (resultado && !resultado.apto) {
    return (
      <section className="tarjeta aviso">
        <span className="ceja">Cribado inicial</span>
        <h2>Gracias por responder</h2>
        <p>{resultado.mensaje}</p>
        <ul>{resultado.motivos.map((m) => <li key={m}>{m}</li>)}</ul>
      </section>
    )
  }

  return (
    <form className="tarjeta" onSubmit={enviar}>
      <div>
        <span className="ceja">Cribado inicial</span>
        <h2>Antes de empezar</h2>
      </div>
      <p className="nota">Estas preguntas nos ayudan a saber si la plataforma es segura para usted. Sus respuestas se guardan cifradas.</p>
      {PREGUNTAS_SCOFF.map((pregunta, i) => (
        <fieldset key={pregunta} className="si-no">
          <legend>{pregunta}</legend>
          {[true, false].map((valor) => (
            <label key={String(valor)} className="opcion">
              <input type="radio" name={`scoff${i}`} checked={scoff[i] === valor}
                onChange={() => setScoff(scoff.map((r, j) => (j === i ? valor : r)))} />
              {valor ? 'Sí' : 'No'}
            </label>
          ))}
        </fieldset>
      ))}
      <h3>Marque si alguna de estas situaciones le aplica</h3>
      {CONDICIONES.map(([campo, texto]) => (
        <label key={campo} className="casilla">
          <input type="checkbox" checked={condiciones[campo] ?? false}
            onChange={(e) => setCondiciones({ ...condiciones, [campo]: e.target.checked })} />
          {texto}
        </label>
      ))}
      {error && <p className="error" role="alert">{error}</p>}
      <button disabled={!completo}>Continuar</button>
    </form>
  )
}

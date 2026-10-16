// HU01: registro con consentimiento informado e inicio de sesión.
import { Lock, ShoppingBasket, Sprout, Store } from 'lucide-react'
import { useEffect, useState, type FormEvent } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { api, guardarToken } from '../api'

type Consentimiento = { version: string; texto: string }

function Bienvenida() {
  return (
    <section className="bienvenida">
      <h1>Coma mejor con lo que <em>cuesta en su mercado</em></h1>
      <p>Planes de comidas peruanas ajustados a su meta y a su presupuesto, con los precios de los mercados de Lima.</p>
      <ul className="ventajas">
        <li><ShoppingBasket />Precios reales del SISAP</li>
        <li><Store />Dónde comprar más barato</li>
        <li><Sprout />Hábitos que se sostienen</li>
      </ul>
    </section>
  )
}

export function Registro() {
  const navegar = useNavigate()
  const [consentimiento, setConsentimiento] = useState<Consentimiento | null>(null)
  const [email, setEmail] = useState('')
  const [clave, setClave] = useState('')
  const [acepta, setAcepta] = useState(false)
  const [error, setError] = useState('')
  const [enviando, setEnviando] = useState(false)

  useEffect(() => {
    api<Consentimiento>('/consentimiento').then(setConsentimiento).catch(() => setError('No se pudo cargar el consentimiento.'))
  }, [])

  async function enviar(e: FormEvent) {
    e.preventDefault()
    setError('')
    setEnviando(true)
    try {
      const r = await api<{ token: string }>('/auth/registro', {
        metodo: 'POST',
        cuerpo: { email, clave, acepta_consentimiento: acepta, version_consentimiento: consentimiento?.version },
      })
      guardarToken(r.token)
      navegar('/')
    } catch (err) {
      setError((err as Error).message)
    } finally {
      setEnviando(false)
    }
  }

  return (
    <>
      <Bienvenida />
      <form className="tarjeta" onSubmit={enviar}>
        <h2>Crear cuenta</h2>
        <label>
          Correo electrónico
          <input type="email" required autoComplete="email" value={email} onChange={(e) => setEmail(e.target.value)} />
        </label>
        <label>
          Contraseña (mínimo 8 caracteres)
          <input type="password" required minLength={8} autoComplete="new-password" value={clave}
            onChange={(e) => setClave(e.target.value)} />
        </label>
        <h3>Consentimiento informado</h3>
        <p className="consentimiento">{consentimiento?.texto ?? 'Cargando…'}</p>
        <label className="casilla">
          <input type="checkbox" checked={acepta} onChange={(e) => setAcepta(e.target.checked)} />
          He leído y acepto participar
        </label>
        {error && <p className="error" role="alert">{error}</p>}
        <button disabled={!acepta || !consentimiento || enviando}>{enviando ? 'Creando…' : 'Crear cuenta'}</button>
        <p className="nota">¿Ya tiene cuenta? <Link to="/ingreso">Ingresar</Link></p>
      </form>
    </>
  )
}

export function Ingreso() {
  const navegar = useNavigate()
  const [email, setEmail] = useState('')
  const [clave, setClave] = useState('')
  const [error, setError] = useState('')

  async function enviar(e: FormEvent) {
    e.preventDefault()
    setError('')
    try {
      const r = await api<{ token: string }>('/auth/login', { metodo: 'POST', cuerpo: { email, clave } })
      guardarToken(r.token)
      navegar('/')
    } catch (err) {
      setError((err as Error).message)
    }
  }

  return (
    <>
      <Bienvenida />
      <form className="tarjeta" onSubmit={enviar}>
        <h2>Ingresar</h2>
        <label>
          Correo electrónico
          <input type="email" required autoComplete="email" value={email} onChange={(e) => setEmail(e.target.value)} />
        </label>
        <label>
          Contraseña
          <input type="password" required autoComplete="current-password" value={clave}
            onChange={(e) => setClave(e.target.value)} />
        </label>
        {error && <p className="error" role="alert">{error}</p>}
        <button><Lock />Ingresar</button>
        <p className="nota">¿Es nuevo? <Link to="/registro">Crear cuenta</Link></p>
      </form>
    </>
  )
}

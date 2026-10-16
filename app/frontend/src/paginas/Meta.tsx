// HU04: meta calórica explicada.
import { CalendarDays, Target } from 'lucide-react'
import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { api, type Requerimientos } from '../api'

const NOMBRES: Record<string, string> = {
  proteinas: 'Proteínas',
  grasas: 'Grasas',
  carbohidratos: 'Carbohidratos',
}

// 1550 -> '1 550' (espacio fino como separador de miles, igual que en la tesis)
const kcal = (n: number) => Math.round(n).toString().replace(/\B(?=(\d{3})+(?!\d))/g, ' ')

export function Meta() {
  const [r, setR] = useState<Requerimientos | null>(null)
  const [error, setError] = useState('')

  useEffect(() => {
    api<Requerimientos>('/requerimientos').then(setR).catch((e) => setError(e.message))
  }, [])

  if (error) return <section className="tarjeta aviso"><p>{error}</p></section>
  if (!r) return <p className="nota">Calculando…</p>

  return (
    <section className="tarjeta">
      <div className="cabecera-tarjeta">
        <div>
          <span className="ceja">Meta energética</span>
          <h2>Mi meta diaria</h2>
        </div>
        <span className="burbuja"><Target /></span>
      </div>
      <p className="meta"><strong>{kcal(r.meta_kcal)}</strong> kcal al día</p>
      <p className="nota">{r.explicacion}</p>
      <dl className="cifras">
        <div><dt>En reposo</dt><dd>{kcal(r.tmr_kcal)} kcal</dd></div>
        <div><dt>Gasto diario</dt><dd>{kcal(r.get_kcal)} kcal</dd></div>
      </dl>
      <h3>Reparto recomendado por día</h3>
      <ul className="macros">
        {Object.entries(r.macronutrientes).map(([nombre, rango]) => (
          <li key={nombre}><span>{NOMBRES[nombre] ?? nombre}</span><span>{rango.minimo_g} a {rango.maximo_g} g</span></li>
        ))}
      </ul>
      <Link to="/plan" className="boton"><CalendarDays />Ver mi plan semanal</Link>
      <p className="nota"><Link to="/perfil">Editar mis datos</Link></p>
    </section>
  )
}

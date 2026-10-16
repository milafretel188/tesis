import { useCallback, useEffect, useState } from 'react'
import { CalendarDays, ChefHat, Clock, Leaf, LogOut, ShieldCheck, ShoppingBasket, Sun, Target, TrendingUp, UserRound } from 'lucide-react'
import { BrowserRouter, Link, Navigate, NavLink, Route, Routes, useLocation, useNavigate } from 'react-router-dom'
import { api, ErrorApi, guardarToken, leerToken, type Cribado as ResultadoCribado, type Usuario } from './api'
import { Ingreso, Registro } from './paginas/Acceso'
import { Admin } from './paginas/Admin'
import { Cribado } from './paginas/Cribado'
import { Hoy } from './paginas/Hoy'
import { Meta } from './paginas/Meta'
import { Perfil } from './paginas/Perfil'
import { ListaCompras, Plan } from './paginas/Plan'
import { Progreso } from './paginas/Progreso'
import { Receta, Recetas } from './paginas/Recetas'
import { Rutina } from './paginas/Rutina'

// Decide a dónde va el usuario según su avance: cribado -> perfil -> meta -> plan -> hoy.
function Inicio() {
  const navegar = useNavigate()
  useEffect(() => {
    if (!leerToken()) {
      navegar('/ingreso', { replace: true })
      return
    }
    api<ResultadoCribado>('/cribado')
      .then((c) => {
        if (!c.apto) return navegar('/cribado', { replace: true })
        return api('/perfil').then(() =>
          api('/planes/actual')
            .then(() => navegar('/hoy', { replace: true }))
            .catch(() => navegar('/meta', { replace: true })))
      })
      .catch((e) => {
        if (e instanceof ErrorApi && e.estado === 401) navegar('/ingreso', { replace: true })
        else if (e instanceof ErrorApi && e.estado === 404) {
          navegar(e.message.includes('cribado') ? '/cribado' : '/perfil', { replace: true })
        }
      })
  }, [navegar])
  return <p className="nota">Cargando…</p>
}

function Protegida({ children }: { children: React.ReactNode }) {
  return leerToken() ? children : <Navigate to="/ingreso" replace />
}

function Marco() {
  const navegar = useNavigate()
  const ubicacion = useLocation()
  const [usuario, setUsuario] = useState<Usuario | null>(null)

  // Se vuelve a consultar el usuario al cambiar de página (por ejemplo, después de ingresar)
  const cargarUsuario = useCallback(() => {
    if (!leerToken()) {
      setUsuario(null)
      return
    }
    api<Usuario>('/auth/yo').then(setUsuario).catch(() => setUsuario(null))
  }, [])
  useEffect(cargarUsuario, [cargarUsuario, ubicacion.pathname])

  const salir = () => {
    guardarToken(null)
    setUsuario(null)
    navegar('/ingreso')
  }
  const esEquipo = usuario?.rol === 'admin' || usuario?.rol === 'investigador'

  return (
    <>
      <header className="encabezado">
        <Link to="/" className="marca" aria-label="Inicio">
          <span className="marca-logo"><Leaf size={21} strokeWidth={2.2} /></span>
          <span className="marca-texto">
            <span className="marca-nombre">Orientación alimentaria</span>
            <span className="marca-lema">Precios de los mercados de Lima</span>
          </span>
        </Link>
        {usuario && <button className="enlace" onClick={salir}><LogOut size={16} />Salir</button>}
      </header>
      {usuario && (
        <nav className="navegacion">
          <NavLink to="/hoy"><Sun />Hoy</NavLink>
          <NavLink to="/plan"><CalendarDays />Mi plan</NavLink>
          <NavLink to="/compras"><ShoppingBasket />Compras</NavLink>
          <NavLink to="/progreso"><TrendingUp />Progreso</NavLink>
          <NavLink to="/rutina"><Clock />Mi rutina</NavLink>
          <NavLink to="/recetas"><ChefHat />Recetas</NavLink>
          <NavLink to="/meta"><Target />Mi meta</NavLink>
          <NavLink to="/perfil"><UserRound />Mis datos</NavLink>
          {esEquipo && <NavLink to="/admin"><ShieldCheck />Administración</NavLink>}
        </nav>
      )}
      <main className="contenedor">
        <Routes>
          <Route path="/" element={<Inicio />} />
          <Route path="/registro" element={<Registro />} />
          <Route path="/ingreso" element={<Ingreso />} />
          <Route path="/cribado" element={<Protegida><Cribado /></Protegida>} />
          <Route path="/perfil" element={<Protegida><Perfil /></Protegida>} />
          <Route path="/meta" element={<Protegida><Meta /></Protegida>} />
          <Route path="/hoy" element={<Protegida><Hoy /></Protegida>} />
          <Route path="/plan" element={<Protegida><Plan /></Protegida>} />
          <Route path="/progreso" element={<Protegida><Progreso /></Protegida>} />
          <Route path="/rutina" element={<Protegida><Rutina /></Protegida>} />
          <Route path="/compras" element={<Protegida><ListaCompras /></Protegida>} />
          <Route path="/recetas" element={<Protegida><Recetas /></Protegida>} />
          <Route path="/recetas/:id" element={<Protegida><Receta /></Protegida>} />
          <Route path="/admin" element={<Protegida>{esEquipo && usuario ? <Admin usuario={usuario} /> : <p className="nota">Sin acceso.</p>}</Protegida>} />
          <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>
      </main>
      <footer className="pie">
        Orientación alimentaria · Precios: SISAP (MIDAGRI) · No reemplaza la atención de un profesional de la salud.
      </footer>
    </>
  )
}

export default function App() {
  return (
    <BrowserRouter>
      <Marco />
    </BrowserRouter>
  )
}

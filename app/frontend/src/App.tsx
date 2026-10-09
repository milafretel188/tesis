import { useCallback, useEffect, useState } from 'react'
import { BrowserRouter, Navigate, NavLink, Route, Routes, useLocation, useNavigate } from 'react-router-dom'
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
        <span className="marca">Orientación alimentaria</span>
        {usuario && <button className="enlace" onClick={salir}>Salir</button>}
      </header>
      {usuario && (
        <nav className="navegacion">
          <NavLink to="/hoy">Hoy</NavLink>
          <NavLink to="/plan">Mi plan</NavLink>
          <NavLink to="/compras">Compras</NavLink>
          <NavLink to="/progreso">Progreso</NavLink>
          <NavLink to="/rutina">Mi rutina</NavLink>
          <NavLink to="/recetas">Recetas</NavLink>
          <NavLink to="/meta">Mi meta</NavLink>
          <NavLink to="/perfil">Mis datos</NavLink>
          {esEquipo && <NavLink to="/admin">Administración</NavLink>}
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

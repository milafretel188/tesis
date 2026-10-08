// Cliente de la API: agrega el token de sesión y convierte los errores en mensajes legibles.

const CLAVE_TOKEN = 'sesion'

export function leerToken(): string | null {
  try {
    return localStorage.getItem(CLAVE_TOKEN)
  } catch {
    return null
  }
}

export function guardarToken(token: string | null) {
  try {
    if (token) localStorage.setItem(CLAVE_TOKEN, token)
    else localStorage.removeItem(CLAVE_TOKEN)
  } catch {
    // almacenamiento no disponible (modo privado): la sesión dura lo que la pestaña
  }
}

export class ErrorApi extends Error {
  estado: number
  constructor(estado: number, mensaje: string) {
    super(mensaje)
    this.estado = estado
  }
}

type DetalleValidacion = { loc: (string | number)[]; msg: string }

function mensajeDeError(cuerpo: unknown): string {
  const detalle = (cuerpo as { detail?: unknown })?.detail
  if (typeof detalle === 'string') return detalle
  // Errores con datos adicionales, p. ej. { mensaje, presupuesto_minimo } al generar el plan
  const mensaje = (detalle as { mensaje?: unknown })?.mensaje
  if (typeof mensaje === 'string') return mensaje
  if (Array.isArray(detalle)) {
    return (detalle as DetalleValidacion[])
      .map((d) => `${String(d.loc[d.loc.length - 1])}: ${d.msg.replace('Value error, ', '')}`)
      .join('. ')
  }
  return 'Ocurrió un error inesperado. Intente de nuevo.'
}

export async function api<T>(ruta: string, opciones: { metodo?: string; cuerpo?: unknown } = {}): Promise<T> {
  const token = leerToken()
  const respuesta = await fetch(`/api${ruta}`, {
    method: opciones.metodo ?? 'GET',
    headers: {
      ...(opciones.cuerpo !== undefined ? { 'Content-Type': 'application/json' } : {}),
      ...(token ? { Authorization: `Bearer ${token}` } : {}),
    },
    body: opciones.cuerpo !== undefined ? JSON.stringify(opciones.cuerpo) : undefined,
  })
  const cuerpo = await respuesta.json().catch(() => null)
  if (!respuesta.ok) {
    if (respuesta.status === 401 && token) guardarToken(null)
    throw new ErrorApi(respuesta.status, mensajeDeError(cuerpo))
  }
  return cuerpo as T
}

// Tipos de la API
export type Cribado = { apto: boolean; scoff_puntaje: number; motivos: string[]; mensaje: string }
export type Perfil = {
  edad: number
  sexo: 'M' | 'F'
  peso_kg: number
  talla_cm: number
  nivel_actividad: string
  distrito: string
  presupuesto_diario: number
  preferencias: string[]
  alergias: string[]
  imc?: number
  aviso_imc?: string | null
}
export type Requerimientos = {
  tmr_kcal: number
  get_kcal: number
  meta_kcal: number
  naf: number
  macronutrientes: Record<string, { minimo_g: number; maximo_g: number }>
  explicacion: string
}

// Sprint 2
export type Usuario = { id: number; email: string; rol: 'usuario' | 'investigador' | 'admin' }
export type PreparacionResumen = {
  id: number
  nombre: string
  tipo_comida: string
  costo_porcion: number | null
  energia_kcal: number
  proteinas_g: number
  grasas_g: number
  carbohidratos_g: number
  porciones_fruta_verdura: number
  revisada: boolean
}
export type PreparacionDetalle = PreparacionResumen & {
  pasos: string[]
  ingredientes: { alimento: string; cantidad_g: number; precio_kg: number | null; origen_precio: string | null; costo: number | null }[]
  sin_precio: string[]
}
export type Corrida = {
  id: number
  inicio: string
  fin: string | null
  estado: string
  registros_nuevos: number
  registros_actualizados: number
  errores: string | null
}
export type EstadoPrecios = { ultima_fecha: string | null; dias_sin_precios: number | null; alerta: string | null; corridas: Corrida[] }
export type ProductoSinVinculo = { producto: string; fuentes: string[]; ultimo_precio: number; unidad: string | null }
export type Alimento = { codigo: string; nombre: string; grupo: string; energia_kcal: number }

export const soles = (n: number) => `S/ ${n.toFixed(2).replace('.', ',')}`
export const decimal = (n: number, d = 1) => n.toFixed(d).replace('.', ',')

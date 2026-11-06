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
  detalle: unknown
  constructor(estado: number, mensaje: string, detalle?: unknown) {
    super(mensaje)
    this.estado = estado
    this.detalle = detalle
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
    throw new ErrorApi(respuesta.status, mensajeDeError(cuerpo), (cuerpo as { detail?: unknown })?.detail)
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
export type Usuario = { id: number; codigo: string; email: string; rol: 'usuario' | 'investigador' | 'admin' }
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
  tiempo_min: number | null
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

// Sprint 4: hábitos
export const COMIDAS: Record<string, string> = { desayuno: 'Desayuno', almuerzo: 'Almuerzo', cena: 'Cena', refrigerio: 'Refrigerio' }
export type ComidaHoy = {
  tipo_comida: string
  preparacion_id: number
  preparacion: string
  tamano: number
  energia_kcal: number
  hora: string
  momento: string | null
  frase: string | null
  cumplida: boolean
  puede_deshacer: boolean
}
export type DiaHoy = { fecha: string; etiqueta: string; comidas: ComidaHoy[]; cumplidas: number; planificadas: number }
export type EstadoPeso = { ultimo_kg: number | null; fecha: string | null; toca_registrar: boolean; proximo: string }
export type Hoy = {
  fecha: string
  dias: DiaHoy[]
  rutina_definida: boolean
  reenganche: string | null
  racha: number
  registro_hoy: boolean
  peso: EstadoPeso
  consejo: { semana: number; texto: string; por_que: string }
}
export type Momento = { tipo_comida: string; momento: string | null; hora: string; recordatorio: boolean; definido: boolean }
export type Semana = {
  semana: number
  desde: string
  hasta: string
  completa: boolean
  planificadas: number
  cumplidas: number
  adherencia: number | null
}
export type Progreso = {
  pesos: { fecha: string; peso_kg: number }[]
  semanas: Semana[]
  racha: number
  registro_hoy: boolean
  dias_con_registro: number
  nivel: { nombre: string; numero: number; siguiente: string | null; faltan_dias: number }
  logros: { codigo: string; nombre: string; descripcion: string; obtenido_en: string | null }[]
}

// Fechas «AAAA-MM-DD» de la API, sin conversión de zona horaria
export const fechaLarga = (f: string) =>
  new Date(`${f}T12:00:00`).toLocaleDateString('es-PE', { weekday: 'long', day: 'numeric', month: 'long' })
export const fechaCorta = (f: string) => `${f.slice(8, 10)}/${f.slice(5, 7)}`

// Sprint 5: recalibración, alzas, alertas y datos del estudio
export type Alza = {
  alimento_id: number
  alimento: string
  precio_antes: number
  precio_ahora: number
  alza: number
  sustitutos: { alimento_id: number; alimento: string; precio_kg: number }[]
}
export type Recalibracion = {
  id: number
  semana: number
  desde: string
  hasta: string
  adherencia: number | null
  regla: 'avanzar' | 'preguntar' | 'simplificar' | 'sin_datos'
  simplificado: boolean
  mensaje: string
  alzas: Alza[]
  dificultad: string | null
  consejo: string | null
}
export type ResumenSemana = { meta_gradual: string; recalibracion: Recalibracion | null; dificultades: Record<string, string> }
export type Alerta = { id: number; fecha: string; mensaje: string; meta_kcal_antes: number; meta_kcal_despues: number; leida: boolean }
export type Indicadores = {
  participantes: number
  usuarios_registrados: number
  planes_generados: number
  x1_1: number | null
  x1_2: number | null
  x1_3: number | null
  x2_1: number | null
  x2_2: number | null
  semana_maxima: number
  alertas: { codigo: string; fecha: string }[]
}

// Descarga un archivo de la API con la sesión del usuario
export async function descargar(ruta: string, nombre: string) {
  const token = leerToken()
  const respuesta = await fetch(`/api${ruta}`, { headers: token ? { Authorization: `Bearer ${token}` } : {} })
  if (!respuesta.ok) throw new ErrorApi(respuesta.status, mensajeDeError(await respuesta.json().catch(() => null)))
  const url = URL.createObjectURL(await respuesta.blob())
  const enlace = document.createElement('a')
  enlace.href = url
  enlace.download = nombre
  enlace.click()
  URL.revokeObjectURL(url)
}

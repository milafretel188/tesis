"""Esquemas de entrada y salida de la API (validación con Pydantic)."""
from datetime import date, datetime, timezone
from typing import Literal

from pydantic import BaseModel, EmailStr, Field, field_validator

from .calculos.requerimientos import NAF
from .referencia import DISTRITOS


# --- HU01: registro, sesión y consentimiento ---------------------------------------------------
class Registro(BaseModel):
    email: EmailStr
    clave: str = Field(min_length=8, max_length=128)
    acepta_consentimiento: bool
    version_consentimiento: str


class Credenciales(BaseModel):
    email: EmailStr
    clave: str


class Token(BaseModel):
    token: str
    tipo: str = "bearer"


class UsuarioSalida(BaseModel):
    id: int
    codigo: str  # código de participante del estudio (HU19)
    email: str
    rol: str


class ConsentimientoSalida(BaseModel):
    version: str
    texto: str


# --- HU02: cribado ------------------------------------------------------------------------------
class CribadoEntrada(BaseModel):
    # Cinco preguntas del SCOFF (Morgan et al., 1999); True = respuesta afirmativa
    scoff: list[bool] = Field(min_length=5, max_length=5)
    embarazo_lactancia: bool
    enfermedad_dieta_terapeutica: bool
    tratamiento_bajar_peso: bool
    marcapasos_o_implante: bool
    otro_programa_peso: bool = False


class CribadoSalida(BaseModel):
    apto: bool
    scoff_puntaje: int
    motivos: list[str]
    mensaje: str
    realizado_en: datetime | None = None


# --- HU03: perfil -------------------------------------------------------------------------------
class PerfilEntrada(BaseModel):
    edad: int = Field(ge=18, le=59, description="Años (18 a 59)")
    sexo: Literal["M", "F"]
    peso_kg: float = Field(ge=35, le=250, description="Kilogramos (35 a 250)")
    talla_cm: float = Field(ge=130, le=210, description="Centímetros (130 a 210)")
    nivel_actividad: str
    distrito: str
    presupuesto_diario: float = Field(ge=3, le=200, description="Soles por día (3 a 200)")
    preferencias: list[str] = Field(default_factory=list, max_length=30)
    alergias: list[str] = Field(default_factory=list, max_length=30)

    @field_validator("nivel_actividad")
    @classmethod
    def _nivel(cls, v: str) -> str:
        if v not in NAF:
            raise ValueError(f"debe ser uno de: {', '.join(NAF)}")
        return v

    @field_validator("distrito")
    @classmethod
    def _distrito(cls, v: str) -> str:
        if v not in DISTRITOS:
            raise ValueError("debe ser un distrito de Lima Metropolitana")
        return v


class PerfilSalida(BaseModel):
    edad: int
    sexo: str
    peso_kg: float
    talla_cm: float
    nivel_actividad: str
    distrito: str
    presupuesto_diario: float
    preferencias: list[str]
    alergias: list[str]
    imc: float
    aviso_imc: str | None


class PesoSalida(BaseModel):
    fecha: date
    peso_kg: float


# --- HU04: requerimientos ----------------------------------------------------------------------
class Rango(BaseModel):
    minimo_g: float
    maximo_g: float


class RequerimientosSalida(BaseModel):
    tmr_kcal: float
    get_kcal: float
    meta_kcal: float
    naf: float
    macronutrientes: dict[str, Rango]
    explicacion: str


# --- HU05: extracción de precios ---------------------------------------------------------------
class CorridaSalida(BaseModel):
    id: int
    inicio: datetime
    fin: datetime | None
    estado: str
    registros_nuevos: int
    registros_actualizados: int
    errores: str | None

    @field_validator("inicio", "fin")
    @classmethod
    def en_utc(cls, v: datetime | None) -> datetime | None:
        # SQLite no guarda la zona horaria: las horas de las corridas se registran en UTC
        return v.replace(tzinfo=timezone.utc) if v is not None and v.tzinfo is None else v


# --- Sprint 2: HU06, HU07, HU08 -----------------------------------------------------------------
class EstadoPrecios(BaseModel):
    ultima_fecha: date | None
    dias_sin_precios: int | None
    alerta: str | None
    corridas: list[CorridaSalida]


class ProductoSinVinculo(BaseModel):
    producto: str
    fuentes: list[str]
    ultimo_precio: float
    unidad: str | None


class EquivalenciaEntrada(BaseModel):
    producto_sisap: str = Field(min_length=1, max_length=120)
    alimento_codigo: str
    kg_por_unidad: float = Field(default=1.0, gt=0, le=50)
    revisado: bool = True
    nota: str | None = None


class AlimentoSalida(BaseModel):
    codigo: str
    nombre: str
    grupo: str
    energia_kcal: float


class IngredienteSalida(BaseModel):
    alimento: str
    cantidad_g: float
    precio_kg: float | None
    origen_precio: str | None
    costo: float | None


class PreparacionResumen(BaseModel):
    id: int
    nombre: str
    tipo_comida: str
    costo_porcion: float | None
    energia_kcal: float
    proteinas_g: float
    grasas_g: float
    carbohidratos_g: float
    porciones_fruta_verdura: float
    revisada: bool
    tiempo_min: int | None = None


class PreparacionDetalle(PreparacionResumen):
    pasos: list[str]
    ingredientes: list[IngredienteSalida]
    sin_precio: list[str]


# --- Sprint 4: hábitos (HU11–HU15) -------------------------------------------------------------
class CambioPlato(BaseModel):
    preparacion_id: int


class MomentoEntrada(BaseModel):
    tipo_comida: Literal["desayuno", "almuerzo", "cena", "refrigerio"]
    momento: str = Field(min_length=3, max_length=120)
    hora: str = Field(pattern=r"^([01]\d|2[0-3]):[0-5]\d$")
    recordatorio: bool = True

    @field_validator("momento")
    @classmethod
    def sin_espacios_sobrantes(cls, v: str) -> str:
        v = " ".join(v.split())
        if len(v) < 3:
            raise ValueError("Describa el momento con al menos 3 letras")
        return v


class RegistroComidaEntrada(BaseModel):
    fecha: date
    tipo_comida: Literal["desayuno", "almuerzo", "cena", "refrigerio"]


class PesoSemanalEntrada(BaseModel):
    peso_kg: float = Field(ge=35, le=250)
    confirmar: bool = False


class SuscripcionEntrada(BaseModel):
    endpoint: str = Field(max_length=500, pattern=r"^https://")
    p256dh: str = Field(max_length=200)
    auth: str = Field(max_length=100)


# --- Sprint 5: recalibración (HU16) -------------------------------------------------------------
class DificultadEntrada(BaseModel):
    dificultad: Literal["tiempo", "costo", "gusto", "horario", "otro"]

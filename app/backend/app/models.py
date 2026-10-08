"""Modelos de datos (Anexo 3, sección 2.3). Sprint 1: usuarios, consentimiento, cribado, perfil,
historial de peso y precios del SISAP."""
from datetime import date, datetime

from sqlalchemy import JSON, Date, DateTime, Float, ForeignKey, Integer, String, Text, UniqueConstraint, func
from sqlalchemy.orm import Mapped, mapped_column

from .db import Base

ROLES = ("usuario", "investigador", "admin")


class Usuario(Base):
    __tablename__ = "usuarios"

    id: Mapped[int] = mapped_column(primary_key=True)
    email: Mapped[str] = mapped_column(String(254), unique=True, index=True)
    hash_clave: Mapped[str] = mapped_column(String(255))
    rol: Mapped[str] = mapped_column(String(20), default="usuario")
    creado_en: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class Consentimiento(Base):
    """Aceptación del consentimiento informado (RF02)."""
    __tablename__ = "consentimientos"

    id: Mapped[int] = mapped_column(primary_key=True)
    usuario_id: Mapped[int] = mapped_column(ForeignKey("usuarios.id"), index=True)
    version: Mapped[str] = mapped_column(String(30))
    aceptado_en: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class Cribado(Base):
    """Resultado del cribado inicial (RF03): SCOFF y condiciones clínicas excluyentes."""
    __tablename__ = "cribados"

    id: Mapped[int] = mapped_column(primary_key=True)
    usuario_id: Mapped[int] = mapped_column(ForeignKey("usuarios.id"), index=True)
    scoff_puntaje: Mapped[int] = mapped_column(Integer)
    respuestas: Mapped[dict] = mapped_column(JSON)
    apto: Mapped[bool]
    realizado_en: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class Perfil(Base):
    """Datos del usuario para calcular requerimientos y generar el plan (RF04)."""
    __tablename__ = "perfiles"

    usuario_id: Mapped[int] = mapped_column(ForeignKey("usuarios.id"), primary_key=True)
    edad: Mapped[int] = mapped_column(Integer)
    sexo: Mapped[str] = mapped_column(String(1))
    talla_cm: Mapped[float] = mapped_column(Float)
    nivel_actividad: Mapped[str] = mapped_column(String(20))
    distrito: Mapped[str] = mapped_column(String(60))
    presupuesto_diario: Mapped[float] = mapped_column(Float)
    preferencias: Mapped[list] = mapped_column(JSON, default=list)
    alergias: Mapped[list] = mapped_column(JSON, default=list)
    actualizado_en: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now())


class RegistroPeso(Base):
    """Historial de peso: el del perfil y los registros semanales (RF13)."""
    __tablename__ = "registros_peso"
    __table_args__ = (UniqueConstraint("usuario_id", "fecha"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    usuario_id: Mapped[int] = mapped_column(ForeignKey("usuarios.id"), index=True)
    fecha: Mapped[date] = mapped_column(Date)
    peso_kg: Mapped[float] = mapped_column(Float)


class Precio(Base):
    """Precio diario de un producto del SISAP (RF06). mercado = '' en los registros por ciudad."""
    __tablename__ = "precios"
    __table_args__ = (UniqueConstraint("fecha", "fuente", "ubigeo", "mercado", "producto"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    fecha: Mapped[date] = mapped_column(Date, index=True)
    fuente: Mapped[str] = mapped_column(String(30))
    tipo: Mapped[str] = mapped_column(String(15))
    mercado: Mapped[str] = mapped_column(String(80), default="")
    ciudad: Mapped[str] = mapped_column(String(60))
    ubigeo: Mapped[str] = mapped_column(String(6))
    producto: Mapped[str] = mapped_column(String(120), index=True)
    unidad: Mapped[str | None] = mapped_column(String(30), nullable=True)
    precio: Mapped[float] = mapped_column(Float)


class CorridaExtraccion(Base):
    """Bitácora de cada extracción de precios (HU05, HU07)."""
    __tablename__ = "corridas_extraccion"

    id: Mapped[int] = mapped_column(primary_key=True)
    inicio: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    fin: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    estado: Mapped[str] = mapped_column(String(15), default="en curso")  # ok | parcial | error
    registros_nuevos: Mapped[int] = mapped_column(Integer, default=0)
    registros_actualizados: Mapped[int] = mapped_column(Integer, default=0)
    errores: Mapped[str | None] = mapped_column(Text, nullable=True)


# --- Sprint 2: alimentos (Tablas peruanas de composición), vínculo con el SISAP y preparaciones ---

TIPOS_COMIDA = ("desayuno", "almuerzo", "cena", "refrigerio")


class Alimento(Base):
    """Alimento de las Tablas peruanas de composición (INS, 2017). Nutrientes por 100 g de parte comestible."""
    __tablename__ = "alimentos"

    id: Mapped[int] = mapped_column(primary_key=True)
    codigo: Mapped[str] = mapped_column(String(20), unique=True, index=True)
    nombre: Mapped[str] = mapped_column(String(160))
    grupo: Mapped[str] = mapped_column(String(60))
    energia_kcal: Mapped[float] = mapped_column(Float)
    proteinas_g: Mapped[float] = mapped_column(Float)
    grasas_g: Mapped[float] = mapped_column(Float)
    carbohidratos_g: Mapped[float] = mapped_column(Float)
    fibra_g: Mapped[float | None] = mapped_column(Float, nullable=True)
    # Parte comestible del alimento tal como se compra (1 = todo se come)
    fraccion_comestible: Mapped[float] = mapped_column(Float, default=1.0)
    fruta_o_verdura: Mapped[bool] = mapped_column(default=False)


class Equivalencia(Base):
    """Diccionario revisado: producto del SISAP -> alimento de las Tablas (HU06)."""
    __tablename__ = "equivalencias"

    id: Mapped[int] = mapped_column(primary_key=True)
    producto_sisap: Mapped[str] = mapped_column(String(120), unique=True, index=True)
    alimento_id: Mapped[int] = mapped_column(ForeignKey("alimentos.id"), index=True)
    # Kilogramos que contiene una unidad de venta (lata, botella...); 1 si el precio ya es por kg o litro
    kg_por_unidad: Mapped[float] = mapped_column(Float, default=1.0)
    revisado: Mapped[bool] = mapped_column(default=False)
    nota: Mapped[str | None] = mapped_column(Text, nullable=True)


class Preparacion(Base):
    """Preparación peruana del catálogo (HU08), revisada por el nutricionista colaborador."""
    __tablename__ = "preparaciones"

    id: Mapped[int] = mapped_column(primary_key=True)
    nombre: Mapped[str] = mapped_column(String(160), unique=True)
    tipo_comida: Mapped[str] = mapped_column(String(15), index=True)
    porciones: Mapped[int] = mapped_column(Integer, default=1)
    pasos: Mapped[str] = mapped_column(Text, default="")
    revisada: Mapped[bool] = mapped_column(default=False)
    activa: Mapped[bool] = mapped_column(default=True)


class Ingrediente(Base):
    """Cantidad comestible (g) de un alimento para toda la receta."""
    __tablename__ = "ingredientes"
    __table_args__ = (UniqueConstraint("preparacion_id", "alimento_id"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    preparacion_id: Mapped[int] = mapped_column(ForeignKey("preparaciones.id"), index=True)
    alimento_id: Mapped[int] = mapped_column(ForeignKey("alimentos.id"))
    cantidad_g: Mapped[float] = mapped_column(Float)


# --- Sprint 3: plan semanal (HU09) ------------------------------------------------------------------

class PlanAlimentario(Base):
    __tablename__ = "planes"

    id: Mapped[int] = mapped_column(primary_key=True)
    usuario_id: Mapped[int] = mapped_column(ForeignKey("usuarios.id"), index=True)
    inicio: Mapped[date] = mapped_column(Date)
    meta_kcal: Mapped[float] = mapped_column(Float)
    presupuesto_diario: Mapped[float] = mapped_column(Float)
    costo_semanal: Mapped[float] = mapped_column(Float)
    variedad_relajada: Mapped[bool] = mapped_column(default=False)
    vigente: Mapped[bool] = mapped_column(default=True)
    segundos: Mapped[float] = mapped_column(Float, default=0)
    generado_en: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class ComidaPlanificada(Base):
    """Una comida del plan. Energía y costo se guardan tal como se calcularon al generarlo."""
    __tablename__ = "comidas_planificadas"

    id: Mapped[int] = mapped_column(primary_key=True)
    plan_id: Mapped[int] = mapped_column(ForeignKey("planes.id"), index=True)
    dia: Mapped[int] = mapped_column(Integer)  # 0 = día de inicio
    tipo_comida: Mapped[str] = mapped_column(String(15))
    preparacion_id: Mapped[int] = mapped_column(ForeignKey("preparaciones.id"))
    tamano: Mapped[float] = mapped_column(Float)  # fracción de la porción estándar
    energia_kcal: Mapped[float] = mapped_column(Float)
    costo: Mapped[float] = mapped_column(Float)

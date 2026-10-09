"""Modelos de datos (Anexo 3, sección 2.3). Sprint 1: usuarios, consentimiento, cribado, perfil,
historial de peso y precios del SISAP."""
from datetime import date, datetime

from sqlalchemy import JSON, Date, DateTime, Float, ForeignKey, Integer, String, Text, UniqueConstraint, func
from sqlalchemy.orm import Mapped, mapped_column

from .cifrado import Cifrado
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
    respuestas: Mapped[dict] = mapped_column(Cifrado("json"))  # RNF04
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
    alergias: Mapped[list] = mapped_column(Cifrado("json"), default=list)  # RNF04
    actualizado_en: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now())


class RegistroPeso(Base):
    """Historial de peso: el del perfil y los registros semanales (RF13)."""
    __tablename__ = "registros_peso"
    __table_args__ = (UniqueConstraint("usuario_id", "fecha"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    usuario_id: Mapped[int] = mapped_column(ForeignKey("usuarios.id"), index=True)
    fecha: Mapped[date] = mapped_column(Date)
    peso_kg: Mapped[float] = mapped_column(Cifrado("real"))  # RNF04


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
    # Minutos de preparación; el plan simplificado (HU16) prefiere las recetas rápidas
    tiempo_min: Mapped[int | None] = mapped_column(Integer, nullable=True)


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
    simplificado: Mapped[bool] = mapped_column(default=False)  # HU16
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
    # Macronutrientes de la comida (g), para verificar el plan (indicador X1.1)
    proteinas_g: Mapped[float | None] = mapped_column(Float, nullable=True)
    grasas_g: Mapped[float | None] = mapped_column(Float, nullable=True)
    carbohidratos_g: Mapped[float | None] = mapped_column(Float, nullable=True)


# --- Sprint 4: adopción de hábitos (HU11–HU15) ---------------------------------------------------------

class PlatoRechazado(Base):
    """Preparación que el usuario cambió en su plan; no vuelve a proponerse (HU11)."""
    __tablename__ = "platos_rechazados"
    __table_args__ = (UniqueConstraint("usuario_id", "preparacion_id"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    usuario_id: Mapped[int] = mapped_column(ForeignKey("usuarios.id"), index=True)
    preparacion_id: Mapped[int] = mapped_column(ForeignKey("preparaciones.id"))
    rechazado_en: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class MomentoComida(Base):
    """Plan «si [momento], entonces [comida]» de cada tipo de comida (HU12) y su recordatorio (HU14)."""
    __tablename__ = "momentos_comida"
    __table_args__ = (UniqueConstraint("usuario_id", "tipo_comida"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    usuario_id: Mapped[int] = mapped_column(ForeignKey("usuarios.id"), index=True)
    tipo_comida: Mapped[str] = mapped_column(String(15))
    momento: Mapped[str] = mapped_column(String(120))
    hora: Mapped[str] = mapped_column(String(5))  # HH:MM, hora de Lima
    recordatorio: Mapped[bool] = mapped_column(default=True)


class RegistroComida(Base):
    """Comida marcada como cumplida (HU13). Se registra por fecha y tipo de comida, no por plan, para que
    regenerar el plan no borre lo ya registrado."""
    __tablename__ = "registros_comida"
    __table_args__ = (UniqueConstraint("usuario_id", "fecha", "tipo_comida"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    usuario_id: Mapped[int] = mapped_column(ForeignKey("usuarios.id"), index=True)
    fecha: Mapped[date] = mapped_column(Date, index=True)
    tipo_comida: Mapped[str] = mapped_column(String(15))
    preparacion_id: Mapped[int | None] = mapped_column(ForeignKey("preparaciones.id"), nullable=True)
    registrado_en: Mapped[datetime] = mapped_column(DateTime(timezone=True))


class SuscripcionPush(Base):
    """Suscripción Web Push de un dispositivo (HU14)."""
    __tablename__ = "suscripciones_push"

    id: Mapped[int] = mapped_column(primary_key=True)
    usuario_id: Mapped[int] = mapped_column(ForeignKey("usuarios.id"), index=True)
    endpoint: Mapped[str] = mapped_column(String(500), unique=True)
    p256dh: Mapped[str] = mapped_column(String(200))
    auth: Mapped[str] = mapped_column(String(100))
    creado_en: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class Notificacion(Base):
    """Bitácora de recordatorios y mensajes de reenganche enviados; evita duplicados (HU14)."""
    __tablename__ = "notificaciones"
    __table_args__ = (UniqueConstraint("usuario_id", "fecha", "clave"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    usuario_id: Mapped[int] = mapped_column(ForeignKey("usuarios.id"), index=True)
    fecha: Mapped[date] = mapped_column(Date)
    clave: Mapped[str] = mapped_column(String(30))  # tipo de comida o «reenganche»
    titulo: Mapped[str] = mapped_column(String(120))
    cuerpo: Mapped[str] = mapped_column(Text)
    dispositivos: Mapped[int] = mapped_column(Integer, default=0)  # suscripciones a las que llegó
    enviado_en: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class Logro(Base):
    """Logro obtenido al alcanzar un hito (HU15). Se conserva aunque la racha se corte después."""
    __tablename__ = "logros"
    __table_args__ = (UniqueConstraint("usuario_id", "codigo"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    usuario_id: Mapped[int] = mapped_column(ForeignKey("usuarios.id"), index=True)
    codigo: Mapped[str] = mapped_column(String(30))
    obtenido_en: Mapped[date] = mapped_column(Date)


# --- Sprint 5: recalibración, alertas y meta energética (HU16–HU18) --------------------------------------

class MetaEnergetica(Base):
    """Meta energética vigente desde una fecha. Se recalcula cada 2 semanas con el último peso (HU16), al
    cambiar el perfil o tras una alerta por pérdida rápida (HU18)."""
    __tablename__ = "metas_energeticas"

    id: Mapped[int] = mapped_column(primary_key=True)
    usuario_id: Mapped[int] = mapped_column(ForeignKey("usuarios.id"), index=True)
    fecha: Mapped[date] = mapped_column(Date)
    peso_kg: Mapped[float] = mapped_column(Cifrado("real"))  # peso con que se calculó (RNF04)
    tmr_kcal: Mapped[float] = mapped_column(Float)
    get_kcal: Mapped[float] = mapped_column(Float)
    meta_kcal: Mapped[float] = mapped_column(Float)
    ajuste_kcal: Mapped[float] = mapped_column(Float, default=0)  # aumento acumulado por alertas
    motivo: Mapped[str] = mapped_column(String(20))  # inicial | recalculo | perfil | alerta
    creado_en: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class Recalibracion(Base):
    """Evaluación de una semana completa con la tabla de reglas del Anexo 3 (HU16) y alzas de precio (HU17)."""
    __tablename__ = "recalibraciones"
    __table_args__ = (UniqueConstraint("usuario_id", "semana"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    usuario_id: Mapped[int] = mapped_column(ForeignKey("usuarios.id"), index=True)
    semana: Mapped[int] = mapped_column(Integer)
    desde: Mapped[date] = mapped_column(Date)
    hasta: Mapped[date] = mapped_column(Date)
    adherencia: Mapped[float | None] = mapped_column(Float, nullable=True)
    regla: Mapped[str] = mapped_column(String(20))  # avanzar | preguntar | simplificar | sin_datos
    simplificado: Mapped[bool] = mapped_column(default=False)
    nivel_meta: Mapped[int] = mapped_column(Integer, default=0)  # meta semanal gradual
    mensaje: Mapped[str] = mapped_column(Text)
    meta_kcal_antes: Mapped[float | None] = mapped_column(Float, nullable=True)
    meta_kcal_despues: Mapped[float | None] = mapped_column(Float, nullable=True)
    alzas: Mapped[list] = mapped_column(JSON, default=list)
    dificultad: Mapped[str | None] = mapped_column(String(20), nullable=True)
    creado_en: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class Alerta(Base):
    """Alerta de seguridad por pérdida de peso rápida (HU18)."""
    __tablename__ = "alertas"
    __table_args__ = (UniqueConstraint("usuario_id", "fecha", "tipo"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    usuario_id: Mapped[int] = mapped_column(ForeignKey("usuarios.id"), index=True)
    fecha: Mapped[date] = mapped_column(Date)
    tipo: Mapped[str] = mapped_column(String(30))
    mensaje: Mapped[str] = mapped_column(Cifrado("json"))  # incluye cambios de peso (RNF04)
    meta_kcal_antes: Mapped[float] = mapped_column(Float)
    meta_kcal_despues: Mapped[float] = mapped_column(Float)
    leida: Mapped[bool] = mapped_column(default=False)

"""Adopción de hábitos (Anexo 3, Tabla «Funciones para la adopción de hábitos»).

HU12  Plan «si [momento], entonces [comida]» para cada tipo de comida.
HU13  Registro de un toque de cada comida cumplida (hoy o ayer; se deshace el mismo día) y peso semanal.
HU15  Adherencia por semana, racha de días con registro (con un comodín por semana), logros y nivel.
HU14  Mensaje de reenganche tras tres días sin registros (también se muestra dentro de la aplicación).
"""
from dataclasses import dataclass
from datetime import date, datetime, timedelta

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from ..calculos.plan import TIPOS
from ..models import (ComidaPlanificada, Logro, MomentoComida, PlanAlimentario, Preparacion, RegistroComida,
                      RegistroPeso)
from .. import tiempo
from .planes import plan_de_fecha

# --- HU12: planificación «si-entonces» ---------------------------------------------------------------
OPCIONES_MOMENTO = {
    "desayuno": ["Después de levantarme y asearme", "Antes de salir de casa", "Al llegar al trabajo",
                 "Después de dejar a mis hijos en el colegio"],
    "almuerzo": ["Al llegar la hora de almuerzo en el trabajo", "Al llegar a casa a mediodía",
                 "Después de terminar mis clases de la mañana"],
    "cena": ["Al llegar a casa del trabajo", "Después de ver las noticias", "Antes de las 8 de la noche"],
    "refrigerio": ["A media tarde, en mi pausa del trabajo", "Al salir del trabajo o de clases",
                   "A media mañana"],
}
HORAS_PREDETERMINADAS = {"desayuno": "07:00", "almuerzo": "13:00", "cena": "19:30", "refrigerio": "16:30"}

# --- HU13: registro ---------------------------------------------------------------------------------
DIAS_REGISTRO_ATRASADO = 1      # se puede registrar lo de ayer, no lo de días anteriores
DIAS_ENTRE_PESOS = 7            # el peso se registra una vez por semana
MAX_CAMBIO_SEMANAL_KG = 5.0     # un cambio mayor por semana pide confirmación
DIAS_SIN_REGISTRO = 3           # reenganche (Tabla «Reglas de recalibración y de reenganche»)

# --- HU15: logros y niveles -------------------------------------------------------------------------
LOGROS = [  # código, nombre, descripción
    ("primer_registro", "Primer paso", "Registró su primera comida cumplida."),
    ("rutina", "Rutina definida", "Asoció sus cuatro comidas a momentos de su día."),
    ("racha_3", "Tres días seguidos", "Registró sus comidas tres días seguidos."),
    ("racha_7", "Una semana seguida", "Registró sus comidas siete días seguidos."),
    ("racha_14", "Dos semanas seguidas", "Registró sus comidas catorce días seguidos."),
    ("racha_30", "Un mes seguido", "Registró sus comidas treinta días seguidos."),
    ("semana_80", "Semana cumplida", "Cumplió al menos el 80 % de las comidas de una semana completa."),
    ("peso_4", "Seguimiento constante", "Registró su peso en cuatro semanas distintas."),
]
# Días con registro necesarios para cada nivel. 66 días es la mediana para automatizar una conducta
# (Lally et al., 2010); la intervención dura 84 días.
NIVELES = [(0, "Inicio"), (7, "En marcha"), (21, "Constante"), (42, "Hábito en formación"), (66, "Hábito")]
RACHAS_LOGRO = {"racha_3": 3, "racha_7": 7, "racha_14": 14, "racha_30": 30}
UMBRAL_SEMANA = 0.80


class RegistroNoPermitido(ValueError):
    pass


# --- HU12 -------------------------------------------------------------------------------------------
def momentos(db: Session, usuario_id: int) -> list[dict]:
    guardados = {m.tipo_comida: m for m in db.scalars(select(MomentoComida)
                                                       .where(MomentoComida.usuario_id == usuario_id))}
    salida = []
    for t in TIPOS:
        m = guardados.get(t)
        salida.append({"tipo_comida": t, "momento": m.momento if m else None,
                       "hora": m.hora if m else HORAS_PREDETERMINADAS[t],
                       "recordatorio": m.recordatorio if m else False, "definido": m is not None})
    return salida


def guardar_momentos(db: Session, usuario_id: int, datos: list[dict]) -> None:
    guardados = {m.tipo_comida: m for m in db.scalars(select(MomentoComida)
                                                       .where(MomentoComida.usuario_id == usuario_id))}
    for d in datos:
        m = guardados.get(d["tipo_comida"])
        if m is None:
            db.add(MomentoComida(usuario_id=usuario_id, **d))
        else:
            m.momento, m.hora, m.recordatorio = d["momento"], d["hora"], d["recordatorio"]
    db.commit()


def frase_si_entonces(momento: str, tipo: str, preparacion: str) -> str:
    return f"Si {momento[0].lower()}{momento[1:]}, entonces {tipo}: {preparacion}."


# --- HU13 -------------------------------------------------------------------------------------------
def comidas_de_fecha(db: Session, usuario_id: int, fecha: date) -> dict[str, tuple[ComidaPlanificada, str]]:
    """Comidas planificadas para una fecha, por tipo, según el plan que rige ese día."""
    plan = plan_de_fecha(db, usuario_id, fecha)
    if plan is None:
        return {}
    filas = db.execute(select(ComidaPlanificada, Preparacion.nombre)
                       .join(Preparacion, ComidaPlanificada.preparacion_id == Preparacion.id)
                       .where(ComidaPlanificada.plan_id == plan.id,
                              ComidaPlanificada.dia == (fecha - plan.inicio).days))
    return {c.tipo_comida: (c, nombre) for c, nombre in filas}


def registros_de_fecha(db: Session, usuario_id: int, fecha: date) -> dict[str, RegistroComida]:
    return {r.tipo_comida: r for r in db.scalars(select(RegistroComida).where(
        RegistroComida.usuario_id == usuario_id, RegistroComida.fecha == fecha))}


def _fecha_lima(momento: datetime) -> date:
    if momento.tzinfo is None:  # SQLite devuelve la hora sin zona; se guarda en hora de Lima
        return momento.date()
    return momento.astimezone(tiempo.ZONA_LIMA).date()


def puede_deshacer(registro: RegistroComida, hoy: date) -> bool:
    return _fecha_lima(registro.registrado_en) == hoy


def registrar_comida(db: Session, usuario_id: int, fecha: date, tipo: str) -> RegistroComida:
    momento = tiempo.ahora()
    hoy = momento.date()
    if fecha > hoy:
        raise RegistroNoPermitido("No se puede registrar una comida de un día que aún no llega")
    if fecha < hoy - timedelta(days=DIAS_REGISTRO_ATRASADO):
        raise RegistroNoPermitido("Solo se pueden registrar las comidas de hoy y de ayer")
    comida = comidas_de_fecha(db, usuario_id, fecha).get(tipo)
    if comida is None:
        raise RegistroNoPermitido("Esa comida no está en su plan para ese día")
    existente = registros_de_fecha(db, usuario_id, fecha).get(tipo)
    if existente is not None:
        return existente
    registro = RegistroComida(usuario_id=usuario_id, fecha=fecha, tipo_comida=tipo,
                              preparacion_id=comida[0].preparacion_id, registrado_en=momento)
    db.add(registro)
    db.commit()
    return registro


def deshacer_registro(db: Session, usuario_id: int, fecha: date, tipo: str) -> None:
    registro = registros_de_fecha(db, usuario_id, fecha).get(tipo)
    if registro is None:
        raise RegistroNoPermitido("Esa comida no está registrada")
    if not puede_deshacer(registro, tiempo.ahora().date()):
        raise RegistroNoPermitido("Un registro solo se puede deshacer el mismo día en que se hizo")
    db.delete(registro)
    db.commit()


@dataclass
class ResultadoPeso:
    registrado: bool
    mensaje: str = ""
    requiere_confirmacion: bool = False


def estado_peso(db: Session, usuario_id: int, hoy: date) -> dict:
    ultimo = db.scalar(select(RegistroPeso).where(RegistroPeso.usuario_id == usuario_id)
                       .order_by(RegistroPeso.fecha.desc()))
    if ultimo is None:
        return {"ultimo_kg": None, "fecha": None, "toca_registrar": True, "proximo": hoy}
    proximo = ultimo.fecha + timedelta(days=DIAS_ENTRE_PESOS)
    return {"ultimo_kg": ultimo.peso_kg, "fecha": ultimo.fecha, "toca_registrar": hoy >= proximo,
            "proximo": max(proximo, hoy)}


def registrar_peso(db: Session, usuario_id: int, peso_kg: float, confirmar: bool, hoy: date) -> ResultadoPeso:
    registros = list(db.scalars(select(RegistroPeso).where(RegistroPeso.usuario_id == usuario_id)
                                .order_by(RegistroPeso.fecha.desc()).limit(2)))
    # Si ya hay un peso de hoy, se corrige y se compara con el registro previo
    de_hoy = registros[0] if registros and registros[0].fecha == hoy else None
    previos = registros[1:] if de_hoy else registros
    anterior = previos[0] if previos else None
    if de_hoy is None and anterior is not None and (hoy - anterior.fecha).days < DIAS_ENTRE_PESOS:
        proximo = anterior.fecha + timedelta(days=DIAS_ENTRE_PESOS)
        return ResultadoPeso(False, f"Ya registró su peso el {anterior.fecha:%d/%m}. El siguiente registro "
                                    f"corresponde desde el {proximo:%d/%m}.")
    if anterior is not None and not confirmar:
        semanas = max(hoy - anterior.fecha, timedelta(days=7)).days / 7
        cambio = peso_kg - anterior.peso_kg
        if abs(cambio) / semanas > MAX_CAMBIO_SEMANAL_KG:
            kg = f"{abs(cambio):.1f}".replace(".", ",")
            return ResultadoPeso(False, f"Su peso cambió {kg} kg desde el {anterior.fecha:%d/%m}, más de lo "
                                        "esperable en ese tiempo. ¿Es correcto?", requiere_confirmacion=True)
    if de_hoy is not None:
        de_hoy.peso_kg = peso_kg
    else:
        db.add(RegistroPeso(usuario_id=usuario_id, fecha=hoy, peso_kg=peso_kg))
    db.commit()
    return ResultadoPeso(True)


# --- HU15 -------------------------------------------------------------------------------------------
def fechas_con_plan(db: Session, usuario_id: int, hasta: date) -> set[date]:
    fechas = set()
    for inicio in db.scalars(select(PlanAlimentario.inicio).where(PlanAlimentario.usuario_id == usuario_id)):
        fechas.update(inicio + timedelta(days=d) for d in range(7) if inicio + timedelta(days=d) <= hasta)
    return fechas


def fechas_con_registro(db: Session, usuario_id: int) -> set[date]:
    return set(db.scalars(select(RegistroComida.fecha).where(RegistroComida.usuario_id == usuario_id).distinct()))


def racha(fechas: set[date], hoy: date) -> int:
    """Días seguidos con al menos un registro, hasta hoy. Un día sin registro por semana (lunes a domingo)
    no corta la racha, pero tampoco suma. Si hoy aún no hay registro, la racha se cuenta hasta ayer."""
    if not fechas:
        return 0
    primero = min(fechas)
    dia = hoy if hoy in fechas else hoy - timedelta(days=1)
    dias, comodines = 0, set()
    while dia >= primero:
        if dia in fechas:
            dias += 1
        else:
            semana = dia.isocalendar()[:2]
            if semana in comodines:
                break
            comodines.add(semana)
        dia -= timedelta(days=1)
    return dias


def adherencia_semanal(db: Session, usuario_id: int, hoy: date) -> list[dict]:
    """Comidas cumplidas / planificadas por semana de intervención, contadas desde el primer plan. La
    semana en curso se cuenta hasta hoy. Es el índice A_s del Anexo 3."""
    con_plan = fechas_con_plan(db, usuario_id, hoy)
    if not con_plan:
        return []
    registros: dict[date, int] = dict(db.execute(
        select(RegistroComida.fecha, func.count()).where(RegistroComida.usuario_id == usuario_id)
        .group_by(RegistroComida.fecha)).all())
    inicio = min(con_plan)
    semanas = []
    for n in range((hoy - inicio).days // 7 + 1):
        desde = inicio + timedelta(days=7 * n)
        dias = [desde + timedelta(days=d) for d in range(7) if desde + timedelta(days=d) in con_plan]
        planificadas = len(TIPOS) * len(dias)
        cumplidas = sum(registros.get(d, 0) for d in dias)
        semanas.append({"semana": n + 1, "desde": desde, "hasta": desde + timedelta(days=6),
                        "completa": desde + timedelta(days=6) < hoy, "planificadas": planificadas,
                        "cumplidas": cumplidas,
                        "adherencia": round(cumplidas / planificadas, 3) if planificadas else None})
    return semanas


def nivel(dias_con_registro: int) -> dict:
    actual = max((n for n in NIVELES if dias_con_registro >= n[0]), key=lambda n: n[0])
    siguiente = next((n for n in NIVELES if n[0] > dias_con_registro), None)
    return {"nombre": actual[1], "numero": NIVELES.index(actual) + 1,
            "siguiente": siguiente[1] if siguiente else None,
            "faltan_dias": siguiente[0] - dias_con_registro if siguiente else 0}


def actualizar_logros(db: Session, usuario_id: int, hoy: date) -> list[str]:
    """Guarda los logros alcanzados y devuelve los nuevos."""
    obtenidos = set(db.scalars(select(Logro.codigo).where(Logro.usuario_id == usuario_id)))
    fechas = fechas_con_registro(db, usuario_id)
    r = racha(fechas, hoy)
    cumple = {
        "primer_registro": bool(fechas),
        "rutina": db.scalar(select(func.count()).select_from(MomentoComida)
                            .where(MomentoComida.usuario_id == usuario_id)) >= len(TIPOS),
        "semana_80": any(s["completa"] and s["adherencia"] is not None and s["adherencia"] >= UMBRAL_SEMANA
                         for s in adherencia_semanal(db, usuario_id, hoy)),
        "peso_4": len({f.isocalendar()[:2] for f in db.scalars(
            select(RegistroPeso.fecha).where(RegistroPeso.usuario_id == usuario_id))}) >= 4,
    }
    cumple.update({codigo: r >= dias for codigo, dias in RACHAS_LOGRO.items()})
    nuevos = [c for c, _, _ in LOGROS if cumple.get(c) and c not in obtenidos]
    for c in nuevos:
        db.add(Logro(usuario_id=usuario_id, codigo=c, obtenido_en=hoy))
    if nuevos:
        db.commit()
    return nuevos


def nombre_logro(codigo: str) -> str:
    return next(n for c, n, _ in LOGROS if c == codigo)


def progreso(db: Session, usuario_id: int, hoy: date) -> dict:
    actualizar_logros(db, usuario_id, hoy)
    fechas = fechas_con_registro(db, usuario_id)
    obtenidos = {l.codigo: l.obtenido_en for l in db.scalars(select(Logro).where(Logro.usuario_id == usuario_id))}
    pesos = db.scalars(select(RegistroPeso).where(RegistroPeso.usuario_id == usuario_id)
                       .order_by(RegistroPeso.fecha))
    return {
        "pesos": [{"fecha": p.fecha, "peso_kg": p.peso_kg} for p in pesos],
        "semanas": adherencia_semanal(db, usuario_id, hoy),
        "racha": racha(fechas, hoy),
        "registro_hoy": hoy in fechas,
        "dias_con_registro": len(fechas),
        "nivel": nivel(len(fechas)),
        "logros": [{"codigo": c, "nombre": n, "descripcion": d, "obtenido_en": obtenidos.get(c)}
                   for c, n, d in LOGROS],
    }


def proxima_comida(db: Session, usuario_id: int, hora_actual: str, disponibles: list[str]) -> str:
    """La siguiente comida del día según las horas de la rutina; si ya pasaron todas, la última."""
    horas = {m["tipo_comida"]: m["hora"] for m in momentos(db, usuario_id)}
    orden = sorted((t for t in disponibles), key=lambda t: horas[t])
    return next((t for t in orden if horas[t] > hora_actual), orden[-1])


def mensaje_reenganche(db: Session, usuario_id: int, hoy: date, hora_actual: str = "00:00") -> str | None:
    """Tres días seguidos con plan y sin ningún registro: se propone una acción pequeña y concreta."""
    dias = [hoy - timedelta(days=n) for n in range(1, DIAS_SIN_REGISTRO + 1)]
    con_plan = fechas_con_plan(db, usuario_id, hoy)
    if not all(d in con_plan for d in dias):
        return None
    if db.scalar(select(RegistroComida.id).where(RegistroComida.usuario_id == usuario_id,
                                                RegistroComida.fecha >= dias[-1]).limit(1)):
        return None
    comidas = comidas_de_fecha(db, usuario_id, hoy)
    if not comidas:
        return None
    tipo = proxima_comida(db, usuario_id, hora_actual, list(comidas))
    return (f"Hace {DIAS_SIN_REGISTRO} días que no registra sus comidas. Empiece con algo pequeño: hoy solo "
            f"prepare el {tipo} de su plan ({comidas[tipo][1]}) y márquelo como cumplido.")

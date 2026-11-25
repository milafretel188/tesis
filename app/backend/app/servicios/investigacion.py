"""HU19: datos de uso anonimizados para calcular los indicadores X1.1, X2.1 y X3.1 (Anexo 4.3; RF18, RNF07).

Cada participante se identifica con un código (P0001, P0002…) que ve en «Mis datos» y que anota en el
cuestionario del estudio; la exportación no incluye correo, nombre, peso, distrito ni ningún otro dato
personal. Una fila por participante y semana de intervención (contada desde su primer plan).

  X1.1 = planes que cumplen la energía ±10 % y los macronutrientes cada día / planes generados × 100   (x1_1)
  X2.1 = planes con costo diario ≤ presupuesto todos los días / planes generados × 100              (x1_2)
  costo diario promedio de los planes (descriptivo)                                                   (x1_3)
  X3.1 = comidas registradas como cumplidas / comidas planificadas × 100                             (x2_1)
  activos en la semana final = participantes con registro en la semana 2 / que iniciaron × 100      (x2_2)
Las claves internas (x1_1…) se conservan para no cambiar la API.
"""
import csv
import io
import statistics
from datetime import date, datetime, timezone

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from ..calculos.plan import MACROS, TOLERANCIA_ENERGIA
from ..models import Alerta, ComidaPlanificada, PlanAlimentario, PlatoRechazado, Usuario
from ..tiempo import ZONA_LIMA
from .habitos import adherencia_semanal

SEMANA_FINAL = 2  # la intervención del estudio de hábitos dura dos semanas
COLUMNAS = ["codigo", "semana", "desde", "hasta", "planes_generados", "planes_cumplen_energia_macros",
            "planes_dentro_presupuesto", "costo_diario_promedio", "comidas_planificadas", "comidas_cumplidas",
            "adherencia", "activo", "plan_simplificado", "cambios_de_plato", "alertas_perdida_rapida"]


def _fecha_lima(momento: datetime) -> date:
    """Fecha de Lima de una marca de tiempo de la base (SQLite la devuelve sin zona y en UTC)."""
    if momento.tzinfo is None:
        momento = momento.replace(tzinfo=timezone.utc)
    return momento.astimezone(ZONA_LIMA).date()


def codigo(usuario_id: int) -> str:
    return f"P{usuario_id:04d}"


def verificar_plan(db: Session, plan: PlanAlimentario) -> tuple[bool | None, bool]:
    """(cumple energía y macronutrientes todos los días, costo diario ≤ presupuesto todos los días).
    La primera es None si el plan no guardó los macronutrientes."""
    comidas = list(db.scalars(select(ComidaPlanificada).where(ComidaPlanificada.plan_id == plan.id)))
    nutricion, presupuesto = True, True
    for d in {c.dia for c in comidas}:
        dia = [c for c in comidas if c.dia == d]
        energia = sum(c.energia_kcal for c in dia)
        if sum(c.costo for c in dia) > plan.presupuesto_diario + 1e-6:
            presupuesto = False
        if any(c.proteinas_g is None for c in dia):
            nutricion = None if nutricion is not False else False
            continue
        ok = abs(energia - plan.meta_kcal) <= TOLERANCIA_ENERGIA * plan.meta_kcal + 1e-6
        for nombre, (minimo, maximo, kcal_g) in MACROS.items():
            aporte = kcal_g * sum(getattr(c, f"{nombre}_g") for c in dia)
            ok = ok and minimo * energia - 1e-6 <= aporte <= maximo * energia + 1e-6
        if not ok:
            nutricion = False
    return nutricion, presupuesto


def participantes(db: Session) -> list[int]:
    """Usuarios con rol «usuario» que generaron al menos un plan."""
    return list(db.scalars(select(Usuario.id).where(Usuario.rol == "usuario",
                                                    Usuario.id.in_(select(PlanAlimentario.usuario_id)))
                           .order_by(Usuario.id)))


def filas(db: Session, hoy: date) -> list[dict]:
    salida = []
    for uid in participantes(db):
        planes = list(db.scalars(select(PlanAlimentario).where(PlanAlimentario.usuario_id == uid)))
        rechazos = [_fecha_lima(r.rechazado_en) for r in db.scalars(select(PlatoRechazado)
                                                               .where(PlatoRechazado.usuario_id == uid))]
        alertas = list(db.scalars(select(Alerta.fecha).where(Alerta.usuario_id == uid)))
        for s in adherencia_semanal(db, uid, hoy):
            de_semana = [p for p in planes if s["desde"] <= p.inicio <= s["hasta"]]
            verif = [verificar_plan(db, p) for p in de_semana]
            salida.append({
                "codigo": codigo(uid), "semana": s["semana"], "desde": s["desde"], "hasta": s["hasta"],
                "planes_generados": len(de_semana),
                "planes_cumplen_energia_macros": sum(1 for n, _ in verif if n),
                "planes_dentro_presupuesto": sum(1 for _, b in verif if b),
                "costo_diario_promedio": (round(statistics.mean(p.costo_semanal / 7 for p in de_semana), 2)
                                          if de_semana else None),
                "comidas_planificadas": s["planificadas"], "comidas_cumplidas": s["cumplidas"],
                "adherencia": s["adherencia"], "activo": int(s["cumplidas"] > 0),
                "plan_simplificado": int(any(p.simplificado for p in de_semana)),
                "cambios_de_plato": sum(1 for f in rechazos if s["desde"] <= f <= s["hasta"]),
                "alertas_perdida_rapida": sum(1 for f in alertas if s["desde"] <= f <= s["hasta"]),
            })
    return salida


def csv_exportacion(db: Session, hoy: date) -> str:
    buffer = io.StringIO()
    escritor = csv.DictWriter(buffer, fieldnames=COLUMNAS, lineterminator="\n")
    escritor.writeheader()
    escritor.writerows(filas(db, hoy))
    return "﻿" + buffer.getvalue()  # BOM: Excel reconoce el UTF-8


def indicadores(db: Session, hoy: date) -> dict:
    datos = filas(db, hoy)
    planes = sum(f["planes_generados"] for f in datos)
    costos = [f["costo_diario_promedio"] for f in datos if f["costo_diario_promedio"] is not None]
    planificadas = sum(f["comidas_planificadas"] for f in datos)
    iniciaron = {f["codigo"] for f in datos}
    en_final = [f for f in datos if f["semana"] == SEMANA_FINAL]
    alertas = db.execute(select(Alerta.usuario_id, Alerta.fecha).join(Usuario, Usuario.id == Alerta.usuario_id)
                         .where(Usuario.rol == "usuario").order_by(Alerta.fecha.desc())).all()

    def pct(a, b):
        return round(100 * a / b, 1) if b else None
    return {
        "participantes": len(iniciaron),
        "planes_generados": planes,
        "x1_1": pct(sum(f["planes_cumplen_energia_macros"] for f in datos), planes),
        "x1_2": pct(sum(f["planes_dentro_presupuesto"] for f in datos), planes),
        "x1_3": round(statistics.mean(costos), 2) if costos else None,
        "x2_1": pct(sum(f["comidas_cumplidas"] for f in datos), planificadas),
        # Solo se calcula cuando alguien llegó a la semana final
        "x2_2": pct(sum(f["activo"] for f in en_final), len(iniciaron)) if en_final else None,
        "semana_maxima": max((f["semana"] for f in datos), default=0),
        "alertas": [{"codigo": codigo(u), "fecha": f} for u, f in alertas],
        "usuarios_registrados": db.scalar(select(func.count()).select_from(Usuario).where(Usuario.rol == "usuario")),
    }

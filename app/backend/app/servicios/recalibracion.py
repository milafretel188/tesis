"""HU16: recalibración semanal del plan (Anexo 3, Tabla «Reglas de recalibración y de reenganche»).

Al generar el plan de una semana nueva se evalúa la última semana completa con el índice A_s:
  - A_s ≥ 0,80: se mantiene el plan y se propone la siguiente meta gradual;
  - 0,50 ≤ A_s < 0,80, o una sola semana con A_s < 0,50: se mantiene el plan y se pregunta qué dificultó;
  - A_s < 0,50 dos semanas seguidas: se simplifica el plan (menos preparaciones distintas, recetas más
    rápidas) y la meta gradual baja un nivel.
El plan vuelve a la variedad normal cuando A_s llega a 0,80. Además, la meta energética se recalcula cada
2 semanas con el último peso (servicios/metas.py) y se informan las alzas de precio (HU17). Cada
evaluación queda guardada con un mensaje que explica qué cambió y por qué.
"""
from dataclasses import dataclass
from datetime import date

from sqlalchemy import select
from sqlalchemy.orm import Session

from ..calculos.plan import ResultadoPlan
from ..models import MetaEnergetica, Perfil, PlanAlimentario, Recalibracion
from .alzas import alzas
from .compras import cantidades_semana
from .habitos import adherencia_semanal
from .metas import meta_vigente
from .planes import crear_plan, plan_de_fecha

UMBRAL_AVANZAR = 0.80
UMBRAL_SIMPLIFICAR = 0.50

# Metas semanales graduales (BCT 1.1 y 1.5): cada nivel pide un poco más que el anterior
METAS_GRADUALES = [
    "Registre al menos una comida del plan cada día.",
    "Cumpla el desayuno del plan al menos 5 días de la semana.",
    "Cumpla el desayuno y el almuerzo del plan al menos 5 días.",
    "Cumpla 3 de las 4 comidas del plan al menos 5 días.",
    "Cumpla las 4 comidas del plan al menos 5 días.",
    "Cumpla las 4 comidas del plan los 7 días.",
]

DIFICULTADES = {
    "tiempo": ("No tuve tiempo para cocinar",
               "En su próximo plan daremos prioridad a las recetas más rápidas."),
    "costo": ("Los alimentos costaron más de lo previsto",
              "Revise la lista de compras: indica dónde le conviene comprar. Si su presupuesto cambió, "
              "actualícelo en «Mis datos»."),
    "gusto": ("No me gustaron algunos platos",
              "Use «Cambiar» en su plan: el plato que cambie no volverá a aparecer."),
    "horario": ("Mis horarios cambiaron",
                "Actualice las horas de sus comidas en «Mi rutina» para que los recordatorios lleguen a tiempo."),
    "otro": ("Otro motivo", "Gracias por contarnos. Lo tendremos en cuenta."),
}


def _pct(a: float) -> str:
    return f"{round(a * 100)}\u00a0%"  # sin salto de línea antes del signo


def _kcal(v: float) -> str:
    return f"{round(v):,}".replace(",", " ")


def ultima(db: Session, usuario_id: int) -> Recalibracion | None:
    return db.scalar(select(Recalibracion).where(Recalibracion.usuario_id == usuario_id)
                     .order_by(Recalibracion.semana.desc()))


def meta_gradual(db: Session, usuario_id: int) -> str:
    r = ultima(db, usuario_id)
    return METAS_GRADUALES[r.nivel_meta if r else 0]


def recalibrar(db: Session, perfil: Perfil, hoy: date) -> Recalibracion | None:
    """Evalúa la última semana completa, si aún no se evaluó. Devuelve la evaluación nueva o None."""
    usuario_id = perfil.usuario_id
    completas = [s for s in adherencia_semanal(db, usuario_id, hoy) if s["completa"]]
    if not completas:
        return None
    s = completas[-1]
    if db.scalar(select(Recalibracion.id).where(Recalibracion.usuario_id == usuario_id,
                                               Recalibracion.semana == s["semana"])):
        return None
    previa = ultima(db, usuario_id)
    nivel = previa.nivel_meta if previa else 0
    simplificado_antes = previa.simplificado if previa else False
    a = s["adherencia"]
    a_previa = completas[-2]["adherencia"] if len(completas) > 1 else None
    partes = []
    if a is None:
        regla, simplificado = "sin_datos", simplificado_antes
        partes.append(f"La semana {s['semana']} no tuvo comidas planificadas.")
    else:
        partes.append(f"En la semana {s['semana']} cumplió {s['cumplidas']} de {s['planificadas']} comidas "
                      f"({_pct(a)}).")
        if a >= UMBRAL_AVANZAR:
            regla, simplificado = "avanzar", False
            nivel = min(nivel + 1, len(METAS_GRADUALES) - 1)
            partes.append("¡Muy bien! Mantenemos su plan" +
                          (" y vuelve a tener más variedad." if simplificado_antes else ".") +
                          f" Su nueva meta para esta semana: {METAS_GRADUALES[nivel]}")
        elif a < UMBRAL_SIMPLIFICAR and a_previa is not None and a_previa < UMBRAL_SIMPLIFICAR:
            regla, simplificado = "simplificar", True
            nivel = max(nivel - 1, 0)
            partes.append("Por segunda semana seguida cumplió menos de la mitad de las comidas, así que "
                          "simplificamos su plan: menos platos distintos y recetas más sencillas. Su meta para "
                          f"esta semana es más pequeña: {METAS_GRADUALES[nivel]}")
        else:
            regla, simplificado = "preguntar", simplificado_antes
            partes.append("Mantenemos su plan. ¿Qué le dificultó cumplirlo? Su respuesta nos ayuda a ajustarlo. "
                          f"Su meta para esta semana sigue siendo: {METAS_GRADUALES[nivel]}")

    anterior = db.scalar(select(MetaEnergetica).where(MetaEnergetica.usuario_id == usuario_id)
                         .order_by(MetaEnergetica.fecha.desc(), MetaEnergetica.id.desc()))
    antes = anterior.meta_kcal if anterior else None
    despues = meta_vigente(db, perfil, hoy).registro.meta_kcal
    if antes is not None and abs(despues - antes) >= 1:
        partes.append(f"Su meta de energía pasó de {_kcal(antes)} a {_kcal(despues)} kcal al día, calculada con "
                      "su último peso registrado.")

    lista_alzas = []
    plan_semana = plan_de_fecha(db, usuario_id, s["hasta"])
    if plan_semana is not None:
        lista_alzas = alzas(db, cantidades_semana(db, plan_semana).keys(), plan_semana.inicio, hoy)
        if lista_alzas:
            nombres = ", ".join(x["alimento"] for x in lista_alzas[:3])
            partes.append(f"Subió el precio de {nombres}; le proponemos alimentos parecidos más baratos.")

    r = Recalibracion(usuario_id=usuario_id, semana=s["semana"], desde=s["desde"], hasta=s["hasta"], adherencia=a,
                      regla=regla, simplificado=simplificado, nivel_meta=nivel, mensaje=" ".join(partes),
                      meta_kcal_antes=antes, meta_kcal_despues=despues, alzas=lista_alzas)
    db.add(r)
    db.commit()
    return r


@dataclass
class PlanSemanal:
    plan: PlanAlimentario | None
    resultado: ResultadoPlan
    recalibracion: Recalibracion | None


def siguiente_plan(db: Session, perfil: Perfil, hoy: date) -> PlanSemanal:
    """Genera el plan desde hoy, con la recalibración de la semana anterior si corresponde."""
    nueva = recalibrar(db, perfil, hoy)
    vigente = ultima(db, perfil.usuario_id)
    simplificado = bool(vigente and vigente.simplificado)
    rapidas = bool(vigente and vigente.dificultad == "tiempo")
    meta = meta_vigente(db, perfil, hoy).registro.meta_kcal
    plan, resultado = crear_plan(db, perfil.usuario_id, perfil, meta, inicio=hoy, simplificado=simplificado,
                                 preferir_rapidas=rapidas)
    return PlanSemanal(plan, resultado, nueva)

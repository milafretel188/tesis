"""HU11: cambiar un plato del plan por otro equivalente (RF11).

Alternativas de una comida: preparaciones del mismo tipo de comida, sin alérgenos ni platos rechazados,
que no superen las repeticiones semanales del plan y que, en alguno de los tamaños de porción:
  - tengan una energía dentro de ±10 % de la comida que reemplazan;
  - mantengan la energía del día entre 0,9E y 1,1E;
  - mantengan el costo del día dentro del presupuesto.
Se proponen hasta 3, primero las de energía más cercana. El plato cambiado no vuelve a proponerse.
"""
from dataclasses import dataclass

from sqlalchemy import select
from sqlalchemy.orm import Session

from ..calculos.plan import DIAS, MAX_REPETICIONES, TAMANOS, TOLERANCIA_ENERGIA
from ..models import ComidaPlanificada, Perfil, PlanAlimentario, PlatoRechazado
from .costos import Precios
from .planes import candidatos

MAX_ALTERNATIVAS = 3


@dataclass
class Alternativa:
    preparacion_id: int
    nombre: str
    tamano: float
    energia_kcal: float
    costo: float
    costo_dia: float
    proteinas_g: float = 0.0
    grasas_g: float = 0.0
    carbohidratos_g: float = 0.0


class CambioNoPermitido(ValueError):
    pass


def alternativas(db: Session, perfil: Perfil, plan: PlanAlimentario, comida: ComidaPlanificada) -> list[Alternativa]:
    comidas = list(db.scalars(select(ComidaPlanificada).where(ComidaPlanificada.plan_id == plan.id)))
    resto_dia = [c for c in comidas if c.dia == comida.dia and c.id != comida.id]
    energia_resto = sum(c.energia_kcal for c in resto_dia)
    costo_resto = sum(c.costo for c in resto_dia)
    usos: dict[int, int] = {}
    for c in comidas:
        if c.id != comida.id:
            usos[c.preparacion_id] = usos.get(c.preparacion_id, 0) + 1
    tope = DIAS if plan.variedad_relajada else MAX_REPETICIONES

    lista, _ = candidatos(db, perfil, Precios(db))
    propuestas = []
    for cand in lista:
        if cand.tipo != comida.tipo_comida or cand.id == comida.preparacion_id or usos.get(cand.id, 0) >= tope:
            continue
        validos = []
        for s in TAMANOS:
            energia, costo = cand.energia * s, cand.costo * s
            if (abs(energia - comida.energia_kcal) <= TOLERANCIA_ENERGIA * comida.energia_kcal
                    and (1 - TOLERANCIA_ENERGIA) * plan.meta_kcal <= energia_resto + energia
                    <= (1 + TOLERANCIA_ENERGIA) * plan.meta_kcal
                    and costo_resto + costo <= plan.presupuesto_diario + 1e-9):
                validos.append(Alternativa(cand.id, cand.nombre, s, energia, costo, costo_resto + costo,
                                           cand.proteinas * s, cand.grasas * s, cand.carbohidratos * s))
        if validos:
            propuestas.append(min(validos, key=lambda a: abs(a.energia_kcal - comida.energia_kcal)))
    propuestas.sort(key=lambda a: (abs(a.energia_kcal - comida.energia_kcal), a.costo))
    return propuestas[:MAX_ALTERNATIVAS]


def cambiar(db: Session, perfil: Perfil, plan: PlanAlimentario, comida: ComidaPlanificada,
            preparacion_id: int) -> Alternativa:
    elegida = next((a for a in alternativas(db, perfil, plan, comida) if a.preparacion_id == preparacion_id), None)
    if elegida is None:
        raise CambioNoPermitido("Esa preparación no es una alternativa válida para esta comida")
    rechazada = comida.preparacion_id
    if db.scalar(select(PlatoRechazado).where(PlatoRechazado.usuario_id == perfil.usuario_id,
                                             PlatoRechazado.preparacion_id == rechazada)) is None:
        db.add(PlatoRechazado(usuario_id=perfil.usuario_id, preparacion_id=rechazada))
    plan.costo_semanal += elegida.costo - comida.costo
    comida.preparacion_id, comida.tamano = elegida.preparacion_id, elegida.tamano
    comida.energia_kcal, comida.costo = elegida.energia_kcal, elegida.costo
    comida.proteinas_g, comida.grasas_g = elegida.proteinas_g, elegida.grasas_g
    comida.carbohidratos_g = elegida.carbohidratos_g
    db.commit()
    return elegida

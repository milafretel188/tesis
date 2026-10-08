"""HU09: arma los candidatos desde el catálogo, genera el plan semanal y lo guarda."""
from datetime import date

from sqlalchemy import select, update
from sqlalchemy.orm import Session

from ..calculos.plan import Candidato, ResultadoPlan, generar_plan
from ..models import Alimento, ComidaPlanificada, Ingrediente, Perfil, PlanAlimentario, Preparacion
from .costos import Precios, normalizar, resumir


def _excluidas(db: Session, perfil: Perfil) -> set[int]:
    """Preparaciones con algún alimento que coincide con una alergia o un rechazo del perfil (restricción g)."""
    terminos = [normalizar(t) for t in (perfil.alergias or []) + (perfil.preferencias or []) if t.strip()]
    if not terminos:
        return set()
    excluidas = set()
    for prep_id, nombre in db.execute(select(Ingrediente.preparacion_id, Alimento.nombre)
                                      .join(Alimento, Ingrediente.alimento_id == Alimento.id)):
        if any(t in normalizar(nombre) for t in terminos):
            excluidas.add(prep_id)
    return excluidas


def candidatos(db: Session, perfil: Perfil, precios: Precios) -> tuple[list[Candidato], list[str]]:
    """Preparaciones activas con costo conocido. Devuelve también las omitidas por falta de precio."""
    excluidas = _excluidas(db, perfil)
    lista, sin_precio = [], []
    for p in db.scalars(select(Preparacion).where(Preparacion.activa)):
        if p.id in excluidas:
            continue
        r = resumir(db, p, precios)
        if r.costo_porcion is None:
            sin_precio.append(p.nombre)
            continue
        lista.append(Candidato(id=p.id, nombre=p.nombre, tipo=p.tipo_comida, energia=r.energia_kcal,
                               proteinas=r.proteinas_g, grasas=r.grasas_g, carbohidratos=r.carbohidratos_g,
                               costo=r.costo_porcion, fruta_verdura=r.porciones_fruta_verdura))
    return lista, sin_precio


def crear_plan(db: Session, usuario_id: int, perfil: Perfil, meta_kcal: float,
               inicio: date | None = None) -> tuple[PlanAlimentario | None, ResultadoPlan]:
    precios = Precios(db)
    lista, _ = candidatos(db, perfil, precios)
    resultado = generar_plan(lista, meta_kcal, perfil.presupuesto_diario)
    if not resultado.factible:
        return None, resultado
    db.execute(update(PlanAlimentario).where(PlanAlimentario.usuario_id == usuario_id,
                                             PlanAlimentario.vigente).values(vigente=False))
    plan = PlanAlimentario(usuario_id=usuario_id, inicio=inicio or date.today(), meta_kcal=meta_kcal,
                           presupuesto_diario=perfil.presupuesto_diario,
                           costo_semanal=sum(c.costo for c in resultado.comidas),
                           variedad_relajada=resultado.variedad_relajada, segundos=resultado.segundos)
    db.add(plan)
    db.flush()
    for c in resultado.comidas:
        db.add(ComidaPlanificada(plan_id=plan.id, dia=c.dia, tipo_comida=c.tipo, preparacion_id=c.candidato.id,
                                 tamano=c.tamano, energia_kcal=c.energia, costo=c.costo))
    db.commit()
    return plan, resultado


def plan_vigente(db: Session, usuario_id: int) -> PlanAlimentario | None:
    return db.scalar(select(PlanAlimentario).where(PlanAlimentario.usuario_id == usuario_id,
                                                   PlanAlimentario.vigente)
                     .order_by(PlanAlimentario.generado_en.desc(), PlanAlimentario.id.desc()))

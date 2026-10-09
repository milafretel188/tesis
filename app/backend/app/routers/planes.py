"""HU09: plan semanal dentro del presupuesto. HU10: lista de compras y mercado sugerido. HU11: cambiar un plato.
HU16: cada plan nuevo aplica la recalibración de la semana anterior."""
from datetime import timedelta

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..calculos.plan import TIPOS
from ..db import get_db
from ..models import ComidaPlanificada, PlanAlimentario, Preparacion, Usuario
from ..schemas import CambioPlato
from ..seguridad import usuario_actual
from ..servicios.compras import cantidades_semana, lista_de_compras
from ..servicios.alzas import alzas
from ..servicios.planes import plan_vigente
from ..servicios.recalibracion import siguiente_plan
from ..tiempo import hoy as hoy_lima
from ..servicios.sustituciones import CambioNoPermitido, alternativas, cambiar
from .requerimientos import perfil_habilitado, perfil_y_meta

router = APIRouter(prefix="/api/planes", tags=["HU09–HU10 plan y compras"])

DIAS_SEMANA = ("lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo")


def detalle_plan(db: Session, plan: PlanAlimentario) -> dict:
    filas = db.execute(select(ComidaPlanificada, Preparacion.nombre)
                       .join(Preparacion, ComidaPlanificada.preparacion_id == Preparacion.id)
                       .where(ComidaPlanificada.plan_id == plan.id)).all()
    dias = []
    for d in range(7):
        comidas = sorted((c for c, _ in filas if c.dia == d), key=lambda c: TIPOS.index(c.tipo_comida))
        nombres = {c.id: n for c, n in filas}
        fecha = plan.inicio + timedelta(days=d)
        dias.append({
            "dia": d, "fecha": fecha, "nombre": DIAS_SEMANA[fecha.weekday()],
            "energia_kcal": round(sum(c.energia_kcal for c in comidas)),
            "costo": round(sum(c.costo for c in comidas), 2),
            "comidas": [{"id": c.id, "tipo_comida": c.tipo_comida, "preparacion_id": c.preparacion_id,
                         "preparacion": nombres[c.id], "tamano": c.tamano,
                         "energia_kcal": round(c.energia_kcal), "costo": round(c.costo, 2)} for c in comidas],
        })
    return {"id": plan.id, "inicio": plan.inicio, "meta_kcal": round(plan.meta_kcal),
            "simplificado": plan.simplificado, "terminado": plan.inicio + timedelta(days=7) <= hoy_lima(),
            "presupuesto_diario": plan.presupuesto_diario, "costo_semanal": round(plan.costo_semanal, 2),
            "variedad_relajada": plan.variedad_relajada, "segundos": round(plan.segundos, 2), "dias": dias}


@router.post("", status_code=status.HTTP_201_CREATED)
def generar(usuario: Usuario = Depends(usuario_actual), db: Session = Depends(get_db)):
    perfil, _ = perfil_y_meta(db, usuario)
    semana = siguiente_plan(db, perfil, hoy_lima())
    recalibracion = semana.recalibracion.mensaje if semana.recalibracion else None
    if semana.plan is None:
        raise HTTPException(422, {"mensaje": semana.resultado.mensaje, "recalibracion": recalibracion,
                                  "presupuesto_minimo": semana.resultado.presupuesto_minimo})
    salida = detalle_plan(db, semana.plan)
    salida["mensaje"] = semana.resultado.mensaje or None
    salida["recalibracion"] = recalibracion
    return salida


@router.get("/actual")
def actual(usuario: Usuario = Depends(usuario_actual), db: Session = Depends(get_db)):
    plan = plan_vigente(db, usuario.id)
    if plan is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Aún no tiene un plan; genérelo desde esta pantalla")
    return detalle_plan(db, plan)


@router.get("/actual/compras")
def compras(usuario: Usuario = Depends(usuario_actual), db: Session = Depends(get_db)):
    perfil, _ = perfil_habilitado(db, usuario)
    plan = plan_vigente(db, usuario.id)
    if plan is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Aún no tiene un plan")
    salida = lista_de_compras(db, plan, perfil)
    # HU17: alimentos que subieron más de 15 % desde que se armó el plan, con sustitutos más baratos
    salida["alzas"] = alzas(db, cantidades_semana(db, plan).keys(), plan.inicio, hoy_lima())
    return salida


def _comida_del_plan(db: Session, usuario: Usuario, comida_id: int):
    perfil, _ = perfil_habilitado(db, usuario)
    plan = plan_vigente(db, usuario.id)
    comida = db.get(ComidaPlanificada, comida_id)
    if plan is None or comida is None or comida.plan_id != plan.id:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Esa comida no está en su plan vigente")
    return perfil, plan, comida


def _alternativa(a) -> dict:
    return {"preparacion_id": a.preparacion_id, "preparacion": a.nombre, "tamano": a.tamano,
            "energia_kcal": round(a.energia_kcal), "costo": round(a.costo, 2), "costo_dia": round(a.costo_dia, 2)}


@router.get("/actual/comidas/{comida_id}/alternativas")
def ver_alternativas(comida_id: int, usuario: Usuario = Depends(usuario_actual), db: Session = Depends(get_db)):
    perfil, plan, comida = _comida_del_plan(db, usuario, comida_id)
    return [_alternativa(a) for a in alternativas(db, perfil, plan, comida)]


@router.put("/actual/comidas/{comida_id}")
def cambiar_plato(comida_id: int, datos: CambioPlato, usuario: Usuario = Depends(usuario_actual),
                  db: Session = Depends(get_db)):
    perfil, plan, comida = _comida_del_plan(db, usuario, comida_id)
    rechazada = comida.preparacion_id
    try:
        cambiar(db, perfil, plan, comida, datos.preparacion_id)
    except CambioNoPermitido as e:
        raise HTTPException(422, str(e)) from e
    salida = detalle_plan(db, plan)
    # El plato rechazado no se vuelve a proponer, pero puede seguir en otros días de este plan
    salida["otros_dias_con_el_plato"] = [d["nombre"] for d in salida["dias"]
                                        if any(c["preparacion_id"] == rechazada for c in d["comidas"])]
    return salida

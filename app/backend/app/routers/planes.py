"""HU09: plan semanal dentro del presupuesto. HU10: lista de compras y mercado sugerido."""
from datetime import timedelta

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..calculos.plan import TIPOS
from ..db import get_db
from ..models import ComidaPlanificada, PlanAlimentario, Preparacion, Usuario
from ..seguridad import usuario_actual
from ..servicios.compras import lista_de_compras
from ..servicios.planes import crear_plan, plan_vigente
from .requerimientos import perfil_habilitado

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
            "comidas": [{"tipo_comida": c.tipo_comida, "preparacion_id": c.preparacion_id,
                         "preparacion": nombres[c.id], "tamano": c.tamano,
                         "energia_kcal": round(c.energia_kcal), "costo": round(c.costo, 2)} for c in comidas],
        })
    return {"id": plan.id, "inicio": plan.inicio, "meta_kcal": round(plan.meta_kcal),
            "presupuesto_diario": plan.presupuesto_diario, "costo_semanal": round(plan.costo_semanal, 2),
            "variedad_relajada": plan.variedad_relajada, "segundos": round(plan.segundos, 2), "dias": dias}


@router.post("", status_code=status.HTTP_201_CREATED)
def generar(usuario: Usuario = Depends(usuario_actual), db: Session = Depends(get_db)):
    perfil, req = perfil_habilitado(db, usuario)
    plan, resultado = crear_plan(db, usuario.id, perfil, req.meta)
    if plan is None:
        raise HTTPException(422,
                            {"mensaje": resultado.mensaje, "presupuesto_minimo": resultado.presupuesto_minimo})
    salida = detalle_plan(db, plan)
    salida["mensaje"] = resultado.mensaje or None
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
    return lista_de_compras(db, plan, perfil)

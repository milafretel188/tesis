"""HU08: receta, porciones, nutrientes y costo actualizado de cada preparación (RF09)."""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..db import get_db
from ..models import TIPOS_COMIDA, Preparacion, Usuario
from ..schemas import PreparacionDetalle, PreparacionResumen
from ..seguridad import usuario_actual
from ..servicios.costos import Precios, ResumenPreparacion, resumir

router = APIRouter(prefix="/api/preparaciones", tags=["HU08 preparaciones"])


def _resumen(r: ResumenPreparacion) -> dict:
    p = r.preparacion
    return dict(id=p.id, nombre=p.nombre, tipo_comida=p.tipo_comida, revisada=p.revisada, tiempo_min=p.tiempo_min,
                costo_porcion=round(r.costo_porcion, 2) if r.costo_porcion is not None else None,
                energia_kcal=round(r.energia_kcal), proteinas_g=round(r.proteinas_g, 1),
                grasas_g=round(r.grasas_g, 1), carbohidratos_g=round(r.carbohidratos_g, 1),
                porciones_fruta_verdura=round(r.porciones_fruta_verdura, 1))


@router.get("", response_model=list[PreparacionResumen])
def listar(tipo: str | None = None, db: Session = Depends(get_db), _: Usuario = Depends(usuario_actual)):
    if tipo is not None and tipo not in TIPOS_COMIDA:
        raise HTTPException(422, f"tipo debe ser uno de {TIPOS_COMIDA}")
    consulta = select(Preparacion).where(Preparacion.activa).order_by(Preparacion.nombre)
    if tipo:
        consulta = consulta.where(Preparacion.tipo_comida == tipo)
    precios = Precios(db)
    return [_resumen(resumir(db, p, precios)) for p in db.scalars(consulta)]


@router.get("/{preparacion_id}", response_model=PreparacionDetalle)
def detalle(preparacion_id: int, db: Session = Depends(get_db), _: Usuario = Depends(usuario_actual)):
    p = db.get(Preparacion, preparacion_id)
    if p is None or not p.activa:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Preparación no encontrada")
    r = resumir(db, p, Precios(db))
    return {**_resumen(r), "pasos": [x for x in p.pasos.split("\n") if x.strip()],
            "ingredientes": r.ingredientes, "sin_precio": r.sin_precio}

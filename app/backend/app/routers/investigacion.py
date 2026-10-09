"""HU19: indicadores del estudio y exportación anonimizada en CSV (RF18, RNF07). Solo para el rol investigador."""
from fastapi import APIRouter, Depends, Response
from sqlalchemy.orm import Session

from ..db import get_db
from ..models import Usuario
from ..seguridad import requiere_rol
from ..servicios import investigacion
from ..tiempo import hoy as hoy_lima

router = APIRouter(prefix="/api/investigacion", tags=["HU19 datos del estudio"])
solo_investigador = requiere_rol("investigador")


@router.get("/indicadores")
def indicadores(_: Usuario = Depends(solo_investigador), db: Session = Depends(get_db)):
    return investigacion.indicadores(db, hoy_lima())


@router.get("/exportacion.csv")
def exportar(_: Usuario = Depends(solo_investigador), db: Session = Depends(get_db)):
    hoy = hoy_lima()
    return Response(investigacion.csv_exportacion(db, hoy), media_type="text/csv; charset=utf-8",
                    headers={"Content-Disposition": f'attachment; filename="datos_estudio_{hoy:%Y%m%d}.csv"'})

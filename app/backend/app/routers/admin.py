"""Panel de administración: extracción de precios (HU05, HU07) y vínculo SISAP–Tablas (HU06)."""
from datetime import date

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..db import get_db
from ..models import Alimento, CorridaExtraccion, Equivalencia, Precio, Usuario
from ..schemas import (AlimentoSalida, CorridaSalida, EquivalenciaEntrada, EstadoPrecios,
                       ProductoSinVinculo)
from ..seguridad import requiere_rol
from ..servicios.costos import UBIGEO_LIMA
from ..servicios.precios import ultima_fecha_con_precios
from ..tareas import extraccion_diaria
from ..tiempo import hoy as hoy_lima

router = APIRouter(prefix="/api/admin", tags=["Administración (HU05–HU07)"])

solo_admin = requiere_rol("admin")
admin_o_investigador = requiere_rol("admin", "investigador")
DIAS_ALERTA = 2  # sin precios nuevos por más de 2 días -> alerta (HU07)


@router.post("/precios/actualizar", status_code=status.HTTP_202_ACCEPTED)
def actualizar(tareas: BackgroundTasks, _: Usuario = Depends(solo_admin)):
    """Lanza una extracción en segundo plano (tarda varios minutos)."""
    tareas.add_task(extraccion_diaria)
    return {"mensaje": "Extracción iniciada; revise la bitácora en unos minutos."}


def _corridas(db: Session) -> list[CorridaSalida]:
    corridas = db.scalars(select(CorridaExtraccion).order_by(CorridaExtraccion.inicio.desc()).limit(30))
    return [CorridaSalida.model_validate(c, from_attributes=True) for c in corridas]


@router.get("/extracciones", response_model=list[CorridaSalida])
def bitacora(db: Session = Depends(get_db), _: Usuario = Depends(admin_o_investigador)):
    return _corridas(db)


@router.get("/estado-precios", response_model=EstadoPrecios)
def estado_precios(db: Session = Depends(get_db), _: Usuario = Depends(admin_o_investigador)):
    """HU07: última fecha con precios, días sin datos nuevos y bitácora."""
    ultima = ultima_fecha_con_precios(db)
    dias = (hoy_lima() - ultima).days if ultima else None
    alerta = None
    if ultima is None:
        alerta = "Todavía no hay precios cargados."
    elif dias > DIAS_ALERTA:
        alerta = f"No hay precios nuevos desde hace {dias} días; los planes usan los últimos precios válidos."
    corridas = _corridas(db)
    if corridas and corridas[0].estado == "error":
        alerta = (alerta + " " if alerta else "") + "La última extracción falló."
    return EstadoPrecios(ultima_fecha=ultima, dias_sin_precios=dias, alerta=alerta, corridas=corridas)


@router.get("/productos-sin-vinculo", response_model=list[ProductoSinVinculo])
def productos_sin_vinculo(db: Session = Depends(get_db), _: Usuario = Depends(admin_o_investigador)):
    """HU06: productos con precio en Lima que aún no tienen alimento de las Tablas asignado."""
    vinculados = set(db.scalars(select(Equivalencia.producto_sisap)))
    filas = db.execute(select(Precio.producto, Precio.fuente, Precio.precio, Precio.unidad, Precio.fecha)
                       .where(Precio.ubigeo == UBIGEO_LIMA, Precio.fuente.in_(("minorista_ciudades", "mayorista_lima")))
                       .order_by(Precio.fecha)).all()
    productos: dict[str, dict] = {}
    for producto, fuente, precio, unidad, _fecha in filas:
        if producto in vinculados:
            continue
        d = productos.setdefault(producto, {"producto": producto, "fuentes": set(), "unidad": None})
        d["fuentes"].add(fuente)
        d["ultimo_precio"] = precio
        d["unidad"] = unidad or d["unidad"]
    return [ProductoSinVinculo(**{**d, "fuentes": sorted(d["fuentes"])}) for d in sorted(productos.values(), key=lambda x: x["producto"])]


@router.put("/equivalencias", status_code=status.HTTP_200_OK)
def guardar_equivalencia(datos: EquivalenciaEntrada, db: Session = Depends(get_db), _: Usuario = Depends(solo_admin)):
    alimento = db.scalar(select(Alimento).where(Alimento.codigo == datos.alimento_codigo))
    if alimento is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "No existe un alimento con ese código")
    eq = db.scalar(select(Equivalencia).where(Equivalencia.producto_sisap == datos.producto_sisap))
    campos = dict(alimento_id=alimento.id, kg_por_unidad=datos.kg_por_unidad, revisado=datos.revisado, nota=datos.nota)
    if eq is None:
        db.add(Equivalencia(producto_sisap=datos.producto_sisap, **campos))
    else:
        for k, v in campos.items():
            setattr(eq, k, v)
    db.commit()
    return {"mensaje": f"'{datos.producto_sisap}' vinculado a '{alimento.nombre}'"}


@router.get("/alimentos", response_model=list[AlimentoSalida])
def buscar_alimentos(q: str = "", db: Session = Depends(get_db), _: Usuario = Depends(admin_o_investigador)):
    consulta = select(Alimento).order_by(Alimento.nombre).limit(30)
    if q:
        consulta = consulta.where(Alimento.nombre.ilike(f"%{q}%"))
    return [AlimentoSalida(codigo=a.codigo, nombre=a.nombre, grupo=a.grupo, energia_kcal=a.energia_kcal)
            for a in db.scalars(consulta)]

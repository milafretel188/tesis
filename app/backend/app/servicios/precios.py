"""HU05: carga de precios del SISAP (RF06, RNF03).

Se usa la interfaz sisap.api.obtener_precios. Cada corrida queda en CorridaExtraccion. Si la extracción
falla, no se borra nada: la plataforma sigue usando los últimos precios válidos (CP03).
"""
import logging
from datetime import date, datetime, timedelta, timezone

import pandas as pd
from sqlalchemy import select
from sqlalchemy.orm import Session

from sisap.api import ErrorExtraccion, obtener_precios

from ..models import CorridaExtraccion, Precio
from ..tiempo import hoy as hoy_lima

logger = logging.getLogger(__name__)

DIAS_VENTANA = 10  # las ventanas se superponen entre corridas: recoge datos publicados con retraso


def _ahora() -> datetime:
    return datetime.now(timezone.utc)


def guardar_precios(db: Session, df: pd.DataFrame) -> tuple[int, int]:
    """Inserta los precios nuevos y corrige los que el portal cambió. Devuelve (nuevos, actualizados)."""
    if df.empty:
        return 0, 0
    desde, hasta = min(df["fecha"]), max(df["fecha"])
    existentes = {
        (p.fecha, p.fuente, p.ubigeo, p.mercado, p.producto): p
        for p in db.scalars(select(Precio).where(Precio.fecha >= desde, Precio.fecha <= hasta))
    }
    nuevos = actualizados = 0
    for fila in df.itertuples(index=False):
        mercado = fila.mercado or ""
        clave = (fila.fecha, fila.fuente, str(fila.ubigeo), mercado, fila.producto)
        precio = float(fila.precio)
        actual = existentes.get(clave)
        if actual is None:
            nuevo = Precio(fecha=fila.fecha, fuente=fila.fuente, tipo=fila.tipo, mercado=mercado,
                           ciudad=fila.ciudad, ubigeo=str(fila.ubigeo), producto=fila.producto,
                           unidad=fila.unidad if isinstance(fila.unidad, str) else None, precio=precio)
            db.add(nuevo)
            existentes[clave] = nuevo
            nuevos += 1
        elif abs(actual.precio - precio) > 1e-9:
            actual.precio = precio
            actualizados += 1
    return nuevos, actualizados


def actualizar_precios(db: Session, desde: date | None = None, hasta: date | None = None,
                       obtener=obtener_precios) -> CorridaExtraccion:
    """Ejecuta una corrida completa y la registra. `obtener` se reemplaza en las pruebas."""
    hasta = hasta or hoy_lima()
    desde = desde or hasta - timedelta(days=DIAS_VENTANA)
    corrida = CorridaExtraccion(inicio=_ahora(), estado="en curso")
    db.add(corrida)
    db.commit()
    try:
        df = obtener(desde, hasta)
        corrida.registros_nuevos, corrida.registros_actualizados = guardar_precios(db, df)
        errores = df.attrs.get("errores", [])
        corrida.estado = "parcial" if errores else "ok"
        corrida.errores = " | ".join(errores) or None
    except Exception as err:  # ErrorExtraccion u otra falla: no se pierde nada de lo ya cargado
        db.rollback()
        corrida.estado = "error"
        corrida.errores = str(err) if isinstance(err, ErrorExtraccion) else f"{type(err).__name__}: {err}"
        logger.warning("Extracción de precios fallida; se mantienen los últimos precios válidos: %s", err)
    corrida.fin = _ahora()
    db.add(corrida)
    db.commit()
    db.refresh(corrida)
    return corrida


def ultima_fecha_con_precios(db: Session) -> date | None:
    return db.scalar(select(Precio.fecha).order_by(Precio.fecha.desc()).limit(1))

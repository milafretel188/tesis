"""Tareas programadas con APScheduler: extracción diaria de precios (HU05) y recordatorios (HU14)."""
import logging

from apscheduler.schedulers.background import BackgroundScheduler

from .config import settings
from .db import SessionLocal
from .servicios.precios import actualizar_precios
from . import tiempo

logger = logging.getLogger(__name__)


def extraccion_diaria() -> None:
    db = SessionLocal()
    try:
        corrida = actualizar_precios(db)
        logger.info("Extracción de precios: %s (%s nuevos)", corrida.estado, corrida.registros_nuevos)
    finally:
        db.close()


def revisar_recordatorios() -> None:
    from .servicios.recordatorios import revisar
    db = SessionLocal()
    try:
        enviados = revisar(db, tiempo.ahora())
        if enviados:
            logger.info("Recordatorios enviados: %s", enviados)
    finally:
        db.close()


def crear_programador() -> BackgroundScheduler:
    programador = BackgroundScheduler(timezone="America/Lima")
    if settings.programar_extraccion:
        programador.add_job(extraccion_diaria, "cron", hour=settings.hora_extraccion, minute=0,
                            id="extraccion_precios", replace_existing=True, max_instances=1, coalesce=True)
    if settings.programar_recordatorios:
        programador.add_job(revisar_recordatorios, "cron", minute="*", id="recordatorios",
                            replace_existing=True, max_instances=1, coalesce=True)
    return programador

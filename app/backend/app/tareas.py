"""Tareas programadas con APScheduler (HU05: extracción diaria de precios)."""
import logging

from apscheduler.schedulers.background import BackgroundScheduler

from .config import settings
from .db import SessionLocal
from .servicios.precios import actualizar_precios

logger = logging.getLogger(__name__)


def extraccion_diaria() -> None:
    db = SessionLocal()
    try:
        corrida = actualizar_precios(db)
        logger.info("Extracción de precios: %s (%s nuevos)", corrida.estado, corrida.registros_nuevos)
    finally:
        db.close()


def crear_programador() -> BackgroundScheduler:
    programador = BackgroundScheduler(timezone="America/Lima")
    programador.add_job(extraccion_diaria, "cron", hour=settings.hora_extraccion, minute=0,
                        id="extraccion_precios", replace_existing=True, max_instances=1, coalesce=True)
    return programador

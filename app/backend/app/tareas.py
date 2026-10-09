"""Tareas programadas con APScheduler: extracción diaria de precios (HU05), recordatorios (HU14) y plan de cada
semana con recalibración (HU16)."""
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


def planes_semanales() -> None:
    from .servicios.semanal import generar_planes_vencidos
    db = SessionLocal()
    try:
        generados = generar_planes_vencidos(db, tiempo.hoy())
        if generados:
            logger.info("Planes semanales generados: %s", generados)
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
    if settings.programar_planes:
        programador.add_job(planes_semanales, "cron", hour=settings.hora_planes, minute=0, id="planes_semanales",
                            replace_existing=True, max_instances=1, coalesce=True)
    return programador

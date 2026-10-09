"""Fecha y hora de Lima. El servidor de despliegue puede estar en UTC; las comidas, los registros y los
recordatorios se cuentan en la hora del usuario."""
from datetime import date, datetime
from zoneinfo import ZoneInfo

ZONA_LIMA = ZoneInfo("America/Lima")


def ahora() -> datetime:
    return datetime.now(ZONA_LIMA)


def hoy() -> date:
    return ahora().date()

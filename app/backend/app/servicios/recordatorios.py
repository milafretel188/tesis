"""HU14: recordatorios en los momentos de la rutina (HU12) y mensaje de reenganche, por Web Push.

Cada minuto, el programador revisa:
  - los momentos con recordatorio activo cuya hora llegó en los últimos 30 minutos, si la comida de hoy
    aún no está registrada;
  - a la hora de reenganche, a los usuarios con tres días sin registros (como máximo un mensaje cada tres
    días).
Cada envío queda en la bitácora `notificaciones`, que evita repetirlo. Las suscripciones vencidas
(respuesta 404 o 410 del servicio push) se eliminan.
"""
import json
import logging
from dataclasses import dataclass
from datetime import datetime, timedelta

from sqlalchemy import select
from sqlalchemy.orm import Session

from ..config import settings
from ..models import MomentoComida, Notificacion, SuscripcionPush
from .habitos import DIAS_SIN_REGISTRO, comidas_de_fecha, frase_si_entonces, mensaje_reenganche, registros_de_fecha

logger = logging.getLogger(__name__)

VENTANA_MINUTOS = 30
REENGANCHE = "reenganche"


@dataclass
class Mensaje:
    usuario_id: int
    clave: str
    titulo: str
    cuerpo: str
    url: str = "/hoy"


def _minutos(hora: str) -> int:
    h, m = hora.split(":")
    return int(h) * 60 + int(m)


def _ya_enviado(db: Session, usuario_id: int, clave: str, desde) -> bool:
    return db.scalar(select(Notificacion.id).where(Notificacion.usuario_id == usuario_id,
                                                  Notificacion.clave == clave,
                                                  Notificacion.fecha >= desde).limit(1)) is not None


def recordatorios_pendientes(db: Session, momento: datetime) -> list[Mensaje]:
    hoy, minuto = momento.date(), momento.hour * 60 + momento.minute
    mensajes = []
    for m in db.scalars(select(MomentoComida).where(MomentoComida.recordatorio)):
        if not 0 <= minuto - _minutos(m.hora) < VENTANA_MINUTOS:
            continue
        if _ya_enviado(db, m.usuario_id, m.tipo_comida, hoy):
            continue
        comida = comidas_de_fecha(db, m.usuario_id, hoy).get(m.tipo_comida)
        if comida is None or m.tipo_comida in registros_de_fecha(db, m.usuario_id, hoy):
            continue
        mensajes.append(Mensaje(m.usuario_id, m.tipo_comida, f"Es momento de su {m.tipo_comida}",
                                frase_si_entonces(m.momento, m.tipo_comida, comida[1])))
    return mensajes


def reenganches_pendientes(db: Session, momento: datetime) -> list[Mensaje]:
    hoy, minuto = momento.date(), momento.hour * 60 + momento.minute
    if not 0 <= minuto - _minutos(settings.hora_reenganche) < VENTANA_MINUTOS:
        return []
    mensajes = []
    for usuario_id in sorted(set(db.scalars(select(SuscripcionPush.usuario_id)))):
        if _ya_enviado(db, usuario_id, REENGANCHE, hoy - timedelta(days=DIAS_SIN_REGISTRO - 1)):
            continue
        texto = mensaje_reenganche(db, usuario_id, hoy, f"{momento:%H:%M}")
        if texto:
            mensajes.append(Mensaje(usuario_id, REENGANCHE, "¿Retomamos su plan?", texto))
    return mensajes


def _webpush(suscripcion: SuscripcionPush, datos: str) -> None:
    from pywebpush import webpush
    webpush({"endpoint": suscripcion.endpoint, "keys": {"p256dh": suscripcion.p256dh, "auth": suscripcion.auth}},
            datos, vapid_private_key=settings.vapid_clave_privada,
            vapid_claims={"sub": settings.vapid_contacto}, ttl=3600)


def push_configurado() -> bool:
    return bool(settings.vapid_clave_publica and settings.vapid_clave_privada)


def enviar(db: Session, mensajes: list[Mensaje], momento: datetime, enviar_push=_webpush,
           registrar: bool = True) -> int:
    """Envía cada mensaje a todos los dispositivos del usuario. Devuelve cuántos envíos llegaron."""
    from pywebpush import WebPushException
    total = 0
    for msj in mensajes:
        datos = json.dumps({"titulo": msj.titulo, "cuerpo": msj.cuerpo, "url": msj.url, "etiqueta": msj.clave},
                           ensure_ascii=False)
        llegaron = 0
        suscripciones = list(db.scalars(select(SuscripcionPush).where(SuscripcionPush.usuario_id == msj.usuario_id)))
        if enviar_push is _webpush and not push_configurado():
            suscripciones = []  # sin claves VAPID el mensaje solo queda en la aplicación
        for s in suscripciones:
            try:
                enviar_push(s, datos)
                llegaron += 1
            except WebPushException as e:
                codigo = getattr(e.response, "status_code", None)
                if codigo in (404, 410):
                    db.delete(s)
                else:
                    logger.warning("No se pudo enviar el recordatorio %s: %s", msj.clave, e)
            except Exception:  # una suscripción dañada no detiene los demás envíos
                logger.exception("Error al enviar el recordatorio %s", msj.clave)
        if registrar:
            db.add(Notificacion(usuario_id=msj.usuario_id, fecha=momento.date(), clave=msj.clave,
                                titulo=msj.titulo, cuerpo=msj.cuerpo, dispositivos=llegaron))
        db.commit()
        total += llegaron
    return total


def revisar(db: Session, momento: datetime, enviar_push=_webpush) -> int:
    """Tarea programada: envía los recordatorios y los mensajes de reenganche que correspondan."""
    mensajes = recordatorios_pendientes(db, momento) + reenganches_pendientes(db, momento)
    return enviar(db, mensajes, momento, enviar_push) if mensajes else 0

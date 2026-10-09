"""HU14: suscripción de cada dispositivo a los recordatorios Web Push."""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..config import settings
from ..db import get_db
from ..models import SuscripcionPush, Usuario
from ..schemas import SuscripcionEntrada
from ..seguridad import usuario_actual
from ..servicios.recordatorios import Mensaje, enviar, push_configurado
from .. import tiempo

router = APIRouter(prefix="/api/recordatorios", tags=["HU14 recordatorios"])


@router.get("/configuracion")
def configuracion(usuario: Usuario = Depends(usuario_actual), db: Session = Depends(get_db)):
    dispositivos = len(list(db.scalars(select(SuscripcionPush.id).where(SuscripcionPush.usuario_id == usuario.id))))
    return {"disponible": push_configurado(), "clave_publica": settings.vapid_clave_publica or None,
            "dispositivos": dispositivos}


@router.post("/suscripcion", status_code=status.HTTP_201_CREATED)
def suscribir(datos: SuscripcionEntrada, usuario: Usuario = Depends(usuario_actual), db: Session = Depends(get_db)):
    s = db.scalar(select(SuscripcionPush).where(SuscripcionPush.endpoint == datos.endpoint))
    if s is None:
        db.add(SuscripcionPush(usuario_id=usuario.id, **datos.model_dump()))
    else:  # el mismo navegador con otra cuenta o claves renovadas
        s.usuario_id, s.p256dh, s.auth = usuario.id, datos.p256dh, datos.auth
    db.commit()
    return {"ok": True}


@router.delete("/suscripcion", status_code=status.HTTP_204_NO_CONTENT)
def desuscribir(endpoint: str, usuario: Usuario = Depends(usuario_actual), db: Session = Depends(get_db)):
    s = db.scalar(select(SuscripcionPush).where(SuscripcionPush.endpoint == endpoint,
                                               SuscripcionPush.usuario_id == usuario.id))
    if s is not None:
        db.delete(s)
        db.commit()


@router.post("/prueba")
def prueba(usuario: Usuario = Depends(usuario_actual), db: Session = Depends(get_db)):
    """Envía una notificación de prueba a los dispositivos del usuario (no queda en la bitácora)."""
    if not push_configurado():
        raise HTTPException(503, "Las notificaciones aún no están configuradas en el servidor")
    llegaron = enviar(db, [Mensaje(usuario.id, "prueba", "Recordatorios activados",
                                   "Así le avisaremos en los momentos que eligió.")], tiempo.ahora(), registrar=False)
    if not llegaron:
        raise HTTPException(422, "No hay dispositivos suscritos o el envío falló")
    return {"dispositivos": llegaron}

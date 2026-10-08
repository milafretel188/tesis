"""HU02: cribado inicial (RF03). Bloquea el plan si SCOFF ≥ 2 o hay una condición excluyente."""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..db import get_db
from ..models import Cribado, Usuario
from ..schemas import CribadoEntrada, CribadoSalida
from ..seguridad import usuario_actual

router = APIRouter(prefix="/api/cribado", tags=["HU02 cribado"])

UMBRAL_SCOFF = 2

CONDICIONES = {
    "embarazo_lactancia": "embarazo o lactancia",
    "enfermedad_dieta_terapeutica": "enfermedad que requiere una dieta terapéutica",
    "tratamiento_bajar_peso": "tratamiento farmacológico o quirúrgico para bajar de peso",
    "marcapasos_o_implante": "marcapasos u otro dispositivo implantado (impide la bioimpedancia)",
    "otro_programa_peso": "participación en otro programa de pérdida de peso",
}

MENSAJE_APTO = "Puede usar la plataforma. Continúe con su perfil."
MENSAJE_DERIVACION = ("Por su seguridad, la plataforma no generará un plan de alimentación. Le recomendamos "
                      "consultar con un profesional de la salud.")


def evaluar(datos: CribadoEntrada) -> tuple[bool, int, list[str]]:
    puntaje = sum(datos.scoff)
    motivos = []
    if puntaje >= UMBRAL_SCOFF:
        motivos.append("posible riesgo de trastorno de la conducta alimentaria (SCOFF ≥ 2)")
    motivos += [texto for campo, texto in CONDICIONES.items() if getattr(datos, campo)]
    return not motivos, puntaje, motivos


def _salida(c: Cribado) -> CribadoSalida:
    return CribadoSalida(apto=c.apto, scoff_puntaje=c.scoff_puntaje, motivos=c.respuestas.get("motivos", []),
                         mensaje=MENSAJE_APTO if c.apto else MENSAJE_DERIVACION, realizado_en=c.realizado_en)


def ultimo_cribado(db: Session, usuario_id: int) -> Cribado | None:
    return db.scalar(select(Cribado).where(Cribado.usuario_id == usuario_id)
                     .order_by(Cribado.realizado_en.desc(), Cribado.id.desc()))


@router.post("", response_model=CribadoSalida, status_code=status.HTTP_201_CREATED)
def registrar(datos: CribadoEntrada, usuario: Usuario = Depends(usuario_actual), db: Session = Depends(get_db)):
    apto, puntaje, motivos = evaluar(datos)
    c = Cribado(usuario_id=usuario.id, scoff_puntaje=puntaje, apto=apto,
                respuestas={**datos.model_dump(), "motivos": motivos})
    db.add(c)
    db.commit()
    db.refresh(c)
    return _salida(c)


@router.get("", response_model=CribadoSalida)
def ver_ultimo(usuario: Usuario = Depends(usuario_actual), db: Session = Depends(get_db)):
    c = ultimo_cribado(db, usuario.id)
    if c is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Aún no ha respondido el cribado")
    return _salida(c)

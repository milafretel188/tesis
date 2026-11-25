"""HU04: meta calórica (RF05). Solo se calcula si el cribado es apto (RF03). La meta vigente se recalcula cada
2 semanas y tras una alerta por pérdida rápida (servicios/metas.py)."""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from ..calculos.requerimientos import DEFICIT_KCAL, ENERGIA_MINIMA, NAF, Requerimientos
from ..db import get_db
from ..models import Perfil, Usuario
from ..schemas import Rango, RequerimientosSalida
from ..seguridad import usuario_actual
from ..servicios.metas import MetaVigente, meta_vigente
from ..tiempo import hoy as hoy_lima
from .cribado import MENSAJE_DERIVACION, ultimo_cribado

router = APIRouter(prefix="/api", tags=["HU04 meta calórica"])


def _kcal(valor: float) -> str:
    """1464.2 -> '1 464' (separador de miles con espacio fino, como en la tesis)."""
    return f"{round(valor):,}".replace(",", " ")


def perfil_y_meta(db: Session, usuario: Usuario) -> tuple[Perfil, MetaVigente]:
    """Perfil y requerimientos de un usuario con cribado apto; si no cumple, responde 403 o 404 (RF03)."""
    cribado = ultimo_cribado(db, usuario.id)
    if cribado is None:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Primero debe responder el cribado inicial")
    if not cribado.apto:
        raise HTTPException(status.HTTP_403_FORBIDDEN, MENSAJE_DERIVACION)
    perfil = db.get(Perfil, usuario.id)
    if perfil is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Aún no ha completado su perfil")
    return perfil, meta_vigente(db, perfil, hoy_lima())


def perfil_habilitado(db: Session, usuario: Usuario) -> tuple[Perfil, Requerimientos]:
    perfil, meta = perfil_y_meta(db, usuario)
    return perfil, meta.requerimientos


@router.get("/requerimientos", response_model=RequerimientosSalida)
def requerimientos(usuario: Usuario = Depends(usuario_actual), db: Session = Depends(get_db)):
    perfil, vigente = perfil_y_meta(db, usuario)
    r, ajuste = vigente.requerimientos, vigente.registro.ajuste_kcal
    naf = NAF[perfil.nivel_actividad]
    aplica_minimo = r.get - DEFICIT_KCAL < ENERGIA_MINIMA[perfil.sexo]
    factor = f"{naf:.2f}".replace(".", ",")
    explicacion = (
        f"Su cuerpo gasta unas {_kcal(r.tmr)} kcal al día en reposo (ecuación de Mifflin-St Jeor). "
        f"Con su nivel de actividad ({perfil.nivel_actividad}, factor {factor}), su gasto diario es de unas "
        f"{_kcal(r.get)} kcal. "
        + (f"Su meta es el mínimo de ingesta recomendado ({_kcal(r.meta)} kcal), para no comer de menos."
           if aplica_minimo else
           "Su meta cubre ese gasto: el plan busca que coma lo suficiente y de forma variada, no que baje de peso.")
        + (" Como bajó de peso más rápido de lo recomendado, su meta no se reduce aunque baje su peso."
           if ajuste else "")
        + f" Se calculó con su peso de {vigente.registro.peso_kg:.1f} kg".replace(".", ",")
        + f" y se actualizará el {vigente.proximo_recalculo:%d/%m} con su último peso registrado."
    )
    return RequerimientosSalida(
        tmr_kcal=round(r.tmr), get_kcal=round(r.get), meta_kcal=round(r.meta), naf=naf,
        macronutrientes={k: Rango(minimo_g=round(a), maximo_g=round(b)) for k, (a, b) in r.macronutrientes.items()},
        explicacion=explicacion,
    )

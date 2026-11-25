"""HU03: perfil y presupuesto (RF04). Los cambios de peso quedan en el historial."""
from datetime import date

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..db import get_db
from ..models import Perfil, RegistroPeso, Usuario
from ..referencia import DISTRITOS
from ..schemas import PerfilEntrada, PerfilSalida, PesoSalida
from ..seguridad import usuario_actual
from ..servicios.metas import actualizar_por_perfil
from ..tiempo import hoy as hoy_lima

router = APIRouter(prefix="/api", tags=["HU03 perfil"])

IMC_BAJO_PESO, IMC_MAX = 18.5, 39.9


def imc(peso_kg: float, talla_cm: float) -> float:
    return peso_kg / (talla_cm / 100) ** 2


def aviso_imc(valor: float) -> str | None:
    if valor < IMC_BAJO_PESO:
        return ("Su IMC es menor que 18,5 (bajo peso): le recomendamos consultar a un profesional de la salud "
                "antes de seguir un plan de alimentación.")
    if valor > IMC_MAX:
        return ("Su IMC es de 40 o más: le recomendamos un acompañamiento profesional; la plataforma no "
                "está diseñada para ese caso.")
    return None


def peso_actual(db: Session, usuario_id: int) -> RegistroPeso | None:
    return db.scalar(select(RegistroPeso).where(RegistroPeso.usuario_id == usuario_id)
                     .order_by(RegistroPeso.fecha.desc()))


def _salida(p: Perfil, peso: float) -> PerfilSalida:
    valor = imc(peso, p.talla_cm)
    return PerfilSalida(edad=p.edad, sexo=p.sexo, peso_kg=peso, talla_cm=p.talla_cm,
                        nivel_actividad=p.nivel_actividad, distrito=p.distrito,
                        presupuesto_diario=p.presupuesto_diario, preferencias=p.preferencias,
                        alergias=p.alergias, imc=round(valor, 1), aviso_imc=aviso_imc(valor))


@router.get("/distritos", response_model=list[str])
def distritos():
    return sorted(DISTRITOS)


@router.put("/perfil", response_model=PerfilSalida)
def guardar(datos: PerfilEntrada, usuario: Usuario = Depends(usuario_actual), db: Session = Depends(get_db)):
    campos = datos.model_dump(exclude={"peso_kg"})
    perfil = db.get(Perfil, usuario.id)
    if perfil is None:
        perfil = Perfil(usuario_id=usuario.id, **campos)
        db.add(perfil)
    else:
        for campo, valor in campos.items():
            setattr(perfil, campo, valor)

    # Historial de peso: un registro por día; si cambia el mismo día, se corrige
    hoy = hoy_lima()
    ultimo = peso_actual(db, usuario.id)
    if ultimo is None or ultimo.peso_kg != datos.peso_kg:
        if ultimo is not None and ultimo.fecha == hoy:
            ultimo.peso_kg = datos.peso_kg
        else:
            db.add(RegistroPeso(usuario_id=usuario.id, fecha=hoy, peso_kg=datos.peso_kg))
    db.commit()
    actualizar_por_perfil(db, perfil, hoy)
    return _salida(perfil, datos.peso_kg)


@router.get("/perfil", response_model=PerfilSalida)
def ver(usuario: Usuario = Depends(usuario_actual), db: Session = Depends(get_db)):
    perfil = db.get(Perfil, usuario.id)
    if perfil is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Aún no ha completado su perfil")
    return _salida(perfil, peso_actual(db, usuario.id).peso_kg)


@router.get("/perfil/pesos", response_model=list[PesoSalida])
def historial_peso(usuario: Usuario = Depends(usuario_actual), db: Session = Depends(get_db)):
    registros = db.scalars(select(RegistroPeso).where(RegistroPeso.usuario_id == usuario.id)
                           .order_by(RegistroPeso.fecha))
    return [PesoSalida(fecha=r.fecha, peso_kg=r.peso_kg) for r in registros]

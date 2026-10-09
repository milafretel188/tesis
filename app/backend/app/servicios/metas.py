"""Meta energética vigente (Anexo 3, sección 4.1; HU04, HU16 y HU18).

La meta se guarda con su fecha y se recalcula:
  - cada 14 días, con el último peso registrado (HU16), porque el gasto disminuye al bajar de peso;
  - cuando el usuario cambia su perfil;
  - tras una alerta por pérdida rápida, que suma AJUSTE_ALERTA_KCAL a la meta sin superar el gasto
    energético total (HU18). El ajuste se conserva en los recálculos siguientes.
"""
from dataclasses import dataclass
from datetime import date, timedelta

from sqlalchemy import select
from sqlalchemy.orm import Session

from ..calculos.requerimientos import ENERGIA_MINIMA, Requerimientos, calcular_requerimientos, rangos_macronutrientes
from ..models import MetaEnergetica, Perfil, RegistroPeso

DIAS_RECALCULO = 14
AJUSTE_ALERTA_KCAL = 250.0  # provisional, por validar con el nutricionista


@dataclass(frozen=True)
class MetaVigente:
    registro: MetaEnergetica
    requerimientos: Requerimientos

    @property
    def proximo_recalculo(self) -> date:
        return self.registro.fecha + timedelta(days=DIAS_RECALCULO)


def ultimo_peso(db: Session, usuario_id: int) -> RegistroPeso | None:
    return db.scalar(select(RegistroPeso).where(RegistroPeso.usuario_id == usuario_id)
                     .order_by(RegistroPeso.fecha.desc()))


def _ultima(db: Session, usuario_id: int) -> MetaEnergetica | None:
    return db.scalar(select(MetaEnergetica).where(MetaEnergetica.usuario_id == usuario_id)
                     .order_by(MetaEnergetica.fecha.desc(), MetaEnergetica.id.desc()))


def _meta_con_ajuste(base: Requerimientos, sexo: str, ajuste: float) -> float:
    """Meta base más el ajuste por alertas, sin superar el gasto total (ni bajar del mínimo de ingesta)."""
    return min(base.meta + ajuste, max(base.get, ENERGIA_MINIMA[sexo]))


def nueva_meta(db: Session, perfil: Perfil, hoy: date, motivo: str, ajuste: float | None = None) -> MetaEnergetica:
    anterior = _ultima(db, perfil.usuario_id)
    if ajuste is None:
        ajuste = anterior.ajuste_kcal if anterior else 0.0
    peso = ultimo_peso(db, perfil.usuario_id).peso_kg
    base = calcular_requerimientos(perfil.sexo, peso, perfil.talla_cm, perfil.edad, perfil.nivel_actividad)
    meta = MetaEnergetica(usuario_id=perfil.usuario_id, fecha=hoy, peso_kg=peso, tmr_kcal=base.tmr,
                          get_kcal=base.get,
                          meta_kcal=_meta_con_ajuste(base, perfil.sexo, ajuste), ajuste_kcal=ajuste, motivo=motivo)
    db.add(meta)
    db.flush()
    return meta


def meta_vigente(db: Session, perfil: Perfil, hoy: date) -> MetaVigente:
    """La meta actual; la crea la primera vez y la recalcula si pasaron 14 días."""
    meta = _ultima(db, perfil.usuario_id)
    if meta is None:
        meta = nueva_meta(db, perfil, hoy, "inicial")
        db.commit()
    elif (hoy - meta.fecha).days >= DIAS_RECALCULO:
        meta = nueva_meta(db, perfil, hoy, "recalculo")
        db.commit()
    req = Requerimientos(tmr=meta.tmr_kcal, get=meta.get_kcal, meta=meta.meta_kcal,
                         macronutrientes=rangos_macronutrientes(meta.meta_kcal))
    return MetaVigente(meta, req)


def actualizar_por_perfil(db: Session, perfil: Perfil, hoy: date) -> None:
    """Si el perfil cambió algo que afecta el gasto (peso, talla, edad, sexo o actividad), la meta se recalcula."""
    anterior = _ultima(db, perfil.usuario_id)
    if anterior is None:
        return
    peso = ultimo_peso(db, perfil.usuario_id).peso_kg
    base = calcular_requerimientos(perfil.sexo, peso, perfil.talla_cm, perfil.edad, perfil.nivel_actividad)
    if abs(base.tmr - anterior.tmr_kcal) > 0.5 or abs(base.get - anterior.get_kcal) > 0.5:
        nueva_meta(db, perfil, hoy, "perfil")
        db.commit()

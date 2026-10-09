"""HU18: alerta de seguridad por pérdida de peso rápida (RF17; Anexo 3, Tabla «Reglas de recalibración»).

Con cada peso semanal se calcula la pérdida por semana en los dos últimos intervalos (registros separados
por al menos 6 días). Si ambas superan 1 kg por semana, se emite una alerta, la meta energética sube
AJUSTE_ALERTA_KCAL (sin superar el gasto total) y se recomienda consultar a un profesional.
"""
from datetime import date, timedelta

from sqlalchemy import select
from sqlalchemy.orm import Session

from ..models import Alerta, Perfil, RegistroPeso
from .metas import AJUSTE_ALERTA_KCAL, meta_vigente, nueva_meta

PERDIDA_MAXIMA_SEMANAL = 1.0
DIAS_MINIMOS_INTERVALO = 6
TIPO = "perdida_rapida"


def _kg(v: float) -> str:
    return f"{v:.1f}".replace(".", ",")


def _kcal(v: float) -> str:
    return f"{round(v):,}".replace(",", " ")


def perdidas_semanales(registros: list[RegistroPeso]) -> list[float]:
    """Pérdida por semana (kg) en los dos últimos intervalos, del más antiguo al más reciente."""
    ordenados = sorted(registros, key=lambda r: r.fecha, reverse=True)
    if not ordenados:
        return []
    puntos = [ordenados[0]]
    for r in ordenados[1:]:
        if (puntos[-1].fecha - r.fecha).days >= DIAS_MINIMOS_INTERVALO:
            puntos.append(r)
            if len(puntos) == 3:
                break
    pares = list(zip(puntos[1:], puntos[:-1]))  # (anterior, posterior), del intervalo más reciente al más antiguo
    return [(a.peso_kg - b.peso_kg) / ((b.fecha - a.fecha).days / 7) for a, b in reversed(pares)]


def revisar_perdida(db: Session, perfil: Perfil, hoy: date) -> Alerta | None:
    if db.scalar(select(Alerta.id).where(Alerta.usuario_id == perfil.usuario_id, Alerta.fecha == hoy,
                                        Alerta.tipo == TIPO)):
        return None
    desde = hoy - timedelta(days=60)
    registros = list(db.scalars(select(RegistroPeso).where(RegistroPeso.usuario_id == perfil.usuario_id,
                                                            RegistroPeso.fecha >= desde)))
    perdidas = perdidas_semanales(registros)
    if len(perdidas) < 2 or not all(p > PERDIDA_MAXIMA_SEMANAL for p in perdidas[-2:]):
        return None
    vigente = meta_vigente(db, perfil, hoy).registro
    nueva = nueva_meta(db, perfil, hoy, "alerta", ajuste=vigente.ajuste_kcal + AJUSTE_ALERTA_KCAL)
    cambio = (f"su meta pasa de {_kcal(vigente.meta_kcal)} a {_kcal(nueva.meta_kcal)} kcal al día"
              if nueva.meta_kcal - vigente.meta_kcal >= 1 else
              f"su meta se mantiene en {_kcal(nueva.meta_kcal)} kcal al día, que ya es su gasto diario estimado")
    mensaje = (f"En las dos últimas semanas bajó {_kg(perdidas[-2])} y {_kg(perdidas[-1])} kg por semana, más de "
               f"lo recomendado (hasta {_kg(PERDIDA_MAXIMA_SEMANAL)} kg por semana). Para cuidar su salud, {cambio}. "
               "Le recomendamos consultar a un profesional de la salud.")
    alerta = Alerta(usuario_id=perfil.usuario_id, fecha=hoy, tipo=TIPO, mensaje=mensaje,
                    meta_kcal_antes=vigente.meta_kcal, meta_kcal_despues=nueva.meta_kcal)
    db.add(alerta)
    db.commit()
    return alerta

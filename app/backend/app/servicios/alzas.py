"""HU17: sustituto cuando sube el precio de un alimento (Anexo 3, Tabla «Reglas de recalibración»).

Se compara el precio de cada alimento del plan con el que tenía al inicio de ese plan. Si subió más de
15 %, se proponen hasta 2 alimentos del mismo grupo (y del mismo tipo: fruta o verdura, o no) con menor
precio por kilo comestible, primero los de energía más parecida. Se muestra al generar el plan siguiente
(recalibración) y en la lista de compras de la semana.
"""
from datetime import date

from sqlalchemy import select
from sqlalchemy.orm import Session

from ..models import Alimento
from .costos import Precios

UMBRAL_ALZA = 0.15
MAX_SUSTITUTOS = 2


def precio_comestible(precios: Precios, alimento: Alimento) -> float | None:
    p = precios.de_alimento(alimento.id)
    return p.precio_kg / (alimento.fraccion_comestible or 1) if p else None


def sustitutos(db: Session, alimento: Alimento, precios: Precios, tope: float) -> list[dict]:
    opciones = []
    for otro in db.scalars(select(Alimento).where(Alimento.grupo == alimento.grupo, Alimento.id != alimento.id,
                                                  Alimento.fruta_o_verdura == alimento.fruta_o_verdura)):
        precio = precio_comestible(precios, otro)
        if precio is not None and precio < tope:
            opciones.append((abs(otro.energia_kcal - alimento.energia_kcal), precio, otro))
    opciones.sort(key=lambda o: (o[0], o[1]))
    return [{"alimento_id": o.id, "alimento": o.nombre, "precio_kg": round(p, 2)} for _, p, o in opciones[:MAX_SUSTITUTOS]]


def alzas(db: Session, alimento_ids, referencia: date, hoy: date) -> list[dict]:
    """Alimentos cuyo precio por kilo comestible subió más de 15 % desde la fecha de referencia."""
    antes, ahora = Precios(db, hoy=referencia), Precios(db, hoy=hoy)
    resultado = []
    for alimento_id in alimento_ids:
        ali = db.get(Alimento, alimento_id)
        previo, actual = precio_comestible(antes, ali), precio_comestible(ahora, ali)
        if previo and actual and actual > previo * (1 + UMBRAL_ALZA):
            resultado.append({"alimento_id": ali.id, "alimento": ali.nombre, "precio_antes": round(previo, 2),
                              "precio_ahora": round(actual, 2), "alza": round(actual / previo - 1, 3),
                              "sustitutos": sustitutos(db, ali, ahora, actual)})
    return sorted(resultado, key=lambda a: -a["alza"])

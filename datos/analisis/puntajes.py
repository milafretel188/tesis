"""Cálculo de los indicadores a partir de los instrumentos (tesis, Anexo 4).

- Y1 (IMC) = peso (kg) / talla (m)²; la talla se mide solo en el pre-test.
- Y2 (cintura) = promedio de las mediciones registradas (dos, o tres si las dos primeras difieren en más de 1 cm).
- Y3 (% de grasa) = valor que reporta el analizador de bioimpedancia.
- X2.4 (hábitos, 0–100) = (Σ ítems − 16) / 64 × 100, con los ítems inversos recodificados como 6 − x.
- X2.3 (SRBAI, 1–7) = promedio de los cuatro ítems.
- X3.2 (SUS, 0–100) = 2,5 × [Σ(impares − 1) + Σ(5 − pares)].
"""
import pandas as pd

ITEMS_HABITOS = 16
HABITOS_INVERSOS = {7, 8, 9, 10, 11, 12}
ITEMS_SRBAI = 4
ITEMS_SUS = 10
DIFERENCIA_MAXIMA_CINTURA = 1.0  # cm; si se supera, se toma una tercera medición


def imc(peso_kg: float, talla_cm: float) -> float:
    return peso_kg / (talla_cm / 100) ** 2


def cintura(m1: float, m2: float, m3: float | None = None) -> float:
    medidas = [m for m in (m1, m2, m3) if m is not None and not pd.isna(m)]
    if len(medidas) < 2:
        raise ValueError("La cintura necesita al menos dos mediciones")
    if abs(medidas[0] - medidas[1]) > DIFERENCIA_MAXIMA_CINTURA and len(medidas) < 3:
        raise ValueError("Las dos mediciones difieren en más de 1 cm: falta la tercera")
    return sum(medidas) / len(medidas)


def _items(respuestas: dict[int, float], n: int, minimo: int, maximo: int, nombre: str) -> dict[int, float]:
    faltan = [k for k in range(1, n + 1) if k not in respuestas or pd.isna(respuestas[k])]
    if faltan:
        raise ValueError(f"{nombre}: faltan los ítems {faltan}")
    fuera = [k for k, v in respuestas.items() if not minimo <= v <= maximo]
    if fuera:
        raise ValueError(f"{nombre}: ítems fuera de la escala {minimo}–{maximo}: {fuera}")
    return respuestas


def habitos(respuestas: dict[int, float]) -> float:
    r = _items(respuestas, ITEMS_HABITOS, 1, 5, "hábitos")
    total = sum(6 - v if k in HABITOS_INVERSOS else v for k, v in r.items())
    return (total - ITEMS_HABITOS) / (4 * ITEMS_HABITOS) * 100


def srbai(respuestas: dict[int, float]) -> float:
    r = _items(respuestas, ITEMS_SRBAI, 1, 7, "SRBAI")
    return sum(r.values()) / ITEMS_SRBAI


def sus(respuestas: dict[int, float]) -> float:
    r = _items(respuestas, ITEMS_SUS, 1, 5, "SUS")
    return 2.5 * sum(v - 1 if k % 2 else 5 - v for k, v in r.items())


PUNTAJES = {"habitos": habitos, "srbai": srbai, "sus": sus}

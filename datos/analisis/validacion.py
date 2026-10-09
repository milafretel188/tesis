"""Validez y confiabilidad de los cuestionarios (Capítulo III, «Validez y confiabilidad»).

- V de Aiken por ítem y criterio: V = S / [n (c − 1)], con la escala de 1 a 4 de la ficha de expertos
  (Anexo 4.6); se conservan los ítems con V ≥ 0,80.
- Alfa de Cronbach de cada instrumento en la prueba piloto; aceptable desde 0,70.

Fuentes (datos/estudio/privado/; formatos en datos/estudio/plantillas/):
  validacion_expertos.csv   experto, instrumento, item, criterio, valor
  cuestionarios_piloto.csv  codigo, instrumento, item, respuesta   (los ítems inversos ya como se respondieron)

    python validacion.py
"""
import argparse
from pathlib import Path

import pandas as pd

from puntajes import HABITOS_INVERSOS

DIR_PRIVADO = Path(__file__).resolve().parents[1] / "estudio" / "privado"
ESCALA_EXPERTOS = (1, 4)
V_MINIMA = 0.80
ALFA_MINIMO = 0.70


def v_aiken(valores: pd.Series, minimo: int = ESCALA_EXPERTOS[0], maximo: int = ESCALA_EXPERTOS[1]) -> float:
    n, c = len(valores), maximo - minimo + 1
    return (valores - minimo).sum() / (n * (c - 1))


def tabla_aiken(expertos: pd.DataFrame) -> pd.DataFrame:
    t = (expertos.groupby(["instrumento", "item", "criterio"])["valor"]
         .agg(expertos="count", v_aiken=v_aiken).reset_index())
    t["se_conserva"] = t["v_aiken"] >= V_MINIMA
    return t


def alfa_cronbach(items: pd.DataFrame) -> float:
    """items: una columna por ítem, una fila por persona (sin datos faltantes)."""
    k = items.shape[1]
    return k / (k - 1) * (1 - items.var(ddof=1).sum() / items.sum(axis=1).var(ddof=1))


def tabla_alfa(piloto: pd.DataFrame) -> pd.DataFrame:
    filas = []
    for instrumento, grupo in piloto.groupby("instrumento"):
        anchas = grupo.pivot(index="codigo", columns="item", values="respuesta").dropna()
        if instrumento == "habitos":  # los ítems inversos se recodifican antes de calcular el alfa
            for k in HABITOS_INVERSOS & set(anchas.columns):
                anchas[k] = 6 - anchas[k]
        if instrumento == "sus":
            anchas = anchas.apply(lambda col: col - 1 if col.name % 2 else 5 - col)
        a = alfa_cronbach(anchas)
        filas.append({"instrumento": instrumento, "personas": len(anchas), "items": anchas.shape[1],
                      "alfa": a, "aceptable": a >= ALFA_MINIMO})
    return pd.DataFrame(filas)


def main() -> None:
    p = argparse.ArgumentParser(description="V de Aiken y alfa de Cronbach")
    p.add_argument("--fuentes", type=Path, default=DIR_PRIVADO)
    p.add_argument("--salida", type=Path, help="carpeta de resultados (por omisión, <fuentes>/resultados)")
    args = p.parse_args()
    salida = args.salida or args.fuentes / "resultados"
    salida.mkdir(parents=True, exist_ok=True)
    for archivo, funcion, nombre in [("validacion_expertos.csv", tabla_aiken, "v_aiken"),
                                     ("cuestionarios_piloto.csv", tabla_alfa, "alfa_cronbach")]:
        ruta = args.fuentes / archivo
        if not ruta.exists():
            print(f"Sin {archivo}: se omite {nombre}.")
            continue
        tabla = funcion(pd.read_csv(ruta, encoding="utf-8-sig"))
        tabla.to_csv(salida / f"{nombre}.csv", index=False, encoding="utf-8-sig")
        print(tabla.to_string(index=False))


if __name__ == "__main__":
    main()

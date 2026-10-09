"""Construye la base de datos del estudio: una fila por participante (código), con el pre-test y el post-test
de la variable dependiente (Y1–Y3), los indicadores de la variable independiente (X1.1–X3.2) y los datos
descriptivos. Es el equivalente del «dataset» sobre el que se contrastan las hipótesis.

Fuentes (en datos/estudio/privado/, que no se versiona; formatos en datos/estudio/plantillas/):
  ficha_datos_generales.csv   Anexo 4.1
  ficha_antropometrica.csv    Anexo 4.2 (una fila por participante y momento: pre o post)
  cuestionarios.csv           Anexo 4.3–4.5 (una fila por participante, momento, instrumento e ítem)
  registro_sistema.csv        exportación de la plataforma (HU19): una fila por participante y semana

    python construir_matriz.py                       # lee y escribe en datos/estudio/privado/
    python construir_matriz.py --fuentes carpeta --salida carpeta

Salidas:
  matriz_estudio.csv              completa, para el análisis (con distrito, edad, ocupación)
  matriz_estudio_anonimizada.csv  para entregar: sin distrito, ocupación, lugar de compra ni edad exacta
"""
import argparse
from pathlib import Path

import pandas as pd

import puntajes as pt

DIR_DATOS = Path(__file__).resolve().parents[1]
DIR_PRIVADO = DIR_DATOS / "estudio" / "privado"
SEMANAS_INTERVENCION = 12
GRUPOS_EDAD = [(18, 29, "18-29"), (30, 44, "30-44"), (45, 59, "45-59")]
QUITAR_AL_ANONIMIZAR = ["edad", "distrito", "ocupacion", "lugar_compra"]


def leer(carpeta: Path, nombre: str) -> pd.DataFrame:
    ruta = carpeta / nombre
    if not ruta.exists():
        raise SystemExit(f"Falta {ruta}. Copie la plantilla de datos/estudio/plantillas/ y complétela.")
    return pd.read_csv(ruta, encoding="utf-8-sig")


def _duplicados(df: pd.DataFrame, claves: list[str], nombre: str) -> None:
    repetidos = df[df.duplicated(claves, keep=False)]
    if not repetidos.empty:
        raise ValueError(f"{nombre}: filas repetidas para {repetidos[claves].drop_duplicates().values.tolist()}")


def antropometria(ficha: pd.DataFrame) -> pd.DataFrame:
    """Peso, IMC, cintura y grasa del pre-test y del post-test, por participante."""
    _duplicados(ficha, ["codigo", "momento"], "ficha antropométrica")
    ficha = ficha.copy()
    ficha["cintura"] = [pt.cintura(a, b, c) for a, b, c in
                        zip(ficha["cintura_1_cm"], ficha["cintura_2_cm"], ficha["cintura_3_cm"])]
    pre = ficha[ficha["momento"] == "pre"].set_index("codigo")
    post = ficha[ficha["momento"] == "post"].set_index("codigo")
    salida = pd.DataFrame(index=pre.index)
    salida["talla_cm"] = pre["talla_cm"]  # solo se mide en el pre-test
    for momento, datos in (("pre", pre), ("post", post)):
        salida[f"peso_{momento}"] = datos["peso_kg"]
        salida[f"imc_{momento}"] = [pt.imc(p, t) if pd.notna(p) else None
                                    for p, t in zip(datos["peso_kg"].reindex(salida.index), salida["talla_cm"])]
        salida[f"cintura_{momento}"] = datos["cintura"]
        salida[f"grasa_{momento}"] = datos["grasa_pct"]
    salida["completo"] = salida[["peso_pre", "peso_post"]].notna().all(axis=1).astype(int)
    for indicador in ("imc", "cintura", "grasa"):  # post − pre: negativo = reducción
        salida[f"dif_{indicador}"] = salida[f"{indicador}_post"] - salida[f"{indicador}_pre"]
    salida["cambio_peso_pct"] = (salida["peso_post"] - salida["peso_pre"]) / salida["peso_pre"] * 100
    salida["perdio_3pct"] = (salida["cambio_peso_pct"] <= -3).astype("Int64").where(salida["completo"] == 1)
    salida["perdio_5pct"] = (salida["cambio_peso_pct"] <= -5).astype("Int64").where(salida["completo"] == 1)
    return salida


def cuestionarios(respuestas: pd.DataFrame) -> pd.DataFrame:
    """Puntaje de hábitos y SRBAI (pre y post) y SUS (post), por participante."""
    _duplicados(respuestas, ["codigo", "momento", "instrumento", "item"], "cuestionarios")
    filas = {}
    for (codigo, momento, instrumento), grupo in respuestas.groupby(["codigo", "momento", "instrumento"]):
        valor = pt.PUNTAJES[instrumento](dict(zip(grupo["item"].astype(int), grupo["respuesta"])))
        columna = instrumento if instrumento == "sus" else f"{instrumento}_{momento}"
        filas.setdefault(codigo, {})[columna] = valor
    return pd.DataFrame.from_dict(filas, orient="index")


def registro_sistema(registro: pd.DataFrame) -> pd.DataFrame:
    """Indicadores X1.1–X2.2 de cada participante en las semanas 1 a 12."""
    r = registro[registro["semana"].between(1, SEMANAS_INTERVENCION)]
    salida = pd.DataFrame(index=sorted(r["codigo"].unique()))
    g = r.groupby("codigo")
    planes = g["planes_generados"].sum()
    salida["planes_generados"] = planes
    salida["x1_1_pct"] = g["planes_cumplen_energia_macros"].sum() / planes * 100
    salida["x1_2_pct"] = g["planes_dentro_presupuesto"].sum() / planes * 100
    ponderado = (r["costo_diario_promedio"] * r["planes_generados"]).groupby(r["codigo"]).sum()
    salida["x1_3_costo"] = ponderado / planes
    salida["comidas_planificadas"] = g["comidas_planificadas"].sum()
    salida["comidas_cumplidas"] = g["comidas_cumplidas"].sum()
    salida["x2_1_pct"] = salida["comidas_cumplidas"] / salida["comidas_planificadas"] * 100
    semana_final = r[r["semana"] == SEMANAS_INTERVENCION].set_index("codigo")["activo"]
    salida["activo_semana_12"] = semana_final.reindex(salida.index).fillna(0).astype(int)
    salida["semanas_con_registro"] = g["activo"].sum()
    salida["semanas_simplificadas"] = g["plan_simplificado"].sum()
    salida["cambios_de_plato"] = g["cambios_de_plato"].sum()
    salida["alertas_perdida_rapida"] = g["alertas_perdida_rapida"].sum()
    return salida


def grupo_edad(edad: float) -> str | None:
    return next((g for a, b, g in GRUPOS_EDAD if a <= edad <= b), None)


def construir(generales: pd.DataFrame, ficha: pd.DataFrame, respuestas: pd.DataFrame,
              registro: pd.DataFrame) -> pd.DataFrame:
    _duplicados(generales, ["codigo"], "ficha de datos generales")
    base = generales.set_index("codigo")
    base["grupo_edad"] = base["edad"].map(grupo_edad)
    matriz = (base.join(antropometria(ficha), how="left")
              .join(cuestionarios(respuestas), how="left")
              .join(registro_sistema(registro), how="left"))
    matriz.index.name = "codigo"
    return matriz.reset_index()


def anonimizar(matriz: pd.DataFrame) -> pd.DataFrame:
    return matriz.drop(columns=[c for c in QUITAR_AL_ANONIMIZAR if c in matriz.columns])


def main() -> None:
    p = argparse.ArgumentParser(description="Construye la base de datos del estudio")
    p.add_argument("--fuentes", type=Path, default=DIR_PRIVADO)
    p.add_argument("--salida", type=Path, default=DIR_PRIVADO)
    args = p.parse_args()
    matriz = construir(leer(args.fuentes, "ficha_datos_generales.csv"), leer(args.fuentes, "ficha_antropometrica.csv"),
                       leer(args.fuentes, "cuestionarios.csv"), leer(args.fuentes, "registro_sistema.csv"))
    args.salida.mkdir(parents=True, exist_ok=True)
    matriz.to_csv(args.salida / "matriz_estudio.csv", index=False, encoding="utf-8-sig", float_format="%.4f")
    anonimizar(matriz).to_csv(args.salida / "matriz_estudio_anonimizada.csv", index=False, encoding="utf-8-sig",
                              float_format="%.4f")
    print(f"{len(matriz)} participantes; {int(matriz['completo'].fillna(0).sum())} con pre-test y post-test. "
          f"Archivos en {args.salida}")


if __name__ == "__main__":
    main()

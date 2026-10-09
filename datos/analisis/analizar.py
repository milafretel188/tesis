"""Análisis de la base de datos del estudio, según el «Método de análisis de datos» del Capítulo III.

1. Descriptivo: media, DE, mediana, RIC, mínimo y máximo de cada indicador en el pre-test y el post-test;
   frecuencias de la clasificación del IMC y del riesgo por cintura.
2. Inferencial, para cada hipótesis específica (H1: IMC, H2: cintura, H3: % de grasa): diferencia
   post − pre; Shapiro-Wilk; si es normal, t de Student para muestras relacionadas; si no, Wilcoxon;
   contraste unilateral (se espera una reducción), α = 0,05; tamaño del efecto d_z o r = Z/√N.
3. Complementario: participantes que redujeron al menos 3 % y 5 % de su peso; correlación de Spearman
   entre la adherencia (X2.1) y el cambio del IMC; resumen de los indicadores de la VI.

Solo entran al análisis principal los participantes con pre-test y post-test.

    python analizar.py                                   # datos/estudio/privado/matriz_estudio.csv
    python analizar.py --matriz archivo.csv --salida carpeta
"""
import argparse
import math
from pathlib import Path

import pandas as pd
from scipy import stats

DIR_PRIVADO = Path(__file__).resolve().parents[1] / "estudio" / "privado"
ALFA = 0.05
HIPOTESIS = [("H1", "imc", "Índice de masa corporal (kg/m²)"),
             ("H2", "cintura", "Circunferencia de cintura (cm)"),
             ("H3", "grasa", "Porcentaje de grasa corporal (%)")]
# Clasificación del IMC (OMS) y riesgo metabólico por cintura (OMS, 2011): (aumentado, sustancialmente aumentado)
CLASES_IMC = [(0, 18.5, "Bajo peso"), (18.5, 25, "Normal"), (25, 30, "Sobrepeso"), (30, 35, "Obesidad I"),
              (35, 40, "Obesidad II"), (40, 100, "Obesidad III")]
RIESGO_CINTURA = {"M": (94, 102), "F": (80, 88)}


def describir(serie: pd.Series) -> dict:
    s = serie.dropna()
    return {"n": len(s), "media": s.mean(), "de": s.std(ddof=1), "mediana": s.median(),
            "ric": s.quantile(0.75) - s.quantile(0.25), "minimo": s.min(), "maximo": s.max()}


def descriptivos(m: pd.DataFrame) -> pd.DataFrame:
    filas = []
    for _, ind, nombre in HIPOTESIS:
        for momento in ("pre", "post"):
            filas.append({"indicador": nombre, "momento": momento, **describir(m[f"{ind}_{momento}"])})
    for col, nombre in [("peso", "Peso (kg)"), ("habitos", "Hábitos alimentarios X2.4 (0–100)"),
                        ("srbai", "Automaticidad X2.3 (1–7)")]:
        for momento in ("pre", "post"):
            filas.append({"indicador": nombre, "momento": momento, **describir(m[f"{col}_{momento}"])})
    return pd.DataFrame(filas)


def clase_imc(valor: float) -> str | None:
    return next((c for a, b, c in CLASES_IMC if a <= valor < b), None) if pd.notna(valor) else None


def riesgo_cintura(valor: float, sexo: str) -> str | None:
    if pd.isna(valor) or sexo not in RIESGO_CINTURA:
        return None
    aumentado, sustancial = RIESGO_CINTURA[sexo]
    return "Sustancialmente aumentado" if valor >= sustancial else "Aumentado" if valor >= aumentado else "Bajo"


def frecuencias(m: pd.DataFrame) -> pd.DataFrame:
    filas = []
    for momento in ("pre", "post"):
        for nombre, valores in (("Clasificación del IMC", m[f"imc_{momento}"].map(clase_imc)),
                                ("Riesgo por cintura", [riesgo_cintura(v, s) for v, s in
                                                        zip(m[f"cintura_{momento}"], m["sexo"])])):
            conteo = pd.Series(valores).value_counts()
            for categoria, n in conteo.items():
                filas.append({"variable": nombre, "momento": momento, "categoria": categoria, "n": n,
                              "porcentaje": 100 * n / conteo.sum()})
    return pd.DataFrame(filas)


def contrastar(diferencias: pd.Series) -> dict:
    """Prueba unilateral de que la diferencia post − pre es menor que 0 (hay reducción)."""
    d = diferencias.dropna()
    n = len(d)
    shapiro = stats.shapiro(d)
    normal = shapiro.pvalue > ALFA
    if normal:
        # La t para muestras relacionadas es la t de una muestra sobre las diferencias
        prueba = stats.ttest_1samp(d, 0, alternative="less")
        efecto, nombre_efecto, estadistico = d.mean() / d.std(ddof=1), "d_z", prueba.statistic
        nombre = "t de Student para muestras relacionadas"
    else:
        prueba = stats.wilcoxon(d, alternative="less", method="approx")
        z = stats.norm.ppf(prueba.pvalue)  # Z de la aproximación normal (negativo si hay reducción)
        efecto, nombre_efecto, estadistico = abs(z) / math.sqrt(n), "r", prueba.statistic
        nombre = "Rangos con signo de Wilcoxon"
    return {"n": n, "media_dif": d.mean(), "de_dif": d.std(ddof=1), "mediana_dif": d.median(),
            "shapiro_w": shapiro.statistic, "shapiro_p": shapiro.pvalue, "normal": normal, "prueba": nombre,
            "estadistico": estadistico, "p_unilateral": prueba.pvalue, "efecto": nombre_efecto,
            "tamano_efecto": efecto, "decision": "Se acepta la hipótesis" if prueba.pvalue < ALFA
            else "No se acepta la hipótesis"}


def inferencial(m: pd.DataFrame) -> pd.DataFrame:
    completos = m[m["completo"] == 1]
    return pd.DataFrame([{"hipotesis": h, "indicador": nombre, **contrastar(completos[f"dif_{ind}"])}
                         for h, ind, nombre in HIPOTESIS])


def complementarios(m: pd.DataFrame) -> dict:
    c = m[m["completo"] == 1]
    rho = stats.spearmanr(c["x2_1_pct"], c["dif_imc"], nan_policy="omit")
    iniciaron = m["planes_generados"].fillna(0) > 0
    planes = m["planes_generados"].sum()
    return {
        "participantes_inscritos": len(m), "completaron": len(c),
        "perdida_3pct": 100 * c["perdio_3pct"].mean(), "perdida_5pct": 100 * c["perdio_5pct"].mean(),
        "spearman_adherencia_dif_imc": rho.statistic, "spearman_p": rho.pvalue,
        "x1_1_pct": 100 * (m["x1_1_pct"] * m["planes_generados"] / 100).sum() / planes if planes else None,
        "x1_2_pct": 100 * (m["x1_2_pct"] * m["planes_generados"] / 100).sum() / planes if planes else None,
        "x1_3_costo": (m["x1_3_costo"] * m["planes_generados"]).sum() / planes if planes else None,
        "x2_1_pct": 100 * m["comidas_cumplidas"].sum() / m["comidas_planificadas"].sum(),
        "x2_2_pct": 100 * m.loc[iniciaron, "activo_semana_12"].sum() / iniciaron.sum(),
        "x2_3_srbai_post": m["srbai_post"].mean(), "x2_4_habitos_post": m["habitos_post"].mean(),
        "x3_2_sus": m["sus"].mean(),
    }


def _fmt(v) -> str:
    if isinstance(v, float):
        return "—" if math.isnan(v) else f"{v:.3f}".replace(".", ",")
    return str(v)


def a_markdown(df: pd.DataFrame) -> str:
    cols = list(df.columns)
    lineas = ["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
    lineas += ["| " + " | ".join(_fmt(v) for v in fila) + " |" for fila in df.itertuples(index=False)]
    return "\n".join(lineas)


def main() -> None:
    p = argparse.ArgumentParser(description="Analiza la base de datos del estudio")
    p.add_argument("--matriz", type=Path, default=DIR_PRIVADO / "matriz_estudio.csv")
    p.add_argument("--salida", type=Path, default=DIR_PRIVADO / "resultados")
    args = p.parse_args()
    m = pd.read_csv(args.matriz, encoding="utf-8-sig")
    args.salida.mkdir(parents=True, exist_ok=True)
    tablas = {"descriptivos": descriptivos(m), "frecuencias": frecuencias(m), "inferencial": inferencial(m),
              "complementarios": pd.DataFrame([complementarios(m)]).T.reset_index()
              .rename(columns={"index": "medida", 0: "valor"})}
    texto = ["# Resultados del análisis\n", f"Fuente: `{args.matriz.name}`.\n"]
    for nombre, tabla in tablas.items():
        tabla.to_csv(args.salida / f"{nombre}.csv", index=False, encoding="utf-8-sig")
        texto += [f"\n## {nombre.capitalize()}\n", a_markdown(tabla), ""]
    (args.salida / "resultados.md").write_text("\n".join(texto), encoding="utf-8")
    print(f"Resultados en {args.salida}")


if __name__ == "__main__":
    main()

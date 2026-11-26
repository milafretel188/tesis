"""Análisis del estudio de hábitos alimentarios (Capítulos III y V de la tesis).

Lee las respuestas exportadas de Google Forms que están en datos/estudio/privado/ (carpeta ignorada por git):
  pretest.csv   obligatorio
  postest.csv   opcional (desde el 9/12/2026); si existe, se emparejan por código y se hacen las pruebas

    python datos/analisis/habitos_pre_post.py

Imprime solo resultados agregados y guarda la base por participante en datos/estudio/privado/matriz_habitos.csv.
Puntaje de cada dimensión: (suma − k) ÷ (4k) × 100; ítems 7 a 12 recodificados como 6 − respuesta.
"""
import re
import sys
from pathlib import Path

import pandas as pd
from scipy import stats

PRIV = Path(__file__).resolve().parents[1] / "estudio" / "privado"
DIMS = {"Y1": range(1, 7), "Y2": range(7, 13), "Y3": range(13, 17)}
INVERSOS = set(range(7, 13))


def leer(nombre: str) -> pd.DataFrame:
    d = pd.read_csv(PRIV / nombre, dtype=str)
    col_codigo = next(c for c in d.columns if "digo" in c.lower())
    items = [c for c in d.columns if "[" in c and "plataforma" not in c.lower()]
    sus = [c for c in d.columns if "[" in c and "plataforma" in c.lower()]  # escala SUS (solo post-test)
    if len(items) != 16:
        raise SystemExit(f"{nombre}: se esperaban 16 ítems y hay {len(items)}")
    salida = pd.DataFrame({"codigo": d[col_codigo].str.strip().str.upper(),
                           "marca": d[d.columns[0]]})
    for n, c in enumerate(items, 1):
        salida[f"i{n}"] = d[c].str.extract(r"^\s*(\d)")[0].astype(float)
    if len(sus) == 10:
        v = pd.DataFrame({n: d[c].str.extract(r"^\s*(\d)")[0].astype(float) for n, c in enumerate(sus, 1)})
        salida["SUS"] = (sum(v[n] - 1 for n in (1, 3, 5, 7, 9)) + sum(5 - v[n] for n in (2, 4, 6, 8, 10))) * 2.5
    for clave, patron in (("edad", "edad"), ("sexo", "sexo"), ("gasto", "gast")):
        col = next((c for c in d.columns if patron in c.lower() and "[" not in c), None)
        if col:
            salida[clave] = d[col] if clave == "sexo" else pd.to_numeric(d[col].str.replace(",", "."), errors="coerce")
    salida = salida.drop_duplicates("codigo", keep="last")  # si alguien respondió dos veces, vale la última
    equiv = PRIV / "codigos.csv"  # código asignado en el formulario -> código real de la cuenta en la app
    if nombre == "pretest.csv" and equiv.exists():
        m = pd.read_csv(equiv, dtype=str).dropna()
        mapa = dict(zip(m["codigo_formulario"].str.strip().str.upper(), m["codigo_app"].str.strip().str.upper()))
        if mapa:  # solo si se llenó la columna codigo_app; si está vacía, el código del formulario ya es el de la app
            sin = sorted(set(salida["codigo"]) - set(mapa))
            print(f"pretest: {len(mapa)} códigos con equivalencia; sin cuenta en la app (se excluyen): {len(sin)}")
            salida = salida[salida["codigo"].isin(mapa)].assign(codigo=lambda x: x["codigo"].map(mapa))
    return salida


def puntajes(d: pd.DataFrame) -> pd.DataFrame:
    r = d.copy()
    for n in INVERSOS:
        r[f"i{n}"] = 6 - r[f"i{n}"]
    for dim, its in DIMS.items():
        k = len(its)
        d[dim] = (r[[f"i{n}" for n in its]].sum(axis=1) - k) / (4 * k) * 100
    d["Total"] = (r[[f"i{n}" for n in range(1, 17)]].sum(axis=1) - 16) / 64 * 100
    d.attrs["recodificado"] = r
    return d


def alfa(r: pd.DataFrame, its) -> float:
    x = r[[f"i{n}" for n in its]]
    k = x.shape[1]
    return k / (k - 1) * (1 - x.var(ddof=1).sum() / x.sum(axis=1).var(ddof=1))


def revisar(d: pd.DataFrame, nombre: str) -> None:
    validos = d["codigo"].str.fullmatch(r"P\d{4}")
    print(f"{nombre}: {len(d)} participantes; códigos válidos {validos.sum()}; "
          f"respuestas fuera de 1-5: {int(((d.filter(regex=r'^i') < 1) | (d.filter(regex=r'^i') > 5)).sum().sum())}; "
          f"vacías: {int(d.filter(regex=r'^i').isna().sum().sum())}")
    if not validos.all():
        print("  códigos no válidos:", d.loc[~validos, "codigo"].tolist())


def describir(d: pd.DataFrame, nombre: str) -> None:
    r = d.attrs["recodificado"]
    print(f"\n{nombre}: puntajes (0 a 100)")
    for dim in list(DIMS) + ["Total"]:
        x = d[dim]
        print(f"  {dim}: media {x.mean():.1f} (DE {x.std(ddof=1):.1f}); mediana {x.median():.1f}; "
              f"mín {x.min():.1f}; máx {x.max():.1f}")
    print("  alfa de Cronbach:", {dim: round(alfa(r, its), 3) for dim, its in DIMS.items()},
          "| 16 ítems:", round(alfa(r, range(1, 17)), 3))
    print("  media por ítem (respuesta original):",
          {n: round(d[f"i{n}"].mean(), 2) for n in range(1, 17)})


def indicadores_x(par: pd.DataFrame) -> pd.DataFrame:
    """X1.1, X2.1, X3.1 y costo por participante con la exportación del panel (exportacion.csv) y F(x): Spearman
    entre la adherencia X3.1 y el cambio de cada dimensión."""
    ruta = PRIV / "exportacion.csv"
    if not ruta.exists():
        print("\n(Sin exportacion.csv: no se calculan los indicadores X ni F(x).)")
        return par
    e = pd.read_csv(ruta, encoding="utf-8-sig")
    g = e.groupby("codigo").agg(pg=("planes_generados", "sum"), pc=("planes_cumplen_energia_macros", "sum"),
                                pp=("planes_dentro_presupuesto", "sum"), cp=("comidas_planificadas", "sum"),
                                cc=("comidas_cumplidas", "sum"), costo=("costo_diario_promedio", "mean"))
    x = pd.DataFrame({"X1_1": g.pc / g.pg * 100, "X2_1": g.pp / g.pg * 100, "X3_1": g.cc / g.cp * 100,
                      "costo": g.costo}).reset_index()
    print("\nIndicadores X por participante (media, DE, mín, máx):")
    for c in ("X1_1", "X2_1", "X3_1", "costo"):
        print(f"  {c}: {x[c].mean():.1f} ({x[c].std(ddof=1):.1f}); {x[c].min():.1f} a {x[c].max():.1f}; n = {x[c].notna().sum()}")
    par = par.merge(x, on="codigo", how="left")
    print("F(x): Spearman entre X3.1 y el cambio (post − pre):")
    for dim in list(DIMS) + ["Total"]:
        ok = par[["X3_1", f"{dim}_pre", f"{dim}_post"]].dropna()
        rho, p = stats.spearmanr(ok["X3_1"], ok[f"{dim}_post"] - ok[f"{dim}_pre"])
        print(f"  {dim}: rho = {rho:.3f}; p = {p:.4f}; n = {len(ok)}")
    return par


def main() -> None:
    pre = puntajes(leer("pretest.csv"))
    revisar(pre, "Pre-test")
    describir(pre, "Pre-test")
    pre.attrs.clear()  # pandas compara attrs al unir tablas
    base = pre.drop(columns=["marca"]).rename(columns=lambda c: c if c == "codigo" else f"{c}_pre")
    if (PRIV / "postest.csv").exists():
        post = puntajes(leer("postest.csv"))
        revisar(post, "Post-test")
        describir(post, "Post-test")
        post.attrs.clear()  # pandas compara attrs al unir tablas
        par = pre.merge(post, on="codigo", suffixes=("_pre", "_post"))
        print(f"\nEmparejados: {len(par)} (solo pre: {len(pre) - len(par)}; solo post: {len(post) - len(par)})")
        for dim in list(DIMS) + ["Total"]:
            dif = par[f"{dim}_post"] - par[f"{dim}_pre"]
            w, p_norm = stats.shapiro(dif)
            t = stats.ttest_rel(par[f"{dim}_post"], par[f"{dim}_pre"])
            wil = stats.wilcoxon(par[f"{dim}_post"], par[f"{dim}_pre"])
            print(f"  {dim}: dif media {dif.mean():.2f} (DE {dif.std(ddof=1):.2f}); Shapiro W={w:.3f} p={p_norm:.3f}; "
                  f"t({len(dif) - 1})={t.statistic:.3f} p={t.pvalue:.4f}; Wilcoxon p={wil.pvalue:.4f}; "
                  f"dz={dif.mean() / dif.std(ddof=1):.2f}")
        if "edad" in post:
            print(f"\nParticipantes (post-test): edad media {post['edad'].mean():.1f} (DE {post['edad'].std(ddof=1):.1f}); "
                  f"sexo {post['sexo'].value_counts().to_dict()}; gasto diario mediano S/ {post['gasto'].median():.2f}")
        if "SUS" in post:
            print(f"SUS: media {post['SUS'].mean():.1f} (DE {post['SUS'].std(ddof=1):.1f}); n = {post['SUS'].notna().sum()}")
        par = indicadores_x(par)
        base = par
    base.to_csv(PRIV / "matriz_habitos.csv", index=False)
    print("\nBase por participante guardada en datos/estudio/privado/matriz_habitos.csv")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()

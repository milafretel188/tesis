"""Arma datos/bd_milagros_fretel.zip: la base de datos de la tesis con DATOS SIMULADOS de los participantes,
lista para compartir (no contiene datos reales de nadie).

    python empaquetar_bd.py               # simula, construye la matriz, analiza y comprime
    python empaquetar_bd.py --semilla 7

Como el dataset de un modelo de Machine Learning, el zip lleva solo lo esencial: una fila por participante con
los indicadores de la variable independiente (X) y de la dependiente (Y) en el pre-test y el post-test, y el
diccionario de esas columnas. Las fuentes por instrumento, la matriz de trabajo y los resultados del análisis
quedan en datos/estudio/simulado/. El zip es reproducible: la misma semilla produce el mismo archivo.
"""
import argparse
import io
import re
import shutil
import zipfile
from datetime import datetime
from pathlib import Path

import pandas as pd

import analizar as an
import construir_matriz as cm
import simular_datos as sim
import validacion as va

DATOS = Path(__file__).resolve().parents[1]
SIMULADO = DATOS / "estudio" / "simulado"
NOMBRE = "bd_milagros_fretel"
FECHA_ZIP = (2026, 1, 1, 0, 0, 0)

# Columnas de la base de datos que se entrega: (columna de la matriz, nombre en la BD, decimales, descripción,
# unidad, indicador de la tesis)
COLUMNAS = [
    ("codigo", "codigo", None, "Código del participante", "P0001…", "—"),
    ("sexo", "sexo", None, "Sexo", "F, M", "Descriptivo"),
    ("grupo_edad", "grupo_edad", None, "Grupo de edad", "18-29, 30-44, 45-59", "Descriptivo"),
    ("x1_1_pct", "x1_1_planes_cumplen_meta", 1, "Planes que cumplen la meta energética ±10 % y los rangos de "
     "macronutrientes", "%", "F1.1"),
    ("x1_2_pct", "x1_2_planes_en_presupuesto", 1, "Planes que respetan el presupuesto diario", "%", "F1.2"),
    ("x1_3_costo", "x1_3_costo_diario", 2, "Costo diario medio del plan", "S/", "F1.3"),
    ("x2_1_pct", "x2_1_adherencia", 1, "Comidas planificadas registradas como cumplidas", "%", "F2.1"),
    ("activo_semana_10", "x2_2_activo_semana_10", 0, "Registró al menos una comida en la semana 10", "0 = no, 1 = sí",
     "F2.2"),
    ("srbai_pre", "x2_3_automaticidad_pre", 2, "Automaticidad de la conducta objetivo (SRBAI), pre-test", "1–7", "F2.3"),
    ("srbai_post", "x2_3_automaticidad_post", 2, "Automaticidad de la conducta objetivo (SRBAI), post-test", "1–7",
     "F2.3"),
    ("habitos_pre", "x2_4_habitos_pre", 1, "Puntaje de hábitos alimentarios, pre-test", "0–100", "F2.4"),
    ("habitos_post", "x2_4_habitos_post", 1, "Puntaje de hábitos alimentarios, post-test", "0–100", "F2.4"),
    ("sus", "x3_1_usabilidad_sus", 1, "Usabilidad percibida (SUS), post-test", "0–100", "F3.1"),
    ("imc_pre", "y1_imc_pre", 2, "Índice de masa corporal, pre-test", "kg/m²", "Y1.1"),
    ("imc_post", "y1_imc_post", 2, "Índice de masa corporal, post-test", "kg/m²", "Y1.1"),
    ("cintura_pre", "y2_cintura_pre", 1, "Circunferencia de cintura, pre-test", "cm", "Y2.1"),
    ("cintura_post", "y2_cintura_post", 1, "Circunferencia de cintura, post-test", "cm", "Y2.1"),
    ("grasa_pre", "y3_grasa_pre", 1, "Porcentaje de grasa corporal, pre-test", "%", "Y3.1"),
    ("grasa_post", "y3_grasa_post", 1, "Porcentaje de grasa corporal, post-test", "%", "Y3.1"),
]
NOTA_DICCIONARIO = ("Una fila por participante. Las celdas vacías en el post-test corresponden a quienes abandonaron "
                    "el estudio; el análisis de las hipótesis usa a quienes tienen pre-test y post-test. Cada "
                    "indicador de la tesis corresponde a una columna de esta base, o a dos si se mide antes y después.")


def generar(semilla: int, carpeta: Path = SIMULADO) -> pd.DataFrame:
    """Escribe en `carpeta` las fuentes, la matriz y los resultados del análisis; devuelve la matriz."""
    fuentes = sim.simular(semilla)
    dir_fuentes = carpeta / "fuentes"
    dir_res = carpeta / "resultados"
    for d in (dir_fuentes, dir_res):
        shutil.rmtree(d, ignore_errors=True)
        d.mkdir(parents=True)
    for nombre, df in fuentes.items():
        df.to_csv(dir_fuentes / f"{nombre}.csv", index=False, encoding="utf-8-sig")
    leidas = {n: pd.read_csv(dir_fuentes / f"{n}.csv", encoding="utf-8-sig") for n in fuentes}
    matriz = cm.construir(leidas["ficha_datos_generales"], leidas["ficha_antropometrica"], leidas["cuestionarios"],
                          leidas["registro_sistema"])
    matriz.to_csv(carpeta / "matriz_estudio.csv", index=False, encoding="utf-8-sig", float_format="%.4f")
    cm.anonimizar(matriz).to_csv(carpeta / "matriz_estudio_anonimizada.csv", index=False, encoding="utf-8-sig",
                                 float_format="%.4f")
    m = pd.read_csv(carpeta / "matriz_estudio.csv", encoding="utf-8-sig")
    resultados = {"descriptivos": an.descriptivos(m), "frecuencias": an.frecuencias(m),
                  "inferencial": an.inferencial(m),
                  "complementarios": pd.DataFrame([an.complementarios(m)]).T.reset_index()
                  .rename(columns={"index": "medida", 0: "valor"}),
                  "v_aiken": va.tabla_aiken(leidas["validacion_expertos"]),
                  "alfa_cronbach": va.tabla_alfa(leidas["cuestionarios_piloto"])}
    texto = ["# Resultados del análisis (DATOS SIMULADOS)\n", "Fuente: `matriz_estudio.csv` simulada.\n"]
    for nombre, tabla in resultados.items():
        tabla.to_csv(dir_res / f"{nombre}.csv", index=False, encoding="utf-8-sig")
        texto += [f"\n## {nombre.replace('_', ' ').capitalize()}\n", an.a_markdown(tabla), ""]
    (dir_res / "resultados.md").write_text("\n".join(texto), encoding="utf-8")
    return m


def base_de_datos(matriz: pd.DataFrame) -> pd.DataFrame:
    """Solo las columnas esenciales, con el nombre del indicador de la tesis y los decimales que corresponden."""
    bd = pd.DataFrame()
    for origen, destino, decimales, *_ in COLUMNAS:
        col = matriz[origen]
        if decimales is not None:
            col = col.round(decimales)
            if decimales == 0:
                col = col.astype("Int64")
        bd[destino] = col
    return bd


def diccionario() -> pd.DataFrame:
    return pd.DataFrame([{"variable": destino, "descripcion": desc, "unidad": unidad, "indicador": ind}
                         for _, destino, _, desc, unidad, ind in COLUMNAS])


def libro_excel(bd: pd.DataFrame) -> bytes:
    buffer = io.BytesIO()
    with pd.ExcelWriter(buffer, engine="openpyxl") as w:
        for nombre, df in (("datos", bd), ("diccionario", diccionario())):
            df.to_excel(w, sheet_name=nombre, index=False)
            hoja = w.sheets[nombre]
            hoja.freeze_panes = "B2" if nombre == "datos" else "A2"
            for col in hoja.columns:
                ancho = max(len(str(c.value)) if c.value is not None else 0 for c in col)
                hoja.column_dimensions[col[0].column_letter].width = min(max(ancho + 2, 8), 70)
        nota = w.sheets["diccionario"]
        nota.cell(row=len(COLUMNAS) + 3, column=1, value=NOTA_DICCIONARIO)
        w.book.properties.creator = "Milagros Valeria Fretel Calderon"
        w.book.properties.title = "Base de datos de la tesis (datos simulados)"
        w.book.properties.created = datetime(2026, 1, 1)
    return sin_fechas(buffer.getvalue())


def sin_fechas(xlsx: bytes) -> bytes:
    """openpyxl guarda la hora actual; se fija para que el mismo contenido produzca el mismo archivo."""
    salida = io.BytesIO()
    with zipfile.ZipFile(io.BytesIO(xlsx)) as origen, zipfile.ZipFile(salida, "w", zipfile.ZIP_DEFLATED) as z:
        for info in origen.infolist():
            contenido = origen.read(info.filename)
            if info.filename == "docProps/core.xml":
                contenido = re.sub(rb"(<dcterms:modified[^>]*>)[^<]*", rb"\g<1>2026-01-01T00:00:00Z", contenido)
            z.writestr(zipfile.ZipInfo(info.filename, date_time=FECHA_ZIP), contenido, zipfile.ZIP_DEFLATED)
    return salida.getvalue()


def empaquetar(semilla: int, destino: Path, carpeta: Path = SIMULADO) -> Path:
    bd = base_de_datos(generar(semilla, carpeta))
    archivos = [(f"{NOMBRE}.xlsx", libro_excel(bd)),
                (f"{NOMBRE}.csv", bd.to_csv(index=False).encode("utf-8-sig"))]
    destino.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(destino, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for nombre, contenido in archivos:
            info = zipfile.ZipInfo(f"{NOMBRE}/{nombre}", date_time=FECHA_ZIP)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            z.writestr(info, contenido)
    return destino


def main() -> None:
    p = argparse.ArgumentParser(description="Arma el zip de la base de datos con datos simulados")
    p.add_argument("--semilla", type=int, default=2026)
    p.add_argument("--destino", type=Path, default=DATOS / f"{NOMBRE}.zip")
    args = p.parse_args()
    ruta = empaquetar(args.semilla, args.destino)
    with zipfile.ZipFile(ruta) as z:
        print(f"{ruta} ({ruta.stat().st_size / 1024:.0f} KB): {', '.join(z.namelist())}")


if __name__ == "__main__":
    main()

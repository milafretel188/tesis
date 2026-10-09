"""Arma datos/bd_milagros_fretel.zip: la base de datos de la tesis con DATOS SIMULADOS de los participantes,
lista para compartir (no contiene datos reales de nadie).

    python empaquetar_bd.py               # simula, construye la matriz, analiza y comprime
    python empaquetar_bd.py --semilla 7

Pasos: simular_datos → construir_matriz → analizar → validacion → libro Excel → LEEME → zip. El zip es
reproducible: la misma semilla produce el mismo contenido.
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
SCRIPTS = ["simular_datos.py", "construir_matriz.py", "puntajes.py", "analizar.py", "validacion.py",
           "empaquetar_bd.py", "requirements.txt", "pytest.ini", "tests/test_analisis.py"]


def generar(semilla: int, carpeta: Path = SIMULADO) -> dict[str, dict[str, pd.DataFrame]]:
    """Escribe en `carpeta` las fuentes, la matriz y los resultados; los devuelve."""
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
    anonima = cm.anonimizar(matriz)
    matriz.to_csv(carpeta / "matriz_estudio.csv", index=False, encoding="utf-8-sig", float_format="%.4f")
    anonima.to_csv(carpeta / "matriz_estudio_anonimizada.csv", index=False, encoding="utf-8-sig",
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
    return {"fuentes": leidas, "matrices": {"matriz_estudio": m, "matriz_anonimizada": anonima},
            "resultados": resultados}


def tabla_markdown(ruta: Path, titulo: str) -> pd.DataFrame:
    """Primera tabla markdown que sigue al encabezado indicado (para la hoja «diccionario» del Excel)."""
    lineas = ruta.read_text(encoding="utf-8").splitlines()
    i = next(k for k, l in enumerate(lineas) if l.startswith("#") and titulo in l)
    filas = []
    for l in lineas[i + 1:]:
        if l.startswith("|"):
            filas.append([re.sub(r"`|\*\*", "", c).strip() for c in l.strip().strip("|").split("|")])
        elif filas:
            break
    return pd.DataFrame(filas[2:], columns=filas[0])


def resumen(datos) -> dict:
    m = datos["matrices"]["matriz_estudio"]
    inf = datos["resultados"]["inferencial"].set_index("hipotesis")
    comp = datos["resultados"]["complementarios"].set_index("medida")["valor"]
    completos = m[m["completo"] == 1]
    return {
        "n": len(m), "completos": len(completos), "abandonos": len(m) - len(completos),
        "mujeres": int((m["sexo"] == "F").sum()), "imc_pre": m["imc_pre"].mean(),
        "perdida_kg": (completos["peso_pre"] - completos["peso_post"]).mean(),
        "adherencia": comp["x2_1_pct"], "sus": comp["x3_2_sus"],
        **{f"{h}_prueba": inf.loc[h, "prueba"] for h in ("H1", "H2", "H3")},
        **{f"{h}_p": inf.loc[h, "p_unilateral"] for h in ("H1", "H2", "H3")},
        **{f"{h}_dif": inf.loc[h, "media_dif"] for h in ("H1", "H2", "H3")},
    }


def coma(v: float, dec: int = 1) -> str:
    return f"{v:.{dec}f}".replace(".", ",")


def leeme(r: dict, semilla: int) -> str:
    def p(v):
        return "< 0,001" if v < 0.001 else coma(v, 3)
    return f"""# Base de datos de la tesis — Milagros Valeria Fretel Calderon

> **ATENCIÓN: LOS DATOS DE LOS PARTICIPANTES DE ESTE ARCHIVO SON SIMULADOS.**
> Se generaron por computadora (`simular_datos.py`, semilla {semilla}) con el formato exacto de los
> instrumentos de la tesis. No corresponden a ninguna persona, no son resultados de la investigación y
> no deben citarse como tales. Sirven para mostrar la estructura de la base de datos y comprobar que el
> análisis del Capítulo V se ejecuta de principio a fin. Cuando termine el trabajo de campo, el mismo
> proceso se aplicará a los datos reales.

**Tesis:** *Plataforma digital integral de orientación alimentaria personalizada enfocada en la adopción de
hábitos saludables para reducir el exceso de peso en adultos de Lima Metropolitana, 2026.* Universidad
Nacional de Ingeniería, Facultad de Ingeniería Industrial y de Sistemas.

## ¿Cuál es «la base de datos» de esta tesis?

En una tesis de *Machine Learning*, la base de datos es el *dataset* del que salen los resultados. Esta
tesis tiene un diseño pre-experimental (pre-test, 12 semanas de uso de la plataforma y post-test) y lo que
se contrasta son las hipótesis: que la plataforma reduce el IMC (H1), la circunferencia de cintura (H2) y
el porcentaje de grasa corporal (H3). Su equivalente del *dataset* es la **matriz del estudio**: una fila
por participante con sus mediciones antes y después y sus indicadores de uso de la plataforma.

Archivo principal: **`1_estudio/matriz_estudio_anonimizada.csv`** (también en la hoja
`matriz_anonimizada` de `{NOMBRE}.xlsx`).

## Contenido

```
{NOMBRE}/
├── LEEME.md                        este documento
├── {NOMBRE}.xlsx              todo lo de 1_estudio en un libro de Excel (una hoja por tabla)
├── 1_estudio/                      BASE DE DATOS DEL ESTUDIO (simulada)
│   ├── diccionario.md              significado, unidad e indicador de cada variable
│   ├── matriz_estudio.csv          matriz completa (una fila por participante)
│   ├── matriz_estudio_anonimizada.csv   sin edad exacta, distrito, ocupación ni lugar de compra
│   ├── fuentes/                    datos tal como se capturan con cada instrumento
│   │   ├── ficha_datos_generales.csv    Anexo 4.1
│   │   ├── ficha_antropometrica.csv     Anexo 4.2 (pre y post)
│   │   ├── cuestionarios.csv            hábitos, SRBAI y SUS, ítem por ítem
│   │   ├── registro_sistema.csv         exportación semanal de la plataforma (HU19)
│   │   ├── validacion_expertos.csv      juicio de 5 expertos (V de Aiken)
│   │   └── cuestionarios_piloto.csv     prueba piloto con 18 personas (alfa de Cronbach)
│   ├── resultados/                 salida de analizar.py y validacion.py
│   └── plantillas/                 los mismos archivos vacíos, para el trabajo de campo
├── 2_insumos/
│   └── precios_sisap.csv           precios REALES de los mercados de Lima (SISAP, MIDAGRI) que usa el optimizador
├── 3_plataforma/
│   ├── esquema_postgresql.sql      estructura de la base de datos del software (22 tablas)
│   └── diccionario.md              tablas, columnas cifradas y diagrama entidad-relación
└── 4_analisis/                     scripts en Python que reproducen todo lo anterior
```

## Resumen de los datos simulados

| Concepto | Valor |
|---|---|
| Inscritos | {r['n']} ({r['mujeres']} mujeres) |
| Completan el post-test | {r['completos']} ({r['abandonos']} abandonos) |
| IMC medio en el pre-test | {coma(r['imc_pre'])} kg/m² |
| Pérdida media de peso (quienes completan) | {coma(r['perdida_kg'])} kg |
| Adherencia media al plan (X2.1) | {coma(r['adherencia'])} % |
| Usabilidad, SUS (X3.2) | {coma(r['sus'])} |

| Hipótesis | Diferencia media post − pre | Prueba | p (unilateral) |
|---|---|---|---|
| H1: IMC | {coma(r['H1_dif'], 2)} kg/m² | {r['H1_prueba']} | {p(r['H1_p'])} |
| H2: Circunferencia de cintura | {coma(r['H2_dif'], 2)} cm | {r['H2_prueba']} | {p(r['H2_p'])} |
| H3: Porcentaje de grasa corporal | {coma(r['H3_dif'], 2)} puntos | {r['H3_prueba']} | {p(r['H3_p'])} |

Estos números dependen de los supuestos de la simulación; no anticipan el resultado real.

## Supuestos de la simulación

- 43 inscritos (el tamaño de muestra de la tesis) y 8 abandonos (cerca del 20 % de pérdida previsto); los
  que abandonan solo tienen pre-test y unas pocas semanas de registro.
- 70 % mujeres, como en los ensayos de salud digital revisados (71 % en el metaanálisis de Lee y Park, 2026).
- Distritos ponderados por su población (INEI, 2025). Talla supuesta: mujeres 155 ± 6 cm, hombres
  167 ± 7 cm. IMC inicial entre 25 y 39,9 kg/m² (criterio de inclusión).
- Porcentaje de grasa con la ecuación de Deurenberg et al. (1991) más el error de la bioimpedancia; la
  cintura, a partir del IMC y el sexo, medida dos veces (tres si difieren en más de 1 cm).
- Adherencia individual con distribución Beta(3; 2,5), que baja un poco cada semana. La pérdida de peso
  depende de la adherencia, con una media cercana a los 2 kg a 3 meses del metaanálisis de Antoun et al. (2022).
- Las respuestas a los cuestionarios salen de un nivel latente por persona, que mejora con la adherencia.
- En la validación por expertos, dos ítems del cuestionario de hábitos quedan con V de Aiken baja a
  propósito, para mostrar cómo se detecta un ítem que debe reformularse.

## Cómo reproducirlo

Requiere Python 3.12. Desde `4_analisis/`:

```bash
python -m venv .venv
.venv/Scripts/python -m pip install -r requirements.txt
.venv/Scripts/python -m pytest
.venv/Scripts/python simular_datos.py --salida ../1_estudio/fuentes
.venv/Scripts/python construir_matriz.py --fuentes ../1_estudio/fuentes --salida ../1_estudio
.venv/Scripts/python analizar.py --matriz ../1_estudio/matriz_estudio.csv --salida ../1_estudio/resultados
.venv/Scripts/python validacion.py --fuentes ../1_estudio/fuentes --salida ../1_estudio/resultados
```

## Datos reales

Los datos reales de los participantes son datos de salud (datos sensibles, Ley N.º 29733). No se publican:
se guardan cifrados y solo se entrega la matriz anonimizada, con el mismo formato que la de este archivo.
"""


def libro_excel(datos, texto_leeme: str) -> bytes:
    hojas = {"LEEME": pd.DataFrame({"LEEME": texto_leeme.splitlines()})}
    hojas["diccionario"] = tabla_markdown(DATOS / "estudio" / "diccionario.md", "Matriz del estudio")
    hojas["matriz_anonimizada"] = datos["matrices"]["matriz_anonimizada"]
    hojas["matriz_completa"] = datos["matrices"]["matriz_estudio"]
    hojas.update(datos["fuentes"])
    hojas.update({f"res_{k}": v for k, v in datos["resultados"].items()})
    buffer = io.BytesIO()
    with pd.ExcelWriter(buffer, engine="openpyxl") as w:
        for nombre, df in hojas.items():
            df.to_excel(w, sheet_name=nombre[:31], index=False)
            hoja = w.sheets[nombre[:31]]
            hoja.freeze_panes = "A2"
            for col in hoja.columns:
                ancho = max(len(str(c.value)) if c.value is not None else 0 for c in col)
                hoja.column_dimensions[col[0].column_letter].width = min(max(ancho + 2, 8), 100 if nombre == "LEEME" else 45)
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
    datos = generar(semilla, carpeta)
    texto = leeme(resumen(datos), semilla)
    (carpeta / "LEEME.md").write_text(texto, encoding="utf-8")
    archivos: list[tuple[str, bytes]] = [("LEEME.md", texto.encode("utf-8")),
                                         (f"{NOMBRE}.xlsx", libro_excel(datos, texto))]
    est = DATOS / "estudio"
    archivos.append(("1_estudio/diccionario.md", (est / "diccionario.md").read_bytes()))
    for ruta in sorted([carpeta / "matriz_estudio.csv", carpeta / "matriz_estudio_anonimizada.csv"]
                       + list((carpeta / "fuentes").glob("*.csv")) + list((carpeta / "resultados").glob("*"))):
        archivos.append((f"1_estudio/{ruta.relative_to(carpeta).as_posix()}", ruta.read_bytes()))
    for ruta in sorted((est / "plantillas").glob("*.csv")):
        archivos.append((f"1_estudio/plantillas/{ruta.name}", ruta.read_bytes()))
    precios = pd.read_csv(DATOS / "insumos" / "precios_sisap.csv.gz", dtype=str, keep_default_na=False)
    archivos.append(("2_insumos/precios_sisap.csv", precios.to_csv(index=False).encode("utf-8-sig")))
    for nombre in ("esquema_postgresql.sql", "diccionario.md"):
        archivos.append((f"3_plataforma/{nombre}", (DATOS / "plataforma" / nombre).read_bytes()))
    for nombre in SCRIPTS:
        archivos.append((f"4_analisis/{nombre}", (Path(__file__).parent / nombre).read_bytes()))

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
        print(f"{ruta} ({ruta.stat().st_size / 1024:.0f} KB, {len(z.namelist())} archivos)")


if __name__ == "__main__":
    main()

# SISAP scraper

Extracción, procesamiento y exportación de precios y abastecimiento de productos agrícolas
del portal SISAP de MIDAGRI (`http://sistemas.midagri.gob.pe/sisap/portal2/`).

## Uso

```bash
cd SISAP
python -m venv .venv
.venv/Scripts/python -m pip install -r requirements.txt   # Windows
.venv/Scripts/python main.py
```

Las rutas se resuelven a partir de la ubicación del módulo (`sisap/helpers.py`), así que se puede
ejecutar desde cualquier carpeta (por ejemplo, `SISAP/.venv/Scripts/python SISAP/main.py` desde la raíz
del repositorio). Los CSV se escriben en `SISAP/data/` y el log en `SISAP/logs/`.

> Requiere pandas 2.x: el código usa operaciones `inplace` que cambian de comportamiento en pandas 3.

## Salidas (`data/N_<nombre>_<YYYYMMDD>_0945.csv`, separador `;`, UTF-8 con BOM)

| # | Archivo | Fuente | Ventana |
|---|---|---|---|
| 1 | santa_anita_precios | POST `mayorista/resumenes/filtrar`, mercado 15013704 | últimos 10 días (hasta ayer) |
| 2 | santa_anita_abastecimiento | ídem, variable `volumen` | últimos 10 días (hasta ayer) |
| 3 | verduras_precios | mercado 15011501 (Gran Mercado Mayorista de Lima) | últimos 10 días |
| 4 | verduras_abastecimiento | ídem, variable `volumen` | últimos 10 días |
| 5 | frutas_precios | mercado 15011502 (Mayorista N°2 Frutas) | últimos 10 días |
| 6 | frutas_abastecimiento | ídem, variable `volumen` | últimos 10 días |
| 7 | pollos_precios | mercado 15010106 (Aves vivas) | últimos 10 días |
| 8 | pescados | Excel público en Google Drive (hoja "Mayoristas") | últimos 10 días |
| 9 | minorista_ciudades | GET `ciudades/resumenes/filtrar`, `min_precio_prom`, 28 regiones | últimos 28 días |
| 10 | mayorista_ciudades | GET `ciudades/resumenes/filtrar`, `may_precio_prom`, 28 regiones | últimos 28 días |

## Estructura

- `main.py`: orquesta todas las extracciones.
- `sisap/`: un scraper por fuente, `helpers.py` (códigos de productos y regiones),
  `ciudades.json` (ubigeo → ciudad), `Departamentos.json` (provincias por departamento), `logger.py`.
- `build_hist_mayorista_ciudades/`, `build_hist_minorista_ciudades/`: construcción del histórico
  mes a mes (`run.ipynb`) y unión con el CSV histórico (`concat.py`).
  El histórico mayorista 2008–2024 está comprimido (`hist_mayorista_2008_2024.csv.gz`);
  pandas lo lee directamente con `pd.read_csv(..., compression='infer')`.

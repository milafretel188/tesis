# CLAUDE.md

Scraper del portal **SISAP** (MIDAGRI, Perú) para una tesis: precios y abastecimiento de productos
agrícolas en mercados mayoristas de Lima y precios mayoristas y minoristas por ciudad, más un Excel de
precios de pescado. El usuario escribe en español; responde en español.

## Ejecutar

```bash
python -m venv .venv
.venv/Scripts/python -m pip install -r requirements.txt   # en Mac/Linux: .venv/bin/python
.venv/Scripts/python main.py
```

- Este módulo vive en `SISAP/` dentro del repositorio de la tesis (ver el `CLAUDE.md` de la raíz). Las rutas
  (`sisap/*.json`, `data/`, `logs/`) se resuelven desde `sisap/helpers.py` (`DIR_SISAP`, `DIR_DATA`,
  `DIR_LOGS`), así que se puede ejecutar desde cualquier carpeta. Las copias de `build_hist_*/` siguen
  usando rutas relativas (`../sisap/ciudades.json`): ejecutarlas desde su propia carpeta.
- **pandas 2.x obligatorio** (`<3`): el código usa `inplace` y `df.columns.values[i] = ...`, que dejan de
  funcionar con el copy-on-write de pandas 3. Los `FutureWarning` de pandas 2.3 son esperables.
- Duración aproximada: entre 1 y 5 minutos según lo lento que esté SISAP, más unos 2 minutos para
  descargar el Excel de pescados.
- Salidas: `data/N_<nombre>_<YYYYMMDD>_0945.csv` (separador `;`, `utf-8-sig`). Log:
  `logs/SISAP_<YYYYMMDD>.log` (DEBUG en archivo, INFO en consola). `main.py` captura las excepciones de
  cada scraper y solo las registra, así que **revisar el log** antes de dar una corrida por buena.

## Cómo funciona el portal

La página (`http://sistemas.midagri.gob.pe/sisap/portal2/mayorista/` y `.../ciudades/`) tiene un
formulario `#consulta` cuyos datos se envían por AJAX a `.../resumenes/filtrar` con
`__ajax_carga_final=consulta&ajax=true`. La respuesta es un **fragmento HTML** (unos `<h1>` y una
`<table>` con encabezados `<td>` y `colspan`/`rowspan`), no JSON. Con `periodicidad=intervalo` +
`desde`/`hasta`, las filas son fechas y las columnas productos. El código hace `pd.read_html` → transpone
→ toma la primera fila como encabezado.

Cuando no hay datos, el portal responde unos 245 B con "EL SISTEMA sugiere... Verificar y/o cambiar la
fecha" y sin `<table>`, lo que da `No tables found`. **Es normal** para Junín, Apurímac y Cusco (y para
Callao en mayorista): no es un bug.

| CSV | Clase | Petición |
|---|---|---|
| 1–7 | `sisap/mayorista_scraper.py` → `MayoristaScraper(mercado, desde, hasta)` | `POST /mayorista/resumenes/filtrar`; `mercado`: 15013704 Santa Anita, 15011501 Gran Mercado Mayorista (verduras), 15011502 Mayorista N°2 Frutas, 15010106 Aves vivas; `variables[]=precio_prom` o `volumen` (+ `procedencias[]`) |
| 8 | `sisap/pesquero_scraper.py` → `PescadosScraper` | **No es SISAP**: Excel de Google Drive, id `1M8-jfB6yrtK5b6UL7HIubNqy5kcLa8U7`, hoja "Mayoristas" |
| 9 | `sisap/minorista_ciudades_scraper.py` | `GET /ciudades/resumenes/filtrar?region=<ubigeo>&variables[]=min_precio_prom` × 28 regiones |
| 10 | `sisap/mayorista_ciudades_scraper.py` | ídem con `may_precio_prom` |

Las listas de productos y regiones están en `sisap/helpers.py` (`PRODUCTOS`, `CIUDADES`) y en cadenas
dentro de `mayorista_scraper.py`. `sisap/ciudades.json` mapea ubigeo → ciudad;
`sisap/Departamentos.json` mapea provincia → departamento (para abastecimiento).

## Decisiones de procesamiento que importan para la tesis

- **Santa Anita (CSV 1):** el domingo se rellena copiando el sábado (`mayorista_scraper.py:221`). Es un
  dato imputado, no observado. Los días que faltan se marcan `'nd'` en vez de `'n.d.'` (línea 150).
- **Mayorista ciudades (CSV 10):** el precio se **divide por la equivalencia** (S/ por kg o lt,
  `mayorista_ciudades_scraper.py:179`); la unidad queda como `Cajon/1.0`.
  **Minorista ciudades (CSV 9) no convierte**: deja el precio por unidad con la etiqueta `Unidad/equiv`.
  Las dos series no se comparan directamente.
- **Abastecimiento:** los vacíos se ponen en 0, salvo la columna del día de hoy, que queda `n.d.`.
- **Pescados:** las procedencias con ECUADOR, ARICA, CHILE o IMPORTADO pasan a `IMPORTADO`; se agrupa por
  fecha, mercado, especie y nacional/importado **sumando KG y con promedio simple de precios (sin ponderar
  por volumen)**.

## Bugs ya corregidos (no reintroducir)

- Reintentos de los scrapers de ciudades: `resp = None` antes de cada ciudad y `continue` si fallan los
  3 intentos. Antes se reutilizaba la respuesta de la ciudad anterior; así pasó que Lima salió idéntica a
  Lambayeque. Timeout subido de 7 s a 30 s.
- `MayoristaScraper`: usaba `self.count` (inexistente) en lugar de `self.counter`, así que los reintentos
  nunca funcionaban.
- `tqdm.notebook` → `tqdm.auto` (el primero falla fuera de Jupyter).
- El logger antes dependía de un paquete interno externo; ahora es `sisap/logger.py`.
- (Sprint 0) Los JSON se abren con `encoding='utf-8'`; antes, en Windows, salía «HuÃ¡nuco» en la columna Ciudad.
- (Sprint 0) `OnePL` acepta el nombre actual «Leche reconstituida (azul) 395 gr» además del antiguo, sale sin
  tocar nada si no hay leche en Lima y ya no sobrescribe la fila combinada.
- (Sprint 0) `PescadosScraper` lanza `RuntimeError` en lugar de `SystemExit`, que abortaba todo `main.py`.

## Interfaz para otros sistemas (`sisap/api.py`)

`obtener_precios(desde, hasta, fuentes, estricto)` devuelve un DataFrame largo con las columnas
`fecha, fuente, tipo, mercado, ciudad, ubigeo, producto, unidad, precio`, sin escribir CSV. Lanza
`ErrorExtraccion` cuando una fuente no devuelve datos (con `estricto=False`, solo si fallan todas; las
fallidas quedan en `df.attrs['errores']`). El paquete se instala con `pip install -e SISAP` (pyproject.toml).
Pruebas: `pytest` desde `SISAP/` (sin red); `pytest -m red` consulta el portal real.
Los precios mayoristas de Lima no traen unidad; por comparación con el minorista corresponden a S/ por kg
(ver `docs/decisiones/ADR-003-mercado-sugerido.md` en la raíz).

## Bugs pendientes

2. **Provincias sin mapear en abastecimiento (`mayorista_scraper.py:277-282`):** si aparece una
   procedencia que no está en `Departamentos.json`, las listas quedan más cortas, `insert` falla y se
   exporta un CSV a medio procesar. Solución: agregar la provincia al JSON y/o fallar explícitamente.
4. **Mayorista ciudades:** si un solo producto no tiene fila "Equiv. (kg./lt)" (`línea 142`), se
   descarta la ciudad entera.
5. **Copias en `build_hist_*/` (`mayorista_scraper_copia.py`, `copiaMinC.py`)** siguen con el bug de
   reutilizar `resp` y con timeout de 7 s: no recibieron los arreglos de `sisap/`.
6. Menores: `weekday() == 7` nunca es cierto (`mayorista_scraper.py:212`); hay imports sin usar.

## Histórico (`build_hist_*/`)

`run.ipynb` recorre los meses, llama al scraper copiado y `concat.py` (`ConcatDF`) une el resultado con
el CSV histórico, alineando productos por nombre normalizado y registrando los productos nuevos en
`info_productos/info_prod_<fecha>.txt`. `concat.py` lee `../sisap/ciudades.json`, así que se ejecuta desde
dentro de su carpeta.

`hist_mayorista_2008_2024.csv` (117 MB) **supera el límite de GitHub**: en el repo solo está el `.csv.gz`
y el `.csv` está en `.gitignore`. pandas lee el `.gz` directamente; para usar `concat.py`, descomprimir
antes con `gzip -dk`. **Nunca hacer commit del `.csv` sin comprimir.**

## Reglas del repo

- Repo privado `milafretel188/tesis` (antes `sisap_scraper`). **No incluir referencias institucionales** de donde provino
  el código: nombres de organizaciones, códigos internos de proceso o de empleado, autores con código,
  rutas de servidores internos ni nombres de paquetes internos. Revisar el diff antes de cada push.
- Mantener el estilo existente: código y comentarios en español, una clase por fuente con
  `ejecutar()` → `extraer_datos()` → `procesar_datos()` → `exportar_csv()`.
- Para comprobar que una corrida no repite datos entre ciudades, comparar los bloques de filas por
  `Ciudad` en los CSV 9 y 10: dos ciudades nunca deberían ser idénticas.

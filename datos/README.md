# La base de datos de la tesis

## Planteamiento

En una tesis de *Machine Learning*, la base de datos es el **dataset**: los datos de los que salen los
resultados. Con ellos se entrena y evalúa el modelo, y cualquiera que los tenga puede reproducir lo que
reporta la tesis.

Esta tesis es aplicada, con diseño pre-experimental (pre-test, intervención de 10 semanas y post-test). Lo
que se contrasta no es un modelo, sino las hipótesis: que la plataforma reduce el IMC (H1), la
circunferencia de cintura (H2) y el porcentaje de grasa (H3). Por eso **el equivalente del dataset es la
base de datos del estudio**: una matriz con una fila por participante, con las mediciones del pre-test y
el post-test y los indicadores de uso de la plataforma. Los Capítulos V y VI salen de esa matriz.

Alrededor de ella hay otras dos bases, que no son el dataset del estudio pero conviene distinguir:

| Capa | Qué es | Analogía con ML | Estado | ¿Se versiona? |
|---|---|---|---|---|
| **1. Base de datos del estudio** (`estudio/`) | Matriz por participante: Y1–Y3 en el pre-test y el post-test, F1.1–F3.2 y datos descriptivos | El *dataset* de evaluación: de aquí salen las pruebas de hipótesis | Estructura, plantillas y diccionario listos; se llena en el trabajo de campo (semanas 0 y 13) | **Estructura sí; datos reales no** (datos de salud, Ley N.º 29733) |
| **2. Insumos del modelo** (`insumos/`) | Precios del SISAP, Tablas peruanas de composición y catálogo de preparaciones | Los datos de entrada del modelo (*features*) | Precios: corte real del 28/09 al 08/10/2026. Tablas y catálogo: pendientes | Sí: son datos públicos o del equipo, sin datos personales |
| **3. Base de la plataforma** (`plataforma/`) | Base PostgreSQL del software: usuarios, planes, registros, alertas… | La base operativa; de ella se exporta el registro de uso (capa 1) | Esquema y diccionario generados | Solo la estructura, nunca su contenido |

```
 Insumos (capa 2)              Plataforma (capa 3)                     Estudio (capa 1)
 precios SISAP ─┐              planes, comidas registradas,            ficha de datos generales ─┐
 Tablas INS ────┼─► optimizador ─► alertas, recalibraciones ─► CSV ─► ficha antropométrica ──────┼─► matriz ─► análisis ─► Cap. V
 catálogo ──────┘                                    (HU19)          cuestionarios ─────────────┘   del estudio
```

## Qué contiene esta carpeta

```
datos/
├── README.md                   este documento
├── bd_milagros_fretel.zip      la base de datos con participantes SIMULADOS, para compartir
├── estudio/                    CAPA 1: la base de datos del estudio
│   ├── diccionario.md          variables, unidades, instrumento e indicador de cada columna
│   ├── plantillas/             CSV vacíos con el formato de captura de cada instrumento
│   ├── simulado/               43 participantes simulados: fuentes, matriz y resultados
│   └── privado/                datos reales (NO se versiona; ver .gitignore)
├── insumos/                    CAPA 2
│   ├── precios_sisap.csv.gz    13 930 precios reales del SISAP guardados por la plataforma
│   └── sintetico/              catálogo SINTÉTICO provisional (alimentos y preparaciones) para probar la plataforma
├── plataforma/                 CAPA 3
│   ├── esquema_postgresql.sql  estructura de la base (22 tablas)
│   └── diccionario.md          tablas, columnas, columnas cifradas y diagrama entidad-relación
└── analisis/                   del dato al resultado (como el código de entrenamiento en ML)
    ├── simular_datos.py        genera participantes simulados con el formato de las plantillas
    ├── empaquetar_bd.py        simula, analiza y arma bd_milagros_fretel.zip
    ├── construir_matriz.py     fuentes → matriz_estudio.csv y su versión anonimizada
    ├── analizar.py             descriptivos, Shapiro-Wilk, t o Wilcoxon, tamaño del efecto, Spearman
    ├── validacion.py           V de Aiken (expertos) y alfa de Cronbach (piloto)
    └── tests/                  pruebas con datos sintéticos generados en la prueba
```

## Por qué los datos reales de los participantes no van al repositorio

El peso, la cintura, el porcentaje de grasa, los cuestionarios y el cribado son datos de salud: datos
sensibles según la Ley N.º 29733. El consentimiento informado promete que se analizan con códigos y que solo
se conservan los datos anonimizados necesarios. Un repositorio de código guarda todo el historial, se
copia en cada clon y no permite borrar un dato de forma segura. Por eso:

- los archivos reales se guardan en `estudio/privado/` (ignorado por git) y en un respaldo cifrado del
  equipo;
- **al asesor o al jurado se les entrega `matriz_estudio_anonimizada.csv`**, sin edad exacta, distrito,
  ocupación ni lugar de compra, junto con este diccionario y los scripts que reproducen los resultados.
  Si la facultad exige depositarla, se adjunta a la tesis o se publica en un repositorio de datos, pero no
  en el de código.

## Datos simulados y `bd_milagros_fretel.zip`

Mientras no haya trabajo de campo, `estudio/simulado/` contiene **43 participantes inventados por
computadora** (8 abandonos), generados con `simular_datos.py` a partir de supuestos declarados en el propio
script. No son de nadie, así que se pueden compartir; tampoco son resultados y no se citan en la tesis.
Sirven para mostrarle al asesor cómo es la base de datos y para comprobar que el análisis corre completo.

`bd_milagros_fretel.zip` es lo que se entrega, y como el dataset de un modelo de *Machine Learning* lleva
solo lo esencial: una fila por participante con los indicadores F1.1–F3.2 y Y1–Y3 (pre-test y post-test),
en `bd_milagros_fretel.csv` y en `bd_milagros_fretel.xlsx` (hojas «datos» y «diccionario»). Las fuentes por
instrumento, la matriz de trabajo y los resultados se quedan en `estudio/simulado/`. Se regenera, siempre
igual para la misma semilla, con:

```bash
.venv/Scripts/python empaquetar_bd.py
```

## Uso

Desde `datos/analisis` (Python 3.12, sin contenedores):

```bash
python -m venv .venv
.venv/Scripts/python -m pip install -r requirements.txt
.venv/Scripts/python -m pytest
.venv/Scripts/python construir_matriz.py     # lee estudio/privado/ y escribe ahí la matriz
.venv/Scripts/python analizar.py             # escribe estudio/privado/resultados/
.venv/Scripts/python validacion.py           # V de Aiken y alfa de Cronbach
```

Para actualizar las capas 2 y 3 desde la base de la plataforma (en `app/backend`):

```bash
.venv/Scripts/python scripts/exportar_datos.py
```

## Qué se puede entregar hoy y qué después

| Momento | Entregable |
|---|---|
| Ahora (proyecto) | `bd_milagros_fretel.zip`: esta estructura con participantes simulados, el corte de precios del SISAP y los scripts de análisis probados |
| Tras la validación de instrumentos | `v_aiken.csv` y `alfa_cronbach.csv` |
| Tras el post-test (semana 11) | `matriz_estudio_anonimizada.csv` y los resultados de `analizar.py` (Capítulo V) |
| Antes de la intervención | Las Tablas y el catálogo en `insumos/` y la verificación de 100 perfiles (Anexo 3, 5.3) |

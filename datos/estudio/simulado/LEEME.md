# Base de datos de la tesis — Milagros Valeria Fretel Calderon

> **ATENCIÓN: LOS DATOS DE LOS PARTICIPANTES DE ESTE ARCHIVO SON SIMULADOS.**
> Se generaron por computadora (`simular_datos.py`, semilla 2026) con el formato exacto de los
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
`matriz_anonimizada` de `bd_milagros_fretel.xlsx`).

## Contenido

```
bd_milagros_fretel/
├── LEEME.md                        este documento
├── bd_milagros_fretel.xlsx              todo lo de 1_estudio en un libro de Excel (una hoja por tabla)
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
| Inscritos | 43 (27 mujeres) |
| Completan el post-test | 35 (8 abandonos) |
| IMC medio en el pre-test | 31,9 kg/m² |
| Pérdida media de peso (quienes completan) | 1,9 kg |
| Adherencia media al plan (X2.1) | 49,3 % |
| Usabilidad, SUS (X3.2) | 77,2 |

| Hipótesis | Diferencia media post − pre | Prueba | p (unilateral) |
|---|---|---|---|
| H1: IMC | -0,76 kg/m² | t de Student para muestras relacionadas | < 0,001 |
| H2: Circunferencia de cintura | -1,72 cm | t de Student para muestras relacionadas | < 0,001 |
| H3: Porcentaje de grasa corporal | -0,97 puntos | t de Student para muestras relacionadas | < 0,001 |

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

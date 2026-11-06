# Formatos de los datos de referencia (CSV)

La plataforma necesita dos conjuntos de datos que no se pueden generar automáticamente:

1. **Tablas peruanas de composición de alimentos** (INS, 2017): energía y nutrientes por 100 g.
2. **Catálogo de preparaciones peruanas** revisado por el nutricionista colaborador.

Se cargan con el CLI del backend (desde `app/backend`). Todos los archivos van en UTF-8, separados por
comas, con encabezado. Los decimales pueden usar punto o coma (entre comillas si usan coma). Volver a
cargar un archivo actualiza los registros existentes; no los duplica.

```bash
.venv/Scripts/python -m app.cli importar-alimentos datos/alimentos.csv
.venv/Scripts/python -m app.cli importar-equivalencias datos/equivalencias.csv
.venv/Scripts/python -m app.cli importar-preparaciones datos/preparaciones.csv datos/ingredientes.csv
```

El catálogo de la plataforma está en `datos/insumos/catalogo/` (49 alimentos de las Tablas peruanas del INS y
58 preparaciones); `datos/insumos/sintetico/` conserva el catálogo sintético que usan las pruebas. Ver sus README.

## alimentos.csv (Tablas peruanas de composición)

| Columna | Obligatoria | Descripción |
|---|---|---|
| `codigo` | sí | Código del alimento en las Tablas (p. ej., `A12`) |
| `nombre` | sí | Nombre tal como figura en las Tablas |
| `grupo` | sí | Grupo de alimentos (cereales, verduras, frutas…) |
| `energia_kcal` | sí | kcal por 100 g de parte comestible |
| `proteinas_g`, `grasas_g`, `carbohidratos_g` | sí | g por 100 g de parte comestible |
| `fibra_g` | no | g por 100 g |
| `fraccion_comestible` | no | Parte comestible del alimento tal como se compra, entre 0 y 1 (por defecto 1). Ej.: plátano ≈ 0,65 |
| `fruta_o_verdura` | no | `sí` si cuenta para las 5 porciones diarias de frutas y verduras |

## equivalencias.csv (producto del SISAP → alimento)

| Columna | Obligatoria | Descripción |
|---|---|---|
| `producto_sisap` | sí | Nombre exacto del producto en el SISAP (ver «Productos sin vincular» en Administración) |
| `alimento_codigo` | sí | Código del alimento en `alimentos.csv` |
| `kg_por_unidad` | no | Kilos por unidad de venta si el precio no es por kg o litro (p. ej., lata de leche de 395 g → `0,395`). Por defecto 1 |
| `revisado` | no | `sí` cuando la equivalencia fue revisada |
| `nota` | no | Observaciones |

También se pueden vincular uno por uno desde la pantalla de Administración.

## preparaciones.csv

| Columna | Obligatoria | Descripción |
|---|---|---|
| `nombre` | sí | Nombre único de la preparación |
| `tipo_comida` | sí | `desayuno`, `almuerzo`, `cena` o `refrigerio` |
| `porciones` | no | Porciones que rinde la receta (por defecto 1) |
| `pasos` | no | Pasos separados por ` \| ` (barra vertical con espacios) |
| `revisada` | no | `sí` cuando el nutricionista la aprobó |
| `tiempo_min` | no | Minutos de preparación. El plan simplificado (HU16) prefiere las recetas de hasta 30 minutos cuando hay al menos 3 por tipo de comida |

## ingredientes.csv

| Columna | Obligatoria | Descripción |
|---|---|---|
| `preparacion` | sí | Nombre de la preparación (igual que en `preparaciones.csv`) |
| `alimento_codigo` | sí | Código del alimento |
| `cantidad_g` | sí | Gramos **comestibles** del alimento para toda la receta |

## Qué necesita el catálogo para que el optimizador encuentre planes

El modelo exige cada día energía entre 0,9 y 1,1 de la meta, los rangos de macronutrientes, el
presupuesto y **al menos 5 porciones (5 × 80 g) de frutas y verduras**, con cada preparación como máximo
2 veces por semana. En las pruebas con un catálogo sintético, los planes salieron factibles para metas de
1 200 a 2 600 kcal cuando había, por tipo de comida, al menos 6 a 8 opciones y algunas ligeras y ricas en
frutas y verduras (ensaladas, frutas enteras como refrigerio). Un catálogo de unas 30 a 40 preparaciones
es un buen punto de partida.

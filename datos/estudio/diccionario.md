# Diccionario de la base de datos del estudio

Una fila por participante, identificado por su **código** (P0001, P0002…), el mismo que le asigna la
plataforma y que ve en «Mis datos». La genera `datos/analisis/construir_matriz.py` a partir de las cuatro
fuentes de la tabla siguiente.

## Fuentes (formato de captura)

Plantillas vacías en `plantillas/`. Los archivos con datos reales van en `privado/`, que **no se versiona**.

| Archivo | Instrumento (tesis) | Una fila por | Columnas |
|---|---|---|---|
| `ficha_datos_generales.csv` | Ficha de datos generales (Anexo 4.1) | participante | `codigo`, `fecha`, `edad`, `sexo` (M/F), `distrito`, `ocupacion`, `presupuesto_diario` (S/), `lugar_compra`, `nivel_actividad` (sedentario, ligero, activo, vigoroso) |
| `ficha_antropometrica.csv` | Ficha antropométrica (Anexo 4.2) | participante y momento | `codigo`, `momento` (pre/post), `fecha`, `hora`, `evaluador`, `peso_kg`, `talla_cm` (solo pre), `cintura_1_cm`, `cintura_2_cm`, `cintura_3_cm` (solo si las dos primeras difieren en más de 1 cm), `grasa_pct` |
| `cuestionarios.csv` | Hábitos (4.3), SRBAI (4.4) y SUS (4.5) | participante, momento, instrumento e ítem | `codigo`, `momento` (pre/post), `instrumento` (habitos, srbai, sus), `item` (1–16, 1–4, 1–10), `respuesta` (tal como se marcó; los inversos se recodifican al calcular) |
| `registro_sistema.csv` | Registro del sistema | participante y semana | Exportación de la plataforma (panel del investigador, HU19); columnas en `datos/plataforma/diccionario.md` y en la plantilla |

Para la validación de los cuestionarios (Capítulo III, «Validez y confiabilidad»):

| Archivo | Uso | Columnas |
|---|---|---|
| `validacion_expertos.csv` | V de Aiken (Anexo 4.6) | `experto` (E1…E5, sin nombres), `instrumento`, `item`, `criterio` (pertinencia, relevancia, claridad), `valor` (1–4) |
| `cuestionarios_piloto.csv` | Alfa de Cronbach (prueba piloto, 15–20 personas que no participan) | `codigo`, `instrumento`, `item`, `respuesta` |

## Matriz del estudio (`matriz_estudio.csv`)

| Variable | Descripción | Unidad / valores | Origen | Indicador |
|---|---|---|---|---|
| `codigo` | Código del participante | P0001… | Plataforma | — |
| `fecha` | Fecha de la ficha de datos generales | AAAA-MM-DD | Ficha 4.1 | — |
| `edad` | Edad | años | Ficha 4.1 | Descriptivo |
| `grupo_edad` | Grupo de edad | 18-29, 30-44, 45-59 | Calculado | Descriptivo |
| `sexo` | Sexo | M, F | Ficha 4.1 | Descriptivo |
| `distrito` | Distrito de residencia | 50 distritos de Lima Metropolitana | Ficha 4.1 | Descriptivo |
| `ocupacion` | Ocupación | texto | Ficha 4.1 | Descriptivo |
| `presupuesto_diario` | Presupuesto diario declarado para su alimentación | S/ | Ficha 4.1 | Descriptivo |
| `lugar_compra` | Dónde suele comprar | texto | Ficha 4.1 | Descriptivo |
| `nivel_actividad` | Nivel de actividad habitual | sedentario, ligero, activo, vigoroso | Ficha 4.1 | Descriptivo |
| `talla_cm` | Talla (pre-test) | cm | Ficha 4.2 | — |
| `peso_pre`, `peso_post` | Peso | kg | Ficha 4.2 | Complementario |
| `imc_pre`, `imc_post` | Índice de masa corporal = peso / talla² | kg/m² | Calculado | **Y1.1** |
| `cintura_pre`, `cintura_post` | Promedio de las mediciones de cintura | cm | Calculado | **Y2.1** |
| `grasa_pre`, `grasa_post` | Porcentaje de grasa (bioimpedancia) | % | Ficha 4.2 | **Y3.1** |
| `completo` | Tiene pre-test y post-test | 0, 1 | Calculado | Análisis principal |
| `dif_imc`, `dif_cintura`, `dif_grasa` | Post − pre (negativo = reducción) | kg/m², cm, puntos % | Calculado | H1, H2, H3 |
| `cambio_peso_pct` | (peso post − peso pre) / peso pre × 100 | % | Calculado | Complementario |
| `perdio_3pct`, `perdio_5pct` | Redujo al menos 3 % / 5 % de su peso | 0, 1 | Calculado | Complementario |
| `habitos_pre`, `habitos_post` | Puntaje de hábitos alimentarios | 0–100 | Cuestionario 4.3 | **X2.4** |
| `srbai_pre`, `srbai_post` | Automaticidad de la conducta objetivo | 1–7 | SRBAI 4.4 | **X2.3** |
| `sus` | Usabilidad percibida (post-test) | 0–100 | SUS 4.5 | **X3.1** |
| `planes_generados` | Planes generados en las semanas 1–10 | n | Registro | Base de X1 |
| `x1_1_pct` | Planes que cumplen energía ±10 % y macronutrientes | % | Registro | **X1.1** |
| `x1_2_pct` | Planes dentro del presupuesto | % | Registro | **X1.2** |
| `x1_3_costo` | Costo diario medio de sus planes | S/ | Registro | **X1.3** |
| `comidas_planificadas`, `comidas_cumplidas` | Comidas del plan y comidas registradas como cumplidas | n | Registro | Base de X2.1 |
| `x2_1_pct` | Comidas cumplidas / planificadas | % | Registro | **X2.1** |
| `activo_semana_10` | Registró al menos una comida en la semana 10 | 0, 1 | Registro | **X2.2** |
| `semanas_con_registro` | Semanas con al menos un registro | 0–12 | Registro | Descriptivo |
| `semanas_simplificadas` | Semanas con plan simplificado (HU16) | n | Registro | Descriptivo |
| `cambios_de_plato` | Platos cambiados (HU11) | n | Registro | Descriptivo |
| `alertas_perdida_rapida` | Alertas por pérdida rápida (HU18) | n | Registro | Seguridad |

Cada indicador de la tesis corresponde a una columna de esta matriz (dos si se mide en el pre-test y el
post-test): la tesis no tiene indicadores que no salgan de esta base de datos.

## Versión anonimizada (`matriz_estudio_anonimizada.csv`)

La misma matriz sin `edad`, `distrito`, `ocupacion` ni `lugar_compra` (se conserva `grupo_edad`). Con 43
participantes, la combinación de edad exacta, sexo y distrito podría identificar a una persona; esta es la
versión para entregar al asesor o al jurado.

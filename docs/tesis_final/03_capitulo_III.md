# Capítulo III. Método de la investigación

## 3.1 Tipo, nivel y diseño de investigación

### 3.1.1 Tipo de investigación

La investigación es de tipo aplicada, porque usa el conocimiento disponible sobre optimización, sistemas de información y cambio de conducta para resolver un problema concreto: los hábitos alimentarios inadecuados de los estudiantes. Tiene un enfoque cuantitativo, porque mide los hábitos con un instrumento estandarizado y contrasta las hipótesis con pruebas estadísticas (Hernández-Sampieri y Mendoza, 2018).

### 3.1.2 Nivel de investigación

El nivel es explicativo, porque busca determinar si la plataforma, como variable independiente, produce un cambio en los hábitos alimentarios, la variable dependiente.

### 3.1.3 Diseño de investigación

El diseño es pre-experimental, con pre-test y post-test en un solo grupo (Hernández-Sampieri y Mendoza, 2018):

$$G: \quad O_1 \quad X \quad O_2$$

donde *G* es el grupo de estudiantes, *O*~1~ la medición de los hábitos en el pre-test (26 de noviembre de 2026), *X* el uso de la plataforma durante dos semanas y *O*~2~ la medición en el post-test (10 de diciembre de 2026). Se eligió este diseño porque el plazo de la investigación no permitía formar y seguir un grupo control; su principal debilidad es que no descarta que otros factores del periodo expliquen el cambio, lo que se discute en el Capítulo V.

## 3.2 Variables y operacionalización

La plataforma es la variable independiente y los hábitos alimentarios, la variable dependiente. Para la operacionalización, la plataforma se descompone en sus componentes (X), la relación entre su uso y el cambio de los hábitos se expresa como F(x) y los hábitos se miden como el resultado (Y), según el modelo de la Figura {{ref F:modelo}}.

::: {custom-style="Image Caption"}
Figura {{F:modelo}}. Relación entre los componentes de la plataforma (X), su procesamiento F(x) y los hábitos alimentarios (Y)
:::

::: {custom-style="Centrado"}
![](img/modelo_xfy.png){width=15.5cm}
:::

::: {custom-style="Nota"}
*Nota.* Elaboración propia.
:::

**Definición conceptual de la variable independiente.** La plataforma web de planificación de menús con optimización de costos es un sistema de información que genera, para cada usuario, un plan semanal de comidas que cumple sus requerimientos de energía y nutrientes al menor costo, con los precios de los mercados de Lima, y que acompaña su cumplimiento con recordatorios, registro de comidas y metas graduales.

**Definición conceptual de la variable dependiente.** Los hábitos alimentarios son conductas recurrentes de selección, preparación y consumo de alimentos (MINSA, 2019).

**Definición operacional.** Los componentes de la plataforma se miden con los registros que la propia plataforma guarda de cada participante (Anexo 4). Los hábitos alimentarios se miden con el cuestionario de 16 ítems del Anexo 4, que produce un puntaje de 0 a 100 en cada dimensión; un puntaje mayor indica hábitos más saludables. La Tabla {{ref T:operacionalizacion}} presenta las dimensiones, los indicadores y sus fórmulas; la matriz completa está en el Anexo 1.

: Tabla {{T:operacionalizacion}}. Tabla de operacionalización

| Variable | Dimensión | Indicador | Fórmula | Instrumento |
| :------------- | :------------- | :--------------- | :---------------------- | :------------ |
| X: Componentes de la plataforma | X1. Planificación de menús | X1.1 Porcentaje de planes que cumplen los requerimientos | Planes que cumplen la energía (±10 %) y los macronutrientes todos los días ÷ planes generados × 100 | Registro del sistema |
|  | X2. Optimización de costos | X2.1 Porcentaje de planes dentro del presupuesto | Planes con costo diario menor o igual que el presupuesto todos los días ÷ planes generados × 100 | Registro del sistema |
|  | X3. Seguimiento | X3.1 Adherencia al plan | Comidas registradas como cumplidas ÷ comidas planificadas × 100 | Registro del sistema |
| F(x): Relación entre el uso de la plataforma y el cambio de los hábitos | F1, F2 y F3 (una por cada dimensión de Y) | Cambio del puntaje y su relación con la adherencia | ΔY = puntaje del post-test − puntaje del pre-test; correlación de Spearman entre X3.1 y ΔY | Cuestionario y registro |
| Y: Hábitos alimentarios | Y1. Consumo de alimentos recomendados | Y1.1 Puntaje de consumo de alimentos recomendados | (Suma de los ítems 1 a 6 − 6) ÷ 24 × 100 | Cuestionario |
|  | Y2. Moderación de alimentos no recomendados | Y2.1 Puntaje de moderación de alimentos no recomendados | (Suma de 6 − respuesta en los ítems 7 a 12 − 6) ÷ 24 × 100 | Cuestionario |
|  | Y3. Prácticas de alimentación | Y3.1 Puntaje de prácticas de alimentación | (Suma de los ítems 13 a 16 − 4) ÷ 16 × 100 | Cuestionario |

::: {custom-style="Nota"}
*Nota.* Los indicadores de X están en una escala de razón (%) y los de Y en una escala de intervalo (0 a 100). Los ítems se responden con una escala de frecuencia de 1 (nunca) a 5 (siempre) referida a las últimas dos semanas; los ítems 7 a 12 se recodifican como 6 − respuesta. Elaboración propia.
:::

## 3.3 Población y muestra

### 3.3.1 Población

La población está conformada por [1 500]{custom-style="Pendiente"} estudiantes de pregrado matriculados en la Facultad de Ingeniería Industrial y de Sistemas de la UNI en el semestre 2026-II. [Confirmar la cifra con la oficina de estadística o de matrícula de la facultad y citar la fuente.]{custom-style="Pendiente"}

### 3.3.2 Muestra

El tamaño mínimo de la muestra se calculó para la prueba *t* de muestras relacionadas con el programa G\*Power (Faul et al., 2007), con un tamaño del efecto medio (*d*~z~ = 0,5; Cohen, 1988), un nivel de significancia de 0,05 en una prueba bilateral y una potencia de 0,80. El resultado fue de 34 participantes con pre-test y post-test. Como en las intervenciones dietarias digitales el abandono medio es del 38 % en los grupos de intervención (Wang et al., 2024) y en este estudio la intervención es corta, se convocó a 40 estudiantes para compensar las pérdidas.

El muestreo es no probabilístico, por conveniencia: participan los estudiantes que responden voluntariamente a la convocatoria y cumplen los criterios de la Tabla {{ref T:criterios}}.

: Tabla {{T:criterios}}. Criterios de selección de los participantes

| Criterios de inclusión | Criterios de exclusión |
|:------------------------------------|:------------------------------------|
| Estudiante de pregrado de la FIIS-UNI matriculado en 2026-II | Riesgo de trastorno de la conducta alimentaria en el cribado SCOFF (dos o más respuestas afirmativas) |
| 18 años o más | Embarazo o lactancia |
| Teléfono celular con acceso a internet | Enfermedad que requiere una dieta indicada por un profesional |
| Aceptar el consentimiento informado | Tratamiento con medicamentos o cirugía para bajar de peso, o participación en otro programa para bajar de peso |
| | Marcapasos u otro dispositivo electrónico implantado |

::: {custom-style="Nota"}
*Nota.* El cribado SCOFF (Morgan et al., 1999), en su versión en español (García-Campayo et al., 2005), lo aplica la plataforma al registrarse; si hay riesgo, recomienda consultar a un profesional y no genera el plan. Elaboración propia.
:::

La población y la muestra difieren según el indicador, porque los de X se calculan con los registros de la plataforma y los de Y con el cuestionario (Tabla {{ref T:pobmuestra}}).

: Tabla {{T:pobmuestra}}. Población y muestra de cada indicador

| Indicador | Población | Muestra |
|:------------------|:----------------------------|:----------------------------|
| X1.1 y X2.1 | Planes semanales generados por los participantes durante la intervención | Todos los planes (censo) |
| X3.1 | Comidas planificadas para los participantes durante la intervención | Todas las comidas planificadas (censo) |
| Y1.1, Y2.1 e Y3.1 | [1 500]{custom-style="Pendiente"} estudiantes de la FIIS-UNI | Participantes con pre-test y post-test (mínimo 34) |

::: {custom-style="Nota"}
*Nota.* Elaboración propia.
:::

## 3.4 Técnica e instrumento de recolección de datos

### 3.4.1 Técnica de recolección de datos

Se emplean dos técnicas. Para los indicadores de Y, la **encuesta**: el participante responde el cuestionario de hábitos alimentarios en un formulario en línea, en el pre-test y en el post-test. Para los indicadores de X, el **análisis de registros del sistema**: la plataforma guarda cada plan generado, su costo y su cumplimiento de los requerimientos, y cada comida registrada, y la investigadora exporta esos datos al final de la intervención. Como información complementaria, en el post-test se aplica la escala de usabilidad SUS.

### 3.4.2 Instrumentos de medición

: Tabla {{T:instrumentos}}. Técnica e instrumento de cada indicador

| Indicador | Técnica | Instrumento | Momento |
|:-------------|:-------------|:----------------------------|:-------------|
| Y1.1, Y2.1 e Y3.1 | Encuesta | Cuestionario de hábitos alimentarios: 16 ítems, escala de frecuencia de 1 a 5 (Anexo 4) | Pre-test y post-test |
| X1.1, X2.1 y X3.1 | Análisis de registros | Registro del sistema: exportación anonimizada por participante y semana (Anexo 4) | Al final de la intervención |
| Usabilidad (complementario) | Encuesta | Escala SUS, 10 ítems (Brooke, 1996) (Anexo 4) | Post-test |

::: {custom-style="Nota"}
*Nota.* Las fichas técnicas de los instrumentos están en el Anexo 4. Elaboración propia.
:::

La escala SUS (*System Usability Scale*) es un instrumento estandarizado de diez ítems que produce un puntaje de 0 a 100 (Brooke, 1996); un puntaje de 68 corresponde al promedio de los sistemas evaluados con esta escala (Sauro y Lewis, 2016). Se aplica solo como información complementaria sobre la plataforma.

El cuestionario de hábitos alimentarios es de elaboración propia, a partir de las *Guías alimentarias para la población peruana* (MINSA, 2019). Se eligió construirlo porque los cuestionarios validados en universitarios de la región incluyen dimensiones que la plataforma no aborda, como la actividad física o la alimentación emocional; por ejemplo, el cuestionario ECHAES, validado en 405 universitarios chilenos, tiene 35 preguntas en 10 dimensiones (Díaz et al., 2019).

### 3.4.3 Procedimiento de aplicación

: Tabla {{T:procedimiento}}. Procedimiento de aplicación de la intervención y de los instrumentos

| Fecha | Actividad | Responsable |
|:-------------|:------------------------------------|:-------------|
| 24 y 25 de noviembre de 2026 | Juicio de experto sobre el cuestionario y reformulación de los ítems | Investigadora y experta |
| 26 de noviembre de 2026 | Pre-test: consentimiento, registro en la plataforma, cuestionario de hábitos y primer plan | Investigadora y participantes |
| 27 de noviembre al 9 de diciembre de 2026 | Uso de la plataforma: plan semanal, lista de compras, recordatorios y registro de comidas | Participantes |
| 10 de diciembre de 2026 | Post-test: cuestionario de hábitos y escala SUS; exportación del registro del sistema | Investigadora y participantes |

::: {custom-style="Nota"}
*Nota.* El guion de la sesión del pre-test está en el protocolo del estudio. Elaboración propia.
:::

En el pre-test, cada participante crea su cuenta, acepta el consentimiento y anota el código que la plataforma le asigna (P0001, P0002…). Responde el cuestionario antes de ver su primer plan, para que la línea de base no esté influida por la plataforma. Durante la intervención no hay sesiones presenciales: el participante usa la plataforma por su cuenta. En el post-test responde el mismo cuestionario y la escala SUS, y la investigadora exporta el registro del sistema. Ambas fuentes se unen por el código del participante.

## 3.5 Validez y confiabilidad

**Validez del cuestionario.** La validez de contenido se evaluó por juicio de experto. Una especialista, [nombre, profesión y grado académico de la experta]{custom-style="Pendiente"}, valoró cada ítem según su pertinencia, relevancia y claridad, en una escala de 1 a 4, con la ficha del Anexo 4. Para cada ítem y criterio se calculó el coeficiente V de Aiken (Aiken, 1985):

$$V = \frac{S}{n\,(c - 1)}$$

donde *S* es la suma de las diferencias entre la valoración de cada experto y el valor mínimo de la escala, *n* el número de expertos y *c* el número de valores de la escala. Se conservan los ítems con *V* ≥ 0,80 (Escurra, 1988) y los demás se reformulan según las observaciones de la experta. Con una sola jueza, el coeficiente solo puede valer 1,00 (valoración de 4) o 0,67 (valoración de 3), por lo que expresa su juicio y no el acuerdo entre varios jueces.

**Resultados de la validación.** De los 48 coeficientes (16 ítems por tres criterios), 39 fueron iguales a 1,00 y 9 iguales a 0,67; el promedio fue de 1,00 en pertinencia, 0,96 en relevancia y 0,85 en claridad. Los ítems 1, 5, 6, 9, 10, 13, 14, 15 y 16 tuvieron un coeficiente menor que 0,80 en algún criterio y se reformularon según sus observaciones: se precisó la redacción de los ítems 1 y 5; se indicó una cantidad de agua de referencia (ítem 6); se acotaron los snacks a los de bajo valor nutricional (ítem 9); el ítem 10 se centró en una sola conducta, el consumo de alimentos fritos, porque las frituras y la comida rápida pueden tener frecuencias distintas; se admitió que la hora del desayuno varíe según las clases (ítem 13); se definió qué es comer en horarios regulares (ítem 14); se agregó una imagen del plato saludable (ítem 15); y se incluyeron las preparaciones caseras hechas por familiares o en menús (ítem 16). La experta consideró el instrumento aplicable después de incorporar estas correcciones. La versión aplicada en el pre-test y en el post-test es la del Anexo 4.

**Confiabilidad del cuestionario.** La consistencia interna se estima con el coeficiente alfa de Cronbach (Cronbach, 1951) para cada dimensión, con las respuestas del pre-test. Se considera aceptable un valor igual o superior a 0,70. Con las 40 respuestas del pre-test, el alfa fue de 0,751 en Y1, 0,774 en Y2, 0,588 en Y3 y 0,830 en el cuestionario completo. La consistencia de Y3 es inferior a 0,70, lo que se atribuye a que la dimensión tiene solo cuatro ítems que describen prácticas distintas; sus resultados se interpretan con esa reserva.

**Validez del registro del sistema.** Los indicadores de X se calculan con el mismo código que genera los planes, y ese cálculo está cubierto por pruebas automatizadas que comprueban, con casos conocidos, el cumplimiento de la energía y los macronutrientes, el costo y la adherencia (Anexo 3).

[Resultado del alfa de Cronbach por dimensión con las respuestas del pre-test.]{custom-style="Pendiente"}

## 3.6 Método de análisis de datos

1. **Análisis descriptivo.** Para cada dimensión se calculan la media, la desviación estándar, la mediana y el rango en el pre-test y en el post-test, y la diferencia (post-test − pre-test). Para los indicadores de X se calculan la media y la desviación estándar por participante.
2. **Prueba de normalidad.** Se aplica la prueba de Shapiro-Wilk (Shapiro y Wilk, 1965) a las diferencias de cada dimensión, adecuada para muestras menores de 50.
3. **Prueba de hipótesis.** Si las diferencias tienen distribución normal, se aplica la prueba *t* de Student para muestras relacionadas; si no, la prueba de rangos con signo de Wilcoxon. Se rechaza la hipótesis nula si el valor *p* es menor que 0,05 y la diferencia media es positiva.
4. **Tamaño del efecto.** Se informa *d*~z~ = diferencia media ÷ desviación estándar de las diferencias (Cohen, 1988).
5. **Relación F(x).** Se calcula la correlación de Spearman entre la adherencia al plan (X3.1) y el cambio de cada dimensión (ΔY).

Los cálculos se realizan en una hoja de cálculo preparada para el estudio, que calcula los puntajes, el alfa, la prueba *t* y el tamaño del efecto, y se verifican con Python (pandas y SciPy).

## 3.7 Limitaciones del estudio

- El muestreo por conveniencia no garantiza que la muestra represente a todos los estudiantes de la FIIS; es probable que participen quienes ya tienen interés en mejorar su alimentación.
- Sin grupo control, el cambio entre el pre-test y el post-test puede deberse en parte a otros factores, como el efecto de responder dos veces el mismo cuestionario o el cambio de rutina por los exámenes de fin de semestre.
- El autorreporte puede sobrestimar las conductas saludables, en especial en el post-test, cuando el participante sabe que usó una herramienta para mejorarlas.
- La dimensión Y3 (prácticas de alimentación) tuvo una consistencia interna menor que 0,70 (alfa = 0,588).
- La validez de contenido del cuestionario se evaluó con una sola experta, por lo que no se pudo estimar el acuerdo entre jueces.
- Los participantes que abandonan antes del post-test no se incluyen en la prueba de hipótesis; se informa su número y se comparan sus puntajes del pre-test con los de quienes completaron el estudio.

## 3.8 Aspectos éticos

- **Consentimiento informado.** Cada participante lee y acepta en la plataforma el consentimiento (versión 2.0), que explica el objetivo del estudio, lo que implica, que la participación es voluntaria y gratuita, que no afecta sus notas y que puede retirarse en cualquier momento y pedir que se eliminen sus datos (Anexo 4).
- **Protección de datos personales.** Los datos se tratan conforme a la Ley N.º 29733 (Congreso de la República del Perú, 2011). Las respuestas se analizan con un código en lugar del nombre; la lista de asistencia con los nombres se guarda por separado; solo la investigadora accede a los datos y los resultados se publican de forma agrupada. Los datos se guardan en un servidor ubicado en Alemania, lo que constituye un flujo transfronterizo de datos personales que se informa en el consentimiento.
- **Seguridad del participante.** El plan cubre el gasto energético estimado, sin déficit; no se busca que el participante baje de peso. El cribado inicial impide generar un plan a quienes tienen riesgo de trastorno de la conducta alimentaria o una condición que requiere atención profesional, y les recomienda consultar a un profesional.
- **Juicio de experto.** La experta firmó una constancia en la que se le informó que su nombre, grado y firma formarán parte de los anexos de la tesis.
- [Indicar la autorización de la facultad para aplicar el estudio a sus estudiantes, si se obtuvo.]{custom-style="Pendiente"}

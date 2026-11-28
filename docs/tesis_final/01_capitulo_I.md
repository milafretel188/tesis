# Introducción

La etapa universitaria es un momento decisivo para la alimentación. Muchos estudiantes empiezan a decidir por primera vez qué comen, con un presupuesto limitado, horarios de clases que cambian de un día a otro y poco tiempo para cocinar. En ese contexto es frecuente que se salten comidas, que reemplacen el almuerzo por comida rápida o productos envasados y que consuman pocas verduras, frutas y menestras. Los hábitos que se forman en estos años tienden a mantenerse en la adultez, cuando el exceso de peso y las enfermedades no transmisibles ya afectan a la mayoría de la población peruana.

Esta investigación aborda ese problema desde la ingeniería de sistemas. Se desarrolló una plataforma web que planifica los menús de la semana con los precios reales de los mercados de Lima, publicados por el Sistema de Abastecimiento y Precios (SISAP) del Ministerio de Desarrollo Agrario y Riego (MIDAGRI), y que elige las preparaciones que cumplen los requerimientos de energía y nutrientes del estudiante al menor costo y dentro de su presupuesto. La plataforma, además, acompaña al estudiante con recordatorios, registro de comidas, metas graduales y un resumen semanal, para que la conducta se repita hasta convertirse en hábito. Su efecto se evaluó con un diseño pre-experimental: un grupo de estudiantes de la Facultad de Ingeniería Industrial y de Sistemas (FIIS) de la Universidad Nacional de Ingeniería (UNI) respondió un cuestionario de hábitos alimentarios antes y después de usar la plataforma durante dos semanas.

El documento sigue el índice de la facultad. El Capítulo I presenta el problema, los objetivos, las hipótesis, la justificación, los limitantes y los antecedentes. El Capítulo II reúne las bases teóricas y el marco conceptual. El Capítulo III describe el método de la investigación. El Capítulo IV presenta el desarrollo de la plataforma con la metodología Scrum Solo, y el Capítulo V, el análisis y la discusión de los resultados. Al final se presentan las conclusiones, las recomendaciones, las referencias y los anexos.

# Capítulo I. Parte introductoria del trabajo

## 1.1 Generalidades

Los hábitos alimentarios son las conductas que una persona repite al seleccionar, preparar y consumir sus alimentos (Ministerio de Salud [MINSA], 2019). Las *Guías alimentarias para la población peruana* recomiendan priorizar los alimentos naturales y mínimamente procesados, consumir a diario verduras, frutas y menestras, beber agua y limitar los productos ultraprocesados, las bebidas azucaradas, la sal y el azúcar (MINSA, 2019). En el Perú, sin embargo, solo el 9,6 % de las personas de 15 años a más consumía en 2025 al menos cinco porciones diarias de frutas y verduras (Instituto Nacional de Estadística e Informática [INEI], 2026b).

Las consecuencias de una alimentación inadecuada se acumulan con los años. En 2025, el 63,8 % de las personas de 15 años a más tenía sobrepeso u obesidad, y en Lima Metropolitana la proporción llegaba al 67,2 % (INEI, 2026b). Además del gusto y la costumbre, influye el costo: en 2024, el 33,0 % de la población peruana no podía costear una dieta saludable (Food and Agriculture Organization of the United Nations [FAO] et al., 2026).

Al mismo tiempo, la tecnología forma parte de la vida diaria de los jóvenes. En el último trimestre de 2025, el 90,3 % de la población de Lima Metropolitana de 6 años a más usaba internet, y el 91,0 % de ellos lo hacía desde el teléfono celular (INEI, 2026a). Este acceso permite acompañar la alimentación de forma continua y a bajo costo.

La investigación se ubica en la línea de los sistemas de información aplicados a la salud y se desarrolla en la FIIS de la UNI, en Lima, durante el segundo semestre de 2026.

## 1.2 Descripción del problema de investigación

**Situación actual.** La Tabla {{ref T:cifras}} reúne los indicadores que dimensionan el problema. La mayoría de la población no consume la cantidad recomendada de frutas y verduras, una de cada tres personas no puede costear una dieta saludable y dos de cada tres limeños de 15 años a más tienen exceso de peso. En la FIIS, el pre-test de esta investigación confirmó el problema: en los 40 estudiantes evaluados, el puntaje medio fue de 39,2 sobre 100 en el consumo de alimentos recomendados, de 37,0 en la moderación de alimentos no recomendados y de 44,7 en las prácticas de alimentación (Capítulo V).

: Tabla {{T:cifras}}. Indicadores cuantitativos del problema

| Indicador | Valor | Ámbito y año | Fuente |
|:--------------------------------------------|:-------:|:--------------|:-------------|
| Personas de 15 años a más que consumen al menos cinco porciones diarias de frutas y verduras | 9,6 % | Perú, 2025 | INEI (2026b) |
| Personas que no pueden costear una dieta saludable | 33,0 % | Perú, 2024 | FAO et al. (2026) |
| Personas de 15 años a más con sobrepeso u obesidad | 63,8 % | Perú, 2025 | INEI (2026b) |
| Personas de 15 años a más con sobrepeso u obesidad | 67,2 % | Lima Metropolitana, 2025 | INEI (2026b) |
| Población de 6 años a más que usa internet | 90,3 % | Lima Metropolitana, 2025 | INEI (2026a) |
| Abandono medio en los grupos de intervención de estudios con intervenciones dietarias digitales | 38 % | Revisión internacional, 2024 | Wang et al. (2024) |

::: {custom-style="Nota"}
*Nota.* Elaboración propia a partir de las fuentes indicadas.
:::

En la FIIS, los estudiantes combinan clases, laboratorios y trabajos en horarios que cambian a lo largo de la semana. Muchos almuerzan fuera de casa, con un presupuesto diario fijo, y deciden qué comer en el momento. Cuando el tiempo o el dinero no alcanzan, la opción más rápida suele ser la menos saludable: un snack, una bebida azucarada o un menú de comida rápida. El estudiante sabe, en general, que debería comer más verduras y menos frituras, pero no cuenta con un plan concreto que le diga qué preparar en la semana, cuánto le costará y dónde comprar a mejor precio, ni con un acompañamiento que lo ayude a sostener el cambio.

La Figura {{ref F:arbol}} resume las causas y los efectos del problema. El problema central son los hábitos alimentarios inadecuados; sus causas son la falta de planificación, el presupuesto limitado y el desconocimiento del costo de comer saludable, el desconocimiento de dónde comprar, los horarios irregulares y la falta de herramientas de seguimiento adaptadas al estudiante.

::: {custom-style="Image Caption"}
Figura {{F:arbol}}. Árbol de problemas
:::

::: {custom-style="Centrado"}
![](img/arbol_problemas.png){width=15.5cm}
:::

::: {custom-style="Nota"}
*Nota.* El problema central se ubica al medio; las causas, en la parte inferior, y los efectos, en la superior. Elaboración propia.
:::

**Secuencia actual y secuencia con la plataforma.** La Figura {{ref F:flujograma}} compara cómo se organiza hoy la alimentación de un estudiante con la secuencia que propone la plataforma. En la secuencia manual, cada decisión se toma en el momento, sin plan, sin precios de referencia y sin registro, por lo que nada indica al estudiante si su alimentación mejora. En la secuencia con la plataforma, el plan semanal se genera al inicio con los precios vigentes, la lista de compras indica dónde comprar, los recordatorios y el registro de un toque acompañan cada comida y, si el estudiante no cumple, el plan se simplifica en lugar de abandonarse.

::: {custom-style="Image Caption"}
Figura {{F:flujograma}}. Secuencia actual (manual) y secuencia con la plataforma
:::

::: {custom-style="Centrado"}
![](img/flujograma.png){width=15.5cm}
:::

::: {custom-style="Nota"}
*Nota.* X1, X2 y X3 son los componentes de la plataforma; Y1, Y2 e Y3, las dimensiones de los hábitos alimentarios (Capítulo III). Elaboración propia.
:::

**Alternativas de solución.** Existen varias formas de orientar la alimentación de un estudiante. La Tabla {{ref T:alternativas}} las compara con criterios que responden a las causas del problema.

: Tabla {{T:alternativas}}. Comparación de alternativas de solución

| Criterio | Consejería nutricional presencial | Charlas y material educativo | Aplicaciones comerciales de nutrición | Plataforma propuesta |
|:---------------------|:-------------|:-------------|:-------------|:-------------|
| Plan concreto de la semana | Sí, elaborado por el profesional | No; recomendaciones generales | Parcial; según la aplicación | Sí, generado cada semana |
| Usa precios de los mercados de Lima y respeta un presupuesto | No necesariamente | No | No | Sí, con los precios del SISAP |
| Indica dónde comprar | No | No | No | Sí, mercado de la zona o mayorista |
| Seguimiento entre sesiones | No; solo en cada cita | No | Sí, autorregistro y recordatorios | Sí, registro de un toque, recordatorios y resumen semanal |
| Costo para el estudiante | Costo por consulta | Gratuito | Gratuito con funciones de pago | Gratuito |
| Alcance | Una persona por consulta | Grupos en un horario fijo | Masivo | Masivo |
| Criterio profesional | Directo | Directo, en el diseño del material | Variable | Indirecto: guías del MINSA, Tablas del INS y cribado que deriva al profesional |

::: {custom-style="Nota"}
*Nota.* Las aplicaciones comerciales consideradas son MyFitnessPal, Yazio, Lifesum y Fitia. Elaboración propia.
:::

La consejería presencial es la opción con más criterio profesional, aunque atiende a pocas personas y no sigue al estudiante entre una cita y la siguiente. Las charlas y el material educativo explican qué conviene comer, pero no llegan a convertir esa recomendación en un menú con su costo. Las aplicaciones comerciales sí acompañan el día a día; ninguna de las consideradas usa los precios de Lima ni ajusta el plan a un presupuesto. La plataforma propuesta junta esas piezas en una sola herramienta. No reemplaza al profesional: sus contenidos se basan en las guías alimentarias del MINSA (2019) y en las Tablas peruanas de composición de alimentos (Instituto Nacional de Salud [INS], 2017); el plan cubre el gasto energético estimado, sin déficit, y el cribado inicial deriva a un profesional a quienes no deben seguir un plan general, como las personas con riesgo de trastorno de la conducta alimentaria o con enfermedades que requieren una dieta indicada. Por eso se plantea como complemento de la consejería: el nutricionista revisa el catálogo y las reglas, y la plataforma aplica ese criterio cada semana a muchos estudiantes a la vez.

## 1.3 Formulación del problema (Problema general y específicos)

**Problema general**

¿De qué manera la plataforma web de planificación de menús con optimización de costos mejora los hábitos alimentarios de estudiantes de la FIIS-UNI, 2026?

**Problemas específicos**

- PE1. ¿De qué manera la plataforma web de planificación de menús con optimización de costos mejora el consumo de alimentos recomendados de estudiantes de la FIIS-UNI, 2026?
- PE2. ¿De qué manera la plataforma web de planificación de menús con optimización de costos mejora la moderación de alimentos no recomendados de estudiantes de la FIIS-UNI, 2026?
- PE3. ¿De qué manera la plataforma web de planificación de menús con optimización de costos mejora las prácticas de alimentación de estudiantes de la FIIS-UNI, 2026?

## 1.4 Objetivos del estudio

### 1.4.1 Objetivo general

Determinar de qué manera la plataforma web de planificación de menús con optimización de costos mejora los hábitos alimentarios de estudiantes de la FIIS-UNI, 2026.

### 1.4.2 Objetivos específicos

- OE1. Determinar de qué manera la plataforma web de planificación de menús con optimización de costos mejora el consumo de alimentos recomendados de estudiantes de la FIIS-UNI, 2026.
- OE2. Determinar de qué manera la plataforma web de planificación de menús con optimización de costos mejora la moderación de alimentos no recomendados de estudiantes de la FIIS-UNI, 2026.
- OE3. Determinar de qué manera la plataforma web de planificación de menús con optimización de costos mejora las prácticas de alimentación de estudiantes de la FIIS-UNI, 2026.

## 1.5 Justificación del estudio

**Justificación teórica.** La investigación reúne dos líneas de conocimiento que suelen estudiarse por separado: la optimización de dietas de costo mínimo con precios reales de mercado (Masters et al., 2025) y las intervenciones digitales que usan técnicas de cambio de conducta para formar hábitos (Michie et al., 2013; Lally et al., 2010). Sus resultados muestran si una herramienta que resuelve el problema del costo y, a la vez, acompaña la repetición de la conducta mejora los hábitos alimentarios de estudiantes universitarios.

**Justificación práctica.** La plataforma convierte datos públicos que el Estado ya publica, los precios del SISAP, en un plan semanal concreto con su lista de compras, y lo hace de forma automática. Con ella, el estudiante ya no tiene que averiguar por su cuenta qué cocinar en la semana ni en qué mercado le conviene hacer las compras. El modelo puede extenderse a otras facultades o a servicios de bienestar universitario.

**Justificación social y económica.** Los hábitos alimentarios que se forman en la juventud influyen en la salud de la adultez, cuando el exceso de peso ya afecta a dos de cada tres limeños (INEI, 2026b). Una herramienta gratuita, que funciona desde el celular y que orienta a comer mejor sin gastar más, contribuye a la prevención en una población que rara vez accede a una consulta nutricional periódica y que, en muchos casos, tiene un presupuesto ajustado.

## 1.6 Hipótesis (General y específicas)

**Hipótesis general**

La plataforma web de planificación de menús con optimización de costos mejora significativamente los hábitos alimentarios de estudiantes de la FIIS-UNI, 2026.

**Hipótesis específicas**

- HE1. La plataforma web de planificación de menús con optimización de costos mejora significativamente el consumo de alimentos recomendados de estudiantes de la FIIS-UNI, 2026.
- HE2. La plataforma web de planificación de menús con optimización de costos mejora significativamente la moderación de alimentos no recomendados de estudiantes de la FIIS-UNI, 2026.
- HE3. La plataforma web de planificación de menús con optimización de costos mejora significativamente las prácticas de alimentación de estudiantes de la FIIS-UNI, 2026.

Las hipótesis nula y alterna de cada contraste se formulan en el Capítulo V, junto con la prueba estadística.

## 1.7 Limitantes de la investigación (teóricas, temporales, espaciales)

**Limitantes teóricas.**

- Los hábitos se miden con un cuestionario de autorreporte, que puede verse afectado por la memoria y por la tendencia a responder lo socialmente deseable. No se mide la ingesta con registros dietéticos ni se toman medidas corporales.
- El diseño pre-experimental no tiene grupo control, por lo que los cambios observados pueden deberse también a otros factores del periodo, como la cercanía de los exámenes.
- La plataforma interviene solo sobre la alimentación; la actividad física no forma parte de la intervención.
- El catálogo de preparaciones y las reglas de la plataforma se elaboraron con las guías del MINSA y las Tablas del INS, pero no fueron revisados por un nutricionista antes del estudio.

**Limitantes temporales.**

- La intervención tuvo una duración de dos semanas, del 13 al 26 de noviembre de 2026. Es un plazo suficiente para observar cambios en la frecuencia de las conductas, pero no para afirmar que se convirtieron en hábitos estables, lo que en promedio toma alrededor de 66 días (Lally et al., 2010).
- Los precios de los planes corresponden a los publicados por el SISAP durante el estudio.

**Limitantes espaciales.**

- El estudio se realizó con estudiantes de la FIIS de la UNI, por lo que sus resultados no se generalizan a otras facultades o universidades.
- La sugerencia de dónde comprar se limita a los mercados con precios publicados por el SISAP para Lima; los supermercados, las bodegas y los comedores universitarios no se incluyen.

## 1.8 Antecedentes investigativos

Los antecedentes provienen de una búsqueda realizada el 5 de octubre de 2026 en Scopus, Web of Science, PubMed/MEDLINE, IEEE Xplore, SciELO, LILACS y el repositorio ALICIA del CONCYTEC, limitada a publicaciones de 2021 a 2026. De 5 841 registros únicos se incluyeron 33 estudios, cuyos datos se extrajeron del texto completo; de ellos se presentan los que corresponden al problema de esta investigación. El 25 de noviembre de 2026 se hizo una búsqueda complementaria centrada en intervenciones digitales con estudiantes universitarios y adultos jóvenes, de la que se incluyeron tres estudios más. Se agrupan en dos líneas: las intervenciones digitales sobre la alimentación y la planificación de dietas con precios reales. La Tabla {{ref T:antecedentes}} resume los más cercanos a esta investigación.

: Tabla {{T:antecedentes}}. Matriz de comparación de antecedentes

| Autor (año), país | Tipo de estudio y muestra | Solución evaluada | Resultado principal | Aporte a esta investigación |
|:-------------|:-------------|:-------------|:----------------------|:-------------|
| Zhou et al. (2026), revisión | Revisión sistemática; 46 estudios con estudiantes universitarios, 26 sobre alimentación | Intervenciones digitales de salud sobre el estilo de vida | El 67 % de los estudios informó efectos positivos; fueron más efectivas en la actividad física y la alimentación | Evidencia en la misma población: estudiantes universitarios |
| Vanwinkelen et al. (2026), revisión | Metaanálisis; 51 estudios, 24 652 participantes | Intervenciones digitales sobre la conducta alimentaria | d = 0,33 en el consumo de alimentos; d = 0,46 en adultos jóvenes; d = 0,58 con recordatorios frente a 0,30 sin ellos | Sustenta el uso de recordatorios y el tamaño del efecto esperado |
| Atalaya Benites y Mamani-Urrutia (2026), Perú | Cuasiexperimental pre-post; 40 adultos de Lima | Aplicación móvil de nutrición, 10 semanas | La mediana del puntaje de hábitos subió de 3,0 a 6,0 (p < 0,01); el consumo adecuado de menestras pasó de 10 % a 65 % en el grupo gratuito | Evidencia peruana de que una aplicación de uso autónomo mejora hábitos autorreportados |
| Mar Porras y Valdivia Huarac (2024), Perú | Pre-experimental pre-post; 26 adultos de un asentamiento humano de Lima | Aplicación móvil inteligente de estilo de vida | La adherencia a la dieta pasó de 6,23 a 13,88 puntos (t = −19,525; p < 0,001) | Mismo diseño y prueba estadística que esta investigación |
| Veramendi Veramendi (2023), Perú | Correlacional; 24 adultos de Lima | Aplicación móvil desarrollada con Scrum | Correlación de 0,450 entre la aplicación y los hábitos alimenticios (p = 0,027) | Desarrollo ágil de una aplicación de dieta en Lima |
| Garcia et al. (2021), Filipinas | Evaluación con usuarios; 397 personas, 66 % de 18 a 25 años | Recomendador de planes de comidas con lista de compras | El 77 % encontró muy útil la lista de compras; SUS de 83,4 | Planes personalizados con lista de compras en jóvenes |
| Cohen et al. (2023), EE. UU. | Pilotos pre-post; 37 adultos | Menús semanales de bajo costo con recetas y víveres | El índice de alimentación saludable subió 21,1 puntos (p < 0,0001) | Los menús de bajo costo mejoran la calidad de la dieta |
| Li et al. (2026), revisión | Revisión sistemática; 20 estudios, 2948 participantes | Intervenciones adaptativas justo a tiempo | Beneficios más consistentes en conductas como el consumo de frutas y verduras y el autorregistro | Sustenta los recordatorios y la retroalimentación |
| Vasiloglou et al. (2026), revisión | Revisión de alcance; 59 estudios | Estrategias de compromiso en aplicaciones de nutrición | Recordatorios en el 49 % y metas en el 31 % de los estudios | Selección de las estrategias de seguimiento |
| Germino et al. (2023), EE. UU. | Desarrollo y evaluación computacional | Recomendación de dietas con precios reales de una tienda | Costo diario de US$ 4,05 a 5,23 con programación lineal | Optimización con precios reales obtenidos por extracción web |
| Yoshioka Vargas et al. (2026), Colombia | Modelado de dietas de costo mínimo | Costo de la dieta con precios de un sistema público | Costo de una dieta adecuada en nutrientes de US$ 1,66 diarios en promedio | Uso de precios de un sistema público, análogo al SISAP |

::: {custom-style="Nota"}
*Nota.* Las cifras provienen del texto completo de cada estudio. Elaboración propia.
:::

**Intervenciones digitales sobre la alimentación.** En estudiantes universitarios, la revisión sistemática de Zhou et al. (2026) reunió 46 estudios de intervenciones digitales sobre el estilo de vida, 26 de ellos sobre la alimentación: el 67 % informó efectos positivos, las intervenciones fueron más efectivas en la actividad física y la alimentación que en el sedentarismo y el sueño, y las de 8 a 16 semanas se asociaron con mejores resultados, aunque la evidencia sobre su efecto a largo plazo es limitada. El metaanálisis de Vanwinkelen et al. (2026), con 51 estudios y 24 652 participantes, encontró un efecto pequeño a moderado de las intervenciones digitales sobre el consumo de alimentos (d = 0,33), mayor en adultos jóvenes (d = 0,46) y en las intervenciones que usaban indicaciones o recordatorios (d = 0,58 frente a 0,30). No toda aplicación produce cambios: en el ensayo de Shatwan et al. (2023), una aplicación que solo permitía fijar metas diarias por grupo de alimentos no mejoró el consumo de frutas y verduras de 104 escolares después de seis semanas. En el Perú, Atalaya Benites y Mamani-Urrutia (2026) evaluaron la calidad de 19 aplicaciones de nutrición y el efecto de una de ellas en 40 adultos de Lima que la usaron durante diez semanas: la mediana del puntaje de hábitos alimentarios subió de 3,0 a 6,0 (p < 0,01) y la proporción con consumo adecuado de frutas y verduras pasó del 20 % al 60 % en el grupo con la versión gratuita, aunque persistió una alta inadecuación en el consumo de frituras y en la adición de sal. Mar Porras y Valdivia Huarac (2024), con un diseño pre-experimental igual al de esta investigación, aplicaron una aplicación móvil a 26 adultos de un asentamiento humano de Lima y encontraron que la adherencia a la dieta pasó de 6,23 a 13,88 puntos (t = −19,525; p < 0,001). Veramendi Veramendi (2023) desarrolló con Scrum una aplicación para optimizar la dieta de adultos de Lima y halló una correlación de 0,450 entre el uso de la aplicación y los hábitos alimenticios. En el plano internacional, la revisión de Li et al. (2026) encontró que las intervenciones que envían recordatorios y retroalimentación en el momento oportuno mejoran sobre todo conductas concretas, como el consumo de frutas y verduras y el autorregistro, mientras que sus efectos sobre el peso son inconsistentes. Vasiloglou et al. (2026) mostraron que las estrategias de compromiso más usadas en aplicaciones de nutrición son las notificaciones (49 % de los estudios), la teoría conductual (41 %) y las metas (31 %), y Wang et al. (2024) estimaron un abandono medio del 38 % en los grupos de intervención de estudios con intervenciones dietarias digitales.

**Planificación de dietas con precios reales.** Masters et al. (2025) revisaron la medición del costo de las dietas saludables y mostraron que los modelos de costo mínimo con precios minoristas reales permiten saber si una dieta es asequible. Germino et al. (2023) obtuvieron por extracción web los precios de una tienda de Estados Unidos y, con programación lineal, construyeron dietas que cumplían los requerimientos con un costo de 4,05 a 5,23 dólares diarios. En Colombia, Yoshioka Vargas et al. (2026) usaron los precios de un sistema público de información de mercados, análogo al SISAP, para estimar el costo de tres niveles de calidad de la dieta. Garcia et al. (2021) evaluaron con 397 usuarios, en su mayoría de 18 a 25 años, un recomendador de planes de comidas con lista de compras; el 77 % consideró muy útil la lista y la usabilidad alcanzó 83,4 puntos en la escala SUS. Cohen et al. (2023) mostraron que entregar menús semanales de bajo costo con sus recetas mejoró en 21,1 puntos el índice de alimentación saludable.

**Brecha de investigación.** Los antecedentes muestran que las aplicaciones mejoran conductas alimentarias concretas y que los modelos de costo mínimo con precios reales permiten planificar dietas asequibles. Sin embargo, ninguno de los estudios revisados integra ambas líneas en una herramienta que genere el plan semanal con los precios de los mercados donde compra el usuario y que, además, lo acompañe para sostener el cambio; y en el Perú no se encontraron estudios de este tipo con estudiantes universitarios. Además, la evidencia sobre el efecto a largo plazo de estas intervenciones en universitarios es todavía limitada (Zhou et al., 2026). Esta investigación cubre ese vacío con una plataforma que une el plan semanal de costo mínimo con los precios del SISAP y el seguimiento de la conducta, y la evalúa con estudiantes de la FIIS-UNI.

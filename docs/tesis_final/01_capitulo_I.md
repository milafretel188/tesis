# Introducción

Al iniciar la vida universitaria, muchos estudiantes deciden por primera vez qué comen cada día. Suelen hacerlo con un presupuesto ajustado, horarios de clase que cambian según el día y poco tiempo para cocinar, por lo que resulta frecuente que se salten comidas, reemplacen el almuerzo por comida rápida o productos envasados y consuman pocas verduras, frutas y menestras. Las conductas alimentarias que se adoptan en esta etapa suelen perdurar en la adultez, cuando el exceso de peso y las enfermedades no transmisibles ya afectan a gran parte de la población peruana.

Desde la ingeniería de sistemas, este estudio propone y evalúa una plataforma web que organiza los menús de la semana con los precios reales de los mercados de Lima, publicados por el Sistema de Abastecimiento y Precios (SISAP) del Ministerio de Desarrollo Agrario y Riego (MIDAGRI). El sistema selecciona preparaciones que cubren los requerimientos de energía y nutrientes del estudiante al menor costo posible y dentro de su presupuesto. Para favorecer la repetición de la conducta hasta convertirla en hábito, incluye recordatorios, registro de comidas, metas graduales y un resumen semanal. Su efecto se evaluó mediante un diseño pre-experimental en el que un grupo de estudiantes de la Facultad de Ingeniería Industrial y de Sistemas (FIIS) de la Universidad Nacional de Ingeniería (UNI) respondió un cuestionario de hábitos alimentarios antes y después de utilizar la plataforma durante dos semanas.

El documento sigue la estructura dispuesta por la facultad. En el primer capítulo se plantean el problema, los objetivos, las hipótesis, la justificación, los limitantes y los antecedentes; en el segundo se exponen las bases teóricas y el marco conceptual. El tercer capítulo detalla el método de investigación, el cuarto describe la construcción de la plataforma bajo la metodología Scrum Solo y el quinto analiza y discute los resultados. Al cierre figuran las conclusiones, las recomendaciones, las referencias y los anexos.

# Capítulo I. Parte introductoria del trabajo

## 1.1 Generalidades

Los hábitos alimentarios son las conductas que una persona repite al seleccionar, preparar y consumir sus alimentos (Ministerio de Salud [MINSA], 2019). Las *Guías alimentarias para la población peruana* recomiendan priorizar alimentos naturales y mínimamente procesados, incluir a diario verduras, frutas y menestras, beber agua y limitar los ultraprocesados, las bebidas azucaradas, la sal y el azúcar (MINSA, 2019). En el Perú, sin embargo, solo el 9,6 % de las personas de 15 años a más consumía en 2025 al menos cinco porciones diarias de frutas y verduras (Instituto Nacional de Estadística e Informática [INEI], 2026b).

Los efectos de una alimentación deficiente se acumulan con los años. En 2025, el 63,8 % de los peruanos de 15 años a más tenía sobrepeso u obesidad, proporción que en Lima Metropolitana ascendía al 67,2 % (INEI, 2026b). Junto con el gusto y la costumbre, el factor económico pesa de manera directa. En 2024, el 33,0 % de la población del país no podía costear una dieta saludable (Food and Agriculture Organization of the United Nations [FAO] et al., 2026).

El acceso digital, en cambio, es amplio entre los jóvenes limeños. Durante el último trimestre de 2025, el 90,3 % de los habitantes de Lima Metropolitana de 6 años a más usaba internet, y el 91,0 % de ellos se conectaba desde el teléfono celular (INEI, 2026a), condición que hace viable brindar orientación alimentaria continua y a bajo costo desde un dispositivo de uso cotidiano.

La investigación se ubica en la línea de los sistemas de información aplicados a la salud y se desarrolló en la FIIS de la UNI, en Lima, durante el segundo semestre de 2026.

## 1.2 Descripción del problema de investigación

**Situación actual.** La Tabla {{ref T:cifras}} reúne los principales indicadores del problema. La mayoría de la población consume menos frutas y verduras de lo recomendado, una de cada tres personas no logra costear una dieta saludable y dos de cada tres limeños de 15 años a más presentan exceso de peso. El pre-test realizado en la FIIS arrojó resultados coherentes con esa realidad. En los 40 estudiantes evaluados, el puntaje medio sobre 100 fue de 39,2 en consumo de alimentos recomendados, 37,0 en moderación de alimentos no recomendados y 44,7 en prácticas de alimentación (Capítulo V).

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

En la FIIS, los estudiantes combinan clases, laboratorios y trabajos en horarios que cambian a lo largo de la semana. Muchos almuerzan fuera de casa con un presupuesto diario fijo y resuelven qué comer sobre la marcha. Cuando falta tiempo o dinero, suelen inclinarse por un snack, una bebida azucarada o comida rápida. Aunque en general saben que conviene comer más verduras y menos frituras, carecen de un plan concreto que indique qué preparar en la semana, cuánto costará y dónde comprar a mejor precio, así como de un seguimiento que ayude a mantener el cambio.

La Figura {{ref F:arbol}} sintetiza las causas y los efectos de esta problemática. El problema central son los hábitos alimentarios inadecuados, originados por la falta de planificación, el presupuesto ajustado y el desconocimiento tanto del costo de comer saludable como de los mercados convenientes, además de horarios irregulares y la ausencia de herramientas de seguimiento pensadas para el estudiante.

::: {custom-style="Image Caption"}
Figura {{F:arbol}}. Árbol de problemas
:::

::: {custom-style="Centrado"}
![](img/arbol_problemas.png){width=15.5cm}
:::

::: {custom-style="Nota"}
*Nota.* El problema central se ubica al medio; las causas, en la parte inferior, y los efectos, en la superior. Elaboración propia.
:::

**Secuencia actual y secuencia con la plataforma.** La Figura {{ref F:flujograma}} contrasta la manera habitual en que un estudiante organiza sus comidas con el flujo que propone la plataforma. En el esquema manual, cada comida se decide en el momento, sin menú previo, sin precios de referencia ni registro, de modo que el estudiante tampoco advierte si su alimentación mejora. Con la plataforma, el plan semanal se genera desde el inicio a partir de precios vigentes y la lista de compras señala el mercado más conveniente. Durante la semana, los recordatorios y el registro de un toque acompañan cada comida; si el estudiante no logra cumplir lo previsto, el plan se simplifica para evitar el abandono.

::: {custom-style="Image Caption"}
Figura {{F:flujograma}}. Secuencia actual (manual) y secuencia con la plataforma
:::

::: {custom-style="Centrado"}
![](img/flujograma.png){width=15.5cm}
:::

::: {custom-style="Nota"}
*Nota.* X1, X2 y X3 son los componentes de la plataforma; Y1, Y2 e Y3, las dimensiones de los hábitos alimentarios (Capítulo III). Elaboración propia.
:::

**Alternativas de solución.** Existen distintas opciones para orientar la alimentación universitaria. La Tabla {{ref T:alternativas}} las compara según criterios vinculados con las causas identificadas.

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

La consejería presencial ofrece el mayor respaldo profesional, aunque llega a pocas personas y carece de seguimiento entre una cita y la siguiente. Las charlas y los materiales educativos orientan sobre qué conviene comer, pero no traducen esa pauta en un menú semanal con su costo. Las aplicaciones comerciales sí acompañan el día a día, pero ninguna de las revisadas emplea precios locales de Lima ni ajusta los menús a un presupuesto. La plataforma diseñada reúne la planificación semanal con precios locales, la recomendación de compra y el seguimiento diario. Su función complementa la consejería sin reemplazar al nutricionista. Los contenidos se apoyan en las guías alimentarias del MINSA (2019) y en las Tablas peruanas de composición de alimentos (Instituto Nacional de Salud [INS], 2017); los planes cubren el gasto energético estimado sin aplicar déficit, y el cribado inicial deriva a atención especializada a quienes presentan riesgo de trastorno de la conducta alimentaria o enfermedades que exigen una dieta clínica. Bajo ese esquema, un nutricionista puede validar el catálogo y las reglas, mientras el sistema lleva ese criterio cada semana a un gran número de estudiantes.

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

**Justificación teórica.** Este trabajo conecta dos campos que suelen abordarse por separado: la optimización de dietas de costo mínimo a partir de precios reales de mercado (Masters et al., 2025) y las intervenciones digitales basadas en técnicas de cambio de conducta para formar hábitos (Michie et al., 2013; Lally et al., 2010). Los resultados permiten comprobar si una herramienta que resuelve la restricción de costo y acompaña la repetición diaria modifica los hábitos alimentarios de estudiantes universitarios.

**Justificación práctica.** El sistema transforma automáticamente los precios diarios publicados por el SISAP en un plan semanal concreto con su lista de compras. Así, el estudiante deja de calcular por su cuenta qué cocinar en la semana o en qué mercado conviene adquirir los ingredientes, con un modelo replicable en otras facultades y servicios de bienestar universitario.

**Justificación social y económica.** Los hábitos adquiridos en la juventud repercuten en la salud adulta, etapa en la que dos de cada tres limeños ya presentan exceso de peso (INEI, 2026b). Disponer de una herramienta gratuita y accesible desde el celular, capaz de orientar hacia una alimentación más saludable sin elevar el gasto, apoya la prevención en jóvenes con presupuesto restringido que rara vez acuden a consultas nutricionales periódicas.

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

Los antecedentes parten de una búsqueda realizada el 5 de octubre de 2026 en Scopus, Web of Science, PubMed/MEDLINE, IEEE Xplore, SciELO, LILACS y el repositorio ALICIA del CONCYTEC, acotada a trabajos publicados entre 2021 y 2026. De 5 841 registros únicos se seleccionaron 33 estudios con extracción de datos a texto completo, de los cuales se exponen aquí los más pertinentes al tema. El 25 de noviembre de 2026 se efectuó una búsqueda complementaria centrada en intervenciones digitales con estudiantes universitarios y adultos jóvenes que sumó tres estudios adicionales. La literatura revisada se organiza en dos líneas, intervenciones digitales sobre alimentación y planificación de dietas con precios reales, resumidas en la Tabla {{ref T:antecedentes}}.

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

**Intervenciones digitales sobre la alimentación.** En población universitaria, la revisión sistemática de Zhou et al. (2026) analizó 46 estudios de intervenciones digitales sobre estilo de vida, 26 de ellos enfocados en la alimentación. El 67 % reportó resultados favorables, con mayor efecto en alimentación y actividad física que en sedentarismo o sueño; los programas de 8 a 16 semanas obtuvieron mejores desempeños, aunque la evidencia a largo plazo sigue siendo escasa. El metaanálisis de Vanwinkelen et al. (2026), con 51 estudios y 24 652 participantes, halló un efecto pequeño a moderado sobre el consumo de alimentos (d = 0,33), más pronunciado en adultos jóvenes (d = 0,46) y cuando las herramientas incluían recordatorios o indicaciones (d = 0,58 frente a 0,30). Sin embargo, el uso de una aplicación no asegura cambios por sí solo. En el ensayo de Shatwan et al. (2023) con 104 escolares durante seis semanas, una aplicación limitada a fijar metas diarias por grupo de alimentos no mejoró el consumo de frutas y verduras. Otras revisiones ayudan a explicar esta diferencia: Li et al. (2026) observaron que enviar recordatorios y retroalimentación oportuna favorece conductas concretas como comer frutas y verduras o mantener el autorregistro, mientras el efecto sobre el peso resulta irregular. Vasiloglou et al. (2026) registraron que las aplicaciones de nutrición recurren con mayor frecuencia a notificaciones (49 % de los estudios), teoría conductual (41 %) y metas (31 %), en un ámbito donde Wang et al. (2024) estimaron un abandono promedio del 38 % en los grupos de intervención.

En el Perú, Atalaya Benites y Mamani-Urrutia (2026) evaluaron 19 aplicaciones de nutrición y probaron una de ellas durante diez semanas en 40 adultos de Lima. La mediana del puntaje de hábitos subió de 3,0 a 6,0 (p < 0,01) y el consumo adecuado de frutas y verduras en el grupo de versión gratuita pasó del 20 % al 60 %, aunque persistieron altos niveles inadecuados en frituras y adición de sal. Con un diseño pre-experimental igual al empleado aquí, Mar Porras y Valdivia Huarac (2024) aplicaron una aplicación móvil a 26 adultos de un asentamiento humano de Lima y registraron un aumento en la adherencia dietaria de 6,23 a 13,88 puntos (t = −19,525; p < 0,001). También en Lima, Veramendi Veramendi (2023) construyó con Scrum una aplicación para optimizar la dieta de adultos y reportó una correlación de 0,450 entre su uso y los hábitos alimenticios.

**Planificación de dietas con precios reales.** La revisión de Masters et al. (2025) sobre la medición del costo de dietas saludables mostró que los modelos de costo mínimo con precios minoristas reales permiten determinar cuándo una dieta resulta asequible. Esa aproximación se aplicó en distintos contextos: en Estados Unidos, Germino et al. (2023) extrajeron precios web de una tienda y generaron con programación lineal dietas nutricionalmente válidas de entre 4,05 y 5,23 dólares diarios; en Colombia, Yoshioka Vargas et al. (2026) recurrieron a un sistema público de información de mercados, comparable al SISAP, para calcular el costo de tres niveles de calidad dietaria. Desde el lado del usuario, Garcia et al. (2021) evaluaron un recomendador de planes de comidas con lista de compras en 397 personas, en su mayoría de 18 a 25 años; el 77 % consideró muy útil la lista y la usabilidad llegó a 83,4 puntos en la escala SUS. Cohen et al. (2023) comprobaron también que entregar menús semanales de bajo costo acompañados de recetas aumentó en 21,1 puntos el índice de alimentación saludable.

**Brecha de investigación.** Los estudios previos confirman que las aplicaciones modifican conductas alimentarias puntuales y que los modelos de costo mínimo con precios reales generan dietas asequibles. Aun así, ninguno de los trabajos revisados integra ambas propuestas en una plataforma que arme menús semanales con los precios locales donde compra el usuario y brinde seguimiento conductual. En el Perú tampoco se hallaron estudios de este tipo con estudiantes universitarios, población en la que la evidencia a largo plazo continúa siendo limitada (Zhou et al., 2026). Esta investigación atiende ese vacío al unir la planificación de costo mínimo con precios del SISAP y el acompañamiento conductual, y evalúa sus resultados en estudiantes de la FIIS-UNI.

# Capítulo IV. Desarrollo del trabajo de investigación

En este capítulo se expone cómo se construyó y verificó la plataforma evaluada, desde la organización del desarrollo en sprints hasta la implementación de sus tres componentes y las pruebas con precios reales. Las especificaciones técnicas completas se encuentran en el Anexo 3 y las pantallas del sistema, en el Anexo 5.

## 4.1 Metodología de desarrollo: Scrum Solo

Se empleó Scrum Solo (Pagotto et al., 2016) porque el software estuvo a cargo de una sola persona y los requisitos se fueron precisando conforme avanzaba el desarrollo. El flujo de trabajo se muestra en la Figura {{ref F:scrum}}, con los roles distribuidos de la siguiente manera:

- ***Product Owner*:** los estudiantes destinatarios de la plataforma. Al no participar directamente en el desarrollo, sus necesidades fueron representadas por la investigadora, encargada de definir y priorizar las historias de usuario a partir de los antecedentes.
- **Desarrolladora:** la investigadora, responsable del diseño, la programación, las pruebas y el despliegue.
- **Orientador:** el asesor de tesis, encargado de validar los incrementos.

::: {custom-style="Image Caption"}
Figura {{F:scrum}}. Proceso de Scrum Solo
:::

::: {custom-style="Centrado"}
![](img/scrum_solo.png){width=15cm}
:::

::: {custom-style="Nota"}
*Nota.* Adaptado de Pagotto et al. (2016).
:::

Cada sprint duró una semana. Al arrancar se escogían las historias del *Product Backlog* y se desglosaban en tareas; durante los días siguientes se programaban junto con sus pruebas automatizadas, y al cerrar se revisaba el incremento y se ajustaba el backlog. Una historia se daba por terminada cuando su código ingresaba a la rama principal del repositorio, sus pruebas pasaban sin fallos y cumplía todos los criterios de aceptación.

## 4.2 Requisitos y Product Backlog

El alcance se estructuró en 18 requisitos funcionales, siete no funcionales y 20 historias de usuario estimadas con la serie de Fibonacci (Anexo 3). La Tabla {{ref T:sprints}} resume la planificación y el cierre de cada sprint.

: Tabla {{T:sprints}}. Plan y resultado de los sprints

| Sprint | Fechas (2026) | Objetivo del sprint | Historias | Puntos | Componente | Resultado |
|:-----:|:-----------:|:------------------------------|:-------------|:-----:|:-----:|:-------------|
| 0 | 1 al 7 oct. | Definir el alcance, el backlog, la arquitectura y el entorno; exponer el extractor de precios como módulo | — | — | — | Terminado |
| 1 | 8 al 14 oct. | El usuario se registra, pasa el cribado y conoce su meta energética; la plataforma obtiene cada día los precios del SISAP | HU01 a HU05 | 22 | X1, X2 | Terminado |
| 2 | 15 al 21 oct. | Cada preparación tiene receta, nutrientes y costo; la plataforma se instala en el teléfono | HU06, HU07, HU08 y HU20 | 14 | X2 | Terminado |
| 3 | 22 al 28 oct. | El usuario recibe un plan semanal dentro de su presupuesto y sabe dónde comprar | HU09 y HU10 | 21 | X1, X2 | Terminado |
| 4 | 29 oct. al 4 nov. | El usuario cambia platos, planifica y registra sus comidas, y recibe recordatorios, rachas y logros | HU11 a HU15 | 23 | X3 | Terminado |
| 5 | 5 al 11 nov. | El plan se adapta a lo que el usuario cumple y a los precios; alertas y exportación de datos | HU16 a HU19 | 19 | X1, X2, X3 | Terminado |
| **Total** | | | **20 historias** | **99** | | |

::: {custom-style="Nota"}
*Nota.* El detalle de cada historia y sus criterios de aceptación está en el Anexo 3. Elaboración propia.
:::

Los sprints abarcaron del 1 de octubre al 11 de noviembre de 2026, a razón de una semana por iteración. Durante el sprint 5 la aplicación se desplegó en un servidor propio el 5 de noviembre de 2026, y el 6 de noviembre se cargó el catálogo con los datos de las Tablas peruanas de composición de alimentos. El 10 de noviembre se completó la adaptación al estudio de hábitos, de modo que la meta energética cubriera el gasto estimado sin déficit y el consentimiento informado pasara a su versión 2.0.

## 4.3 Arquitectura de la plataforma

El sistema utiliza una arquitectura cliente-servidor (Figura {{ref F:arquitectura}}). En el lado del cliente funciona una aplicación web progresiva escrita en React y TypeScript, accesible desde el navegador móvil e instalable en la pantalla de inicio. El servidor corre una API en Python con FastAPI que separa la lógica en módulos de perfil y requerimientos, precios, planes y hábitos. Los datos se almacenan en PostgreSQL y la optimización se resuelve con la librería PuLP y el solver CBC.

::: {custom-style="Image Caption"}
Figura {{F:arquitectura}}. Arquitectura general de la plataforma
:::

::: {custom-style="Centrado"}
![](img/arquitectura.png){width=15.5cm}
:::

::: {custom-style="Nota"}
*Nota.* Elaboración propia.
:::

El servidor está dividido en cuatro capas (Figura {{ref F:componentes}}). La API gestiona las solicitudes y valida la sesión, mientras que los servicios concentran las reglas de cada historia de usuario. Los módulos de cálculo (requerimientos y optimizador) operan desacoplados de la base de datos para facilitar sus pruebas unitarias, y la capa de persistencia cifra los datos sensibles de salud.

::: {custom-style="Image Caption"}
Figura {{F:componentes}}. Diagrama de componentes de la plataforma
:::

::: {custom-style="Centrado"}
![](img/componentes.png){width=15.5cm}
:::

::: {custom-style="Nota"}
*Nota.* Las flechas indican dependencia. Elaboración propia.
:::

La aplicación opera en un servidor virtual privado con Ubuntu ubicado en Alemania, bajo el dominio https://planalimentario.duckdns.org (Figura {{ref F:despliegue}}). Debido a que el portal del SISAP rechaza conexiones originadas fuera del Perú, la extracción diaria de precios corre a las 7:00 en un equipo localizado en Lima que transfiere los archivos al servidor mediante SSH.

::: {custom-style="Image Caption"}
Figura {{F:despliegue}}. Diagrama de despliegue de la plataforma
:::

::: {custom-style="Centrado"}
![](img/despliegue.png){width=15.5cm}
:::

::: {custom-style="Nota"}
*Nota.* Elaboración propia.
:::

## 4.4 Implementación de los componentes

### X1. Planificación de menús

Luego del registro y el cribado, el usuario ingresa edad, sexo, peso, talla, nivel de actividad, distrito y presupuesto diario. El sistema calcula la TMR mediante la ecuación de Mifflin et al. (1990) y obtiene el GET multiplicándola por 1,40 para un estilo de vida sedentario o ligero, 1,70 para uno activo y 2,00 para uno vigoroso (FAO et al., 2004). La meta diaria coincide con el GET, respetando un piso de 1 500 kcal en hombres y 1 200 kcal en mujeres. A modo de ejemplo, una mujer de 35 años, 80 kg, 160 cm y actividad sedentaria tiene una TMR de 1 464 kcal y una meta aproximada de 2 050 kcal diarias.

El catálogo reúne 58 preparaciones peruanas de desayuno, almuerzo, cena y refrigerio, elaboradas con 49 alimentos cuyos nutrientes proceden de las Tablas peruanas de composición de alimentos (INS, 2017). Para cada comida de la semana, el plan asigna una preparación en uno de cuatro tamaños de porción (0,75; 1; 1,25 o 1,5 veces la receta base). Esta asignación garantiza que la energía diaria permanezca entre el 90 % y el 110 % de la meta, que los macronutrientes respeten sus rangos, que se incluyan al menos cinco porciones diarias de frutas y verduras (de 80 g cada una) y que ningún plato se repita más de dos veces por semana. Si una preparación no es del agrado del usuario, puede sustituirla por otra equivalente en energía y costo.

### X2. Optimización de costos

El costo de cada preparación *r* se calcula a partir de los precios vigentes:

$$c_r = \sum_{i \in I_r} q_{ri}\,\frac{p_i}{f_i}$$

donde *q*~ri~ representa la cantidad del ingrediente *i*, *p*~i~ su precio por kilogramo y *f*~i~ su fracción comestible. Como precio de cada alimento se toma la mediana del último precio minorista publicado por el SISAP para los productos asociados, con hasta 14 días de antigüedad; si falta el dato minorista, se estima desde el precio mayorista.

El menú semanal se genera resolviendo un modelo de programación lineal entera en el que la variable *y*~dmrs~ vale 1 cuando la preparación *r*, en tamaño *s*, se asigna a la comida *m* del día *d*. La función objetivo minimiza el gasto semanal aplicando un ajuste a favor de las preparaciones mejor valoradas por el usuario:

$$\min \sum_{d,m,r,s} \left(s\,c_r - \lambda\,g_r\right) y_{dmrs}$$

El modelo queda sujeto a las restricciones de energía, macronutrientes, frutas y verduras y variedad definidas en X1, además de exigir que ningún día exceda el presupuesto diario del usuario. En la expresión, *g*~r~ corresponde a la valoración asignada a la preparación y λ = S/ 0,50 por punto. Cada resolución tiene un tope de 2,5 segundos y concluye antes si encuentra una solución a menos del 1 % del valor óptimo. En las pruebas con precios reales el solver alcanzó primero el límite de tiempo, con planes entre 4 % y 7 % por encima de la cota inferior; por tanto, obtiene menús de bajo costo aunque no siempre el mínimo exacto. Cuando el presupuesto declarado no basta para cubrir los requerimientos, el sistema indica el monto mínimo necesario sin generar un plan deficiente.

La lista de compras agrupa los ingredientes de toda la semana y compara el costo de adquirirlos en el mercado minorista de la zona frente a uno de los tres mercados mayoristas de Lima, sumando el traslado a razón de S/ 0,30 por kilómetro desde el distrito del usuario. Solo recomienda acudir al mercado mayorista si el ahorro semanal supera los S/ 10.

### X3. Seguimiento

La Tabla {{ref T:seguimiento}} vincula las funciones implementadas en este componente con las técnicas de cambio de conducta correspondientes.

: Tabla {{T:seguimiento}}. Funciones de seguimiento y técnicas de cambio de conducta

| Función | Descripción | Técnica de cambio de conducta (Michie et al., 2013) |
|:------------------|:------------------------------------|:-------------------------|
| Planificación «si-entonces» | El usuario vincula cada comida con un momento de su rutina | Planificación de la acción |
| Recordatorios | Notificaciones en los momentos que eligió el usuario | Indicaciones o señales |
| Registro de un toque | El usuario marca cada comida como cumplida | Automonitoreo de la conducta |
| Resumen semanal | Comparación entre lo planificado y lo cumplido | Retroalimentación sobre la conducta |
| Metas graduales | Metas semanales que avanzan según lo logrado | Establecimiento y revisión de metas |
| Rachas, niveles y logros | Días seguidos con registro y niveles de 7, 21, 42 y 66 días | Recompensa |
| Recalibración | Si la adherencia de la semana es menor de 50 % dos semanas seguidas, el plan se simplifica; vuelve a la normalidad cuando llega a 80 % | Revisión de metas |

::: {custom-style="Nota"}
*Nota.* Elaboración propia.
:::

La adherencia semanal equivale al porcentaje de comidas planificadas que el usuario marca como cumplidas. Ese dato alimenta tanto el resumen semanal de la pantalla del usuario como el indicador X3.1 del estudio.

## 4.5 Verificación de la plataforma

**Pruebas automatizadas.** El servidor dispone de 113 pruebas automatizadas que validan el cálculo de requerimientos con el caso de control, el costo de las preparaciones, el cumplimiento de restricciones, la lista de compras, la adherencia, la recalibración y la exportación de datos del estudio. Todas las pruebas pasan en la versión desplegada.

**Experimento con precios reales.** Para evaluar el optimizador sobre datos reales del mercado peruano, se ejecutó el motor con los precios minoristas de Lima publicados por el SISAP durante las 52 semanas de 2023, usando una referencia de 2 000 kcal diarias y sin intervención de usuarios. En cada semana se compararon cuatro opciones: (a) el plan optimizado con los precios vigentes de esa semana, como opera la plataforma; (b) el plan optimizado en la primera semana y repetido todo el año; (c) un plan nutricionalmente válido armado sin considerar precios; y (d) una regla simple que selecciona los platos más económicos en cada comida. Treinta y nueve de los 49 alimentos del catálogo contaban con registro en el histórico de 2023; para los restantes se empleó un alimento equivalente y se excluyó el culantro por usarse solo como condimento. Los resultados aparecen en la Tabla {{ref T:experimento}} y en la Figura {{ref F:costos}}.

: Tabla {{T:experimento}}. Costo y cumplimiento de las alternativas de planificación con precios reales de 2023

| Alternativa | Costo diario promedio (S/) | Mínimo (S/) | Máximo (S/) | Semanas que cumplen los requerimientos |
|:------------------------------------|:-----:|:-----:|:-----:|:-----:|
| (a) Plan optimizado cada semana (plataforma) | 10,05 | 8,69 | 11,52 | 52 de 52 |
| (b) Plan optimizado en la semana 1 y repetido | 9,99 | 8,69 | 10,77 | 52 de 52 |
| (c) Plan válido sin considerar los precios | 14,45 | 12,27 | 16,66 | 52 de 52 |
| (d) Platos más baratos de cada comida | 6,89 | 6,10 | 7,53 | 0 de 52 |

::: {custom-style="Nota"}
*Nota.* Precios minoristas de Lima del SISAP, semanas del 2 de enero al 25 de diciembre de 2023; requerimiento de referencia de 2 000 kcal diarias. El programa y los resultados están en la carpeta `datos/analisis/experimento_precios` del repositorio. Elaboración propia.
:::

::: {custom-style="Image Caption"}
Figura {{F:costos}}. Costo diario del plan en cada semana de 2023 según la alternativa de planificación
:::

::: {custom-style="Centrado"}
![](img/costo_alternativas.png){width=15.5cm}
:::

::: {custom-style="Nota"}
*Nota.* Elaboración propia con los precios minoristas de Lima del SISAP.
:::

El plan optimizado costó en promedio S/ 10,05 diarios, 30,5 % menos que el plan válido elaborado sin considerar precios (S/ 14,45), y cumplió los requerimientos durante las 52 semanas. La regla basada únicamente en los platos más baratos redujo el gasto diario, pero no cubrió los requerimientos nutricionales en ninguna semana. Repetir el plan de la primera semana resultó en un gasto casi igual al de reoptimizar semanalmente (S/ 9,99 frente a S/ 10,05), dado que los precios minoristas variaron poco y el solver se detiene por límite de tiempo antes de llegar al óptimo exacto. Reoptimizar cada semana sigue siendo útil para responder cuando un alimento sube de precio o deja de cotizarse, además de rotar las preparaciones.

## 4.6 Implantación para el estudio

Para el estudio se habilitaron un consentimiento informado específico (versión 2.0), un código anónimo por participante y un panel desde el cual la investigadora exporta el registro semanal de planes y comidas sin nombres ni datos de contacto. Como la plataforma se accede desde el navegador del celular y algunas redes institucionales bloquean los dominios «duckdns», durante el pre-test se indicó a los participantes registrarse usando datos móviles. La jornada del 12 de noviembre de 2026 transcurrió sin contratiempos y los 40 estudiantes crearon su cuenta y completaron el cuestionario inicial.

# Capítulo IV. Desarrollo del trabajo de investigación

Este capítulo describe cómo se construyó la plataforma que se evalúa: la metodología de desarrollo, los requisitos, los sprints, la arquitectura, el funcionamiento de cada componente y su verificación. El detalle técnico está en el Anexo 3 y las pantallas, en el Anexo 5.

## 4.1 Metodología de desarrollo: Scrum Solo

La plataforma se desarrolló con Scrum Solo (Pagotto et al., 2016), porque la construyó una sola persona y sus requisitos se precisaron a medida que avanzaba el trabajo. La Figura {{ref F:scrum}} muestra el proceso. Los roles se asignaron así:

- ***Product Owner*:** los estudiantes que usarán la plataforma, como grupo de usuarios. Como no participan en el desarrollo, sus necesidades las representa la investigadora, que define y prioriza las historias de usuario a partir de los antecedentes.
- **Desarrolladora:** la investigadora, que realiza el diseño, la programación, las pruebas y el despliegue.
- **Orientador:** el asesor de la tesis, a quien corresponde validar los incrementos.

::: {custom-style="Image Caption"}
Figura {{F:scrum}}. Proceso de Scrum Solo
:::

::: {custom-style="Centrado"}
![](img/scrum_solo.png){width=15cm}
:::

::: {custom-style="Nota"}
*Nota.* Adaptado de Pagotto et al. (2016).
:::

Cada sprint duró una semana y siguió el mismo ciclo: al inicio se eligieron las historias del *Product Backlog* y se dividieron en tareas; durante la semana se programaron con sus pruebas automatizadas; y al cierre se revisó el incremento y se actualizó el backlog. Una historia se consideró terminada cuando su código estaba en la rama principal del repositorio, sus pruebas automatizadas pasaban y cumplía sus criterios de aceptación.

## 4.2 Requisitos y Product Backlog

Los requisitos se organizaron en 18 requisitos funcionales, siete no funcionales y 20 historias de usuario, estimadas con puntos de historia en la serie de Fibonacci (Anexo 3). La Tabla {{ref T:sprints}} agrupa las historias por sprint.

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

Los sprints se ejecutaron del 1 de octubre al 11 de noviembre de 2026, una semana cada uno. En el sprint 5, la plataforma se desplegó en un servidor propio (5 de noviembre de 2026); luego se cargó el catálogo con los valores de las Tablas peruanas de composición de alimentos (6 de noviembre) y se adaptó al estudio de hábitos (10 de noviembre): la meta energética pasó a cubrir el gasto estimado, sin déficit, y se actualizó el consentimiento a su versión 2.0.

## 4.3 Arquitectura de la plataforma

La plataforma sigue una arquitectura cliente-servidor (Figura {{ref F:arquitectura}}). El cliente es una aplicación web progresiva, hecha en React y TypeScript, que se usa desde el navegador del teléfono y puede instalarse en la pantalla de inicio. El servidor es una API en Python con FastAPI, que organiza la lógica en módulos: perfil y requerimientos, precios, planes y hábitos. Los datos se guardan en PostgreSQL. El modelo de optimización se resuelve con la librería PuLP y el solver CBC.

::: {custom-style="Image Caption"}
Figura {{F:arquitectura}}. Arquitectura general de la plataforma
:::

::: {custom-style="Centrado"}
![](img/arquitectura.png){width=15.5cm}
:::

::: {custom-style="Nota"}
*Nota.* Elaboración propia.
:::

El servidor se organiza en capas (Figura {{ref F:componentes}}): la API recibe las solicitudes y comprueba la sesión; los servicios implementan las reglas de cada historia de usuario; los cálculos (requerimientos y optimizador) no dependen de la base de datos y se prueban por separado; y la capa de datos cifra los datos de salud.

::: {custom-style="Image Caption"}
Figura {{F:componentes}}. Diagrama de componentes de la plataforma
:::

::: {custom-style="Centrado"}
![](img/componentes.png){width=15.5cm}
:::

::: {custom-style="Nota"}
*Nota.* Las flechas indican dependencia. Elaboración propia.
:::

La plataforma funciona en un servidor virtual privado con Ubuntu, ubicado en Alemania, con el dominio https://planalimentario.duckdns.org (Figura {{ref F:despliegue}}). El portal del SISAP no acepta conexiones desde servidores ubicados fuera del Perú; por eso, la extracción diaria de precios se ejecuta a las 7:00 en una computadora en Lima, que envía los precios al servidor por una conexión segura (SSH).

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

Tras el registro y el cribado, el usuario ingresa su edad, sexo, peso, talla, nivel de actividad, distrito y presupuesto diario. La plataforma calcula su TMR con la ecuación de Mifflin et al. (1990) y su GET con un nivel de actividad de 1,40 para un estilo de vida sedentario o ligero, 1,70 para uno activo y 2,00 para uno vigoroso (FAO et al., 2004). La meta energética diaria es el GET, con un mínimo de 1 500 kcal en hombres y 1 200 kcal en mujeres. Por ejemplo, para una mujer de 35 años, 80 kg, 160 cm y vida sedentaria, la TMR es de 1 464 kcal y la meta de unos 2 050 kcal diarios.

El catálogo tiene 58 preparaciones peruanas de desayuno, almuerzo, cena y refrigerio, elaboradas con 49 alimentos cuyos nutrientes provienen de las Tablas peruanas de composición de alimentos (INS, 2017). El plan asigna una preparación a cada comida de la semana, en uno de cuatro tamaños de porción (0,75; 1; 1,25 o 1,5 veces la receta), de modo que la energía de cada día esté entre el 90 % y el 110 % de la meta, las proteínas, grasas y carbohidratos estén dentro de sus rangos, haya al menos cinco porciones diarias de frutas y verduras (de 80 g cada una) y ninguna preparación se repita más de dos veces en la semana. El usuario puede cambiar un plato que no le gusta por otro equivalente en energía y costo.

### X2. Optimización de costos

El costo de cada preparación *r* se calcula con los precios vigentes:

$$c_r = \sum_{i \in I_r} q_{ri}\,\frac{p_i}{f_i}$$

donde *q*~ri~ es la cantidad del ingrediente *i*, *p*~i~ su precio por kilogramo y *f*~i~ su fracción comestible. El precio de cada alimento es la mediana del último precio minorista publicado por el SISAP para sus productos, con una antigüedad máxima de 14 días; si no lo hay, se estima a partir del precio mayorista.

El plan semanal se obtiene resolviendo un modelo de programación lineal entera. La variable *y*~dmrs~ vale 1 si la preparación *r* se asigna, en el tamaño *s*, a la comida *m* del día *d*. La función objetivo minimiza el costo de la semana, con un descuento por las preparaciones que el usuario valoró mejor:

$$\min \sum_{d,m,r,s} \left(s\,c_r - \lambda\,g_r\right) y_{dmrs}$$

sujeto a las restricciones de energía, macronutrientes, frutas y verduras y variedad descritas en X1, y a que el costo de cada día no supere el presupuesto del usuario. En la función objetivo, *g*~r~ es la valoración que el usuario da a la preparación y λ = S/ 0,50 por punto. El modelo se resuelve con un límite de 2,5 segundos por resolución, y el solver se detiene antes si encuentra un plan a menos del 1 % del costo óptimo. En las pruebas con precios reales, el solver alcanzó primero el límite de tiempo, con planes entre un 4 % y un 7 % más caros que la cota inferior del costo; es decir, el plan es de bajo costo, pero no necesariamente el de costo mínimo. Si el presupuesto no alcanza para cumplir los requerimientos, la plataforma informa el presupuesto mínimo necesario en lugar de ofrecer un plan inadecuado.

La lista de compras suma los ingredientes de la semana y compara el costo de comprarlos en el mercado de la zona, con precios minoristas, con el de comprarlos en uno de los tres mercados mayoristas de Lima, más el costo del traslado (S/ 0,30 por kilómetro desde el distrito del usuario). Se sugiere el mercado mayorista solo si el ahorro semanal supera los S/ 10.

### X3. Seguimiento

La Tabla {{ref T:seguimiento}} relaciona las funciones de seguimiento con las técnicas de cambio de conducta que aplican.

: Tabla {{T:seguimiento}}. Funciones de seguimiento y técnicas de cambio de conducta

| Función | Descripción | Técnica de cambio de conducta (Michie et al., 2013) |
|:------------------|:------------------------------------|:-------------------------|
| Planificación «si–entonces» | El usuario vincula cada comida con un momento de su rutina | Planificación de la acción |
| Recordatorios | Notificaciones en los momentos que eligió el usuario | Indicaciones o señales |
| Registro de un toque | El usuario marca cada comida como cumplida | Automonitoreo de la conducta |
| Resumen semanal | Comparación entre lo planificado y lo cumplido | Retroalimentación sobre la conducta |
| Metas graduales | Metas semanales que avanzan según lo logrado | Establecimiento y revisión de metas |
| Rachas, niveles y logros | Días seguidos con registro y niveles de 7, 21, 42 y 66 días | Recompensa |
| Recalibración | Si la adherencia de la semana es menor de 50 % dos semanas seguidas, el plan se simplifica; vuelve a la normalidad cuando llega a 80 % | Revisión de metas |

::: {custom-style="Nota"}
*Nota.* Elaboración propia.
:::

La adherencia de cada semana es el porcentaje de comidas planificadas que el usuario registró como cumplidas. Ese mismo dato alimenta el resumen semanal del usuario y el indicador X3.1 del estudio.

## 4.5 Verificación de la plataforma

**Pruebas automatizadas.** El servidor tiene 113 pruebas automatizadas que verifican, entre otros, el cálculo de los requerimientos con el caso de control, el costo de las preparaciones, el cumplimiento de las restricciones del plan, la lista de compras, la adherencia, la recalibración y la exportación de los datos del estudio. Todas pasan en la versión desplegada.

**Experimento con precios reales.** Para comprobar que la optimización de costos funciona con precios del mercado peruano, se aplicó el optimizador de la plataforma a los precios minoristas de Lima publicados por el SISAP en las 52 semanas de 2023, con un requerimiento de referencia de 2 000 kcal diarias, sin participantes. Cada semana se generaron cuatro alternativas: (a) el plan optimizado con los precios de esa semana, como lo hace la plataforma; (b) el plan optimizado en la primera semana y repetido todo el año; (c) un plan que cumple los mismos requerimientos, pero se arma sin considerar los precios; y (d) una regla simple que elige los platos más baratos de cada comida. Treinta y nueve de los 49 alimentos del catálogo tenían precio en el histórico de 2023; para los demás se usó un alimento equivalente y se excluyó el culantro, que solo se usa como condimento. La Tabla {{ref T:experimento}} y la Figura {{ref F:costos}} muestran los resultados.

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

El plan optimizado costó en promedio S/ 10,05 diarios, un 30,5 % menos que el plan válido elaborado sin considerar los precios (S/ 14,45), y cumplió los requerimientos en las 52 semanas. La regla de los platos más baratos costó menos, pero no cumplió los requerimientos en ninguna semana: ahorrar sin un modelo lleva a una alimentación insuficiente. Repetir el plan de la primera semana costó prácticamente lo mismo que reoptimizarlo cada semana (S/ 9,99 frente a S/ 10,05), porque los precios minoristas variaron poco y el solver se detiene por tiempo antes de alcanzar el óptimo. La ventaja de generar el plan cada semana está en usar los precios vigentes cuando un alimento sube o deja de publicarse, y en variar las preparaciones.

## 4.6 Implantación para el estudio

Para el estudio, la plataforma se preparó con un consentimiento específico (versión 2.0), un código anónimo para cada participante y un panel desde el que la investigadora exporta, al final de la intervención, el registro de planes y comidas de cada participante por semana, sin nombres ni datos de contacto. La plataforma se usa desde el navegador del teléfono; como algunas redes institucionales bloquean los dominios «duckdns», en el pre-test se indica a los participantes que se registren con datos móviles. El pre-test se aplicó el 12 de noviembre de 2026 sin incidencias: los 40 participantes crearon su cuenta en la plataforma y respondieron el cuestionario.

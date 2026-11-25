# Capítulo II. Marcos teórico y conceptual

## 2.1 Marco teórico

### 2.1.1 Bases teóricas

#### Hábitos alimentarios (variable Y)

Los hábitos alimentarios son conductas recurrentes de selección, preparación y consumo de alimentos (MINSA, 2019). Desde la psicología, un hábito es una conducta que se activa de forma automática ante una señal del contexto porque se repitió muchas veces en esa misma situación. Lally et al. (2010) siguieron a 96 personas que repetían a diario una conducta de alimentación, bebida o actividad en un mismo momento del día, y encontraron que la automaticidad crece rápido al inicio y se estabiliza después, con una mediana de 66 días para alcanzar su meseta. De ahí se desprenden dos ideas que guían la plataforma: la conducta debe repetirse en un contexto estable, como un momento fijo de la rutina, y los primeros días de repetición son los que más cambian la conducta.

Las *Guías alimentarias para la población peruana* (MINSA, 2019) traducen las recomendaciones nutricionales en conductas concretas. Esta investigación agrupa esas conductas en tres dimensiones, que se miden con el cuestionario del Anexo 4:

- **Y1. Consumo de alimentos recomendados.** Comprende el consumo de verduras en el almuerzo y la cena, de fruta entera, de menestras y de pescado, la preferencia por cereales integrales y tubérculos frente a las harinas refinadas, y el consumo de agua. Son los grupos de alimentos que las guías recomiendan consumir a diario o varias veces por semana (MINSA, 2019).
- **Y2. Moderación de alimentos no recomendados.** Comprende la frecuencia con que se consumen bebidas azucaradas, productos envasados con advertencias publicitarias (octógonos), golosinas y snacks, frituras y comida rápida, y la adición de azúcar y sal. En el Perú, los productos procesados que superan los límites de azúcar, sodio o grasas deben advertirlo en su envase (Congreso de la República del Perú, 2013). Un puntaje alto en esta dimensión indica un consumo poco frecuente de estos productos.
- **Y3. Prácticas de alimentación.** Comprende tomar desayuno, comer en horarios regulares, servir el plato con la proporción recomendada de verduras, cereales o tubérculos y alimentos proteicos, y preparar las comidas con ingredientes frescos. Son las prácticas que ordenan la alimentación a lo largo del día (MINSA, 2019).

Para explicar por qué un estudiante no sigue estas recomendaciones aunque las conozca, se emplea el modelo COM-B (Michie et al., 2011), según el cual una conducta ocurre cuando la persona tiene la capacidad, la oportunidad y la motivación para realizarla. En el estudiante universitario, la limitación principal no suele ser el conocimiento, sino la oportunidad (tiempo, dinero, acceso a alimentos frescos) y la motivación automática, es decir, los hábitos ya formados. La plataforma actúa sobre ambas: reduce el costo y el esfuerzo de decidir qué comer y ayuda a repetir la conducta nueva hasta que se vuelva automática.

#### Componentes de la plataforma (variable X)

**X1. Planificación de menús.** El plan parte de los requerimientos de energía y nutrientes de cada usuario. La tasa metabólica en reposo (TMR) se estima con la ecuación de Mifflin et al. (1990):

$$\text{TMR} = 10\,P + 6{,}25\,T - 5\,E + s$$

donde *P* es el peso en kilogramos, *T* la talla en centímetros, *E* la edad en años y *s* vale +5 en hombres y −161 en mujeres. El gasto energético total (GET) es la TMR multiplicada por el nivel de actividad física (FAO et al., 2004), y la meta energética diaria cubre ese gasto, sin bajar de un mínimo de ingesta. Las proteínas, las grasas y los carbohidratos se fijan dentro de los intervalos aceptables de distribución del Institute of Medicine (2005). A partir de estos requerimientos, un sistema de planificación selecciona preparaciones de un catálogo para cada comida de la semana. Este tipo de sistema pertenece a los sistemas de recomendación de alimentos, que buscan equilibrar lo que el usuario prefiere con lo que le conviene (Trattner y Elsweiler, 2017).

**X2. Optimización de costos.** Elegir los alimentos que cumplen los requerimientos nutricionales al menor costo es un problema clásico de la investigación de operaciones. Stigler (1945) lo planteó como el «costo de la subsistencia», y desde entonces se resuelve con programación lineal: las variables de decisión indican qué alimentos o preparaciones se eligen, la función objetivo minimiza el costo y las restricciones aseguran la energía, los nutrientes y la variedad (Donkor et al., 2023). Cuando las decisiones son discretas, como asignar o no una preparación a una comida, el problema se resuelve con programación lineal entera. La calidad de la solución depende de los precios: los modelos de costo mínimo con precios minoristas reales permiten saber qué dieta es asequible en un lugar y momento dados (Masters et al., 2025). En el Perú, el SISAP del MIDAGRI publica a diario los precios de los mercados mayoristas de Lima y los precios minoristas por ciudad (Ministerio de Desarrollo Agrario y Riego [MIDAGRI], s. f.).

**X3. Seguimiento.** El seguimiento reúne las técnicas de cambio de conducta que ayudan a repetir la conducta. Según la taxonomía de Michie et al. (2013), la plataforma aplica el establecimiento y la revisión de metas, la planificación de la acción, el automonitoreo de la conducta, la retroalimentación y las señales o recordatorios. En los programas de alimentación para el control del peso, el autorregistro de lo que se come se asocia de forma consistente con mejores resultados (Burke et al., 2011). La planificación «si–entonces» vincula cada conducta con una situación concreta («si es la una de la tarde, entonces almuerzo lo planificado») y facilita que la conducta ocurra sin depender de la voluntad del momento (Gollwitzer, 1999). Los recordatorios en el momento elegido por el usuario aplican la lógica de las intervenciones justo a tiempo, que entregan el apoyo cuando la persona lo necesita (Nahum-Shani et al., 2018).

#### Relación entre la plataforma y los hábitos: F(x)

La plataforma solo puede cambiar los hábitos si el estudiante la usa. El compromiso con una intervención digital tiene una dimensión de conducta, la frecuencia y la cantidad de uso, y una dimensión de experiencia, el interés y la atención que despierta (Perski et al., 2017). Por eso, en esta investigación la relación entre la plataforma y los hábitos, F(x), se expresa en dos niveles: el cambio de cada dimensión de los hábitos entre el pre-test y el post-test, y su relación con la adherencia al plan registrada por la plataforma. Si la plataforma mejora los hábitos, se espera que los puntajes aumenten y que aumenten más en quienes más cumplieron el plan.

#### Ingeniería de software: Scrum Solo y usabilidad

Scrum Solo es una adaptación de Scrum para proyectos desarrollados por una sola persona (Pagotto et al., 2016). Conserva lo esencial de Scrum, una lista priorizada de requisitos (*Product Backlog*), iteraciones cortas (*sprints*) que entregan un incremento utilizable y la revisión de cada incremento, y elimina lo que solo tiene sentido en equipo, como la reunión diaria. El proceso tiene cuatro actividades: requisitos, *sprint*, implantación y gestión del proyecto. El *Product Owner* es el usuario o grupo de usuarios, y un orientador valida los incrementos.

La usabilidad, que la norma ISO/IEC 25010 denomina capacidad de interacción (International Organization for Standardization [ISO], 2023), expresa qué tan fácil le resulta al usuario lograr sus objetivos con el sistema. Se mide con la escala SUS (*System Usability Scale*), de diez ítems, que produce un puntaje de 0 a 100 (Brooke, 1996); un puntaje de 68 corresponde al promedio de los sistemas evaluados con esta escala (Sauro y Lewis, 2016).

## 2.2 Marco conceptual

- **Adherencia al plan:** porcentaje de las comidas planificadas que el usuario registra como cumplidas.
- **Automaticidad:** característica de una conducta que se realiza sin deliberación, activada por una señal del contexto (Lally et al., 2010).
- **Cribado:** cuestionario inicial que identifica a las personas que no deben seguir un plan general y deben consultar a un profesional.
- **Gasto energético total (GET):** energía que una persona gasta en un día; se estima multiplicando la tasa metabólica en reposo por el nivel de actividad física.
- **Hábito alimentario:** conducta recurrente de selección, preparación y consumo de alimentos (MINSA, 2019).
- **Lista de compras:** suma de los ingredientes del plan semanal, agrupada por el lugar de compra sugerido.
- **Plan semanal:** asignación de una preparación a cada comida (desayuno, almuerzo, cena y refrigerio) de los siete días de la semana.
- **Preparación:** receta del catálogo de la plataforma, con sus ingredientes, su aporte nutricional y su costo por porción.
- **Programación lineal entera:** modelo matemático que optimiza una función lineal sujeta a restricciones lineales, con variables que solo toman valores enteros.
- **SISAP:** Sistema de Abastecimiento y Precios del MIDAGRI, que publica los precios de los alimentos en los mercados del país.
- **Sprint:** iteración de duración fija, en este proyecto de una semana, que entrega un incremento del software.

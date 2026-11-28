# Capítulo II. Marcos teórico y conceptual

## 2.1 Marco teórico

### 2.1.1 Bases teóricas

#### Bases teóricas de la variable dependiente: hábitos alimentarios

Los hábitos alimentarios son conductas recurrentes de selección, preparación y consumo de alimentos (MINSA, 2019). Desde la psicología, un hábito surge cuando una acción repetida en una misma situación pasa a activarse de modo automático ante una señal del entorno. Lally et al. (2010) siguieron a 96 personas que repetían a diario una conducta de alimentación, bebida o actividad física en un horario fijo y observaron que la automaticidad crece rápido en los primeros días y luego se estabiliza, con una mediana de 66 días hasta alcanzar su meseta. Para el diseño de la plataforma, esto implica vincular cada conducta con un momento estable de la rutina y prestar atención especial a las primeras semanas de repetición, donde se concentran los mayores cambios iniciales.

Las *Guías alimentarias para la población peruana* (MINSA, 2019) traducen las recomendaciones nutricionales en conductas concretas. En este estudio se agrupan en tres dimensiones evaluadas mediante el cuestionario del Anexo 4:

- **Y1. Consumo de alimentos recomendados.** Abarca la inclusión de verduras en el almuerzo y la cena, el consumo de fruta entera, menestras y pescado, la elección de cereales integrales y tubérculos frente a harinas refinadas, y la ingesta diaria de agua, grupos promovidos de forma regular por las guías nacionales (MINSA, 2019).
- **Y2. Moderación de alimentos no recomendados.** Mide la frecuencia con que se ingieren bebidas azucaradas, productos envasados con octógonos de advertencia publicitaria, golosinas, snacks salados de bolsa, frituras, además de la adición de azúcar y sal. La normativa peruana exige señalar en los envases cuando un producto procesado supera los límites establecidos de azúcar, sodio o grasas (Congreso de la República del Perú, 2013); por ello, un puntaje alto en esta dimensión indica menor frecuencia de consumo.
- **Y3. Prácticas de alimentación.** Evalúa la toma regular de desayuno, la constancia en los horarios de las comidas principales, la conformación del plato según la proporción recomendada de verduras, cereales o tubérculos y fuentes proteicas, y el consumo de preparaciones caseras con ingredientes frescos, dentro o fuera de casa (MINSA, 2019).

El modelo COM-B (Michie et al., 2011) explica la aparición de una conducta a partir de tres condiciones: capacidad, oportunidad y motivación. Aunque muchos estudiantes conocen las pautas básicas de alimentación, suelen enfrentar barreras de oportunidad, como falta de tiempo, presupuesto limitado y poco acceso a alimentos frescos, junto con la inercia de rutinas ya instaladas (motivación automática). La plataforma interviene sobre ambos factores al reducir el costo y la carga de decidir qué cocinar, mientras apoya la repetición cotidiana hasta afianzar nuevas conductas.

#### Bases teóricas de la variable independiente: plataforma web de planificación de menús con optimización de costos

La plataforma es un sistema de información organizado en tres componentes que corresponden a las dimensiones de la variable independiente: planificación de menús (X1), optimización de costos (X2) y seguimiento (X3). Su desarrollo siguió la metodología Scrum Solo.

**X1. Planificación de menús.** El cálculo parte de los requerimientos individuales de energía y nutrientes. La tasa metabólica en reposo (TMR) se estima mediante la ecuación de Mifflin et al. (1990):

$$\text{TMR} = 10\,P + 6{,}25\,T - 5\,E + s$$

donde *P* es el peso en kilogramos, *T* la talla en centímetros, *E* la edad en años y *s* toma el valor de +5 en hombres y −161 en mujeres. El gasto energético total (GET) resulta de multiplicar la TMR por el factor de actividad física (FAO et al., 2004), y la meta energética diaria iguala ese gasto respetando un mínimo de ingesta. Las proteínas, las grasas y los carbohidratos se ajustan a los intervalos aceptables de distribución propuestos por el Institute of Medicine (2005). Con esos parámetros, el planificador escoge preparaciones del catálogo para cada comida semanal, siguiendo el enfoque de los recomendadores de alimentos que buscan equilibrar las preferencias del usuario con sus necesidades nutricionales (Trattner y Elsweiler, 2017).

**X2. Optimización de costos.** Seleccionar alimentos que satisfagan requerimientos nutricionales al menor gasto constituye un problema clásico de la investigación de operaciones, planteado inicialmente por Stigler (1945) como el «costo de la subsistencia». Desde entonces suele formularse con programación lineal, donde las variables deciden qué alimentos o preparaciones incluir, la función objetivo minimiza el gasto y las restricciones garantizan energía, nutrientes y variedad (Donkor et al., 2023). Cuando la decisión es discreta, como asignar o no una receta a una comida, se recurre a la programación lineal entera. La utilidad práctica del modelo depende de contar con precios reales de mercado, pues permiten verificar si una dieta saludable resulta asequible en un contexto específico (Masters et al., 2025). En el Perú, esa información la publica diariamente el SISAP del MIDAGRI para los mercados mayoristas de Lima y los mercados minoristas por ciudad (Ministerio de Desarrollo Agrario y Riego [MIDAGRI], s. f.).

**X3. Seguimiento.** Este componente agrupa técnicas de cambio conductual orientadas a sostener la práctica diaria. Siguiendo la taxonomía de Michie et al. (2013), el sistema incorpora establecimiento y revisión de metas, planificación de la acción, automonitoreo, retroalimentación y señales o recordatorios. La evidencia en programas de control de peso muestra que el autorregistro alimentario se relaciona de manera consistente con mejores desenlaces (Burke et al., 2011). Los planes «si-entonces» enlazan cada comida con una situación concreta («si es la una de la tarde, entonces almuerzo lo planificado»), lo que reduce la dependencia de la voluntad del momento (Gollwitzer, 1999). A su vez, los recordatorios enviados en los horarios escogidos por el usuario aplican el principio de las intervenciones justo a tiempo, pensadas para brindar apoyo en el instante preciso (Nahum-Shani et al., 2018).

**Relación entre el uso de la plataforma y los hábitos.** Ninguna herramienta digital cambia hábitos si no se utiliza de forma regular. Perski et al. (2017) distinguen en el compromiso digital una dimensión conductual, ligada a la frecuencia y cantidad de uso, y otra experiencial, asociada al interés y la atención del usuario. Por ello, la relación F(x) entre la plataforma y los hábitos se analiza mediante la variación de cada dimensión entre el pre-test y el post-test y su asociación con la adherencia al plan registrada por el sistema.

**Metodología de desarrollo: Scrum Solo.** Propuesta por Pagotto et al. (2016) para proyectos a cargo de un único desarrollador, Scrum Solo mantiene las prácticas centrales de Scrum, como la lista priorizada de requisitos (*Product Backlog*), las iteraciones cortas (*sprints*) que producen incrementos funcionales y la revisión periódica, pero prescinde de ceremonias pensadas para equipos, como la reunión diaria. El ciclo abarca cuatro actividades (requisitos, *sprint*, implantación y gestión del proyecto), en las que el usuario o grupo de usuarios cumple el papel de *Product Owner* y un orientador valida los avances. Su aplicación concreta se detalla en el Capítulo IV.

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

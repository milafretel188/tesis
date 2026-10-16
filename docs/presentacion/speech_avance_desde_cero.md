# Speech: presentación del avance de tesis desde cero (Capítulos I a IV)

Duración aproximada: 12 a 14 minutos. Documento de apoyo: `latex/tesis_avance.pdf`. Entre corchetes, la tabla
o figura que conviene mostrar en ese momento.

---

## 1. Apertura y título *(40 s)*

Buenos días. Mi tesis se titula:

> *Plataforma digital integral de orientación alimentaria personalizada enfocada en la adopción de hábitos
> saludables para reducir el exceso de peso en adultos de Lima Metropolitana, 2026.*

El título tiene la estructura de toda la investigación. La primera parte, hasta «hábitos saludables», es la
**variable independiente**: la solución que propongo. Lo que sigue a «para reducir» es la **variable
dependiente**: el problema, el exceso de peso. Luego vienen la unidad de análisis, los adultos; el lugar, Lima
Metropolitana; y el año, 2026.

Voy a presentar el avance hasta el Capítulo IV: el problema, las variables, los objetivos y las hipótesis, los
antecedentes, el método y el desarrollo de la plataforma.

## 2. El problema *(2 min)* [Tabla de indicadores del problema y árbol de problemas]

El exceso de peso afecta a la mayoría de los adultos del país. Según la ENDES 2025, el 63,8 % de los peruanos
de 15 años a más tiene sobrepeso u obesidad, y en Lima Metropolitana la cifra llega al 67,2 %: dos de cada
tres personas. La obesidad pasó del 18,3 % en 2016 al 27,2 % en 2025, el valor más alto de la serie. Y no es
solo un problema de salud: el sobrepeso y la obesidad le costaron al Perú 4 022 millones de dólares en 2019.

¿Por qué ocurre? El factor que más directamente se puede cambiar es la alimentación. Solo el 9,6 % de las
personas come al menos cinco porciones diarias de frutas y verduras, y según la FAO, el 33 % de los peruanos
no puede costear una dieta saludable. El adulto que quiere comer mejor recibe recomendaciones generales que no
le dicen qué comprar, dónde comprarlo ni cuánto va a gastar.

Las aplicaciones que existen, como MyFitnessPal, Yazio, Noom o Fitia, no resuelven esto para un limeño por tres
razones: no arman el plan con los precios reales de los mercados ni respetan un presupuesto, no sugieren dónde
comprar y no acompañan a la persona hasta que el cambio se vuelve hábito. Ese último punto es crítico: en las
intervenciones dietarias digitales, el abandono medio es del 38 %, y formar un hábito toma en promedio 66 días.

El árbol de problemas lo resume: el problema central es el exceso de peso; sus causas son los malos hábitos,
los planes que ignoran el precio, no saber dónde comprar y herramientas que no sostienen el cambio; sus efectos
son las enfermedades, el costo económico y los ciclos de dieta y abandono.

## 3. Variables, dimensiones e indicadores *(2 min)* [Tabla de operacionalización]

**La variable dependiente es el exceso de peso**: el problema que quiero reducir. Tiene tres dimensiones, y de
cada una nace un indicador:

| Dimensión | Indicador |
|---|---|
| Y1. Masa corporal | Y1.1 Índice de masa corporal (kg/m²) |
| Y2. Adiposidad abdominal | Y2.1 Circunferencia de cintura (cm) |
| Y3. Composición corporal | Y3.1 Porcentaje de grasa corporal (%) |

Uso tres indicadores y no solo el peso porque el IMC no distingue la grasa del músculo. La cintura mide la
grasa abdominal, que es la más riesgosa, y el porcentaje de grasa muestra si lo que se pierde es grasa.

**La variable independiente es la plataforma**, la solución. Tiene tres dimensiones que verifican que la
intervención se entregó como se diseñó:

- **X1. Personalización del plan alimentario:** el porcentaje de planes que cumplen la meta de energía y los
  nutrientes, el porcentaje que respeta el presupuesto y el costo diario del plan.
- **X2. Adopción de hábitos saludables:** el porcentaje de comidas cumplidas, los usuarios activos en la
  semana 10, la automaticidad de la conducta y el puntaje de hábitos alimentarios.
- **X3. Usabilidad:** el puntaje del cuestionario SUS.

Un punto importante: **cada indicador es una columna de la base de datos del estudio**. Así como en un
proyecto de Machine Learning el *dataset* es la base de datos, aquí la base es una matriz con una fila por
participante y una columna por indicador, medido antes y después.

## 4. Problemas, objetivos e hipótesis *(1 min 30 s)*

Todas las formulaciones siguen la misma estructura: la variable independiente *reduce* la variable dependiente
o uno de sus indicadores.

- **Problema general:** ¿De qué manera la plataforma digital integral de orientación alimentaria
  personalizada enfocada en la adopción de hábitos saludables reduce el exceso de peso en adultos de Lima
  Metropolitana, 2026?
- **Problemas específicos:** la misma pregunta para cada indicador: el índice de masa corporal, la
  circunferencia de cintura y el porcentaje de grasa corporal.
- **Objetivo general:** determinar de qué manera la plataforma reduce el exceso de peso en adultos de Lima
  Metropolitana, 2026. Los **objetivos específicos** son determinar de qué manera reduce cada indicador.
- **Hipótesis general:** la plataforma reduce significativamente el exceso de peso en adultos de Lima
  Metropolitana, 2026. Las **hipótesis específicas** dicen que reduce significativamente el IMC, la
  circunferencia de cintura y el porcentaje de grasa corporal.

## 5. Justificación *(40 s)*

En lo teórico, la tesis une tres campos que suelen estudiarse por separado: la nutrición para el control del
peso, la ciencia del cambio de conducta y los modelos de optimización para planificar menús. En lo práctico,
usa datos públicos que el Estado ya publica, los precios del SISAP del MIDAGRI, y los convierte en un plan con
lista de compras. En lo social, es una herramienta de bajo costo que funciona desde el celular, que en Lima usa
casi toda la población.

## 6. Antecedentes y brecha *(1 min 30 s)* [Flujo de selección y figura de componentes]

Hice una búsqueda reproducible en siete bases de datos, entre ellas Scopus, Web of Science, PubMed, IEEE
Xplore, SciELO y ALICIA, para publicaciones de 2021 a 2026. De 10 607 registros quedaron 5 841 únicos, y tras
cinco etapas de selección incluí **33 estudios**, leídos en texto completo.

Encontré cuatro brechas:

- **Tecnológica:** los recomendadores de menús rara vez se prueban con personas y casi nunca consideran el
  costo o la ubicación.
- **Contextual:** en el Perú, las soluciones desarrolladas no midieron el exceso de peso o se probaron con
  muestras muy pequeñas.
- **Empírica:** el efecto sobre el peso es modesto, de 1,37 a 2,80 kg frente al grupo control, y la cintura y
  la grasa casi no se reportan.
- **Metodológica:** el abandono es alto y el compromiso se mide de formas muy distintas.

Ninguno de los 33 estudios integra la orientación alimentaria, los hábitos, el precio y la ubicación a la vez.
Ese es el aporte de esta tesis.

## 7. Marco teórico *(40 s)*

El marco está organizado por dimensión. Para la variable dependiente: la masa corporal y el IMC, la adiposidad
abdominal y la cintura, y la composición corporal y la bioimpedancia, además del balance energético. Para la
independiente: la personalización del plan con la ecuación de Mifflin-St Jeor, la adopción de hábitos según
Lally y la taxonomía de técnicas de cambio de conducta de Michie, y la usabilidad según la norma ISO/IEC 25010
y la escala SUS. También explica los fundamentos de la construcción: la planificación de menús según precio y
la metodología Scrum Solo.

## 8. Metodología *(2 min 30 s)* [Diseño G O1 X O2; criterios de selección; instrumentos]

- **Tipo:** aplicada. **Enfoque:** cuantitativo. **Nivel:** explicativo.
- **Diseño:** pre-experimental con pre-test y post-test en un solo grupo: G O1 X O2. Mido, aplico la
  plataforma durante **diez semanas** y vuelvo a medir. Diez semanas son 70 días: superan los 66 días que toma
  formar un hábito, coinciden con estudios con aplicaciones que vieron cambios en ese plazo y permiten que todo
  el estudio quepa en 2026. La limitación es que, sin grupo control, no puedo descartar del todo otros
  factores; la discuto en el capítulo.
- **Población:** adultos de 18 a 59 años con IMC entre 25 y 39,9 que viven en Lima Metropolitana.
- **Muestra:** calculada para una t de Student para muestras relacionadas, con un efecto medio de 0,5, una
  significancia de 0,05 y una potencia de 0,80: son 34 participantes; con 20 % de pérdida, recluto **43**,
  por conveniencia.
- **Exclusión:** embarazo o lactancia, enfermedades que requieren dieta terapéutica, marcapasos y riesgo de
  trastorno alimentario según el cuestionario SCOFF.
- **Instrumentos:** la ficha antropométrica (balanza de bioimpedancia, tallímetro y cinta métrica), el
  cuestionario de hábitos alimentarios, el SRBAI para la automaticidad, el registro del sistema y el SUS.
- **Validez y confiabilidad:** juicio de cinco expertos con la V de Aiken, conservando los ítems con 0,80 o
  más, y prueba piloto con el alfa de Cronbach, aceptable desde 0,70.
- **Análisis:** para cada indicador calculo la diferencia entre el post-test y el pre-test, reviso la
  normalidad con Shapiro-Wilk y aplico la t de Student o Wilcoxon, con un contraste unilateral al 5 % y su
  tamaño del efecto. Como complemento, reporto cuántos bajan al menos el 3 % y el 5 % de su peso, y la
  relación entre la adherencia y la reducción del IMC.
- **Cronograma:** el desarrollo fue del 4 de septiembre al 15 de octubre de 2026. El pre-test es el 16 y 17
  de octubre, la intervención va del 19 de octubre al 27 de diciembre y el post-test, del 28 al 30 de
  diciembre.
- **Ética:** consentimiento informado; los datos de salud se protegen según la Ley N.º 29733, cifrados y con
  códigos en lugar de nombres.

## 9. Desarrollo de la plataforma *(2 min 30 s)* [Plan de sprints, arquitectura, Anexo 5]

Desarrollé la plataforma con **Scrum Solo**, de Pagotto et al. (2016), la adaptación de Scrum para una sola
persona. Tiene cuatro actividades: requisitos, sprint, entrega (que llamo implantación) y gestión. Sus actores son el
*Product Owner*, que aquí son los adultos con exceso de peso a quienes represento; el desarrollador, que soy
yo; el orientador, que es mi asesor y valida cada sprint; y un grupo de validación de usuarios piloto.

El *Product Backlog* tiene 18 requisitos funcionales, 7 no funcionales y **20 historias de usuario**, que
suman 99 puntos. Las trabajé en seis sprints de una semana, entre el 4 de septiembre y el 15 de octubre, y una
semana de implantación, del 16 al 22 de octubre, en paralelo con el inicio del trabajo de campo.

¿Qué hace la plataforma? Es una aplicación web que se instala en el celular:

1. La persona se registra, acepta el consentimiento y pasa el cribado.
2. Con su edad, sexo, peso, talla y actividad, la plataforma calcula su **meta de calorías**.
3. Cada día extrae los **precios reales del SISAP**.
4. Un **modelo de optimización** arma el plan semanal de comidas peruanas más barato que cumple la meta, los
   nutrientes, las frutas y verduras, y el presupuesto de la persona.
5. Arma la **lista de compras** y le sugiere si le conviene el mercado de su zona o un mayorista.
6. Para sostener el cambio usa técnicas de cambio de conducta: asocia cada comida a un momento de la rutina,
   registra lo cumplido con un toque, envía recordatorios, muestra rachas y logros, y **cada semana ajusta el
   plan** según lo que la persona pudo cumplir.
7. Si alguien baja de peso demasiado rápido, emite una **alerta**.

La interfaz tiene un diseño pensado para el celular, cálido y accesible. Antes de la intervención, la
plataforma se verificó con **130 pruebas automatizadas**, con los casos de prueba de cada historia y con 100
perfiles sintéticos. Todos los planes que generó cumplieron la energía, los nutrientes y el presupuesto.

## 10. Cierre *(30 s)*

En resumen: la tesis ataca un problema que afecta a dos de cada tres limeños, mide ese problema en las
personas con tres indicadores y propone una solución que integra lo que ningún antecedente integra: precio,
dónde comprar y hábitos. Lo que sigue es el trabajo de campo, del que saldrán los Capítulos V y VI. Muchas
gracias; quedo a la espera de sus observaciones.

---

## Preguntas probables

**¿Por qué no hay grupo control?** Por factibilidad: reclutar y medir en persona a 43 adultos ya ocupa los
recursos del estudio. Está declarado como limitación, junto con los eventos externos, el efecto de la primera
medición y la regresión a la media.

**¿Por qué tres indicadores y no solo el peso?** Porque el IMC no distingue grasa de músculo. La cintura mide
la grasa abdominal y el porcentaje de grasa, la composición del cuerpo.

**¿De dónde salen los indicadores?** De la base de datos del estudio. Cada indicador es una columna: las Y de
la ficha antropométrica; X1.1 a X2.2, del registro de la plataforma; y X2.3, X2.4 y X3.1, de los cuestionarios.

**¿Por qué diez semanas?** Porque 70 días superan los 66 que toma formar un hábito, otros estudios con
aplicaciones ya vieron cambios en ese plazo y así el estudio se completa en 2026.

**¿Qué la diferencia de Fitia u otras apps?** Que el plan se arma con los precios reales de los mercados de
Lima, respeta el presupuesto diario, sugiere dónde comprar y se recalibra cada semana.

**¿Y la actividad física?** La intervención es solo alimentaria. Se registra el nivel de actividad habitual y
queda como limitante y recomendación futura.

**¿Por qué Scrum Solo y no Scrum?** Porque Scrum supone un equipo con roles y reuniones diarias. Aquí
desarrolla una sola persona; Scrum Solo conserva los *backlogs*, los sprints de una semana y la validación
del orientador.

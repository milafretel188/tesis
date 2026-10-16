# Speech: presentación de la base de datos

Duración aproximada: 4 minutos. Archivo que se muestra: `bd_milagros_fretel.xlsx` (hoja «datos» y luego «diccionario»).

---

**1. Qué es la base de datos en esta tesis** *(abrir la hoja «datos»)*

Profesor, en una tesis de *Machine Learning* la base de datos es el *dataset*: las filas con las que se
entrena y se evalúa el modelo. En mi tesis no entreno un modelo, contrasto hipótesis. Por eso mi *dataset*
es la matriz del estudio: una fila por participante, con lo que mido antes y después de la intervención.

Las columnas siguen la tabla de operacionalización. Las que empiezan con X describen la variable
independiente, es decir, la plataforma tal como cada persona la usó. Las que empiezan con Y son la variable
dependiente, el exceso de peso, medida con sus tres indicadores: IMC, circunferencia de cintura y porcentaje
de grasa corporal, cada uno en el pre-test y en el post-test. Si seguimos con la analogía, las X son las
variables de entrada y las Y son lo que observo para responder las hipótesis.

**2. Los datos son simulados**

Una aclaración importante: estos datos son simulados. El trabajo de campo todavía no empieza, así que generé
por computadora 43 participantes con el mismo formato que tendrán los reales. No los voy a reportar como
resultados. Sirven para mostrar la estructura de la base y comprobar que el análisis corre completo, de
principio a fin.

La simulación no es arbitraria: usa supuestos tomados de los antecedentes. Por ejemplo, alrededor del 70 % son
mujeres, como en el metaanálisis de Lee y Park (2026), y la pérdida de peso media en las diez semanas queda
entre los 1,5 kg en ocho semanas de Payne et al. (2022) y los 1,99 kg a tres meses de Antoun et al. (2022).

**3. Estructura** *(señalar las columnas)*

Son 43 filas, que es el tamaño de muestra de la tesis: 34 participantes calculados para una potencia de 0,80
más un 20 % de pérdida prevista. Hay 19 columnas:

- El código del participante, el sexo y el grupo de edad, para describir la muestra.
- X1, la personalización del plan: el porcentaje de planes que cumplen la meta energética y los
  macronutrientes, el porcentaje dentro del presupuesto y el costo diario medio del plan.
- X2, la adopción de hábitos: la adherencia, si la persona seguía activa en la semana 10, la automaticidad
  medida con el SRBAI y el puntaje de hábitos alimentarios, estos dos en el pre-test y el post-test.
- X3, la usabilidad, con el cuestionario SUS.
- Y1.1, Y2.1 e Y3.1, en el pre-test y en el post-test.

Las celdas vacías del post-test son los participantes que abandonan: en la simulación son 8 de 43, cerca del
20 % previsto. El análisis principal usa a quienes tienen ambas mediciones.

**4. De dónde sale cada dato** *(abrir la hoja «diccionario»)*

Cada columna tiene su descripción, su unidad y su indicador en el diccionario. Las Y salen de la ficha
antropométrica, tomada en persona con una balanza de bioimpedancia, un tallímetro y una cinta métrica, con el
mismo evaluador y a la misma hora en las dos mediciones. Las X de hábitos y usabilidad salen de los
cuestionarios. Las X de personalización y adherencia las exporta directamente la plataforma, desde el panel
del investigador, sin que nadie las digite.

**5. Cómo se usa**

Con esta base se contrasta cada hipótesis específica. Para cada indicador calculo la diferencia entre el
post-test y el pre-test, reviso la normalidad con Shapiro-Wilk y aplico la t de Student para muestras
relacionadas, o Wilcoxon si no hay normalidad, con un contraste unilateral al 5 %. Con los datos simulados el
proceso corre completo y entrega la tabla de resultados del Capítulo V, pero repito que esos números dependen
de cómo se simularon y no anticipan nada.

**6. Datos reales y privacidad**

Cuando tenga los datos reales, el peso, la cintura y la grasa corporal serán datos de salud, que la Ley
N.º 29733 considera datos sensibles. Por eso no se publican: se guardan cifrados y lo que se entrega al asesor
y al jurado es una versión anonimizada con exactamente este formato, sin nombres, sin edad exacta y sin
distrito. Eso es todo sobre la base de datos.

---

## Preguntas probables

**¿Por qué no me entregas los datos reales?** Porque todavía no existen: la medición inicial es en la semana 0
de la intervención. Cuando existan, se entrega la versión anonimizada con este mismo formato.

**¿Por qué X1.1 y X1.2 salen al 100 %?** Porque el motor de planes solo entrega un plan si cumple la meta
energética, los macronutrientes y el presupuesto. Con datos reales, ese indicador confirma que la plataforma
hizo lo que promete con perfiles y precios reales.

**¿Dónde están las respuestas ítem por ítem de los cuestionarios?** Se guardan aparte, como fuentes; la base
lleva el puntaje calculado de cada instrumento, que es lo que se analiza. Si las necesita, se las paso.

**¿Y los precios del SISAP?** Son un insumo de la plataforma, no un dato de los participantes. Sirven para
calcular el costo de los planes (X1.3), que sí está en la base.

**¿Cómo se hizo la simulación?** Con un programa en Python que usa una semilla fija, así que siempre genera la
misma base. Los supuestos están escritos en el propio programa.

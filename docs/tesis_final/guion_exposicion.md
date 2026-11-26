# Speech de sustentación y guía de defensa ante jurado

**Tesis:** *Plataforma web de planificación de menús con optimización de costos para mejorar los hábitos alimentarios de estudiantes de la FIIS-UNI, 2026*  
**Tesista:** Milagros Valeria Fretel Calderon · **Asesor:** Juan Carlos Sotelo Villena  
**Duración total recomendada:** **14 a 15 minutos** (18 diapositivas en formato oficial UNI)

> **Cómo usar esta guía:** en cada diapositiva encontrarás tres bloques:
> 1. **Lo que dices:** el texto listo para hablar en voz alta (claro, natural y sin jerga innecesaria).
> 2. **Para que domines:** el sustento técnico, metodológico o estadístico detrás de cada cifra y concepto.
> 3. **Si el jurado te pregunta aquí:** posibles objeciones o repreguntas ligadas a esa diapositiva.
>
> Al final tienes un **Banco Maestro de 20 preguntas difíciles del jurado** organizadas por tema (metodología, estadística, ingeniería/optimización, nutrición/ética y demostración en vivo).

---

## Parte 1. Speech diapositiva por diapositiva (~15 min)

### Diapositiva 1. Portada *(0:00 – 0:30 | 30 s)*

**Lo que dices:**  
«Buenos días, señores miembros del jurado y estimado asesor. Soy Milagros Valeria Fretel Calderon, de la Facultad de Ingeniería Industrial y de Sistemas, y presento mi tesis titulada *Plataforma web de planificación de menús con optimización de costos para mejorar los hábitos alimentarios de estudiantes de la FIIS-UNI, 2026*. En una sola frase, esta tesis construye y evalúa una plataforma web que genera menús semanales al menor costo posible usando los precios reales de los mercados de Lima, y acompaña al estudiante día a día para que mejore sus hábitos alimentarios.»

**Para que domines:**
- **Estructura del título (regla del asesor):** Variable independiente (*plataforma web de planificación de menús con optimización de costos*) + *para mejorar* + Variable dependiente (*los hábitos alimentarios*) + unidad de análisis (*estudiantes de la FIIS-UNI*) + año (*2026*).
- **Enfoque:** solo alimentación (la actividad física quedó fuera de alcance para acotar la intervención) y enfocado en **hábitos alimentarios saludables**, no en bajar de peso (meta energética sin déficit calórico).

---

### Diapositiva 2. El problema de investigación *(0:30 – 1:30 | 60 s)*

**Lo que dices:**  
«El problema de fondo no es que los estudiantes no sepan qué es saludable, sino que no logran llevarlo a la práctica. A nivel nacional, según la ENDES 2025 del INEI, solo el 9,6 % de las personas de 15 años a más consume cinco porciones diarias de frutas y verduras, y en Lima Metropolitana el 67,2 % presenta sobrepeso u obesidad. Además, según la FAO, el 33,0 % de la población peruana no puede costear una dieta saludable.  
Cuando medimos la realidad en nuestra propia facultad con el pre-test a 40 estudiantes, el problema se confirmó con claridad: las tres dimensiones de hábitos alimentarios estuvieron por debajo de 50 sobre 100 —39,2 en consumo de alimentos recomendados, 37,0 en moderación de no recomendados y 44,7 en prácticas de alimentación—. El estudiante de la FIIS vive con horarios cambiantes y presupuesto diario fijo; cuando falta tiempo o planificación, termina recurriendo a snacks con octógonos, gaseosas o comida rápida.»

**Para que domines:**
- **Fuentes exactas:** ENDES 2025 (INEI, 2026b) para 9,6 % frutas/verduras, 63,8 % exceso de peso nacional y 67,2 % Lima Metropolitana; FAO et al. (2026) para 33,0 % que no puede costear una dieta saludable; INEI (2026a) para 90,3 % uso de internet en Lima (91,0 % desde celular).
- **Por qué mostrar el pre-test aquí:** demuestra empíricamente que el problema existe en la propia población objetivo (FIIS-UNI) antes de aplicar la intervención.

---

### Diapositiva 3. Causas y efectos del problema *(1:30 – 2:15 | 45 s)*

**Lo que dices:**  
«El árbol de problemas resume la relación causal. Al centro tenemos el problema principal: los hábitos alimentarios inadecuados de los estudiantes de la FIIS. En la base están las causas directas: la falta de planificación semanal, el presupuesto limitado junto al desconocimiento de cuánto cuesta comer sano, no saber en qué mercado conviene comprar, los horarios irregulares y la falta de herramientas de seguimiento. Arriba se ven sus consecuencias: dietas con exceso de ultraprocesados, gasto ineficiente y mayor riesgo acumulado de exceso de peso y enfermedades no transmisibles.»

**Para que domines:**
- Conecta visualmente cada causa con un componente de la plataforma: *falta de planificación* → motor de menús (X1); *presupuesto y dónde comprar* → optimizador con precios SISAP y lista de compras por mercado (X2); *horarios y falta de seguimiento* → rutina «si–entonces», recordatorios y registro de un toque (X3).

---

### Diapositiva 4. Secuencia manual vs. plataforma *(2:15 – 3:00 | 45 s)*

**Lo que dices:**  
«Este flujograma compara cómo se organiza hoy un estudiante frente al proceso con la plataforma. En la secuencia manual, decide qué comer en el momento, sin precios de referencia ni registro, por lo que nada le muestra si está mejorando. Con la plataforma, en cambio, se genera un plan semanal ajustado a sus requerimientos y a su presupuesto con precios vigentes del SISAP, obtiene su lista de compras indicando si conviene el mercado local o un mayorista, recibe recordatorios ligados a su rutina y registra cada comida con un toque. Además, cada semana el sistema evalúa su adherencia y recalibra o simplifica el plan si tuvo dificultades.»

**Si el jurado te pregunta aquí:** *«¿Qué pasa si un estudiante no cumple el plan una semana?»*  
→ La plataforma no penaliza: con adherencia ≥ 80 % propone la siguiente meta gradual; entre 50 % y 80 % pregunta qué lo dificultó (tiempo, costo, gusto u horario); y si cae debajo de 50 % dos semanas seguidas, simplifica el plan a recetas más rápidas y menos platos distintos para evitar el abandono.

---

### Diapositiva 5. Alternativas de solución *(3:00 – 3:45 | 45 s)*

**Lo que dices:**  
«Antes de diseñar el sistema comparamos cuatro alternativas: la consejería presencial, las charlas educativas, las aplicaciones comerciales —como MyFitnessPal, Yazio, Lifesum y Fitia— y nuestra plataforma. La consejería tiene máximo criterio profesional, pero cuesta por consulta y no acompaña el día a día. Las aplicaciones comerciales sí acompañan, pero ninguna usa precios de los mercados de Lima ni optimiza el costo según el presupuesto del estudiante.  
Quiero recalcar que la plataforma no reemplaza al nutricionista: se apoya en las guías alimentarias del MINSA y las Tablas peruanas del INS, cubre el gasto energético sin déficit y aplica un cribado inicial que deriva a un profesional a quien presente algún riesgo clínico.»

**Para que domines:**
- El **cribado inicial** incluye el test **SCOFF** (5 preguntas sobre riesgo de trastorno de conducta alimentaria; puntaje ≥ 2 bloquea el plan) y 5 condiciones excluyentes (embarazo/lactancia, enfermedad con dieta terapéutica, tratamiento farmacológico/quirúrgico para bajar de peso, marcapasos/implante u otro programa de pérdida de peso).

---

### Diapositiva 6. Problema, objetivo e hipótesis *(3:45 – 4:30 | 45 s)*

**Lo que dices:**  
«Manteniendo la consistencia metodológica de toda la tesis, el problema general pregunta de qué manera la plataforma web de planificación de menús con optimización de costos mejora los hábitos alimentarios de estudiantes de la FIIS-UNI, 2026. El objetivo general busca determinarlo y la hipótesis general plantea que la plataforma los mejora significativamente. Los tres problemas, objetivos e hipótesis específicos desagregan el estudio en las tres dimensiones de los hábitos alimentarios: Y1, consumo de alimentos recomendados; Y2, moderación de alimentos no recomendados; y Y3, prácticas de alimentación.»

**Para que domines:**
- **Criterio de aceptación de la hipótesis general:** se acepta solo si se rechaza la hipótesis nula (H₀) en **las tres dimensiones** (p < 0,05 y diferencia media post − pre positiva).

---

### Diapositiva 7. Variables y operacionalización *(4:30 – 5:15 | 45 s)*

**Lo que dices:**  
«Para operacionalizar la investigación representamos la relación como un sistema Y = F(X). Las entradas X son los componentes de la plataforma, medidos objetivamente con el registro del sistema: X1.1 porcentaje de planes que cumplen requerimientos, X2.1 porcentaje de planes dentro del presupuesto y X3.1 adherencia al plan. La salida Y son los hábitos alimentarios medidos en escala de 0 a 100 con nuestro cuestionario en Y1.1, Y2.1 e Y3.1. Y F(x) representa el procesamiento: la relación entre el grado de uso real de la plataforma (X3.1) y el cambio observado en los hábitos (ΔY), medida mediante la correlación de Spearman.»

**Para que domines:**
- **Fórmulas del cuestionario (escala 1–5):**
  - Y1.1 (6 ítems directos): `(suma − 6) ÷ 24 × 100`
  - Y2.1 (6 ítems **inversos**, recodificados `6 − respuesta`): `(suma_recodificada − 6) ÷ 24 × 100`
  - Y3.1 (4 ítems directos): `(suma − 4) ÷ 16 × 100`
- En todas las dimensiones, **mayor puntaje = mejores hábitos**.

---

### Diapositiva 8. Antecedentes investigativos *(5:15 – 6:15 | 60 s)*

**Lo que dices:**  
«A partir de una búsqueda sistemática de 5 841 registros entre 2021 y 2026 en bases como Scopus, Web of Science, PubMed, IEEE y ALICIA, organizamos la evidencia en dos líneas. En intervenciones digitales, Zhou et al. (2026) hallaron efectos positivos en el 67 % de 46 estudios en universitarios; Vanwinkelen et al. (2026), en un metaanálisis de 51 estudios, observaron un efecto mayor en adultos jóvenes (d = 0,46) y cuando existen recordatorios (d = 0,58 frente a 0,30); y en Perú, Atalaya Benites y Mamani-Urrutia (2026) y Mar Porras y Valdivia Huarac (2024) confirmaron mejoras en adultos de Lima. En optimización con precios reales, Germino et al. (2023) y Yoshioka Vargas et al. (2026) demostraron dietas viables a costo mínimo.  
La brecha que cubre esta tesis es clara: ningún trabajo previo integraba la optimización semanal con precios reales del mercado local y el acompañamiento conductual, ni lo había evaluado con universitarios peruanos.»

**Si el jurado te pregunta aquí:** *«¿Por qué incluyó el estudio de Shatwan et al. (2023) si no tuvo resultados positivos?»*  
→ Justamente porque demuestra que no basta una app que solo fije metas diarias generales; hace falta convertir la recomendación en un plan concreto con recetas, lista de compras y recordatorios.

---

### Diapositiva 9. Metodología de investigación *(6:15 – 7:15 | 60 s)*

**Lo que dices:**  
«La investigación es aplicada, cuantitativa, explicativa y con diseño pre-experimental de pre-test y post-test en un solo grupo (G: O1 → X → O2). De una población de 1 949 estudiantes de la FIIS (DIRCE, 2026), G*Power estimó un mínimo de 34 participantes para un tamaño del efecto medio dz = 0,5, significancia 0,05 y potencia 0,80. Convocamos a 40 estudiantes y los 40 completaron ambas mediciones, sin pérdidas en el emparejamiento.  
El cuestionario de 16 ítems fue validado por juicio de experta —una nutricionista del Hospital PNP—, obteniendo una V de Aiken promedio de 0,85 en claridad, 0,96 en relevancia y 1,00 en pertinencia tras reformular 9 ítems. En el pre-test el alfa de Cronbach fue 0,830 en el cuestionario completo (0,751 en Y1, 0,774 en Y2 y 0,588 en Y3). Como evaluación complementaria de usabilidad aplicamos la escala SUS. Todo el tratamiento de datos cumple la Ley N.° 29733 mediante códigos anónimos y cifrado.»

**Para que domines:**
- **Post-test Cronbach:** 0,799 total (`Y1 = 0,671`, `Y2 = 0,692`, `Y3 = 0,683`).
- **Regla de análisis:** Shapiro-Wilk sobre las diferencias (ΔY); si *p* ≥ 0,05 → *t* de Student para muestras relacionadas; si *p* < 0,05 → Wilcoxon.

---

### Diapositiva 10. Desarrollo con Scrum Solo *(7:15 – 8:00 | 45 s)*

**Lo que dices:**  
«Para construir la plataforma empleamos Scrum Solo (Pagotto et al., 2016), una adaptación de Scrum diseñada específicamente para proyectos de un solo desarrollador con el asesor como orientador. Organizamos el desarrollo en seis sprints semanales —un sprint 0 de arquitectura y entorno, más cinco sprints de incremento funcional—, completando las 20 historias de usuario (99 puntos de historia) y 113 pruebas automatizadas en pytest que verifican desde la ecuación de Mifflin-St Jeor hasta el optimizador lineal, los costos y la seguridad.»

**Para que domines:**
- **Por qué Scrum Solo y no Scrum clásico:** Scrum clásico presupone un equipo multidisciplinario con roles separados (Product Owner, Scrum Master, equipo); en una tesis individual, Scrum Solo formaliza la entrega incremental con un solo desarrollador y el asesor en rol de orientador.

---

### Diapositiva 11. Arquitectura de la plataforma *(8:00 – 8:50 | 50 s)*

**Lo que dices:**  
«La arquitectura es cliente-servidor sin contenedores (decisión ADR-002), optimizada para ser mantenida por una sola desarrolladora. En el cliente corre una aplicación web progresiva (PWA) en React y TypeScript, instalable en Android e iOS. El servidor en Ubuntu corre FastAPI en Python 3.12 con PostgreSQL 16 local y el optimizador lineal entero en PuLP con el solver CBC, limitado a 2,5 segundos por resolución.  
Un reto técnico relevante fue que el portal SISAP del MIDAGRI bloquea conexiones desde el extranjero (donde está alojado el VPS). Lo resolvimos con un relevo automático desde una computadora en Lima que extrae los precios cada mañana a las 07:00 y los transfiere de forma segura por SSH con llave al servidor.»

**Para que domines:**
- **Catálogo nutricional:** 49 alimentos de las Tablas peruanas de composición de alimentos (INS, 2017), 90 equivalencias con productos SISAP y 58 preparaciones peruanas completas.
- **Tolerancia a fallos (RNF03):** si algún día el SISAP no responde, el sistema continúa usando los últimos precios válidos y alerta al administrador.

---

### Diapositiva 12. La plataforma en el celular *(8:50 – 9:35 | 45 s)*

**Lo que dices:**  
«Aquí vemos tres pantallas reales de la aplicación operativa en `planalimentario.duckdns.org`. A la izquierda, el plan diario con cuatro comidas peruanas, su aporte calórico y su costo calculado con precios vigentes del mercado. Al centro, la lista de compras semanal agrupada, que compara el costo de comprar en el mercado del barrio frente a los mayoristas de Lima (Santa Anita, Gran Mercado Mayorista o Mercado N.° 2) considerando la distancia al distrito del estudiante. Y a la derecha, la pantalla «Hoy», donde el usuario registra sus comidas cumplidas con un toque y visualiza sus recordatorios «si–entonces».»

**Para que domines:**
- **Cálculo de mercado sugerido (ADR-003):** compara el costo minorista del distrito (distancia 0) contra los tres mayoristas considerando el costo de traslado; sugiere mayorista solo cuando el ahorro neto supera un umbral mínimo.

---

### Diapositiva 13. Resultado técnico de la optimización *(9:35 – 10:25 | 50 s)*

**Lo que dices:**  
«Evaluamos el motor de optimización en dos escenarios. Primero, con la serie histórica de precios minoristas reales de Lima de 2023: el optimizador generó planes que cumplieron energía, macronutrientes y al menos cinco porciones diarias de frutas y verduras en las 52 de 52 semanas, con un costo diario promedio de S/ 10,05 —un 30,5 % menos que un plan nutricionalmente válido armado sin considerar precios—.  
Segundo, en la operación real durante el estudio con los 40 estudiantes: los 80 planes semanales generados cumplieron al 100 % los requerimientos nutricionales (X1.1) y el presupuesto declarado (X2.1), con un costo diario promedio de S/ 13,15, por debajo del gasto diario mediano de S/ 17,00 que reportaron los participantes.»

**Si el jurado te pregunta aquí:** *«¿Por qué en 2023 costó S/ 10,05 y en el estudio S/ 13,15?»*  
→ Porque la serie 2023 usó un único perfil de control (mujer de 2 050 kcal), mientras que en el estudio real participaron 20 hombres y 20 mujeres con metas calóricas más altas (hasta ~3 050 kcal en perfiles activos), restricciones individuales de alergias/rechazos y precios vigentes de noviembre de 2026.

---

### Diapositiva 14. Resultados: hábitos antes y después *(10:25 – 11:30 | 65 s)*

**Lo que dices:**  
«Estos son los resultados descriptivos de los 40 participantes emparejados tras dos semanas de uso. Las tres dimensiones mejoraron de forma consistente: Y1.1 (consumo de alimentos recomendados) pasó de 39,2 a 57,1 puntos (+17,9), con los mayores avances en pescado, menestras y verduras; Y2.1 (moderación de no recomendados) subió de 37,0 a 56,4 (+19,4), reduciendo sobre todo productos con octógonos, golosinas y frituras, aunque conductas arraigadas como añadir azúcar o sal cambiaron más lentamente; y Y3.1 (prácticas de alimentación) subió de 44,7 a 66,4 (+21,7), liderado por el armado del plato saludable y la regularidad de horarios.  
En global, el puntaje pasó de 39,7 a 59,1 (+19,4 puntos). La adherencia media registrada por el sistema fue de 64,6 % —con 90,0 % de activos en la segunda semana— y la usabilidad en la escala SUS alcanzó 83,1 puntos sobre 100, muy por encima del promedio internacional de 68.»

---

### Diapositiva 15. Prueba de hipótesis y relación F(x) *(11:30 – 12:40 | 70 s)*

**Lo que dices:**  
«Para contrastar las hipótesis, primero verificamos la normalidad de las diferencias (post menos pre) con Shapiro-Wilk: las tres dimensiones resultaron normales (*p* = 0,444 en Y1, *p* = 0,895 en Y2 y *p* = 0,362 en Y3). Por tanto, aplicamos la prueba *t* de Student para muestras relacionadas (confirmando además los resultados con Wilcoxon, donde también se obtuvo *p* < 0,001).  
En las tres hipótesis específicas se rechazó H₀ con diferencias positivas y *p* < 0,001: en HE1, *t*(39) = 8,708 (*d*~z~ = 1,38); en HE2, *t*(39) = 9,036 (*d*~z~ = 1,43); y en HE3, *t*(39) = 10,466 (*d*~z~ = 1,65). Al rechazarse H₀ en las tres dimensiones, se acepta la hipótesis general (en el puntaje global: *t*(39) = 11,074; *p* < 0,001; *d*~z~ = 1,75).  
En cuanto a F(x), la correlación de Spearman confirmó que a mayor adherencia al plan (X3.1), mayor mejora en los hábitos: *rho* = 0,573 en Y1 (*p* < 0,001), *rho* = 0,423 en Y2 (*p* = 0,007), *rho* = 0,574 en Y3 (*p* < 0,001) y *rho* = 0,620 global (*p* < 0,001). Como buena práctica científica, interpretamos la magnitud de estos efectos con cautela por la ausencia de grupo control, el autorreporte y el plazo de dos semanas.»

---

### Diapositiva 16. Conclusiones *(12:40 – 13:45 | 65 s)*

**Lo que dices:**  
«En síntesis, arribamos a cuatro conclusiones centrales:  
Primero, la plataforma mejoró significativamente el consumo de alimentos recomendados (+17,9 puntos; *t*(39) = 8,708; *p* < 0,001).  
Segundo, mejoró significativamente la moderación de alimentos no recomendados (+19,4 puntos; *t*(39) = 9,036; *p* < 0,001).  
Tercero, mejoró significativamente las prácticas de alimentación (+21,7 puntos; *t*(39) = 10,466; *p* < 0,001, interpretado con la reserva del alfa inicial de 0,588), con lo cual se cumple el objetivo general y se acepta la hipótesis general, respaldada por una correlación positiva entre adherencia y mejora (*rho* = 0,620) y una usabilidad SUS de 83,1.  
Y cuarto, se demostró la viabilidad técnica y económica de aprovechar los precios públicos del SISAP para generar menús nutricionalmente completos y asequibles, tanto en la validación histórica de 2023 (S/ 10,05/día; −30,5 %) como en la operación real con los 40 estudiantes (S/ 13,15/día; 100 % de planes válidos y dentro del presupuesto).»

---

### Diapositiva 17. Recomendaciones *(13:45 – 14:35 | 50 s)*

**Lo que dices:**  
«A partir de los alcances y limitaciones del estudio, planteamos cuatro recomendaciones: primero, que un nutricionista revise el catálogo de preparaciones y las reglas antes de abrir la plataforma de forma masiva; segundo, replicar el estudio con un grupo control y durante al menos diez semanas para evaluar la consolidación real del hábito; tercero, incorporar los precios de los comedores universitarios y menús cercanos a la UNI, y complementar el autorreporte con registros dietéticos o fotografías; y cuarto, escalar la plataforma a otras facultades y programas de bienestar universitario, explorando la integración de la actividad física en futuras versiones.»

---

### Diapositiva 18. Cierre *(14:35 – 15:00 | 25 s)*

**Lo que dices:**  
«La plataforma se encuentra en producción y disponible en `https://planalimentario.duckdns.org`. Agradezco nuevamente al jurado y a mi asesor por su tiempo y atención. Quedo a su disposición para responder las preguntas que consideren pertinentes. Muchas gracias.»

---

## Parte 2. Banco maestro de 20 preguntas probables del jurado

### Bloque A. Metodología y validez del estudio

1. **¿Por qué eligió un diseño pre-experimental sin grupo control? ¿No invalida eso atribuir el cambio a la plataforma?**  
   *Respuesta:* El calendario del semestre no permitía reclutar, asignar y seguir un grupo control paralelo. No ocultamos esa limitación: la declaramos explícitamente en los Capítulos I, III y V. Aun así, la correlación positiva significativa entre adherencia medida por el sistema (X3.1) y el cambio en las tres dimensiones (*rho* = 0,620; *p* < 0,001) aporta evidencia interna de que quienes usaron más la plataforma mejoraron más. Para demostrar causalidad estricta recomendamos un estudio cuasiexperimental o ensayo controlado en trabajos futuros.

2. **¿Por qué solo dos semanas de intervención si la literatura dice que un hábito tarda ~66 días?**  
   *Respuesta:* Dos semanas fue el plazo viable dentro del cronograma académico. Por eso diferenciamos con rigor en el Capítulo V entre *cambio inicial en la frecuencia de conductas alimentarias* (que sí es observable en dos semanas) y *automatización consolidada del hábito* (66 días de mediana según Lally et al., 2010), recomendando evaluaciones de al menos 10 semanas.

3. **¿Por qué validó su cuestionario con una sola experta y no con tres o cinco jueces?**  
   *Respuesta:* Por disponibilidad durante la etapa de validación previa al pre-test se contó con una nutricionista del Hospital PNP (Alicia Olga Calderon Paulino). En la Sección 3.5 y 3.7 aclaramos con transparencia que, con una sola jueza, la V de Aiken refleja su valoración individual (1,00 o 0,67) y no acuerdo interjueces, aunque sus observaciones permitieron mejorar la redacción de 9 de los 16 ítems e incluir la referencia visual del plato saludable.

4. **¿Por qué la muestra fue de 40 estudiantes y cómo la calculó?**  
   *Respuesta:* Con G*Power para una prueba *t* de muestras relacionadas (bilateral, α = 0,05, potencia 0,80 y tamaño del efecto medio *d*~z~ = 0,5) el mínimo requerido fue **34** participantes. Considerando el riesgo de abandono en intervenciones digitales (media de 38 % según Wang et al., 2024), convocamos a **40** estudiantes y los 40 completaron ambas mediciones, superando el mínimo requerido.

5. **¿Por qué creó un cuestionario propio en vez de usar uno existente como ECHAES?**  
   *Respuesta:* Cuestionarios validados como ECHAES (35 preguntas, 10 dimensiones) miden factores que esta plataforma no interviene —como actividad física o alimentación emocional—. Diseñamos un cuestionario breve de 16 ítems alineado directamente a las *Guías alimentarias para la población peruana* (MINSA, 2019) y a las tres dimensiones que aborda la plataforma.

6. **¿Por qué el muestreo fue por conveniencia? ¿Puede generalizar los resultados a toda la UNI?**  
   *Respuesta:* No se generalizan a toda la UNI ni a otras universidades, y así está declarado en las limitantes (Sección 1.7 y 3.7). Al ser voluntarios de la FIIS, puede haber sesgo de autoselección hacia estudiantes ya interesados en mejorar su alimentación.

---

### Bloque B. Estadística y resultados

7. **¿Por qué la dimensión Y3 tuvo alfa de Cronbach de 0,588 en el pre-test?**  
   *Respuesta:* Porque Y3 tiene solo cuatro ítems y estos abarcan prácticas cotidianas distintas (desayunar, regularidad de horarios, armado del plato y comida casera), lo cual reduce la consistencia interna en comparación con dimensiones de seis ítems más homogéneos. En el post-test subió a 0,683 y el instrumento completo superó 0,70 en ambas tomas (0,830 y 0,799). Interpretamos Y3 con esa cautela expresa.

8. **¿Por qué los tamaños del efecto (*d*~z~ = 1,38 a 1,65) son mucho más grandes que los del metaanálisis de Vanwinkelen et al. (2026) (*d* = 0,33 a 0,58)?**  
   *Respuesta:* Por dos razones metodológicas: primero, los metaanálisis reportan efectos *entre grupos* frente a un grupo control, mientras que *d*~z~ es un efecto *intragrupo* de medidas repetidas (que divide entre la desviación estándar de las diferencias, menor que la desviación intersujetos); segundo, al ser autorreporte tras dos semanas sin grupo control, puede incorporar efecto de novedad y deseabilidad social. Ambos puntos se discuten en la Sección 5.3.1.

9. **¿Por qué usó *t* de Student y no Wilcoxon?**  
   *Respuesta:* Seguimos estrictamente la regla definida en el Capítulo III: aplicamos Shapiro-Wilk a las diferencias (post − pre) de cada dimensión. Como los tres valores *p* superaron 0,05 (0,444; 0,895 y 0,362), corresponde la prueba *t* para muestras relacionadas. De todos modos, verificamos con Wilcoxon y las tres dimensiones también arrojaron *p* < 0,001.

10. **¿Qué significa exactamente F(x) y por qué no es una hipótesis aparte?**  
    *Respuesta:* A sugerencia de la cátedra se descompuso el sistema en X (componentes de la plataforma), F(x) (procesamiento o vínculo entre uso y cambio) e Y (hábitos). F(x) no se formula como hipótesis independiente porque las hipótesis específicas ya contrastan el efecto sobre Y1, Y2 e Y3; en cambio, se reporta con Spearman entre adherencia (X3.1) y ΔY (*rho* = 0,573; 0,423; 0,574 y 0,620 global) para verificar que el cambio acompaña al uso real.

11. **¿Por qué cuatro participantes no registraron comidas en la semana 2 si sí respondieron el post-test?**  
    *Respuesta:* Porque dejar de registrar comidas en la aplicación (inactividad de 10,0 % en semana 2, inferior al 38 % de abandono promedio reportado por Wang et al., 2024) no impide responder la encuesta final. Mantener a los 40 en el análisis evita sesgar los resultados quedándonos solo con los usuarios más constantes (enfoque conservador).

12. **¿Cómo se interpreta el puntaje SUS de 83,1?**  
    *Respuesta:* La escala SUS va de 0 a 100 y 68 es el promedio de referencia de sistemas evaluados (Sauro y Lewis, 2016). Un puntaje de 83,1 (DE 7,5) corresponde a una usabilidad buena/excelente y es prácticamente igual al 83,4 reportado por Garcia et al. (2021) en jóvenes usuarios de un recomendador de menús con lista de compras.

---

### Bloque C. Ingeniería de software, optimización y SISAP

13. **¿Cómo funciona exactamente el modelo matemático de optimización del menú semanal?**  
    *Respuesta:* Es un modelo de programación lineal entera binaria resuelto con PuLP y el solver CBC. La variable binaria `x[d, t, r, s]` decide si el día `d` en la comida `t` se sirve la preparación `r` en tamaño `s` (0,75; 1,0; 1,25 o 1,5 porciones). Minimiza el costo semanal sujeto a: una comida por turno, energía diaria dentro de ±10 % de la meta (Mifflin-St Jeor × NAF, sin déficit), macronutrientes del IOM (15–25 % proteínas, 20–30 % grasas, 45–60 % carbohidratos), costo diario ≤ presupuesto, ≥ 5 porciones de frutas y verduras, máximo 2 repeticiones por semana y exclusión de alergias y rechazos.

14. **¿Por qué el optimizador no garantiza siempre el óptimo matemático exacto?**  
    *Respuesta:* Para cumplir el requisito no funcional de respuesta rápida en celular (RNF02 < 10 s), el solver tiene un tope de 2,5 segundos por corrida y una tolerancia (`gapRel`) del 1 %. Si no encuentra solución con variedad estricta, relaja repeticiones; y si el presupuesto no alcanza, calcula el presupuesto mínimo factible en vez de entregar un plan nutricionalmente incompleto.

15. **¿Por qué extrae los precios del SISAP desde una PC en Lima y no directamente desde el servidor?**  
    *Respuesta:* Porque el portal del SISAP del MIDAGRI bloquea conexiones TCP originadas fuera del Perú y nuestro VPS de Contabo está en Alemania. La solución de ingeniería (ADR-007) fue un relevo programado en Windows en Lima que ejecuta el módulo independiente `SISAP/` a las 07:00 y transfiere el CSV por SSH con llave al servidor, donde se importa sin duplicados y con bitácora de corridas.

16. **¿Por qué no usó Docker ni microservicios?**  
    *Respuesta:* Conforme a ADR-002, en un desarrollo individual (Scrum Solo) un único servicio FastAPI administrado con `systemd`, proxy `nginx` con HTTPS y PostgreSQL local elimina sobrecarga de memoria y mantenimiento, manteniendo el desacoplamiento a nivel de módulos de software (`SISAP/` es una biblioteca independiente del backend).

17. **¿Por qué el costo promedio en el estudio (S/ 13,15/día) fue mayor que en la prueba de 2023 (S/ 10,05/día)?**  
    *Respuesta:* La prueba de 2023 evaluó un solo perfil de control (mujer sedentaria de 2 050 kcal) con precios de 2023. En la intervención real hubo 20 hombres y 20 mujeres con metas hasta ~3 050 kcal, restricciones de alergias/rechazos y precios reales de noviembre de 2026; aun así, S/ 13,15/día quedó por debajo del gasto diario mediano reportado por los estudiantes (S/ 17,00).

---

### Bloque D. Seguridad clínica, ética y demostración en vivo

18. **¿No es peligroso que un software de ingeniería recomiende dietas sin supervisión médica directa?**  
    *Respuesta:* La plataforma está acotada como herramienta de orientación alimentaria saludable, no de tratamiento médico: (1) cubre el 100 % del gasto energético estimado sin déficit (no busca bajar de peso), (2) aplica el cribado SCOFF y cinco preguntas de condiciones clínicas excluyentes que bloquean el plan y derivan a un profesional, (3) usa fuentes oficiales peruanas (MINSA 2019 e INS 2017), y (4) recomendamos validación del catálogo por un nutricionista antes del uso masivo.

19. **¿Cómo cumple la plataforma con la Ley N.° 29733 de Protección de Datos Personales?**  
    *Respuesta:* Contraseñas con hash seguro, cifrado Fernet en base de datos para campos sensibles (peso, alergias, respuestas del cribado y alertas), transmisión por HTTPS, consentimiento informado versión 2.0 que informa el flujo transfronterizo de datos al servidor en Alemania, separación de roles (solo `investigador` exporta) y exportación CSV anonimizada solo con código (`P0002`–`P0041`).

20. **¿Puede mostrarnos la plataforma funcionando y cómo se descarga la evidencia del estudio?**  
    *Respuesta:* Sí. La plataforma está desplegada en `https://planalimentario.duckdns.org`. Puedo ingresar como usuario para mostrar el plan semanal, la lista de compras con comparación de mercado y el registro de un toque; y también ingresar con la cuenta de investigadora para mostrar el panel «Datos del estudio» con los indicadores X1.1 (100 %), X2.1 (100 %), X3.1 (64,6 %), costo diario promedio (S/ 13,15) y el botón de descarga del CSV anonimizado.

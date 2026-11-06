# Product Backlog: historias de usuario y criterios de aceptación

Fuente de las historias: Anexo 3 de `latex/tesis.tex` (Tabla «Product Backlog»). Plan: 6 sprints de una
semana (sprint 0 + 5). Los casos de prueba CP01–CP09 del Anexo 3 verifican los criterios marcados.
Cada historia es un issue en GitHub con su milestone de sprint.

## HU01 — Registro y consentimiento
- **Historia:** Como usuario, quiero registrarme y aceptar el consentimiento, para usar la plataforma de forma segura.
- **Sprint:** 1 · **Prioridad:** Alta · **Puntos:** 3 · **Requisitos:** RF01, RF02, RNF04
- **Criterios de aceptación:**
  - Me registro con correo y contraseña de al menos 8 caracteres; la contraseña se guarda con hash, nunca en texto plano.
  - No puedo continuar sin aceptar el consentimiento informado; se guarda la versión aceptada y la fecha.
  - Un correo ya registrado muestra un mensaje claro y no crea otra cuenta.
  - Inicio y cierro sesión; las rutas protegidas rechazan solicitudes sin sesión válida.

## HU02 — Cribado inicial
- **Historia:** Como usuario, quiero responder un cribado inicial, para saber si puedo usar la plataforma sin riesgo.
- **Sprint:** 1 · **Prioridad:** Alta · **Puntos:** 3 · **Requisitos:** RF03 · **Prueba:** CP01
- **Criterios de aceptación:**
  - Respondo las 5 preguntas del SCOFF y las condiciones clínicas excluyentes (embarazo o lactancia, enfermedad con dieta terapéutica, tratamiento para bajar de peso, marcapasos).
  - Con SCOFF ≥ 2 o alguna condición excluyente, no se genera plan y veo la recomendación de consultar a un profesional.
  - El resultado del cribado queda registrado con su fecha.

## HU03 — Perfil y presupuesto
- **Historia:** Como usuario, quiero ingresar mis datos y mi presupuesto diario, para recibir un plan a mi medida.
- **Sprint:** 1 · **Prioridad:** Alta · **Puntos:** 5 · **Requisitos:** RF04
- **Criterios de aceptación:**
  - Ingreso edad (18–59), sexo, peso, talla, nivel de actividad, distrito de Lima Metropolitana, presupuesto diario en soles, preferencias y alergias.
  - Los valores fuera de rango se rechazan con un mensaje que indica el rango válido.
  - Si el IMC calculado está fuera de 25,0–39,9, se informa que la plataforma no está dirigida a ese caso.
  - Puedo editar el perfil; los cambios de peso quedan en el historial.

## HU04 — Meta calórica
- **Historia:** Como usuario, quiero conocer mi meta de calorías, para entender en qué se basa mi plan.
- **Sprint:** 1 · **Prioridad:** Alta · **Puntos:** 3 · **Requisitos:** RF05 · **Prueba:** CP02
- **Criterios de aceptación:**
  - Veo mi TMR, GET, meta energética y rangos de macronutrientes con una explicación breve.
  - Mujer, 35 años, 80 kg, 160 cm, sedentaria: TMR 1 464 kcal, GET ≈ 2 050 kcal, meta ≈ 1 550 kcal.
  - La meta nunca baja de 1 200 kcal (mujeres) ni de 1 500 kcal (hombres).

## HU05 — Precios del SISAP automáticos
- **Historia:** Como administrador, quiero que los precios del SISAP se actualicen automáticamente, para que los planes usen precios vigentes.
- **Sprint:** 1 · **Prioridad:** Alta · **Puntos:** 8 · **Requisitos:** RF06, RNF03 · **Prueba:** CP03
- **Criterios de aceptación:**
  - Una tarea programada ejecuta `sisap.api.obtener_precios` una vez al día y guarda los precios con fecha, fuente, mercado y producto, sin duplicar registros ya cargados.
  - Si la extracción falla, se siguen usando los últimos precios válidos, se registra el error y queda visible para el administrador.
  - Cada corrida guarda su fecha, duración, número de registros y errores.

## HU06 — Vínculo SISAP–Tablas INS
- **Historia:** Como administrador, quiero vincular los productos del SISAP con los alimentos de las tablas de composición, para calcular costo y nutrientes.
- **Sprint:** 2 · **Prioridad:** Alta · **Puntos:** 5 · **Requisitos:** RF07
- **Criterios de aceptación:**
  - Existe un diccionario revisado de equivalencias producto SISAP → alimento de las Tablas peruanas, con fracción comestible.
  - Los productos sin vínculo se listan para revisión.
  - El precio de cada alimento se obtiene según ADR-003 (minorista de Lima o estimado desde el mayorista).

## HU07 — Estado de la extracción
- **Historia:** Como administrador, quiero ver el estado de la última extracción, para detectar fallas a tiempo.
- **Sprint:** 2 · **Prioridad:** Media · **Puntos:** 2 · **Requisitos:** RF18
- **Criterios de aceptación:**
  - Veo la fecha, el resultado, el número de registros y los errores de las últimas corridas.
  - Si no hay precios nuevos en más de 2 días, aparece una alerta.

## HU08 — Receta, porciones y costo
- **Historia:** Como usuario, quiero ver la receta, las porciones y el costo de cada plato, para prepararlo.
- **Sprint:** 2 · **Prioridad:** Alta · **Puntos:** 5 · **Requisitos:** RF09
- **Criterios de aceptación:**
  - Cada preparación muestra ingredientes con cantidades, pasos, energía, macronutrientes y costo por porción.
  - El costo se calcula con c_r = Σ q·p/f usando los precios vigentes y se actualiza cuando cambian.
  - El catálogo inicial tiene preparaciones peruanas revisadas por el nutricionista para desayuno, almuerzo, cena y refrigerio.

## HU09 — Plan semanal dentro del presupuesto
- **Historia:** Como usuario, quiero recibir un plan semanal de comidas peruanas dentro de mi presupuesto, para comer sano sin gastar más.
- **Sprint:** 3 · **Prioridad:** Alta · **Puntos:** 13 · **Requisitos:** RF08, RNF02 · **Pruebas:** CP04, CP05
- **Criterios de aceptación:**
  - El plan cumple cada día: energía entre 0,9E y 1,1E, macronutrientes en rango, costo ≤ presupuesto, ≥ 5 porciones de frutas y verduras; cada preparación aparece máximo 2 veces por semana; sin alérgenos ni rechazos.
  - Se genera en menos de 10 segundos.
  - Si el presupuesto no alcanza, se relaja la variedad; si aún no hay solución, se informa el presupuesto mínimo y no se entrega un plan inadecuado.

## HU10 — Lista de compras y mercado sugerido
- **Historia:** Como usuario, quiero saber si me conviene comprar en el mercado de mi zona o en un mercado mayorista, con la lista de compras agrupada por lugar, para ahorrar tiempo y dinero.
- **Sprint:** 3 · **Prioridad:** Alta · **Puntos:** 8 · **Requisitos:** RF10 · **Prueba:** CP06
- **Criterios de aceptación:**
  - La lista suma los ingredientes de la semana con cantidades de compra.
  - Se compara el mercado de la zona con Santa Anita, el Gran Mercado Mayorista y el Mercado N.° 2 según S_k (ADR-003); se sugiere un mayorista solo si el ahorro supera el umbral U.
  - Veo la lista agrupada por lugar de compra, con el costo estimado de cada grupo y el ahorro estimado.

## HU11 — Cambiar un plato
- **Historia:** Como usuario, quiero cambiar un plato que no me gusta por otro equivalente, para no abandonar el plan.
- **Sprint:** 4 · **Prioridad:** Media · **Puntos:** 5 · **Requisitos:** RF11
- **Criterios de aceptación:**
  - Recibo hasta 3 alternativas del mismo tipo de comida con energía dentro de ±10 % y costo que mantiene el día dentro del presupuesto.
  - Al elegir una, el plan y la lista de compras se actualizan; el plato rechazado no vuelve a proponerse.

## HU12 — Comida asociada a un momento de la rutina
- **Historia:** Como usuario, quiero asociar cada comida a un momento de mi rutina, para que comer según el plan se vuelva costumbre.
- **Sprint:** 4 · **Prioridad:** Alta · **Puntos:** 3 · **Requisitos:** RF12
- **Criterios de aceptación:**
  - Para cada comida defino un plan «si [momento], entonces [comida]» eligiendo de opciones o escribiendo el mío.
  - Los recordatorios (HU14) usan ese momento.

## HU13 — Registro de un toque y peso semanal
- **Historia:** Como usuario, quiero registrar con un toque lo que comí y mi peso semanal, para llevar mi seguimiento sin esfuerzo.
- **Sprint:** 4 · **Prioridad:** Alta · **Puntos:** 5 · **Requisitos:** RF13, RNF01
- **Criterios de aceptación:**
  - Marco una comida como cumplida en máximo 2 toques; puedo deshacerlo el mismo día.
  - Registro el peso una vez por semana; se valida contra cambios imposibles (más de 5 kg en una semana pide confirmación).

## HU14 — Recordatorios
- **Historia:** Como usuario, quiero recibir recordatorios en los momentos que elegí, para no olvidar mis comidas.
- **Sprint:** 4 · **Prioridad:** Alta · **Puntos:** 5 · **Requisitos:** RF14
- **Criterios de aceptación:**
  - Recibo notificaciones push en los momentos definidos (HU12) y puedo activarlas, desactivarlas o cambiar su hora.
  - Tras 3 días sin registros recibo un mensaje de reenganche con una acción pequeña.

## HU15 — Progreso, rachas y logros
- **Historia:** Como usuario, quiero ver mi progreso, mis rachas y mis logros, para mantenerme motivado.
- **Sprint:** 4 · **Prioridad:** Alta · **Puntos:** 5 · **Requisitos:** RF15
- **Criterios de aceptación:**
  - Veo la evolución de mi peso, el porcentaje de comidas cumplidas por semana y mi racha actual de días con registro.
  - Obtengo logros al alcanzar hitos definidos (por ejemplo, 7 días seguidos con registro).

## HU16 — Recalibración semanal
- **Historia:** Como usuario, quiero que el plan se ajuste cada semana según lo que pude cumplir, para que sea realista.
- **Sprint:** 5 · **Prioridad:** Alta · **Puntos:** 8 · **Requisitos:** RF16 · **Prueba:** CP07
- **Criterios de aceptación:**
  - Cada semana se calcula A_s = comidas cumplidas / planificadas y se aplica la tabla de reglas del Anexo 3 (A_s ≥ 0,80; 0,50–0,80; < 0,50 dos semanas).
  - La meta se recalcula cada 2 semanas con el último peso registrado.
  - El usuario ve qué cambió y por qué.

## HU17 — Sustituto cuando sube un precio
- **Historia:** Como usuario, quiero que se me proponga un sustituto cuando un alimento sube de precio, para no salirme del presupuesto.
- **Sprint:** 5 · **Prioridad:** Media · **Puntos:** 5 · **Requisitos:** RF11, RF16 · **Prueba:** CP08
- **Criterios de aceptación:**
  - Si un ingrediente sube más de 15 % frente a su precio de la semana anterior, se propone un sustituto del mismo grupo más barato.
  - Con un aumento de 20 % en un ingrediente del plan, la propuesta aparece al generar el plan siguiente.

## HU18 — Alerta por pérdida rápida
- **Historia:** Como usuario, quiero recibir una alerta si bajo de peso demasiado rápido, para cuidar mi salud.
- **Sprint:** 5 · **Prioridad:** Alta · **Puntos:** 3 · **Requisitos:** RF17 · **Prueba:** CP09
- **Criterios de aceptación:**
  - Si pierdo más de 1 kg por semana dos semanas seguidas, recibo una alerta, sube la meta energética y se recomienda consultar a un profesional.
  - Con −1,3 kg/semana durante 2 semanas se activa la alerta.

## HU19 — Exportación anonimizada
- **Historia:** Como investigador, quiero exportar los datos de uso anonimizados, para calcular los indicadores del estudio.
- **Sprint:** 5 · **Prioridad:** Alta · **Puntos:** 3 · **Requisitos:** RF18, RNF07
- **Criterios de aceptación:**
  - Descargo un CSV con un código por participante, sin nombre ni correo, con los datos para F1.1–F2.2.
  - Solo el rol investigador puede exportar.

## HU20 — Instalar como aplicación
- **Historia:** Como usuario, quiero instalar la plataforma en mi teléfono, para acceder a ella rápidamente.
- **Sprint:** 2 · **Prioridad:** Media · **Puntos:** 2 · **Requisitos:** RNF06
- **Criterios de aceptación:**
  - La plataforma cumple los requisitos de instalación de PWA (manifiesto, íconos, service worker) en Android e iOS.
  - Instalada, abre a pantalla completa con el ícono y nombre de la plataforma.

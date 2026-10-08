# Pendientes de la tesis

Generado a partir de las marcas `\pendiente{}` de `latex/tesis.tex` (46 marcas). Los números de línea son aproximados y cambian al editar.

## Requieren acción del autor (no las puede resolver Claude solo)

- Datos de portada pendientes: mención del grado, asesores y ORCID (autor y facultad ya registrados).
- Descargar el informe ENDES 2025 del INEI y actualizar cifras nacionales y de Lima Metropolitana.
- Describir el SISAP y el extractor (URL, mercados, productos, frecuencia, histórico): sale del código en `SISAP/`.
- Confirmar con el asesor: duración de 12 semanas, comité de ética, conducta objetivo del SRBAI.
- Equipos de medición (marca, modelo, calibración) y nutricionista colaborador.
- Probar las apps comerciales para completar la tabla benchmark (celdas [v]).
- Trabajo de campo: validación por expertos, piloto, pre-test, post-test.

## Lista completa por sección

| Sección | Línea | Pendiente |
|---|---|---|
| Resumen | L293 | el resumen se redacta al final, con los resultados del pre-test y post-test. Máximo un párrafo: objetivo, método (diseño, muestra, instrumentos), resultados principales con sus valores y conclusión. |
| Abstract | L301 | traducción del resumen al inglés. |
| Generalidades | L340 | el INEI ya publicó el informe \textit{Perú: Enfermedades no transmisibles y transmisibles, 2025} (ENDES 2025). Descárgalo de la página del INEI y reemplaza las cifras de 2024 por las de 2025, incluida la de Lima Metropolitana (cuadros por ámbito geográfico). |
| Situación actual | L393 | completar el dato de Lima Metropolitana y actualizar las cifras nacionales con la ENDES 2025 (INEI, 2026b); verificar en el anexo estadístico del Panorama regional de la FAO (2025) la cifra exacta y el porcentaje de peruanos que no pueden costear una dieta saludable. |
| Limitaciones de las soluciones existentes | L444 | instalar cada aplicación en su versión vigente, probar sus funciones con una cuenta gratuita y una de pago (si es posible) y completar cada celda con Sí, No o Parcial; registrar la fecha de la verificación. |
| Limitantes espaciales | L569 | confirmar con tu código de extracción qué mercados y distritos cubre el SISAP y con qué frecuencia se actualizan los precios. |
| Precios de los alimentos, extracción web y ubicación | L1162 | describir con precisión, a partir de tu código y del portal: URL, mercados incluidos, productos, unidad de medida, frecuencia de actualización y periodo histórico disponible. |
| Ingeniería de software: la metodología Scrum Solo | L1240 | verificar los nombres de las actividades, participantes y artefactos con el artículo original de Pagotto et al. (2016). |
| Diseño de investigación | L1342 | confirmar con el asesor la duración de doce semanas según el calendario de la tesis; si el plazo y el reclutamiento lo permiten, evaluar un diseño cuasiexperimental con grupo control no equivalente (por ejemplo, un grupo en lista de espera), que fortalecería la validez interna. |
| Población | L1401 | estimar su tamaño con la población de 18 a 59 años de Lima Metropolitana (proyecciones del INEI) y la prevalencia de exceso de peso de la ENDES 2025 para ese ámbito. |
| Instrumentos de medición | L1492 | definir la conducta objetivo con el asesor antes del pre-test y precisar la marca y el modelo de la balanza, el tallímetro, la cinta métrica y el analizador de bioimpedancia. |
| Validez y confiabilidad | L1528 | reportar los valores de V de Aiken, alfa de Cronbach y error técnico de medida obtenidos. |
| Método de análisis de datos | L1559 | ajustar según las herramientas que finalmente se utilicen. |
| Aspectos éticos | L1581 | consultar con el asesor si el protocolo debe someterse a un comité de ética en investigación de la universidad, dado que el estudio involucra a personas y datos de salud. |
| Desarrollo del trabajo de investigación | L1630 | ajustar los nombres de los componentes y las tecnologías al código efectivamente desarrollado. |
| Análisis y discusión de resultados | L1639 | este capítulo se completa con los datos del pre-test, el post-test y los registros de uso. Las tablas muestran la estructura prevista. |
| Resultados descriptivos | L1643 | tabla de características de la muestra y tabla de indicadores de la VI. |
| Índice de masa corporal (Y1) | L1665 | interpretar la tabla; presentar la distribución de la clasificación del IMC antes y después, el cambio de peso en kilogramos y el porcentaje de participantes que redujo al menos el 3\,\% y el 5\,\% de su peso inicial. |
| Circunferencia de cintura (Y2) | L1687 | interpretar y presentar, por sexo, la proporción de participantes en cada categoría de riesgo (Tabla~\ref{tab:cintura}) antes y después. |
| Prueba de hipótesis | L1787 | redactar la decisión. |
| Interpretación de los hallazgos principales | L1793 | interpretar la magnitud de los cambios (no solo su significancia), compararla con los umbrales de beneficio clínico del 3\,\% y el 5\,\% de pérdida de peso, y relacionarla con la adherencia, la automaticidad y los componentes de la plataforma que más se usaron. |
| Relación con los antecedentes investigativos | L1797 | contrastar los resultados con Antoun et al. (2022), Bernabe-Ortiz et al. (2020), Germino et al. (2023), Wang et al. (2024) y los demás estudios incluidos en la matriz de comparación; contrastar la automaticidad alcanzada con Lally et al. (2010). |
| Implicaciones prácticas y teóricas | L1801 | implicaciones para el uso de datos públicos de precios en salud, para el diseño de herramientas que favorezcan la adopción de hábitos y para la práctica nutricional. |
| Conclusiones | L1808 | redactar una conclusión por objetivo, en el mismo orden, con el dato que la sustenta. |
| Recomendaciones | L1825 | añadir recomendaciones derivadas de los resultados. |
| Referencias bibliográficas | L1888 | verificar el título exacto, el DOI y la cifra de personas que no pueden costear una dieta saludable en el Perú. |
| Referencias bibliográficas | L1920 | verificar el título exacto del informe. |
| Referencias bibliográficas | L1952 | agregar la URL del portal y la fecha de consulta. |
| Referencias bibliográficas | L1966 | verificar el DOI en IEEE Xplore. |
| Anexo 3: Desarrollo del trabajo de investigación | L2164 | ajustar las tecnologías, los nombres y las fechas al proyecto real; incorporar diagramas exportados de tu herramienta de modelado si el asesor los solicita. |
| 2.2 Tecnologías | L2336 | reemplazar las opciones entre corchetes por las tecnologías que usas o vas a usar. |
| 2.3 Modelo de datos | L2340 | incluir el diagrama entidad-relación. |
| 3.2 Aplicación de Scrum Solo en el proyecto | L2390 | verificar la terminología con el artículo original de Pagotto et al. (2016). |
| 3.3 Planificación de los sprints | L2425 | completar las fechas y, al cierre de cada sprint, registrar las historias terminadas y las observaciones del orientador. |
| 4.1 Perfil, cribado y cálculo de requerimientos | L2444 | validar estos parámetros con el nutricionista colaborador. |
| 4.2 Módulo de precios basado en el SISAP | L2451 | describir aquí tu extractor: método, frecuencia, campos obtenidos y manejo de errores. |
| 4.4 Componentes para la adopción de hábitos | L2548 | validar los umbrales con el nutricionista colaborador. |
| 5.2 Casos de prueba | L2596 | completar el estado (aprobado o fallido) tras ejecutar cada caso. |
| 5.3 Verificación de los planes generados | L2600 | reportar los resultados. |
| 5.4 Evaluación de los requisitos no funcionales | L2604 | reportar, para cada requisito de la Tabla~\ref{tab:rnf}, el valor medido (por ejemplo, el tiempo de generación del plan) y si cumple. |
| 4.2 Ficha antropométrica (indicadores Y1, Y2 e Y3) | L2643 | registrar la marca, el modelo y la fecha de calibración de cada equipo. |
| 4.6 Ficha de validación por juicio de expertos | L2735 | diseñar la ficha en el formato que exija la facultad. |
| 4.7 Consentimiento informado | L2739 | redactar el documento completo. |
| 4.7 Consentimiento informado | L2741 | adjuntar la versión en español empleada. |
| Anexo 5: Pantallas del software | L2749 | insertar capturas de pantalla de la versión final de la plataforma, cada una como figura con título y una breve descripción. Pantallas sugeridas: |

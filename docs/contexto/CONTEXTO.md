# Contexto del proyecto (traspaso desde Claude, 8 de octubre de 2026)

Este documento resume lo decidido en la conversación en la que se construyó la tesis, para continuar el trabajo sin perder el porqué de cada decisión.

## 1. Datos generales

- **Universidad:** Universidad Nacional de Ingeniería (UNI), Lima. Facultad de Ingeniería Industrial y de Sistemas (FIIS). Grado de bachiller en Ingeniería de Sistemas (en el plan de tesis: título de Ingeniero de Sistemas).
- **Autor:** Milagros Valeria Fretel Calderon. Cuenta con un extractor propio de precios del SISAP (carpeta `SISAP/`).
- **Título:** Plataforma digital integral de orientación alimentaria personalizada enfocada en la adopción de hábitos saludables para reducir el exceso de peso en adultos de Lima Metropolitana, 2026.

## 2. Variables, dimensiones e indicadores (versión vigente)

Observación del profesor (noviembre de 2026): diferenciar X, F(x) e Y. La plataforma **sigue siendo la variable
independiente** en todo el documento; solo en la operacionalización se la presenta como un sistema, Y = F(X):
X son las entradas que recibe y F(x) su procesamiento. Cada componente tiene tres dimensiones.

| Variable | Componente | Dimensión | Indicador |
|---|---|---|---|
| **VI:** plataforma digital integral de orientación alimentaria personalizada enfocada en la adopción de hábitos saludables | X. Entradas | X1. Perfil del usuario | X1.1 requerimiento energético diario (kcal/día) |
| | | X2. Presupuesto y ubicación | X2.1 presupuesto diario declarado (S/); X2.2 distritos de residencia (número) |
| | | X3. Precios de mercado | X3.1 % de alimentos del catálogo con precio vigente |
| | F(x). Procesamiento | F1. Personalización del plan alimentario | F1.1 % de planes que cumplen la meta energética ±10 % y los macronutrientes; F1.2 % de planes dentro del presupuesto; F1.3 costo diario medio del plan (S/) |
| | | F2. Adopción de hábitos saludables | F2.1 % de comidas registradas como cumplidas; F2.2 % de usuarios activos en la semana 10; F2.3 automaticidad SRBAI (1–7); F2.4 puntaje de hábitos alimentarios (0–100) |
| | | F3. Usabilidad | F3.1 Usabilidad percibida, SUS (0–100) |
| **VD (Y):** exceso de peso | Y = F(X). Resultado | Y1. Masa corporal | Y1.1 IMC (kg/m²) |
| | | Y2. Adiposidad abdominal | Y2.1 Circunferencia de cintura (cm) |
| | | Y3. Composición corporal | Y3.1 Porcentaje de grasa corporal (bioimpedancia) |

En el código y en la base de datos las columnas conservan sus nombres internos (`x1_1_pct`, `x2_1_pct`…), que
corresponden a F1.1, F2.1, etc. Cada indicador tiene su propia población, muestra, técnica e instrumento (Tablas
«Población y muestra de cada indicador» y «Técnica e instrumento de cada indicador» del Capítulo III).

Cada indicador es una columna de la base de datos del estudio (`datos/`). Los casos de prueba aprobados ya no son un
indicador: se reportan como verificación del software en el Capítulo IV.

Problemas, objetivos e hipótesis siguen la regla del asesor descrita en `CLAUDE.md`; la matriz de consistencia (Anexo 2) muestra la correspondencia fila por fila.

## 3. Método

- Aplicada, cuantitativa, explicativa; **pre-experimental con pre-test y post-test** (G: O1 X O2).
- **10 semanas** de intervención (19 de octubre al 27 de diciembre de 2026); pre-test el 16 y 17 de octubre y post-test del 28 al 30 de diciembre. Sprints del 4 de septiembre al 15 de octubre; implantación del 16 al 22 de octubre, en paralelo con el inicio.
- Población: aproximadamente 4 150 000 adultos de 18 a 59 años con exceso de peso (IMC 25,0–39,9) de Lima Metropolitana en 2026 (proyección INEI 2025 × prevalencia ENDES 67,2 %; la fuente no separa 15–17 años, se supuso distribución uniforme en 15–39). La oración de la población va sin cita y con la cifra (pedido del profesor). **Muestra: 43** (34 por t pareada, dz = 0,5, α = 0,05 bilateral, potencia 0,80, + 20 % de pérdida). Muestreo por conveniencia. Contraste unilateral.
- Exclusión: embarazo/lactancia, enfermedad con dieta terapéutica, marcapasos (bioimpedancia), SCOFF ≥ 2, otro programa de pérdida de peso.
- Instrumentos: ficha antropométrica (balanza, tallímetro, cinta, analizador de bioimpedancia), cuestionario de hábitos alimentarios (16 ítems, propio, validar con V de Aiken y alfa), SRBAI, SUS, registros del sistema, SCOFF.
- Análisis: Shapiro-Wilk → t pareada o Wilcoxon; tamaño del efecto; % que pierde ≥ 3 % y ≥ 5 %; Spearman adherencia–ΔIMC.

## 4. Decisiones tomadas y su motivo

| Decisión | Motivo |
|---|---|
| Solo alimentación; se quitó la actividad física | Pedido del autor para acotar la tesis. |
| VD = exceso de peso (antes era «adopción de hábitos») | Pedido del autor: «el problema debe ser el exceso de peso de adultos de Lima tal cual»; la adopción de hábitos pasó a la VI. |
| Indicadores IMC, cintura y % de grasa | Dimensiones estándar del exceso de peso; la literatura reporta poco cintura y grasa (brecha empírica). |
| Scrum Solo | Tesis personal: un solo desarrollador con el asesor como orientador. |
| Sin «Justificación metodológica» | Pedido del autor. |
| La propuesta no va en «Generalidades» | Pedido del autor; se describe en el marco teórico (VI) y en el Capítulo IV. |
| Problema descrito con cifras | Pedido del autor; tabla «Indicadores cuantitativos del problema». |
| Marco teórico organizado por VD y luego VI, cubriendo cada dimensión y componente | Pedido del autor. |
| Estadísticas actualizadas | OMS (dic. 2025), ENDES 2024 (INEI, 2025), INS (2026), INEI TIC IV trim. 2025, PMA-CEPAL-MINSA (2022). La ENDES 2025 ya existe (INEI, 2026b) pero no se pudo leer: pendiente reemplazar cifras. |

## 5. Antecedentes (estado: completos)

- Búsqueda del 5 de octubre de 2026 en Scopus, WoS, PubMed, IEEE, SciELO, LILACS y ALICIA con **6 consultas** (se usó la versión anterior de la guía; Q4 de actividad física se depuró con EC5).
- 10 607 registros → 5 841 únicos → 4 323 excluidos (reglas de palabras clave + revisión manual en español) → 1 518 → 823 con línea → 79 resúmenes → 34 elegibles → **33 incluidos** (1 sin texto completo: Zhao et al., 2026).
- Líneas: L1 intervenciones digitales y peso (10), L2 recomendación y planificación de menús (5), L3 adopción de hábitos y adherencia (6), L4 precios y asequibilidad (6), L5 Perú y América Latina (6, incluye 2 tesis nacionales).
- Datos de cada estudio en `docs/antecedentes/extracciones/<id>.json` (extraídos del texto completo con número de página; incluyen inconsistencias detectadas en cada paper en el campo `verificacion`).
- La tesis tiene 4 gráficas pgfplots en antecedentes: diferencias de peso con IC95 %, estrategias de compromiso (Vasiloglou), asequibilidad por percentil (Yoshioka, Cali/SIPSA) y cobertura de componentes.
- Antecedentes más cercanos a la plataforma: Hu et al. (2021, Foodsmart), Germino et al. (2023, programación lineal con API de precios), Cohen et al. (2023, menús de bajo costo con entrega), Taylor et al. (2023, scraping de precios con ubicación), Garcia et al. (2021, Virtual Dietitian), Ponte-Isminio et al. (2025, app web IA en Lima), Veramendi Veramendi (2023, app con Scrum en Lima).

## 6. Estado por capítulo

| Parte | Estado |
|---|---|
| Portada, preliminares | Faltan datos personales, facultad, asesores, ORCID. |
| Cap. I | Completo salvo cifras ENDES 2025 / Lima Metropolitana y verificación de apps comerciales (tabla benchmark con [v]). |
| Antecedentes | Completos (33 estudios). |
| Cap. II | Completo; falta describir el SISAP con datos de tu extractor. |
| Cap. III | Completo; faltan equipos, conducta objetivo SRBAI, población estimada. |
| Cap. IV | Redactado como propuesta; actualizar con lo que realmente se construya. |
| Cap. V, conclusiones | Estructura lista; se llenan tras el trabajo de campo. |
| Anexos 1–2 | Completos. Anexo 3: requisitos, backlog, Scrum Solo, sprints, modelo LP, reglas; falta stack real y diagramas. Anexo 4: instrumentos (consentimiento por redactar). Anexo 5: capturas por insertar. |

## 7. Preferencias del autor

- Prefiere que se desarrolle todo lo posible y que se le indique concretamente lo que solo él puede hacer (buscar, descargar, medir).
- Quiere estadísticas recientes, problema cuantificado y redacción que no parezca generada.
- Gráficas en TikZ/pgfplots, adaptadas de las fuentes y citadas como «Adaptado de…».

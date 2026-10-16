# Cómo se elaboró la tesis: herramientas, procesos y funcionamiento

Este documento explica, a fondo, con qué se hizo cada parte de la tesis y cómo funciona la plataforma. Está
ordenado como el trabajo: investigación, documento, software, datos, verificación y despliegue.

---

## 1. Investigación bibliográfica (Capítulo I, antecedentes)

**Objetivo:** conocer el estado del arte con un procedimiento que cualquiera pueda repetir.

| Paso | Qué se hizo | Herramienta o archivo |
|---|---|---|
| Estrategia | Ecuaciones de búsqueda por línea de investigación (L1 a L5), con términos en inglés y español, y filtro de años 2021–2026 | `docs/antecedentes/guia_busqueda.md` |
| Búsqueda | Siete bases: Scopus, Web of Science, PubMed/MEDLINE, IEEE Xplore, SciELO, LILACS y ALICIA (CONCYTEC); se hizo el 5 de octubre de 2026 | Exportaciones de cada base |
| Unificación | 10 607 registros en una sola base; se eliminaron 4 766 duplicados por DOI o título normalizado: quedaron 5 841 | `registro_busqueda.xlsx` |
| Cribado | Criterios de exclusión aplicados con reglas de palabras clave sobre título, resumen y tipo de documento; revisión manual de los registros en español; clasificación por línea; lectura de títulos (79 preseleccionados) y de resúmenes (34 elegibles) | `cribado_antecedentes.xlsx` |
| Extracción | Texto completo de los 33 estudios incluidos: país, muestra, intervención, componentes, resultados con su página y limitaciones | `docs/antecedentes/extracciones/*.json` (una ficha por estudio) |
| Síntesis | Matriz de comparación (componentes cubiertos: orientación, hábitos, precio, ubicación), síntesis por línea y tabla de brechas | Capítulo I, Figura de cobertura y Tabla de brechas |

El procedimiento toma como referencia las etapas de PRISMA 2020, sin ser una revisión sistemática formal.
Todas las cifras de los antecedentes salen de las fichas JSON, nunca de memoria.

**Estadísticas de contexto:** se usaron siempre las fuentes oficiales más recientes, descargadas y leídas del
documento original: ENDES 2025 (INEI, 2026b) para el sobrepeso, la obesidad y el consumo de frutas y
verduras; el informe técnico del INS para los adultos de 30 a 59 años; el Panorama de la FAO para la
asequibilidad de la dieta; y las TIC en los hogares (INEI, 2026a) para el uso de internet y del celular.

---

## 2. Documento de la tesis

| Elemento | Herramienta | Detalle |
|---|---|---|
| Redacción | LaTeX (pdfLaTeX) | Un solo archivo, `latex/tesis.tex`, compatible con Overleaf |
| Compilación local | MiKTeX y `latexmk -pdf` | Tres pasadas automáticas para índices y referencias cruzadas |
| Idioma y tipografía | `babel` (español), `helvet` (Arial) | Tablas y figuras con la numeración del índice oficial del asesor |
| Tablas largas | `longtable` | Operacionalización, matriz de consistencia, backlog, casos de prueba |
| Figuras | TikZ y `pgfplots` | Árbol de problemas, flujo de selección, gráficos de barras, arquitectura, componentes, despliegue, casos de uso, modelo entidad-relación y diagramas de secuencia, todos dibujados en código |
| Pantallas | `subcaption` y capturas PNG | Anexo 5 |
| Referencias | APA 7, escritas a mano en el entorno `referenciasapa` | Sin BibTeX, a pedido del formato de la facultad |
| Marcas de trabajo | Macro `\pendiente{}` | Texto gris para lo que falta; el avance las oculta |
| Avance | `latex/generar_avance.py` | Copia `tesis.tex` en `tesis_avance.tex` y comenta, sin borrar, los Capítulos V y VI, el resumen, los pendientes y los datos de portada que faltan |
| Plan de tesis | `latex/plan_tesis.tex` | Formato de la plantilla de plan de tesis de la UNI |

**Estructura de la formulación (regla del asesor):** título = VI + «para reducir el» + VD + unidad + lugar +
año; de la VD nacen dimensiones y de cada dimensión un indicador; problemas específicos = VI + «reduce» +
indicador; objetivos = «Determinar» + problema; hipótesis = VI + «reduce significativamente» + VD o
indicador. Cualquier cambio se aplica a la vez en los Capítulos I, III y V y en los Anexos 1 y 2.

---

## 3. Metodología del software: Scrum Solo

Se siguió Scrum Solo (Pagotto et al., 2016), verificado con el artículo original:

- **Actividades:** requisitos (sprint 0), sprint (uno por semana), entrega o implantación, y gestión.
- **Actores:** *Product Owner* (los adultos con exceso de peso, representados por la autora), desarrollador
  individual (la autora), orientador (el asesor) y grupo de validación (cinco usuarios piloto). Un
  nutricionista colaborador revisa las reglas de cálculo y el catálogo.
- **Artefactos:** alcance (`docs/proyecto/ALCANCE.md`), *Product Backlog* (18 requisitos funcionales, 7 no
  funcionales y 20 historias de usuario, 99 puntos), prototipo del software (Anexo 5), *Sprint Backlog*,
  planta de desarrollo (diagramas del Anexo 3), producto, acta de validación y repositorio del proceso.

| Sprint | Fechas (2026) | Historias | Qué se construyó |
|---|---|---|---|
| 0 | 4–10 sep | — | Alcance, backlog, arquitectura, repositorio, integración continua, extractor como módulo, pruebas del caso de control |
| 1 | 11–17 sep | HU01–HU05 | Registro con consentimiento, cribado, perfil, meta energética, extracción diaria de precios |
| 2 | 18–24 sep | HU06–HU08, HU20 | Vínculo SISAP–alimentos, panel de precios, catálogo con costo, aplicación instalable |
| 3 | 25 sep–1 oct | HU09–HU10 | Motor de optimización, lista de compras y mercado sugerido |
| 4 | 2–8 oct | HU11–HU15 | Cambio de platos, rutina «si–entonces», registro de un toque, recordatorios, rachas y logros |
| 5 | 9–15 oct | HU16–HU19 | Recalibración semanal, sustitución por precio, alertas, exportación anonimizada, cifrado |
| Implantación | 16–22 oct | — | Despliegue y uso por el grupo de validación, en paralelo con el pre-test (16 y 17 oct) y la primera semana de la intervención |

**Gestión con GitHub:** una *issue* por historia de usuario, un *milestone* por sprint y cada cambio del
código vinculado a su historia. Las decisiones de arquitectura quedaron como ADR en `docs/decisiones/`
(ADR-001 a ADR-006) y el registro de cada sprint, en `docs/proyecto/SPRINTS.md`.

---

## 4. Arquitectura y tecnologías

La plataforma es **cliente-servidor**: una aplicación web progresiva en el teléfono y un servidor en Python
con una base de datos relacional.

| Capa | Tecnología | Para qué |
|---|---|---|
| Cliente | React 19, TypeScript, Vite y React Router | Pantallas de la aplicación |
| Aplicación instalable | `vite-plugin-pwa` (Workbox) | Se instala como app desde el navegador y funciona sin conexión para lo ya cargado |
| Diseño | CSS propio, íconos Lucide, fuentes Fraunces y Plus Jakarta Sans (Fontsource) | Sistema visual cálido y accesible |
| API | FastAPI con Pydantic | Servicios REST, validación de datos y documentación automática |
| Datos | SQLAlchemy 2 y Alembic | Modelo de 22 tablas y migraciones versionadas; SQLite en desarrollo, PostgreSQL en producción |
| Optimización | PuLP con el solver CBC | Programación lineal entera para el plan semanal |
| Precios | Paquete `SISAP/` (httpx, requests, BeautifulSoup, pandas) | Extractor propio del portal del SISAP, independiente del servidor |
| Tareas programadas | APScheduler | Extracción diaria (06:00), recordatorios cada minuto, planes semanales (05:00) |
| Notificaciones | Web Push con claves VAPID (`pywebpush`) y un *service worker* | Recordatorios sin servicios pagados |
| Seguridad | argon2 (contraseñas), JWT (sesiones), Fernet de `cryptography` (cifrado) | RNF04 y Ley N.º 29733 |
| Despliegue | Render, región Virginia (EE. UU.): un servicio web de Python sin contenedores y PostgreSQL administrado | Un solo proceso entrega la app, la API y las tareas |
| Calidad | pytest, ESLint, TypeScript estricto y GitHub Actions | Integración continua en cada cambio |

El servidor se organiza en capas: los **routers** reciben las solicitudes y comprueban la sesión y el rol;
los **servicios** implementan las reglas de cada historia; los **cálculos** (requerimientos y optimizador) no
dependen de la base y se prueban aparte; y el **acceso a datos** cifra los datos de salud antes de guardarlos.

---

## 5. Cómo funciona la plataforma, módulo por módulo

### 5.1 Registro, consentimiento y cribado (HU01, HU02)
La persona crea su cuenta solo si acepta el consentimiento informado, que se guarda con su versión. Luego
responde el **SCOFF** (cinco preguntas sobre trastornos alimentarios) y las condiciones de exclusión
(embarazo, enfermedad con dieta terapéutica, marcapasos, otro programa). Con dos o más respuestas positivas
en el SCOFF o una condición excluyente, la plataforma no genera planes y recomienda consultar a un profesional.

### 5.2 Perfil y meta energética (HU03, HU04)
Con edad, sexo, peso, talla, actividad, distrito, presupuesto, alergias y preferencias:

1. **Tasa metabólica en reposo** (Mifflin-St Jeor): 10·peso + 6,25·talla − 5·edad + 5 en hombres, o − 161 en
   mujeres.
2. **Gasto energético total** = TMR × nivel de actividad (1,40 sedentario o ligero; 1,70 activo; 2,00
   vigoroso; se usa el límite inferior de la FAO para no sobrestimar).
3. **Meta** = gasto − 500 kcal, sin bajar de 1 200 kcal (mujeres) o 1 500 kcal (hombres).
4. **Macronutrientes:** proteínas 15–25 %, grasas 20–30 % y carbohidratos 45–60 % de la energía.

Caso de control, probado automáticamente: mujer de 35 años, 80 kg, 160 cm y sedentaria → TMR 1 464 kcal,
gasto 2 050 kcal, meta 1 550 kcal. La meta se recalcula cada 14 días con el último peso.

### 5.3 Precios del SISAP (HU05, HU06, HU07)
Proceso de **extracción, transformación y carga**, cada día a las 06:00:

- **Extracción:** el portal no tiene una API; el extractor reproduce la consulta de su formulario y lee las
  tablas HTML. Trae los precios de los mercados mayoristas de Lima (Santa Anita, Gran Mercado Mayorista,
  Mercado N.º 2 de Frutas y aves vivas), su abastecimiento, y los precios minoristas y mayoristas de 28
  ciudades. Cada consulta tiene 30 segundos de espera y hasta tres reintentos; si una fuente falla, las demás
  siguen.
- **Transformación:** todo se lleva al mismo formato (fecha, fuente, mercado, ciudad, producto, unidad,
  precio). Cada producto del SISAP se vincula con un alimento mediante un diccionario de equivalencias, con
  los kilos por unidad de venta (por ejemplo, una lata de leche de 395 g).
- **Carga:** se guarda sin duplicar producto, mercado y día; si el portal corrige un precio, se actualiza.
- **Imputación:** el precio de un alimento es la mediana del último precio minorista de Lima (máximo 14
  días). Si falta, se estima con el mayorista multiplicado por la razón minorista/mayorista (unos 2,1). Si
  tampoco hay, el alimento queda sin precio y sus platos no entran al plan.

El panel de administración muestra cada corrida, sus errores y los productos aún sin vincular.

### 5.4 Catálogo y costo de las preparaciones (HU08)
Cada preparación tiene ingredientes en gramos comestibles. Su energía y nutrientes salen de la tabla de
composición, y su costo, de los precios vigentes: costo = Σ cantidad × precio por kg ÷ fracción comestible.

### 5.5 Motor del plan semanal (HU09)
Un **modelo de programación lineal entera** elige, para cada comida de los siete días (desayuno, almuerzo,
cena y refrigerio), una preparación y su tamaño (¾, 1, 1¼ o 1½ porciones):

- **Minimiza** el costo, con un pequeño premio por los platos que la persona prefiere.
- **Restricciones:** energía diaria entre 0,9 y 1,1 de la meta; macronutrientes en sus rangos; costo diario
  dentro del presupuesto; al menos cinco porciones de frutas y verduras al día (80 g cada una); cada plato
  como máximo dos veces por semana; sin alérgenos ni platos rechazados.
- Se resuelve con CBC en 2,5 segundos como máximo por intento. Si el presupuesto no alcanza, relaja la
  variedad y, si aún no hay solución, informa el **presupuesto mínimo** en lugar de dar un plan inadecuado.

### 5.6 Lista de compras y dónde comprar (HU10)
Se suman los ingredientes de la semana y se compara el mercado de la zona (precio minorista, distancia cero)
con los tres mayoristas: costo = Σ cantidad × precio + 0,30 S/ por km × distancia desde el distrito. Solo se
sugiere un mayorista si ahorra más de S/ 10 en la semana. Las distancias usan coordenadas de OpenStreetMap.

### 5.7 Adopción de hábitos (HU11 a HU15)
Cada función aplica una técnica de la taxonomía de Michie et al. (2013):

| Función | Técnica de cambio de conducta |
|---|---|
| Cambiar un plato por otro equivalente (±10 % de energía, mismo presupuesto) | Resolución de problemas, sustitución |
| Rutina «si [momento], entonces [comida]» | Planificación de la acción, formación de hábitos |
| Registro de una comida con un toque y del peso semanal | Automonitoreo |
| Recordatorios en la hora elegida | Señales |
| Rachas (con un día comodín por semana), logros y niveles a los 7, 21, 42 y 66 días | Recompensa |
| Resumen semanal y metas graduales | Retroalimentación y establecimiento de metas |
| Recetas paso a paso y lista de compras | Instrucción y reestructuración del entorno |

### 5.8 Recalibración semanal y seguridad (HU16 a HU18)
La **adherencia** de cada semana es comidas cumplidas ÷ planificadas:

- 80 % o más → se mantiene el plan y se propone una meta un poco más exigente.
- Entre 50 % y 80 % → se pregunta qué dificultó cumplirlo (tiempo, costo, gusto u horario) y se da un consejo.
- Menos de 50 % dos semanas seguidas → plan simplificado: menos platos distintos y recetas de hasta 30 minutos.
- Tres días sin registros → mensaje de reenganche.
- Un ingrediente sube más de 15 % → se proponen hasta dos sustitutos más baratos del mismo grupo.
- Pérdida de más de 1 kg por semana dos semanas seguidas → alerta, la meta sube 250 kcal y se recomienda
  consultar a un profesional.

### 5.9 Datos del estudio y privacidad (HU19, RNF04)
- Cada participante tiene un código (P0001…) que lleva a sus mediciones.
- Solo el rol investigador ve los indicadores X1.1 a X2.2 y descarga un CSV anonimizado: una fila por
  participante y semana, sin correo, peso, edad ni distrito.
- El peso, las respuestas del cribado, las alergias y los mensajes de alerta se guardan **cifrados** con una
  clave fuera de la base. Las contraseñas usan argon2 y las sesiones, JWT con control por rol.
- El consentimiento informa que los datos se alojan en Estados Unidos (flujo transfronterizo, Ley N.º 29733).

### 5.10 Diseño de la interfaz
- Paleta cálida (fondo crema, verde salvia, terracota y mostaza), un ícono y color por tipo de comida.
- Tipografías incluidas en la app, que funcionan sin conexión.
- Efectos suaves: tarjetas que se elevan y un halo que sigue al puntero; se desactivan si el usuario prefiere
  reducir el movimiento.
- Accesibilidad WCAG 2.2 nivel AA: contraste del texto de al menos 4,5:1 (calculado para cada combinación),
  foco visible y controles principales de al menos 44 píxeles.

---

## 6. Base de datos del estudio y análisis (Capítulos III y V)

| Pieza | Qué es |
|---|---|
| **Fuentes** | Ficha de datos generales, ficha antropométrica (pre y post), cuestionarios ítem por ítem (hábitos, SRBAI, SUS), registro semanal exportado por la plataforma, validación de expertos y piloto (`datos/estudio/plantillas/`) |
| **Matriz del estudio** | Una fila por participante; cada indicador es una columna (dos si se mide antes y después). Es el equivalente del *dataset* de una tesis de Machine Learning |
| **Construcción** | `construir_matriz.py`: calcula IMC con la talla del pre-test, promedio de cintura (tercera medición si las dos primeras difieren en más de 1 cm), puntajes de los cuestionarios e indicadores de uso |
| **Análisis** | `analizar.py` (pandas y SciPy): descriptivos, Shapiro-Wilk, t de Student o Wilcoxon unilateral, tamaño del efecto (d_z o r), pérdida de 3 % y 5 %, y correlación de Spearman entre adherencia y cambio del IMC |
| **Validación** | `validacion.py`: V de Aiken por ítem (se conservan los de 0,80 o más) y alfa de Cronbach (aceptable desde 0,70) |
| **Datos simulados** | `simular_datos.py`: 43 participantes inventados con supuestos de los antecedentes, para probar todo el flujo; nunca se reportan como resultados |
| **Entregable** | `datos/bd_milagros_fretel.zip`: la matriz en CSV y Excel, con su diccionario |

Los datos reales van a `datos/estudio/privado/`, que no se sube al repositorio, porque son datos de salud.

---

## 7. Verificación

| Prueba | Resultado |
|---|---|
| Pruebas automatizadas (pytest), en cada cambio con GitHub Actions | 130: 111 del servidor, 6 del extractor y 13 del análisis; además, compilación y revisión de estilo de la aplicación |
| Casos de prueba por historia (Anexo 3, sección 5.2) | Criterios de aceptación de cada historia |
| Verificación de 100 perfiles sintéticos con el catálogo sintético y precios reales (`scripts/verificar_planes.py`) | 78 con plan, todos dentro de la energía, los nutrientes y el presupuesto; costo medio S/ 10,01 al día; 21 de los 22 restantes tenían un presupuesto insuficiente y recibieron el mínimo |
| Tiempo de generación del plan (RNF02 < 10 s) | Mediana 2,7 s; máximo 5,7 s |
| Prueba integral | Tres semanas de uso de un participante por la API, de la inscripción a la exportación |
| Capturas del Anexo 5 | Playwright con Microsoft Edge en tamaño de teléfono (390 × 844), sobre un escenario sintético |

---

## 8. Datos de referencia y despliegue

- **Precios:** reales del SISAP; más de 22 000 registros guardados entre septiembre y octubre de 2026.
- **Catálogo:** por ahora sintético (43 alimentos con nutrientes aproximados y 48 preparaciones peruanas,
  `datos/insumos/sintetico/`), con el mismo formato que usarán las Tablas peruanas de composición del INS y
  el catálogo revisado por el nutricionista.
- **Despliegue:** Render, región Virginia; pasos y variables de entorno en `docs/proyecto/DESPLIEGUE.md`.
  En producción el servidor no arranca sin las claves de sesión y de cifrado.

---

## 9. Mapa del repositorio

```
SISAP/            extractor de precios del SISAP (paquete independiente)
app/backend/      servidor: routers, servicios, cálculos, modelos, migraciones, pruebas y scripts
app/frontend/     aplicación web progresiva (React y TypeScript)
datos/            base de datos del estudio, insumos, esquema de la plataforma y análisis
docs/             contexto, antecedentes, decisiones (ADR), proyecto (alcance, sprints, despliegue) y presentaciones
latex/            tesis, avance, plan y vista previa en PDF
```

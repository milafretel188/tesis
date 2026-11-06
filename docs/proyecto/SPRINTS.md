# Registro de sprints (Scrum Solo)

Plan: sprint 0 + 5 sprints de una semana + implantación (Capítulo IV de la tesis). Al cierre de cada
sprint se completa su sección y la Tabla «Registro de los sprints» del Anexo 3.

| Sprint | Fechas planificadas | Historias | Puntos | Estado |
|---|---|---|---|---|
| 0 | 08/10–14/10/2026 | — | — | Hecho; falta la revisión del orientador |
| 1 | 15/10–21/10/2026 | HU01–HU05 | 22 | Hecho (adelantado al 08/10); falta la revisión del orientador |
| 2 | 22/10–28/10/2026 | HU06–HU08, HU20 | 14 | Código hecho; **faltan los datos reales** (Tablas del INS y catálogo) |
| 3 | 29/10–04/11/2026 | HU09, HU10 | 21 | Código hecho; **depende del catálogo real**; μ y U provisionales |
| 4 | 05/11–11/11/2026 | HU11–HU15 | 23 | Código hecho (adelantado al 08/10); falta probar las notificaciones en teléfonos reales y la revisión del orientador |
| 5 | 12/11–18/11/2026 | HU16–HU19 | 19 | Código hecho (adelantado al 08/10); falta elegir el proveedor y desplegar, y la revisión del orientador |
| Implantación | 19/11–25/11/2026 | — | — | Pendiente |

## Sprint 0 — Requisitos y preparación del entorno

- **Inicio:** 08/10/2026

| # | Tarea | Resultado | Estado |
|---|---|---|---|
| 1 | Documento de alcance y criterios de aceptación de HU01–HU20 | `docs/proyecto/ALCANCE.md`, `docs/proyecto/HISTORIAS_USUARIO.md` | Hecho |
| 2 | Tecnologías y arquitectura | `docs/decisiones/ADR-001-stack.md`, `ADR-002-sin-contenedores.md`; Anexo 3, Tabla «Tecnologías» | Hecho |
| 3 | Decisión sobre el mercado sugerido (RF10) con datos reales | `docs/decisiones/ADR-003-mercado-sugerido.md`; RF10, HU10, sección 4.3 y CP06 del Anexo 3 | Hecho |
| 4 | Repositorio: backend, frontend, entorno sin contenedores, CI | `app/backend`, `app/frontend`, `.github/workflows/ci.yml` | Hecho |
| 5 | Extractor como módulo con interfaz | `SISAP/sisap/api.py` (`obtener_precios`), paquete instalable, pruebas | Hecho |
| 6 | Pruebas de los cálculos base (caso de control CP02) | `app/backend/app/calculos/requerimientos.py` y sus pruebas | Hecho |
| 7 | Tablero: issues por historia y milestones por sprint | Issues HU01–HU20 en GitHub | Hecho |
| 8 | Revisión con el orientador | Acta de revisión | Pendiente |

Correcciones al extractor: lectura UTF-8 de `ciudades.json`, `RuntimeError` en lugar de `SystemExit` en
`PescadosScraper` y `OnePL` con el nombre actual de la leche en Lima.

## Sprint 1 — Registro, cribado, perfil, meta y precios (HU01–HU05)

| HU | Qué quedó | Verificación |
|---|---|---|
| HU01 | Registro con consentimiento (versión y fecha), contraseña con hash argon2, sesión JWT, rutas protegidas | 5 pruebas; recorrido en el navegador |
| HU02 | Cribado SCOFF + 5 condiciones; bloquea la meta y el plan y deriva a un profesional | CP01 y 6 pruebas más |
| HU03 | Perfil con validación de rangos, 50 distritos de Lima Metropolitana, aviso de IMC fuera de 25–39,9, historial de peso | 11 pruebas |
| HU04 | TMR, GET, meta y macronutrientes con explicación | CP02: TMR 1 464, GET 2 050, meta 1 550 (pantalla y pruebas) |
| HU05 | Extracción diaria con APScheduler, carga sin duplicados, bitácora, conserva los últimos precios si falla | CP03 y 4 pruebas; corrida real: 13 930 precios en 7 min |

Además: migraciones Alembic (con prueba de que coinciden con los modelos) y CLI de administración.

**Pendientes del sprint 1:**
- Traducción de trabajo del SCOFF: reemplazar por la versión validada en español (Anexo 4).
- Texto del consentimiento: versión `borrador-0.1`; reemplazar por el del Anexo 4.7.
- Cifrado de los datos de salud en reposo (RNF04): se resolverá con el servicio de despliegue (sprint 5).

## Sprint 2 — Vínculo SISAP–Tablas, panel, catálogo con costo y PWA (HU06–HU08, HU20)

| HU | Qué quedó | Verificación |
|---|---|---|
| HU06 | Modelos de alimentos y equivalencias; precio por alimento según ADR-003 (minorista de Lima o estimado desde el mayorista con la razón del mercado); conversión por unidad de venta; lista de productos sin vincular y vinculación desde el panel; importadores CSV | 6 pruebas con datos sintéticos |
| HU07 | Estado de la extracción: última fecha, alerta si pasan más de 2 días o si la última corrida falló, bitácora | 2 pruebas; panel en el navegador con la corrida real |
| HU08 | Costo por porción c_r = Σ q·p/f, nutrientes, porciones de frutas y verduras; pantallas de recetas | 3 pruebas; pantalla revisada con un catálogo de demostración |
| HU20 | Manifiesto con íconos (incluido «maskable»), service worker, metadatos para iPhone | Compilación: manifiesto y service worker generados |

**Bloqueo:** sin las Tablas peruanas de composición ni el catálogo del nutricionista, la plataforma no tiene
recetas reales. Formatos de carga: `docs/proyecto/FORMATOS_DATOS.md`. Además, 259 productos del SISAP
esperan su vínculo con las Tablas.

## Sprint 3 — Plan semanal y mercado sugerido (HU09, HU10)

| HU | Qué quedó | Verificación |
|---|---|---|
| HU09 | Programación lineal entera con PuLP/CBC; tamaños de porción ¾–1½; restricciones (a)–(g) del Anexo 3; variedad relajada si el presupuesto no alcanza; presupuesto mínimo si no hay plan; plan vigente y pantalla por día | CP04 en 4 metas (1 200–2 600 kcal), CP05, variedad relajada, catálogo incompleto, alérgenos; < 10 s |
| HU10 | Lista de compras semanal; comparación zona vs. 3 mayoristas con S_k y umbral U; coordenadas de OpenStreetMap; pantalla agrupada por lugar | CP06 (sugiere mayorista / se queda en la zona); pantalla revisada con demo |

**Pendientes del sprint 3:** validar μ = S/ 0,30 por km y U = S/ 10 semanales; ubicar con precisión Santa
Anita y el Mercado N.° 2 (OpenStreetMap solo dio el centro del distrito); verificar con el catálogo real.

## Sprint 4 — Sostener el plan día a día (HU11–HU15)

Reglas y valores provisionales: `docs/decisiones/ADR-004-reglas-habitos.md`.

| HU | Qué quedó | Verificación |
|---|---|---|
| HU11 | Botón «Cambiar» en cada comida del plan: hasta 3 alternativas con energía ±10 %, el día dentro de 0,9E–1,1E y del presupuesto; el plato rechazado no vuelve a proponerse (tampoco en planes nuevos) y se avisa si aparece otro día | CP10 y 3 pruebas más (datos sintéticos); recorrido en el navegador |
| HU12 | Pantalla «Mi rutina»: momento de cada comida (lista o texto propio), hora y recordatorio | 1 prueba; recorrido en el navegador |
| HU13 | Pantalla «Hoy» (nueva página de inicio): comidas del día ordenadas por la hora de la rutina, «Hecho» con un toque, deshacer el mismo día, comidas de ayer; peso semanal con confirmación de cambios de más de 5 kg por semana | CP11 y 3 pruebas más; recorrido en el navegador |
| HU14 | Web Push con claves VAPID (`python -m app.cli generar-claves-push`), suscripción por dispositivo, recordatorios cada minuto con APScheduler (`PROGRAMAR_RECORDATORIOS=true`), mensaje de reenganche, notificación de prueba; aviso en la pantalla «Hoy» | CP13 y 2 pruebas más con envío simulado; firma y cifrado verificados contra un receptor local; *service worker* compilado con el manejador de notificaciones |
| HU15 | Pantalla «Progreso»: racha con comodín semanal, nivel, comidas cumplidas por semana (A_s), gráfico del peso y 8 logros | CP12 (8 casos de racha) y 2 pruebas más |

Además: fecha y hora de Lima en todo el backend (`app/tiempo.py`), porque el servidor de despliegue
puede estar en UTC.

**Pendientes del sprint 4:**
- Probar la recepción de notificaciones en Android y en un iPhone con la aplicación instalada (requiere
  el despliegue con HTTPS del sprint 5).
- Validar con el nutricionista y el orientador los textos de los mensajes, los hitos de los logros y los
  valores provisionales de ADR-004.

## Sprint 5 — Adaptación del plan y preparación para la intervención (HU16–HU19)

Reglas y valores provisionales: `docs/decisiones/ADR-005-adaptacion-y-datos.md`. Despliegue:
`docs/proyecto/DESPLIEGUE.md`.

| HU | Qué quedó | Verificación |
|---|---|---|
| HU16 | Meta energética guardada con fecha y recalculada cada 14 días; recalibración de la última semana completa con la tabla de reglas (meta gradual, pregunta por la dificultad, plan simplificado); resumen «qué cambió y por qué» en «Hoy» y en «Mi plan»; tarea de madrugada que genera el plan de quien terminó su semana | CP07 y 7 pruebas más (datos sintéticos); recorrido en el navegador |
| HU17 | Alzas de más de 15 % frente al inicio del plan, con hasta 2 sustitutos del mismo grupo más baratos, en la recalibración y en la lista de compras | CP08 (datos sintéticos); recalibración con alza en el navegador |
| HU18 | Alerta por pérdida de más de 1 kg por semana dos semanas seguidas: +250 kcal a la meta, recomendación de consulta, aviso en «Hoy» y por Web Push | CP09 y 3 casos sin alerta; recorrido en el navegador |
| HU19 | Código de participante (P0001) visible en «Mis datos»; indicadores X1.1–X2.2 y alertas en el panel del investigador; CSV anonimizado por participante y semana, solo para el rol investigador | CP14 y 1 prueba más; descarga verificada |

Además:
- **RNF04:** peso, respuestas del cribado, alergias y mensajes de alerta cifrados en la base (Fernet), con
  migración que cifra los datos existentes (CP15).
- **Despliegue:** el backend entrega la aplicación compilada; en producción no arranca sin claves ni con
  SQLite. Falta elegir el proveedor.
- **Pruebas integrales:** recorrido por la API de tres semanas de un participante (registro, plan, registros,
  pesos, recalibración, alerta y exportación).
- **Verificación de planes:** `scripts/verificar_planes.py` (100 perfiles sintéticos; Anexo 3, 5.3).

**Pendientes del sprint 5:**
- Contratar el proveedor elegido (Render), desplegar y probar las notificaciones en teléfonos reales.
- Cargar el catálogo real (con `tiempo_min`) y ejecutar la verificación de los 100 perfiles.
- Validar los valores provisionales de ADR-005 con el nutricionista y el orientador.
- Con el catálogo sintético, las metas de más de unas 2 900 kcal (hombres con actividad vigorosa) no se
  alcanzan con porciones de hasta 1½ y los presupuestos de S/ 8–12 suelen quedar cortos. Revisarlo con el
  catálogo real: quizás hagan falta porciones mayores o un segundo refrigerio.
- Tiempo de generación: hasta 3 resoluciones (2,5 s, 2,5 s y 2 s); con 100 perfiles sintéticos el máximo fue
  7,7 s (RNF02 < 10 s). Medirlo de nuevo en el servidor de despliegue.

## Cierre del sprint 5: diseño de la interfaz y preparación de la implantación (15/10/2026)

Sin historias nuevas (ADR-006):
- **Diseño visual (RNF01):** paleta cálida, tipografías Fraunces y Plus Jakarta Sans servidas desde la
  aplicación, íconos de Lucide, componentes con ícono por comida, anillo de avance en «Hoy», efectos suaves
  al pasar el puntero y contraste de texto ≥ 4,5:1 (WCAG 2.2 AA). Capturas nuevas en el Anexo 5.
- **Catálogo sintético** en `datos/insumos/sintetico` (43 alimentos, 48 preparaciones) con precios reales
  del SISAP: 100 perfiles verificados (Anexo 3, 5.3).
- **Proveedor elegido:** Render, región Virginia; consentimiento `borrador-0.2` con el flujo transfronterizo. *(Reemplazado en noviembre de 2026 por un VPS de Contabo con relevo de precios: ADR-007.)*
- **Correcciones:** hora de las extracciones en UTC en la API, gramos en la lista de compras y tiempo de
  preparación en las recetas.
- Pruebas: 111 del servidor, 6 del extractor y 13 del análisis (130).

## Retrospectiva de los sprints 0–3 (borrador para revisar con el orientador)

- Qué funcionó: separar el extractor con una interfaz clara; pruebas automáticas por cada criterio.
- Qué no funcionó: el desarrollo avanzó más rápido que la llegada de los datos (Tablas, catálogo).
- Qué se cambia: conseguir los datos antes de cerrar los sprints 2 y 3 con el orientador.

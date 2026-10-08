# Registro de sprints (Scrum Solo)

Plan: sprint 0 + 5 sprints de una semana + implantación (Capítulo IV de la tesis). Al cierre de cada
sprint se completa su sección y la Tabla «Registro de los sprints» del Anexo 3.

| Sprint | Fechas planificadas | Historias | Puntos | Estado |
|---|---|---|---|---|
| 0 | 08/10–14/10/2026 | — | — | Hecho; falta la revisión del orientador |
| 1 | 15/10–21/10/2026 | HU01–HU05 | 22 | Hecho (adelantado al 08/10); falta la revisión del orientador |
| 2 | 22/10–28/10/2026 | HU06–HU08, HU20 | 14 | Código hecho; **faltan los datos reales** (Tablas del INS y catálogo) |
| 3 | 29/10–04/11/2026 | HU09, HU10 | 21 | Código hecho; **depende del catálogo real**; μ y U provisionales |
| 4 | 05/11–11/11/2026 | HU11–HU15 | 23 | Pendiente |
| 5 | 12/11–18/11/2026 | HU16–HU19 | 19 | Pendiente |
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

## Retrospectiva de los sprints 0–3 (borrador para revisar con el orientador)

- Qué funcionó: separar el extractor con una interfaz clara; pruebas automáticas por cada criterio.
- Qué no funcionó: el desarrollo avanzó más rápido que la llegada de los datos (Tablas, catálogo).
- Qué se cambia: conseguir los datos antes de cerrar los sprints 2 y 3 con el orientador.

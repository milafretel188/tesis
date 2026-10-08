# Registro de sprints (Scrum Solo)

Plan: sprint 0 + 5 sprints de una semana + implantación (Capítulo IV de la tesis). Al cierre de cada
sprint se completa su sección y la Tabla «Registro de los sprints» del Anexo 3.

| Sprint | Fechas planificadas | Historias | Puntos | Estado |
|---|---|---|---|---|
| 0 | 08/10–14/10/2026 | — | — | En curso |
| 1 | 15/10–21/10/2026 | HU01–HU05 | 22 | Pendiente |
| 2 | 22/10–28/10/2026 | HU06–HU08, HU20 | 14 | Pendiente |
| 3 | 29/10–04/11/2026 | HU09, HU10 | 21 | Pendiente |
| 4 | 05/11–11/11/2026 | HU11–HU15 | 23 | Pendiente |
| 5 | 12/11–18/11/2026 | HU16–HU19 | 19 | Pendiente |
| Implantación | 19/11–25/11/2026 | — | — | Pendiente |

## Sprint 0 — Requisitos y preparación del entorno

- **Inicio:** 08/10/2026
- **Objetivo:** dejar listo todo lo que los sprints 1–5 necesitan para entregar funcionalidades.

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

**Correcciones al extractor hechas en el sprint:** lectura de `ciudades.json` en UTF-8 (nombres como
«Huánuco» salían mal codificados), `PescadosScraper` ya no detiene todo el proceso (`RuntimeError` en
lugar de `SystemExit`) y `OnePL` reconoce el nombre actual de la leche en Lima y ya no sobrescribe la fila
combinada.

**Retrospectiva:** _(completar al cierre)_
- Qué funcionó:
- Qué no funcionó:
- Qué se cambia en el sprint 1:

**Observaciones del orientador:** _(completar en la revisión)_

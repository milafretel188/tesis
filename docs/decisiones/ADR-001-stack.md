# ADR-001. Tecnologías del MVP

- **Estado:** aprobada (sprint 0, 8 de octubre de 2026)
- **Historias afectadas:** todas

## Contexto

El MVP debe funcionar desde el celular (PWA), resolver un modelo de programación lineal entera en
menos de 10 s (RNF02), consumir el extractor `SISAP/`, que ya está en Python, y desarrollarse por una
sola persona en seis sprints de una semana.

## Decisión

| Capa | Tecnología | Motivo |
|---|---|---|
| Cliente | React 19 + Vite + TypeScript, `vite-plugin-pwa` | Una sola base de código para Android e iOS, instalable sin tiendas; Vite compila rápido y no hace falta renderizado en servidor (Next.js no aporta aquí). |
| API | Python 3.12 + FastAPI | Mismo lenguaje que el extractor y el optimizador; validación con Pydantic y documentación automática en `/docs`. |
| Datos | SQLAlchemy 2 + Alembic; SQLite en desarrollo y pruebas, PostgreSQL en el despliegue | Ver ADR-002. Sin PostGIS: con 4 mercados candidatos basta calcular distancias en Python. |
| Optimización | PuLP con el solver CBC | Viene incluido en el paquete, sin instalaciones aparte; suficiente para el tamaño del modelo semanal. |
| Precios | Módulo `SISAP/` instalado como paquete (`sisap.api.obtener_precios`) | Módulo independiente del backend, con interfaz clara (RNF05). |
| Tareas programadas | APScheduler dentro del proceso del backend | Extracción diaria y recalibración semanal sin un servicio aparte (Celery sería excesivo). |
| Notificaciones | Web Push (`pywebpush`) | Recordatorios en la PWA; en iPhone requieren la app instalada (iOS 16.4+). |
| Pruebas e integración continua | pytest, ESLint y GitHub Actions | Pruebas de los cálculos en cada cambio. |
| Gestión | GitHub: issues por historia y milestones por sprint | Trazabilidad HU → código en el mismo repositorio. |

## Consecuencias

- El entorno del backend fija `pandas<3` porque lo exige `SISAP/`.
- El Capítulo IV y el Anexo 3 (Tabla «Tecnologías») de la tesis reflejan esta decisión.

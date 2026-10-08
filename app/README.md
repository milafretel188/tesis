# app/ — MVP de la plataforma

Implementación del MVP descrito en [`docs/contexto/MVP_ESPECIFICACION.md`](../docs/contexto/MVP_ESPECIFICACION.md)
y en el Capítulo IV y el Anexo 3 de [`latex/tesis.tex`](../latex/tesis.tex). Se desarrolla con Scrum Solo
en 6 sprints de una semana; el avance está en [`docs/proyecto/SPRINTS.md`](../docs/proyecto/SPRINTS.md).

```
backend/    API en Python 3.12 + FastAPI (cálculos, planes, precios, hábitos)
frontend/   Aplicación web progresiva en React + Vite + TypeScript
```

Decisiones de diseño: [`docs/decisiones/`](../docs/decisiones/). No se usan contenedores (ADR-002).

## Backend

```bash
cd app/backend
python -m venv .venv
.venv/Scripts/python -m pip install -r requirements-dev.txt   # en Mac/Linux: .venv/bin/python
.venv/Scripts/python -m pytest
.venv/Scripts/python -m alembic upgrade head          # crea o actualiza la base de datos
.venv/Scripts/python -m uvicorn app.main:app --reload
```

Comandos de administración (`app/cli.py`):

```bash
.venv/Scripts/python -m app.cli crear-usuario correo@ejemplo.com admin   # pide la contraseña
.venv/Scripts/python -m app.cli actualizar-precios                       # extracción del SISAP ahora
.venv/Scripts/python -m app.cli importar-alimentos datos/alimentos.csv   # ver docs/proyecto/FORMATOS_DATOS.md
```

`scripts/geocodificar.py` regenera las coordenadas de distritos y mercados (OpenStreetMap) y
`scripts/demo_sintetica.py cargar|borrar` carga un catálogo de demostración sintético solo para revisar
las pantallas en desarrollo.

La API queda en http://localhost:8000 y su documentación en http://localhost:8000/docs. Por defecto usa
SQLite (`dev.db`); para PostgreSQL, copiar `.env.example` a `.env` y cambiar `DATABASE_URL`.
El módulo `SISAP/` se instala en modo editable con las dependencias.

## Frontend

```bash
cd app/frontend
npm ci
npm run dev
```

Abre http://localhost:5173; las llamadas a `/api` se redirigen al backend.

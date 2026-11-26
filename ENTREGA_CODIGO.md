# Entrega del código: plataforma web de planificación de menús con optimización de costos

Tesis: *Plataforma web de planificación de menús con optimización de costos para mejorar los hábitos alimentarios
de estudiantes de la FIIS-UNI, 2026*. Autora: Milagros Valeria Fretel Calderon.

## Plataforma en funcionamiento

- Dirección: https://planalimentario.duckdns.org (si una red institucional bloquea el dominio, usar datos móviles).
- Acceso para el profesor: cuenta con rol **administrador**, entregada por la autora. Permite usar la plataforma y
  ver el panel de precios del SISAP. No da acceso a los datos de los participantes, que solo ve la investigadora
  (consentimiento informado y Ley N.° 29733).

## Contenido

| Carpeta | Contenido |
|---|---|
| `app/backend/` | API en Python 3.12 con FastAPI: requerimientos, optimizador (PuLP/CBC), precios, hábitos y exportación del estudio; 113 pruebas automatizadas en `tests/` |
| `app/frontend/` | Aplicación web progresiva en React, TypeScript y Vite |
| `app/despliegue/` | Scripts de despliegue en el servidor (Ubuntu, nginx, PostgreSQL, sin contenedores) |
| `SISAP/` | Módulo de extracción de precios del Sistema de Abastecimiento y Precios del MIDAGRI |
| `datos/insumos/catalogo/` | Catálogo de 58 preparaciones y 49 alimentos (Tablas peruanas de composición de alimentos) |
| `datos/analisis/` | Análisis del estudio pre/post y experimento de costos con precios reales de 2023 |

## Ejecutar en una computadora

```bash
cd app/backend
python -m venv .venv
.venv/Scripts/python -m pip install -r requirements-dev.txt     # en Linux/Mac: .venv/bin/python
.venv/Scripts/python -m pytest                                  # 113 pruebas
.venv/Scripts/python -m alembic upgrade head
.venv/Scripts/python -m app.cli importar-alimentos ../../datos/insumos/catalogo/alimentos.csv
.venv/Scripts/python -m app.cli importar-equivalencias ../../datos/insumos/catalogo/equivalencias.csv
.venv/Scripts/python -m app.cli importar-preparaciones ../../datos/insumos/catalogo/preparaciones.csv ../../datos/insumos/catalogo/ingredientes.csv
.venv/Scripts/python -m app.cli actualizar-precios              # requiere conexión desde el Perú
.venv/Scripts/python -m uvicorn app.main:app --port 8000

cd ../frontend
npm ci
npm run dev                                                     # http://localhost:5173
```

El detalle de la arquitectura, los requisitos y las historias de usuario está en el Capítulo IV y el Anexo 3 de la
tesis.

# ADR-002. Entorno de desarrollo y despliegue sin contenedores

- **Estado:** aprobada (sprint 0, 8 de octubre de 2026), por pedido de la autora
- **Reemplaza:** la propuesta inicial de usar Docker

## Decisión

No se usa Docker. El entorno se reproduce con:

- **Backend:** entorno virtual de Python (`app/backend/.venv`) y dependencias con rangos de versión en
  `requirements.txt` / `requirements-dev.txt`. El módulo `SISAP/` se instala en modo editable desde ahí.
- **Frontend:** Node 20 y `package-lock.json` (`npm ci` instala exactamente las mismas versiones).
- **Base de datos:** SQLite (archivo `dev.db`) en desarrollo y pruebas, sin instalar nada; PostgreSQL en
  el despliegue. Se cambia con la variable `DATABASE_URL` (ver `.env.example`). El código usa SQLAlchemy
  y no depende de funciones propias de un motor.
- **Integración continua:** GitHub Actions instala lo mismo sobre Ubuntu y ejecuta las pruebas.

## Consecuencias

- Para evitar diferencias entre SQLite y PostgreSQL, las migraciones se escriben con Alembic y no se
  usan tipos exclusivos de PostgreSQL. Antes de la implantación se prueba una vez contra PostgreSQL.
- El despliegue se hará en un servicio que ejecute Python y sirva archivos estáticos directamente
  desde el repositorio (se elige en el sprint 5).

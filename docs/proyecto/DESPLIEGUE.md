# Despliegue de la plataforma (sprint 5)

La plataforma se despliega como **un solo servicio web de Python, sin contenedores** (ADR-002), más una
base de datos **PostgreSQL** administrada. El mismo proceso:

- entrega la aplicación compilada (`app/frontend/dist`) y la API (`/api`), en el mismo dominio y con HTTPS
  del proveedor;
- ejecuta las tareas programadas con APScheduler: extracción diaria del SISAP, recordatorios cada minuto y
  planes semanales de madrugada.

Por eso debe correr **con un solo proceso de uvicorn** (sin `--workers`), siempre encendido: si el servicio
se duerme por inactividad, las tareas programadas no corren.

## Requisitos del servicio

| Requisito | Por qué |
|---|---|
| Python 3.12 y Node 20 en la compilación, sin Docker | ADR-002 |
| Proceso siempre encendido (sin suspensión por inactividad) | Tareas programadas (HU05, HU14, HU16) |
| HTTPS con certificado del proveedor | RNF04; el Web Push solo funciona con HTTPS |
| PostgreSQL administrado con copias de seguridad y cifrado del disco | RNF04, Ley N.º 29733 |
| Variables de entorno secretas | Claves de sesión, de cifrado y VAPID |
| Al menos 1 GB de memoria | pandas (extractor) y el solver CBC |
| Salida a internet hacia el portal del SISAP | Extracción diaria; **verificar que el portal responda desde la región del servidor** |

## Pasos

**Compilación** (desde la raíz del repositorio):

```bash
cd app/frontend && npm ci && npm run build && cd ../backend && pip install -r requirements.txt
```

**Arranque** (desde `app/backend`):

```bash
python -m alembic upgrade head && python -m uvicorn app.main:app --host 0.0.0.0 --port $PORT
```

**Variables de entorno:**

| Variable | Valor |
|---|---|
| `ENTORNO` | `produccion` (el servidor no arranca si falta alguna clave o si la base es SQLite) |
| `DATABASE_URL` | `postgresql+psycopg://usuario:clave@servidor:5432/base` |
| `CLAVE_SECRETA` | 32 caracteres aleatorios o más (firma de las sesiones) |
| `CLAVE_CIFRADO` | `python -m app.cli generar-clave-cifrado`. **Guardar un respaldo fuera del servicio**: sin ella, los datos de salud no se pueden leer |
| `VAPID_CLAVE_PUBLICA`, `VAPID_CLAVE_PRIVADA` | `python -m app.cli generar-claves-push` (las agrega a `.env`; copiarlas al servicio) |
| `VAPID_CONTACTO` | `mailto:` del equipo |
| `PROGRAMAR_EXTRACCION`, `PROGRAMAR_RECORDATORIOS`, `PROGRAMAR_PLANES` | `true` |
| `CORS_ORIGENES` | No hace falta: la aplicación y la API comparten dominio |

**Después del primer arranque:**

1. Crear las cuentas del equipo: `python -m app.cli crear-usuario correo admin` y `… investigador`.
2. Cargar las Tablas, las equivalencias y el catálogo (`docs/proyecto/FORMATOS_DATOS.md`).
3. Ejecutar `python -m app.cli actualizar-precios` y revisar el panel de Administración.
4. Verificar los planes: `python scripts/verificar_planes.py --n 100 --csv verificacion.csv` (Anexo 3, 5.3).
5. Probar las notificaciones en un Android y en un iPhone con la aplicación instalada.

## Proveedor

**Render**, región Virginia (Estados Unidos), elegido para cerrar el diseño del despliegue (octubre de 2026):

| Componente | Servicio |
|---|---|
| Aplicación y API | *Web Service* con entorno nativo de Python (sin Docker), plan de pago con al menos 1 GB de memoria y sin suspensión por inactividad |
| Base de datos | PostgreSQL administrado del mismo proveedor y región, con copias de seguridad |
| Dominio y HTTPS | Subdominio del proveedor con certificado automático (o dominio propio) |

Motivos: ejecuta Python sin contenedores (ADR-002), mantiene el proceso encendido para las tareas
programadas, ofrece PostgreSQL administrado en la misma región y HTTPS automático. Virginia es una de las
regiones del proveedor más cercanas a Lima.

Como el servidor queda fuera del Perú, el consentimiento informado (versión `borrador-0.3` en
`app/referencia.py`) menciona el flujo transfronterizo de los datos personales (Ley N.º 29733). Antes de
contratar, verificar el precio vigente y que el portal del SISAP responda desde la región elegida. Si se
cambia de proveedor, basta con repetir los pasos anteriores: la plataforma no depende de servicios propios
de Render.

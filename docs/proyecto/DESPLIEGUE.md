# Despliegue de la plataforma

La plataforma corre en un **servidor virtual privado (VPS) de Contabo**, centro de datos de Alemania, con
Ubuntu 24.04 (4 núcleos, 8 GB de memoria), **sin contenedores** (ADR-002). Dirección pública:
`https://planalimentario.duckdns.org`. Decisión y motivos: [ADR-007](../decisiones/ADR-007-vps-y-relevo-de-precios.md).

En el mismo servidor:

- **nginx** publica la plataforma con HTTPS (certificado de Let's Encrypt, renovación automática con
  `certbot.timer`) y redirige HTTP a HTTPS;
- **un solo proceso de uvicorn** (servicio `tesis` de systemd, usuario `tesis` sin acceso interactivo) entrega
  la aplicación compilada y la API, y ejecuta con APScheduler los recordatorios (cada minuto) y los planes
  semanales (05:00);
- **PostgreSQL 16** local, con autenticación por usuario del sistema (no hay contraseña de base de datos);
  respaldo diario en `/var/backups/tesis` (14 días).

Seguridad del servidor: acceso solo por SSH con llave (contraseñas desactivadas), cortafuegos `ufw` con
los puertos 22, 80 y 443, `fail2ban` y actualizaciones de seguridad automáticas.

## Relevo de precios del SISAP

El portal del SISAP **no acepta conexiones desde el servidor** (fuera del Perú; la conexión TCP ni siquiera
se establece). Por eso la extracción diaria corre en una computadora en Lima:

1. `app/backend/scripts/relevo_precios.py` extrae con `sisap.api.obtener_precios` (los últimos 10 días);
2. copia el CSV al servidor por SSH, con llave;
3. el servidor lo registra con `python -m app.cli importar-precios`, como una corrida más: sin duplicados,
   corrigiendo los valores que cambiaron y quedando en la bitácora de extracciones (CP03, RNF03).

En el servidor `PROGRAMAR_EXTRACCION=false`. La tarea de Windows se crea una vez con:

```powershell
powershell -ExecutionPolicy Bypass -File app\despliegue\programar_relevo.ps1 -Servidor root@5.183.32.93
```

Corre a las 07:00 o apenas se encienda la computadora si estaba apagada. Registro:
`%USERPROFILE%\relevo_precios.log`. Si un día no llegan precios, la plataforma usa los últimos válidos.

## Instalación inicial (una sola vez, ya hecha)

```bash
ssh tesis-vps 'bash -s planalimentario.duckdns.org' < app/despliegue/instalar_servidor.sh
```

Crea el usuario de servicio, la base, el `.env` con claves aleatorias **generadas en el servidor** (nunca
salen de él), el servicio systemd, nginx con HTTPS y el respaldo diario. Es idempotente.

## Publicar una nueva versión

Desde Git Bash, en la raíz del repositorio, después de hacer commit:

```bash
bash app/despliegue/desplegar.sh
```

Compila la aplicación a partir del último commit, sube el código del servidor y del módulo `sisap`,
instala las dependencias, aplica las migraciones (al arrancar el servicio) y reinicia. El `.env` y el
entorno de Python del servidor se conservan.

## Acceso desde la computadora del equipo

`~/.ssh/config` define el alias `tesis-vps` con la llave `~/.ssh/contabo_tesis` (exclusiva para este
servidor). Comandos útiles:

```bash
ssh tesis-vps 'systemctl status tesis --no-pager'          # estado del servicio
ssh tesis-vps 'journalctl -u tesis -n 100 --no-pager'      # registro reciente
ssh tesis-vps 'ls -lh /var/backups/tesis'                  # respaldos
```

Comandos de administración en el servidor (como el usuario `tesis`):

```bash
ssh -t tesis-vps 'cd /opt/tesis/app/backend && runuser -u tesis -- .venv/bin/python -m app.cli crear-usuario correo@ejemplo.com admin'
```

## Respaldo de la clave de cifrado

`CLAVE_CIFRADO` (en `/opt/tesis/app/backend/.env`) descifra los datos de salud: **sin ella, los respaldos no
sirven**. Guardar una copia fuera del servidor, por ejemplo en un gestor de contraseñas. No subirla al
repositorio ni pegarla en chats.

## Después del primer arranque

1. Crear las cuentas del equipo (`crear-usuario … admin` y `… investigador`).
2. Cargar las Tablas, las equivalencias y el catálogo (`docs/proyecto/FORMATOS_DATOS.md`).
3. Verificar los planes: `python scripts/verificar_planes.py --n 100 --csv verificacion.csv` (Anexo 3, 5.3).
4. Probar las notificaciones en un Android y en un iPhone con la aplicación instalada.

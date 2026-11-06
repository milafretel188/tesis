#!/usr/bin/env bash
# Instalación única del servidor (Ubuntu 24.04), como root:   bash instalar_servidor.sh DOMINIO
# Prepara el usuario de servicio, PostgreSQL, las claves (.env), el servicio systemd, nginx con HTTPS y los
# respaldos diarios. Es idempotente: si algo ya existe, no lo cambia. Las claves se generan aquí y nunca
# salen del servidor.
set -euo pipefail
DOMINIO="${1:?Uso: bash instalar_servidor.sh DOMINIO}"
BASE=/opt/tesis
BACKEND=$BASE/app/backend

# Usuario sin acceso interactivo que ejecuta la aplicación
id tesis &>/dev/null || useradd --system --home-dir "$BASE" --shell /usr/sbin/nologin tesis
mkdir -p "$BACKEND" "$BASE/app/frontend"
chown -R tesis:tesis "$BASE"

# PostgreSQL local con autenticación por usuario del sistema (sin contraseña que guardar)
runuser -u postgres -- psql -tAc "SELECT 1 FROM pg_roles WHERE rolname='tesis'" | grep -q 1 \
  || runuser -u postgres -- createuser tesis
runuser -u postgres -- psql -tAc "SELECT 1 FROM pg_database WHERE datname='plataforma'" | grep -q 1 \
  || runuser -u postgres -- createdb -O tesis -E UTF8 plataforma

# Variables de entorno de producción (solo la primera vez)
if [ ! -f "$BACKEND/.env" ]; then
  umask 077
  cat > "$BACKEND/.env" <<EOF
ENTORNO=produccion
DATABASE_URL=postgresql+psycopg://tesis@/plataforma?host=/var/run/postgresql
CLAVE_SECRETA=$(python3 -c 'import secrets; print(secrets.token_urlsafe(48))')
CLAVE_CIFRADO=$(python3 -c 'import base64, os; print(base64.urlsafe_b64encode(os.urandom(32)).decode())')
# El portal del SISAP no responde desde este servidor: los precios llegan por relevo (scripts/relevo_precios.py)
PROGRAMAR_EXTRACCION=false
PROGRAMAR_RECORDATORIOS=true
PROGRAMAR_PLANES=true
VAPID_CONTACTO=mailto:soporte@$DOMINIO
EOF
  chown tesis:tesis "$BACKEND/.env"
  chmod 600 "$BACKEND/.env"
fi

# Servicio: un solo proceso de uvicorn (las tareas programadas viven dentro de él)
cat > /etc/systemd/system/tesis.service <<EOF
[Unit]
Description=Plataforma de orientación alimentaria (tesis)
After=network-online.target postgresql.service
Wants=network-online.target

[Service]
User=tesis
Group=tesis
WorkingDirectory=$BACKEND
ExecStartPre=$BACKEND/.venv/bin/python -m alembic upgrade head
ExecStart=$BACKEND/.venv/bin/python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --proxy-headers --forwarded-allow-ips=127.0.0.1
Restart=always
RestartSec=5
NoNewPrivileges=true
PrivateTmp=true
ProtectSystem=full
ProtectHome=true

[Install]
WantedBy=multi-user.target
EOF
systemctl daemon-reload
systemctl enable tesis >/dev/null 2>&1

# nginx como proxy inverso; certbot agrega el HTTPS y la redirección
cat > /etc/nginx/sites-available/tesis <<EOF
server {
    listen 80;
    listen [::]:80;
    server_name $DOMINIO;
    client_max_body_size 10m;
    server_tokens off;

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host \$host;
        proxy_set_header X-Real-IP \$remote_addr;
        proxy_set_header X-Forwarded-For \$proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto \$scheme;
        proxy_read_timeout 120s;
    }
}
EOF
ln -sf /etc/nginx/sites-available/tesis /etc/nginx/sites-enabled/tesis
rm -f /etc/nginx/sites-enabled/default
nginx -t -q && systemctl reload nginx
if [ ! -d "/etc/letsencrypt/live/$DOMINIO" ]; then
  certbot --nginx -d "$DOMINIO" --redirect --agree-tos --register-unsafely-without-email -n -q
fi

# Respaldo diario de la base (14 días); los datos de salud ya van cifrados dentro de la base
install -d -m 700 -o postgres -g postgres /var/backups/tesis
cat > /etc/cron.daily/tesis-respaldo <<'EOF'
#!/bin/sh
runuser -u postgres -- pg_dump -Fc plataforma > /var/backups/tesis/plataforma_$(date +%F).dump
chmod 600 /var/backups/tesis/*.dump
find /var/backups/tesis -name '*.dump' -mtime +14 -delete
EOF
chmod 755 /etc/cron.daily/tesis-respaldo

echo "Servidor preparado para $DOMINIO"

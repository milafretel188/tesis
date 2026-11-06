#!/usr/bin/env bash
# Lo ejecuta desplegar.sh en el servidor (como root): instala el código recibido en /tmp y reinicia el servicio.
set -euo pipefail
BASE=/opt/tesis
BACKEND=$BASE/app/backend

# Se reemplaza el código, pero se conservan .env (claves) y .venv (entorno de Python)
rm -rf "$BACKEND/app" "$BACKEND/migraciones" "$BACKEND/scripts" "$BASE/SISAP/sisap" "$BASE/app/frontend/dist"
tar -xf /tmp/tesis_codigo.tar -C "$BASE"
mkdir -p "$BASE/app/frontend" && tar -xf /tmp/tesis_dist.tar -C "$BASE/app/frontend"
chown -R tesis:tesis "$BASE"

cd "$BACKEND"
[ -d .venv ] || runuser -u tesis -- python3 -m venv .venv
runuser -u tesis -- .venv/bin/pip install -q --disable-pip-version-check -r requirements.txt
# Claves VAPID de los recordatorios: se crean una sola vez y quedan solo en .env
grep -q '^VAPID_CLAVE_PRIVADA=' .env || runuser -u tesis -- .venv/bin/python -m app.cli generar-claves-push >/dev/null

systemctl restart tesis
for _ in $(seq 1 30); do
  curl -fs -o /dev/null http://127.0.0.1:8000/ && break
  sleep 1
done
systemctl is-active tesis
curl -fsS -o /dev/null -w "Respuesta local: %{http_code}\n" http://127.0.0.1:8000/
rm -f /tmp/tesis_codigo.tar /tmp/tesis_dist.tar

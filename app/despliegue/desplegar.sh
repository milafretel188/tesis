#!/usr/bin/env bash
# Sube la versión confirmada (último commit) al servidor. Desde Git Bash, en la raíz del repositorio:
#     bash app/despliegue/desplegar.sh
# Requiere el alias «tesis-vps» en ~/.ssh/config (llave SSH, sin contraseñas). Solo sube código del
# repositorio: el .env con las claves vive únicamente en el servidor.
set -euo pipefail
SERVIDOR="${SERVIDOR:-tesis-vps}"
RAIZ="$(git rev-parse --show-toplevel)"
cd "$RAIZ"

if ! git diff --quiet HEAD -- app/backend app/frontend SISAP/sisap; then
  echo "Aviso: hay cambios sin confirmar en app/ o SISAP/; se sube solo el último commit ($(git rev-parse --short HEAD))."
fi

TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT

# Aplicación compilada a partir del último commit
git -c core.autocrlf=false archive --format=tar HEAD app/frontend | tar -xf - -C "$TMP"
(cd "$TMP/app/frontend" && npm ci --silent --no-audit --no-fund && npm run build --silent)
tar -C "$TMP/app/frontend" -cf "$TMP/tesis_dist.tar" dist

# Servidor y módulo de precios, sin la base de desarrollo
git -c core.autocrlf=false archive --format=tar -o "$TMP/tesis_codigo.tar" HEAD app/backend SISAP/sisap SISAP/pyproject.toml \
  ':(exclude)app/backend/dev.db' ':(exclude)app/backend/tests'

scp -q "$TMP/tesis_codigo.tar" "$TMP/tesis_dist.tar" "$SERVIDOR:/tmp/"
ssh "$SERVIDOR" 'bash -s' < app/despliegue/actualizar_en_servidor.sh
echo "Desplegado el commit $(git rev-parse --short HEAD)."

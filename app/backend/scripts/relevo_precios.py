"""Relevo de precios del SISAP (HU05): extrae en un equipo en el Perú y envía los precios al servidor.

El portal del SISAP no acepta conexiones desde el servidor de despliegue (fuera del Perú), así que este
programa se ejecuta a diario en un equipo en Lima con una tarea programada:

    .venv/Scripts/python scripts/relevo_precios.py --servidor root@IP --llave ~/.ssh/llave

1. Extrae los precios de los últimos días con la misma interfaz que usa el servidor (sisap.api).
2. Los guarda en un CSV temporal y lo copia al servidor por SSH (solo con llave, sin contraseñas).
3. En el servidor, «python -m app.cli importar-precios» los registra como una corrida más (RNF03: si algo
   falla, la plataforma sigue usando los últimos precios válidos).
"""
import argparse
import logging
import os
import shlex
import subprocess
import sys
import tempfile
from datetime import timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
# Con pythonw (tarea programada sin ventana) no hay consola: la salida se descarta y queda el registro
for _flujo in ("stdout", "stderr"):
    if getattr(sys, _flujo) is None:
        setattr(sys, _flujo, open(os.devnull, "w", encoding="utf-8"))

from app.servicios.precios import DIAS_VENTANA  # noqa: E402
from app.tiempo import hoy as hoy_lima  # noqa: E402
from sisap.api import ErrorExtraccion, obtener_precios  # noqa: E402

DIR_REMOTO = "/opt/tesis/app/backend"
ARCHIVO_REMOTO = "/tmp/relevo_precios.csv"


def ssh_base(args) -> list[str]:
    return ["-i", str(Path(args.llave).expanduser()), "-o", "IdentitiesOnly=yes",
            "-o", "BatchMode=yes", "-o", "StrictHostKeyChecking=yes", "-o", "ConnectTimeout=20"]


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("--servidor", required=True, help="usuario@host del servidor de despliegue")
    p.add_argument("--llave", required=True, help="llave privada SSH autorizada en el servidor")
    p.add_argument("--dias", type=int, default=DIAS_VENTANA, help="días hacia atrás que se extraen")
    p.add_argument("--registro", default=str(Path.home() / "relevo_precios.log"))
    args = p.parse_args()
    logging.basicConfig(filename=args.registro, level=logging.INFO, encoding="utf-8",
                        format="%(asctime)s %(levelname)s %(message)s")
    logging.getLogger("httpx").setLevel(logging.WARNING)

    hasta = hoy_lima()
    try:
        df = obtener_precios(hasta - timedelta(days=args.dias), hasta)
    except ErrorExtraccion as err:
        logging.error("Extracción fallida en el equipo de relevo: %s", err)
        return 1
    errores = df.attrs.get("errores", [])
    with tempfile.TemporaryDirectory() as tmp:
        csv = Path(tmp) / "relevo_precios.csv"
        df.to_csv(csv, index=False, encoding="utf-8")
        subprocess.run(["scp", *ssh_base(args), str(csv), f"{args.servidor}:{ARCHIVO_REMOTO}"],
                       check=True, capture_output=True, timeout=300)
    remoto = (f"cd {DIR_REMOTO} && runuser -u tesis -- .venv/bin/python -m app.cli importar-precios "
              f"{ARCHIVO_REMOTO} --errores {shlex.quote(' | '.join(errores))} && rm -f {ARCHIVO_REMOTO}")
    r = subprocess.run(["ssh", *ssh_base(args), args.servidor, remoto], capture_output=True, text=True,
                       encoding="utf-8", timeout=600)
    if r.returncode != 0:
        logging.error("El servidor no pudo registrar los precios: %s", r.stderr.strip())
        return 1
    logging.info("%s filas enviadas. %s", len(df), r.stdout.strip())
    print(r.stdout.strip())
    return 0


if __name__ == "__main__":
    sys.exit(main())

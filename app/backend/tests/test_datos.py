"""La exportación del investigador (HU19) alimenta la base de datos del estudio (datos/): sus columnas deben
coincidir con la plantilla que lee datos/analisis/construir_matriz.py."""
import csv
from pathlib import Path

from app.servicios.investigacion import COLUMNAS

PLANTILLA = Path(__file__).resolve().parents[3] / "datos" / "estudio" / "plantillas" / "registro_sistema.csv"


def test_exportacion_coincide_con_la_plantilla_del_estudio():
    with PLANTILLA.open(encoding="utf-8") as archivo:
        assert next(csv.reader(archivo)) == COLUMNAS

"""Obtiene las coordenadas de los distritos de Lima Metropolitana y de los mercados mayoristas
desde OpenStreetMap (Nominatim) y las guarda en app/datos/ubicaciones.json (HU10, ADR-003).

    .venv/Scripts/python scripts/geocodificar.py

Respeta la política de uso de Nominatim: una solicitud por segundo e identificación del cliente.
"""
import json
import sys
import time
from datetime import date
from pathlib import Path

import httpx

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ))
from app.referencia import DISTRITOS_CALLAO, DISTRITOS_LIMA  # noqa: E402

URL = "https://nominatim.openstreetmap.org/search"
CABECERAS = {"User-Agent": "tesis-orientacion-alimentaria/0.1 (proyecto academico UNI)"}

# Consultas especiales: el distrito "Lima" es el Cercado de Lima
CONSULTA_DISTRITO = {"Lima": "Cercado de Lima, Lima, Perú"}
MERCADOS = {
    "Gran Mercado Mayorista de Lima": "Gran Mercado Mayorista de Lima, Santa Anita, Lima, Perú",
    "Santa Anita": "Mercado Mayorista de Productores de Santa Anita, Santa Anita, Lima, Perú",
    "Mercado Mayorista N.° 2 de Frutas": "Mercado Mayorista de Frutas N° 2, La Victoria, Lima, Perú",
}
# Respaldo si el nombre exacto del mercado no está en OpenStreetMap: el distrito donde se ubica
RESPALDO_MERCADO = {
    "Gran Mercado Mayorista de Lima": "Santa Anita, Lima, Perú",
    "Santa Anita": "Santa Anita, Lima, Perú",
    "Mercado Mayorista N.° 2 de Frutas": "La Victoria, Lima, Perú",
}


def buscar(cliente: httpx.Client, consulta: str) -> dict | None:
    r = cliente.get(URL, params={"q": consulta, "format": "json", "limit": 1, "countrycodes": "pe"})
    r.raise_for_status()
    time.sleep(1.1)
    datos = r.json()
    if not datos:
        return None
    d = datos[0]
    return {"lat": round(float(d["lat"]), 5), "lon": round(float(d["lon"]), 5),
            "osm": f"{d.get('osm_type')}/{d.get('osm_id')}", "nombre_osm": d.get("display_name", "")[:120]}


def main() -> None:
    salida = {"fuente": "OpenStreetMap (Nominatim), datos © colaboradores de OpenStreetMap, licencia ODbL",
              "consultado": date.today().isoformat(), "distritos": {}, "mercados": {}}
    faltan = []
    with httpx.Client(headers=CABECERAS, timeout=30) as cliente:
        for distrito in DISTRITOS_LIMA + DISTRITOS_CALLAO:
            region = "Callao" if distrito in DISTRITOS_CALLAO else "Lima"
            consulta = CONSULTA_DISTRITO.get(distrito, f"{distrito}, {region}, Perú")
            res = buscar(cliente, consulta)
            if res is None:
                faltan.append(distrito)
            else:
                salida["distritos"][distrito] = res
        for mercado, consulta in MERCADOS.items():
            res = buscar(cliente, consulta)
            aproximado = False
            if res is None:
                res, aproximado = buscar(cliente, RESPALDO_MERCADO[mercado]), True
            salida["mercados"][mercado] = {**res, "aproximado_al_distrito": aproximado}
    destino = RAIZ / "app" / "datos" / "ubicaciones.json"
    destino.parent.mkdir(exist_ok=True)
    destino.write_text(json.dumps(salida, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{len(salida['distritos'])} distritos y {len(salida['mercados'])} mercados -> {destino}")
    if faltan:
        print("Sin resultado:", ", ".join(faltan))


if __name__ == "__main__":
    main()

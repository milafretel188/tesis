from fastapi.testclient import TestClient

from app.main import app

cliente = TestClient(app)


def test_salud():
    respuesta = cliente.get("/api/salud")
    assert respuesta.status_code == 200
    assert respuesta.json()["estado"] == "ok"


def test_modulo_sisap_disponible():
    """El backend consume SISAP/ como paquete instalado (requirements.txt)."""
    from sisap.api import COLUMNAS, obtener_precios

    assert callable(obtener_precios)
    assert "precio" in COLUMNAS

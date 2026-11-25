"""HU02 cribado (CP01), HU03 perfil y HU04 meta calórica (CP02)."""
import pytest
from sqlalchemy import select

from app.models import RegistroPeso
from tests.conftest import CRIBADO_APTO, PERFIL_CP02, registrar


# --- HU02 ---------------------------------------------------------------------------------------
def test_cp01_scoff_2_bloquea_el_plan(cliente):
    cab = registrar(cliente)
    r = cliente.post("/api/cribado", headers=cab, json={**CRIBADO_APTO, "scoff": [True, True, False, False, False]})
    assert r.status_code == 201
    assert r.json()["apto"] is False
    assert r.json()["scoff_puntaje"] == 2
    assert "profesional" in r.json()["mensaje"]
    cliente.put("/api/perfil", headers=cab, json=PERFIL_CP02)
    bloqueo = cliente.get("/api/requerimientos", headers=cab)
    assert bloqueo.status_code == 403
    assert "profesional" in bloqueo.json()["detail"]


@pytest.mark.parametrize("campo", ["embarazo_lactancia", "enfermedad_dieta_terapeutica",
                                   "tratamiento_bajar_peso", "marcapasos_o_implante"])
def test_condicion_excluyente(cliente, campo):
    cab = registrar(cliente)
    r = cliente.post("/api/cribado", headers=cab, json={**CRIBADO_APTO, campo: True})
    assert r.json()["apto"] is False
    assert len(r.json()["motivos"]) == 1


def test_cribado_apto_y_registro(cliente):
    cab = registrar(cliente)
    assert cliente.get("/api/cribado", headers=cab).status_code == 404
    r = cliente.post("/api/cribado", headers=cab, json={**CRIBADO_APTO, "scoff": [True, False, False, False, False]})
    assert r.json()["apto"] is True
    assert cliente.get("/api/cribado", headers=cab).json()["realizado_en"] is not None


# --- HU03 ---------------------------------------------------------------------------------------
def test_perfil_valido_imc_e_historial(cliente, db):
    cab = registrar(cliente)
    r = cliente.put("/api/perfil", headers=cab, json=PERFIL_CP02)
    assert r.status_code == 200
    assert r.json()["imc"] == 31.2
    assert r.json()["aviso_imc"] is None
    # Cambiar el peso el mismo día corrige el registro; no duplica
    cliente.put("/api/perfil", headers=cab, json={**PERFIL_CP02, "peso_kg": 79.5})
    pesos = db.scalars(select(RegistroPeso)).all()
    assert [p.peso_kg for p in pesos] == [79.5]
    assert cliente.get("/api/perfil/pesos", headers=cab).json()[0]["peso_kg"] == 79.5


@pytest.mark.parametrize("cambio", [{"edad": 17}, {"edad": 60}, {"talla_cm": 300}, {"peso_kg": 10},
                                    {"presupuesto_diario": 0}, {"distrito": "Arequipa"},
                                    {"nivel_actividad": "extremo"}, {"sexo": "X"}])
def test_perfil_fuera_de_rango(cliente, cambio):
    cab = registrar(cliente)
    r = cliente.put("/api/perfil", headers=cab, json={**PERFIL_CP02, **cambio})
    assert r.status_code == 422


def test_aviso_imc_bajo_peso(cliente):
    cab = registrar(cliente)
    r = cliente.put("/api/perfil", headers=cab, json={**PERFIL_CP02, "peso_kg": 45})
    assert r.json()["imc"] < 18.5
    assert "profesional" in r.json()["aviso_imc"]
    r = cliente.put("/api/perfil", headers=cab, json={**PERFIL_CP02, "peso_kg": 55})
    assert r.json()["aviso_imc"] is None                       # peso normal: sin aviso


# --- HU04 ---------------------------------------------------------------------------------------
def test_cp02_meta_calorica(cliente):
    cab = registrar(cliente)
    cliente.post("/api/cribado", headers=cab, json=CRIBADO_APTO)
    cliente.put("/api/perfil", headers=cab, json=PERFIL_CP02)
    r = cliente.get("/api/requerimientos", headers=cab).json()
    assert r["tmr_kcal"] == 1464
    assert r["get_kcal"] == 2050
    assert r["meta_kcal"] == 2050
    assert r["macronutrientes"]["proteinas"] == {"minimo_g": 77, "maximo_g": 128}
    assert "no que baje de peso" in r["explicacion"]


def test_meta_minima_de_ingesta(cliente):
    cab = registrar(cliente)
    cliente.post("/api/cribado", headers=cab, json=CRIBADO_APTO)
    cliente.put("/api/perfil", headers=cab,
                json={**PERFIL_CP02, "edad": 59, "peso_kg": 38, "talla_cm": 145})
    r = cliente.get("/api/requerimientos", headers=cab).json()
    assert r["meta_kcal"] == 1200
    assert "mínimo" in r["explicacion"]


def test_requerimientos_sin_cribado(cliente):
    cab = registrar(cliente)
    cliente.put("/api/perfil", headers=cab, json=PERFIL_CP02)
    assert cliente.get("/api/requerimientos", headers=cab).status_code == 403

"""HU01: registro y consentimiento."""
from sqlalchemy import select

from app.models import Consentimiento, Usuario
from app.referencia import CONSENTIMIENTO_VERSION
from tests.conftest import registrar


def test_registro_guarda_hash_y_consentimiento(cliente, db):
    cabecera = registrar(cliente, "Ana@Example.com")
    usuario = db.scalar(select(Usuario))
    assert usuario.email == "ana@example.com"
    assert usuario.hash_clave != "clave-segura-1" and usuario.hash_clave.startswith("$argon2")
    consentimiento = db.scalar(select(Consentimiento))
    assert consentimiento.usuario_id == usuario.id
    assert consentimiento.version == CONSENTIMIENTO_VERSION
    assert cliente.get("/api/auth/yo", headers=cabecera).json()["email"] == "ana@example.com"


def test_sin_aceptar_el_consentimiento_no_hay_registro(cliente, db):
    r = cliente.post("/api/auth/registro", json={"email": "a@example.com", "clave": "clave-segura-1",
                                                 "acepta_consentimiento": False,
                                                 "version_consentimiento": CONSENTIMIENTO_VERSION})
    assert r.status_code == 400
    assert db.scalar(select(Usuario)) is None


def test_correo_repetido(cliente):
    registrar(cliente)
    r = cliente.post("/api/auth/registro", json={"email": "ANA@example.com", "clave": "otra-clave-9",
                                                 "acepta_consentimiento": True,
                                                 "version_consentimiento": CONSENTIMIENTO_VERSION})
    assert r.status_code == 409
    assert "registrado" in r.json()["detail"]


def test_clave_corta(cliente):
    r = cliente.post("/api/auth/registro", json={"email": "a@example.com", "clave": "corta",
                                                 "acepta_consentimiento": True,
                                                 "version_consentimiento": CONSENTIMIENTO_VERSION})
    assert r.status_code == 422


def test_login_y_rutas_protegidas(cliente):
    registrar(cliente)
    assert cliente.post("/api/auth/login", json={"email": "ana@example.com", "clave": "mal"}).status_code == 401
    r = cliente.post("/api/auth/login", json={"email": "ana@example.com", "clave": "clave-segura-1"})
    assert r.status_code == 200
    assert cliente.get("/api/auth/yo").status_code == 401
    assert cliente.get("/api/auth/yo", headers={"Authorization": "Bearer token-falso"}).status_code == 401
    assert cliente.get("/api/auth/yo", headers={"Authorization": f"Bearer {r.json()['token']}"}).status_code == 200

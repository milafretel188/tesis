"""Base de datos SQLite en memoria para cada prueba y un cliente HTTP de la API."""
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app import models  # noqa: F401  (registra las tablas)
from app.db import Base, get_db
from app.main import app
from app.config import settings
from app.referencia import CONSENTIMIENTO_VERSION

# Las pruebas no dependen del .env local: sin claves de Web Push ni tareas programadas
settings.vapid_clave_publica = settings.vapid_clave_privada = ""
settings.programar_extraccion = settings.programar_recordatorios = settings.programar_planes = False


@pytest.fixture
def db():
    motor = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    Base.metadata.create_all(motor)
    Sesion = sessionmaker(bind=motor, autoflush=False, expire_on_commit=False)
    sesion = Sesion()
    yield sesion
    sesion.close()


@pytest.fixture
def cliente(db):
    app.dependency_overrides[get_db] = lambda: db
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()


def registrar(cliente, email="ana@example.com", clave="clave-segura-1"):
    r = cliente.post("/api/auth/registro", json={
        "email": email, "clave": clave, "acepta_consentimiento": True,
        "version_consentimiento": CONSENTIMIENTO_VERSION})
    assert r.status_code == 201, r.text
    return {"Authorization": f"Bearer {r.json()['token']}"}


CRIBADO_APTO = {"scoff": [False] * 5, "embarazo_lactancia": False, "enfermedad_dieta_terapeutica": False,
                "tratamiento_bajar_peso": False, "marcapasos_o_implante": False}

PERFIL_CP02 = {"edad": 35, "sexo": "F", "peso_kg": 80, "talla_cm": 160, "nivel_actividad": "sedentario",
               "distrito": "San Juan de Lurigancho", "presupuesto_diario": 15, "preferencias": [],
               "alergias": ["maní"]}

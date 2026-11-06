"""HU05: carga de precios del SISAP, sin duplicados y tolerante a fallas (CP03)."""
from datetime import date

import pandas as pd
from sqlalchemy import func, select

from app.models import CorridaExtraccion, Precio, Usuario
from app.servicios.precios import actualizar_precios, ultima_fecha_con_precios
from sisap.api import COLUMNAS, ErrorExtraccion
from tests.conftest import registrar

D1, D2 = date(2026, 10, 6), date(2026, 10, 7)


def _precios(errores=()):
    df = pd.DataFrame([
        [D1, "mayorista_lima", "mayorista", "Gran Mercado Mayorista de Lima", "Lima", "150000", "Tomate", None, 3.4],
        [D2, "mayorista_lima", "mayorista", "Gran Mercado Mayorista de Lima", "Lima", "150000", "Tomate", None, 3.5],
        [D2, "minorista_ciudades", "minorista", None, "Lima", "150000", "Tomate", "Kilogramo", 6.8],
    ], columns=COLUMNAS)
    df.attrs["errores"] = list(errores)
    return df


def test_carga_sin_duplicados_y_corrige_cambios(db):
    c1 = actualizar_precios(db, D1, D2, obtener=lambda d, h: _precios())
    assert (c1.estado, c1.registros_nuevos) == ("ok", 3)
    # La siguiente corrida repite los mismos días: no duplica y corrige el valor que cambió
    df = _precios()
    df.loc[1, "precio"] = 3.6
    c2 = actualizar_precios(db, D1, D2, obtener=lambda d, h: df)
    assert (c2.registros_nuevos, c2.registros_actualizados) == (0, 1)
    assert db.scalar(select(func.count()).select_from(Precio)) == 3
    assert db.scalar(select(Precio.precio).where(Precio.fecha == D2, Precio.tipo == "mayorista")) == 3.6
    assert db.scalar(select(Precio.mercado).where(Precio.tipo == "minorista")) == ""


def test_corrida_parcial(db):
    c = actualizar_precios(db, D1, D2, obtener=lambda d, h: _precios(["Sin datos mayorista por ciudad"]))
    assert c.estado == "parcial"
    assert "mayorista" in c.errores


def test_cp03_sisap_caido_conserva_los_ultimos_precios(db):
    actualizar_precios(db, D1, D2, obtener=lambda d, h: _precios())

    def caido(d, h):
        raise ErrorExtraccion("Ninguna fuente devolvió datos")

    c = actualizar_precios(db, D1, D2, obtener=caido)
    assert c.estado == "error"
    assert "Ninguna fuente" in c.errores
    assert c.fin is not None
    assert db.scalar(select(func.count()).select_from(Precio)) == 3
    assert ultima_fecha_con_precios(db) == D2
    assert db.scalar(select(func.count()).select_from(CorridaExtraccion)) == 2


def test_falla_inesperada_tambien_queda_registrada(db):
    def roto(d, h):
        raise ConnectionError("tiempo de espera agotado")

    c = actualizar_precios(db, D1, D2, obtener=roto)
    assert c.estado == "error"
    assert "ConnectionError" in c.errores


def test_bitacora_solo_para_admin_e_investigador(cliente, db):
    cab = registrar(cliente)
    assert cliente.get("/api/admin/extracciones", headers=cab).status_code == 403
    assert cliente.post("/api/admin/precios/actualizar", headers=cab).status_code == 403
    db.scalar(select(Usuario)).rol = "admin"
    db.commit()
    actualizar_precios(db, D1, D2, obtener=lambda d, h: _precios())
    r = cliente.get("/api/admin/extracciones", headers=cab)
    assert r.status_code == 200
    assert r.json()[0]["registros_nuevos"] == 3


def test_relevo_desde_csv_registra_la_corrida(db, tmp_path):
    """El portal no responde desde el servidor: un equipo en Lima extrae y envía el CSV (relevo)."""
    from app.servicios.precios import importar_relevo

    ruta = tmp_path / "relevo.csv"
    _precios().to_csv(ruta, index=False, encoding="utf-8")
    c = importar_relevo(db, str(ruta), ["Sin datos mayorista por ciudad"])
    assert (c.estado, c.registros_nuevos) == ("parcial", 3)
    assert db.scalar(select(Precio.mercado).where(Precio.tipo == "minorista")) == ""
    assert db.scalar(select(Precio.unidad).where(Precio.tipo == "mayorista")) is None
    assert db.scalar(select(Precio.ubigeo).where(Precio.tipo == "minorista")) == "150000"
    # Reenviar el mismo archivo no duplica nada
    assert importar_relevo(db, str(ruta)).registros_nuevos == 0

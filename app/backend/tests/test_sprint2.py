"""Sprint 2: HU06 (vínculo y precios), HU07 (estado de la extracción) y HU08 (costo y nutrientes)."""
from datetime import date, timedelta
from pathlib import Path

import pytest
from sqlalchemy import select

from app.tiempo import hoy as hoy_lima
from app.models import Alimento, CorridaExtraccion, Equivalencia, Ingrediente, Precio, Preparacion, Usuario
from app.servicios import importacion
from app.servicios.costos import Precios, resumir
from tests import datos_sinteticos as ds
from tests.conftest import registrar


# --- HU06: precio de cada alimento según ADR-003 ------------------------------------------------
def test_precio_minorista_y_estimado_desde_mayorista(db):
    a = ds.todo(db)
    precios = Precios(db, hoy=ds.HOY)
    cereal = precios.de_alimento(a["S01"].id)
    assert (cereal.precio_kg, cereal.origen) == (4.0, "minorista")
    # Lácteo: sin precio minorista -> mayorista 2,5 × razón 2,0 del Mercado M
    assert precios.razon("Mercado M") == pytest.approx(2.0)
    lacteo = precios.de_alimento(a["S06"].id)
    assert lacteo.origen == "estimado desde mayorista"
    assert lacteo.precio_kg == pytest.approx(5.0)


def test_kg_por_unidad_convierte_el_precio(db):
    a = ds.alimentos(db)
    db.add(Precio(fecha=ds.HOY, fuente="minorista_ciudades", tipo="minorista", mercado="", ciudad="Lima",
                  ubigeo="150000", producto="Leche lata", unidad="Lata", precio=3.95))
    db.add(Equivalencia(producto_sisap="Leche lata", alimento_id=a["S06"].id, kg_por_unidad=0.395))
    db.flush()
    assert Precios(db, hoy=ds.HOY).de_alimento(a["S06"].id).precio_kg == pytest.approx(10.0)


def test_precio_vencido_no_se_usa(db):
    a = ds.alimentos(db)
    ds.precios(db, fecha=ds.HOY - timedelta(days=30))
    ds.equivalencias(db, a)
    assert Precios(db, hoy=ds.HOY).de_alimento(a["S01"].id) is None


def test_productos_sin_vinculo_y_equivalencias(cliente, db):
    cab = registrar(cliente)
    db.scalar(select(Usuario)).rol = "admin"
    ds.alimentos(db)
    ds.precios(db)
    db.commit()
    pendientes = {p["producto"] for p in cliente.get("/api/admin/productos-sin-vinculo", headers=cab).json()}
    assert {"Cereal X", "Lacteo X", "Comun A"} <= pendientes
    r = cliente.put("/api/admin/equivalencias", headers=cab,
                    json={"producto_sisap": "Cereal X", "alimento_codigo": "S01"})
    assert r.status_code == 200
    pendientes = {p["producto"] for p in cliente.get("/api/admin/productos-sin-vinculo", headers=cab).json()}
    assert "Cereal X" not in pendientes
    assert cliente.put("/api/admin/equivalencias", headers=cab,
                       json={"producto_sisap": "X", "alimento_codigo": "NO-EXISTE"}).status_code == 404


# --- HU07: estado de la extracción -------------------------------------------------------------
def test_estado_precios_alerta_por_falta_de_datos(cliente, db):
    cab = registrar(cliente)
    assert cliente.get("/api/admin/estado-precios", headers=cab).status_code == 403
    db.scalar(select(Usuario)).rol = "investigador"
    db.commit()
    r = cliente.get("/api/admin/estado-precios", headers=cab).json()
    assert "Todavía no hay precios" in r["alerta"]
    ds.precios(db, fecha=hoy_lima() - timedelta(days=5))
    db.add(CorridaExtraccion(inicio=ds_dt(), estado="error", errores="portal caído"))
    db.commit()
    r = cliente.get("/api/admin/estado-precios", headers=cab).json()
    assert r["dias_sin_precios"] == 5
    assert "5 días" in r["alerta"] and "falló" in r["alerta"]


def test_estado_precios_al_dia_sin_alerta(cliente, db):
    cab = registrar(cliente)
    db.scalar(select(Usuario)).rol = "admin"
    ds.precios(db, fecha=hoy_lima())
    db.commit()
    assert cliente.get("/api/admin/estado-precios", headers=cab).json()["alerta"] is None


def test_hora_de_la_corrida_se_entrega_en_utc(cliente, db):
    # SQLite pierde la zona horaria; la API debe marcar la hora como UTC para que el navegador la muestre en Lima
    from datetime import datetime
    cab = registrar(cliente)
    db.scalar(select(Usuario)).rol = "admin"
    db.add(CorridaExtraccion(inicio=datetime(2026, 10, 16, 3, 20), estado="ok"))
    db.commit()
    corrida = cliente.get("/api/admin/estado-precios", headers=cab).json()["corridas"][0]
    assert corrida["inicio"] in ("2026-10-16T03:20:00Z", "2026-10-16T03:20:00+00:00")


def ds_dt():
    from datetime import datetime, timezone
    return datetime.now(timezone.utc)


# --- HU08: costo y nutrientes por porción ------------------------------------------------------
def test_costo_y_nutrientes_por_porcion(db):
    a = ds.todo(db)
    p = ds.preparacion(db, a)  # 2 porciones
    r = resumir(db, p, Precios(db, hoy=ds.HOY))
    # costo total = Σ q(kg) · p / f = 0,2·4/1 + 0,16·3/0,8 + 0,24·12/0,7 + 0,02·9/1
    total = 0.2 * 4 + 0.16 * 3 / 0.8 + 0.24 * 12 / 0.7 + 0.02 * 9
    assert r.costo_porcion == pytest.approx(total / 2)
    assert r.energia_kcal == pytest.approx((2 * 350 + 1.6 * 25 + 2.4 * 150 + 0.2 * 900) / 2)
    assert r.proteinas_g == pytest.approx((2 * 8 + 1.6 * 1 + 2.4 * 20) / 2)
    assert r.porciones_fruta_verdura == pytest.approx(160 / 80 / 2)
    assert r.sin_precio == []


def test_sin_precio_el_costo_queda_pendiente(db):
    a = ds.alimentos(db)
    p = ds.preparacion(db, a)
    r = resumir(db, p, Precios(db, hoy=ds.HOY))
    assert r.costo_porcion is None
    assert "Cereal sintético" in r.sin_precio


def test_api_preparaciones(cliente, db):
    cab = registrar(cliente)
    a = ds.alimentos(db)
    ds.precios(db, fecha=hoy_lima())
    ds.equivalencias(db, a)
    p = ds.preparacion(db, a)
    ds.preparacion(db, a, nombre="Desayuno sintético", tipo="desayuno", porciones=1,
                   ingredientes=[("S01", 60), ("S03", 150)])
    db.commit()
    lista = cliente.get("/api/preparaciones", headers=cab).json()
    assert [x["nombre"] for x in lista] == ["Desayuno sintético", "Plato sintético"]
    assert len(cliente.get("/api/preparaciones?tipo=desayuno", headers=cab).json()) == 1
    d = cliente.get(f"/api/preparaciones/{p.id}", headers=cab).json()
    assert d["pasos"] == ["Paso 1", "Paso 2"]
    assert d["ingredientes"][0]["cantidad_g"] == 100  # 200 g / 2 porciones
    assert d["costo_porcion"] is not None
    assert cliente.get("/api/preparaciones/9999", headers=cab).status_code == 404
    assert cliente.get("/api/preparaciones?tipo=merienda", headers=cab).status_code == 422


# --- Importación desde CSV ---------------------------------------------------------------------
def test_importacion_csv(db, tmp_path: Path):
    (tmp_path / "alimentos.csv").write_text(
        "codigo,nombre,grupo,energia_kcal,proteinas_g,grasas_g,carbohidratos_g,fibra_g,fraccion_comestible,fruta_o_verdura\n"
        "S01,Cereal sintético,cereales,350,8,1,78,,1,no\n"
        "S02,Verdura sintética,verduras,\"25,0\",1,0,5,2,0.8,sí\n", encoding="utf-8")
    (tmp_path / "equivalencias.csv").write_text(
        "producto_sisap,alimento_codigo,kg_por_unidad,revisado,nota\nVerdura X,S02,1,sí,\n", encoding="utf-8")
    (tmp_path / "preparaciones.csv").write_text(
        "nombre,tipo_comida,porciones,pasos,revisada\nGuiso sintético,almuerzo,4,Lavar | Cocinar,sí\n", encoding="utf-8")
    (tmp_path / "ingredientes.csv").write_text(
        "preparacion,alimento_codigo,cantidad_g\nGuiso sintético,S01,300\nGuiso sintético,S02,400\n", encoding="utf-8")

    assert importacion.importar_alimentos(db, tmp_path / "alimentos.csv") == 2
    verdura = db.scalar(select(Alimento).where(Alimento.codigo == "S02"))
    assert (verdura.energia_kcal, verdura.fraccion_comestible, verdura.fruta_o_verdura) == (25.0, 0.8, True)
    assert importacion.importar_equivalencias(db, tmp_path / "equivalencias.csv") == 1
    assert importacion.importar_preparaciones(db, tmp_path / "preparaciones.csv", tmp_path / "ingredientes.csv") == 1
    guiso = db.scalar(select(Preparacion))
    assert guiso.pasos == "Lavar\nCocinar"
    assert len(db.scalars(select(Ingrediente)).all()) == 2
    # Volver a importar no duplica
    importacion.importar_preparaciones(db, tmp_path / "preparaciones.csv", tmp_path / "ingredientes.csv")
    assert len(db.scalars(select(Ingrediente)).all()) == 2


def test_importacion_errores_claros(db, tmp_path: Path):
    (tmp_path / "e.csv").write_text("producto_sisap,alimento_codigo\nX,NO-EXISTE\n", encoding="utf-8")
    with pytest.raises(ValueError, match="línea 2"):
        importacion.importar_equivalencias(db, tmp_path / "e.csv")

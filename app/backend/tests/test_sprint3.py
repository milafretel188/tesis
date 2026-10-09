"""Sprint 3: HU09 plan semanal (CP04, CP05, RNF02) y HU10 lista de compras y mercado sugerido (CP06)."""
from datetime import date

import pytest
from sqlalchemy import select

from app.tiempo import hoy as hoy_lima
from app.calculos import plan as modelo
from app.calculos.plan import MACROS, generar_plan
from app.config import settings
from app.models import ComidaPlanificada, Perfil, PlanAlimentario, Precio, Usuario
from app.servicios.compras import ZONA, distancia_km, lista_de_compras, ubicaciones
from app.servicios.planes import candidatos
from app.servicios.costos import Precios
from tests import datos_sinteticos as ds
from tests.catalogo_sintetico import catalogo
from tests.conftest import CRIBADO_APTO, PERFIL_CP02, registrar


def verificar_plan(r, meta, presupuesto):
    """Comprueba en cada día las restricciones del modelo (Anexo 3, sección 4.3)."""
    assert r.factible
    usos: dict[int, int] = {}
    for d in range(modelo.DIAS):
        comidas = r.dia(d)
        assert sorted(c.tipo for c in comidas) == sorted(modelo.TIPOS)                  # (a)
        energia = sum(c.energia for c in comidas)
        assert 0.9 * meta - 1e-6 <= energia <= 1.1 * meta + 1e-6                        # (b)
        for nombre, (minimo, maximo, kcal_g) in MACROS.items():                         # (c)
            aporte = sum(kcal_g * getattr(c.candidato, nombre) * c.tamano for c in comidas)
            assert minimo * energia - 1e-6 <= aporte <= maximo * energia + 1e-6
        assert sum(c.costo for c in comidas) <= presupuesto + 1e-6                     # (d)
        assert sum(c.candidato.fruta_verdura * c.tamano for c in comidas) >= 5 - 1e-6   # (e)
        for c in comidas:
            usos[c.candidato.id] = usos.get(c.candidato.id, 0) + 1
    return usos


# --- HU09 ---------------------------------------------------------------------------------------
@pytest.mark.parametrize("meta, presupuesto", [(1550, 15), (1200, 12), (2050, 18), (2600, 25)])
def test_cp04_el_plan_cumple_todas_las_restricciones(meta, presupuesto):
    r = generar_plan(catalogo(), meta, presupuesto)
    usos = verificar_plan(r, meta, presupuesto)
    assert not r.variedad_relajada
    assert max(usos.values()) <= modelo.MAX_REPETICIONES                                # (f)
    assert r.segundos < 10                                                              # RNF02


def test_cp05_presupuesto_insuficiente_informa_el_minimo():
    r = generar_plan(catalogo(), 1550, 5)
    assert not r.factible
    assert r.presupuesto_minimo is not None and r.presupuesto_minimo > 5
    assert "presupuesto mínimo" in r.mensaje
    # con el mínimo informado sí hay plan
    assert generar_plan(catalogo(), 1550, r.presupuesto_minimo).factible


def test_presupuesto_ajustado_relaja_la_variedad():
    r = generar_plan(catalogo(), 1800, 11)
    assert r.factible and r.variedad_relajada
    verificar_plan(r, 1800, 11)
    assert "repiten" in r.mensaje


def test_catalogo_incompleto():
    sin_cenas = [c for c in catalogo() if c.tipo != "cena"]
    r = generar_plan(sin_cenas, 1550, 15)
    assert not r.factible and "catálogo" in r.mensaje


def test_alergias_excluyen_preparaciones(db):
    a = ds.todo(db)
    ds.preparacion(db, a, nombre="Con proteína", tipo="almuerzo")
    ds.preparacion(db, a, nombre="Solo cereal", tipo="almuerzo", ingredientes=[("S01", 100), ("S02", 100)])
    perfil = Perfil(usuario_id=1, edad=35, sexo="F", talla_cm=160, nivel_actividad="sedentario", distrito="Lima",
                    presupuesto_diario=15, preferencias=[], alergias=["proteína sintética"])
    lista, _ = candidatos(db, perfil, Precios(db, hoy=ds.HOY))
    assert [c.nombre for c in lista] == ["Solo cereal"]


def test_api_plan_sin_catalogo_responde_con_mensaje(cliente):
    cab = registrar(cliente)
    cliente.post("/api/cribado", headers=cab, json=CRIBADO_APTO)
    cliente.put("/api/perfil", headers=cab, json=PERFIL_CP02)
    r = cliente.post("/api/planes", headers=cab)
    assert r.status_code == 422
    assert "catálogo" in r.json()["detail"]["mensaje"]
    assert cliente.get("/api/planes/actual", headers=cab).status_code == 404


def test_api_plan_bloqueado_sin_cribado_apto(cliente):
    cab = registrar(cliente)
    cliente.post("/api/cribado", headers=cab, json={**CRIBADO_APTO, "embarazo_lactancia": True})
    cliente.put("/api/perfil", headers=cab, json=PERFIL_CP02)
    assert cliente.post("/api/planes", headers=cab).status_code == 403


# --- HU10 ---------------------------------------------------------------------------------------
def test_distancias():
    u = ubicaciones()
    assert len(u["distritos"]) == 50
    gmm = u["mercados"]["Gran Mercado Mayorista de Lima"]
    assert distancia_km(u["distritos"]["Santa Anita"], gmm) < 5
    assert distancia_km(u["distritos"]["Ventanilla"], gmm) > 20


def _plan_con_compras(db, distrito):
    """Plan de una comida (Plato sintético × 7 días) y precios mayoristas en el Gran Mercado Mayorista."""
    a = ds.alimentos(db)
    ds.precios(db, fecha=hoy_lima())
    ds.equivalencias(db, a)
    prep = ds.preparacion(db, a)  # 200 g cereal, 160 g verdura, 240 g proteína, 20 g aceite; 2 porciones
    for prod, precio in [("Cereal X", 2.0), ("Verdura X", 1.2), ("Proteina X", 6.0)]:
        db.add(Precio(fecha=hoy_lima(), fuente="mayorista_lima", tipo="mayorista",
                      mercado="Gran Mercado Mayorista de Lima", ciudad="Lima", ubigeo="150000",
                      producto=prod, unidad=None, precio=precio))
    db.add(Usuario(id=1, email="u@example.com", hash_clave="x"))
    plan = PlanAlimentario(usuario_id=1, inicio=hoy_lima(), meta_kcal=1550, presupuesto_diario=15, costo_semanal=0)
    db.add(plan)
    db.flush()
    for d in range(7):
        db.add(ComidaPlanificada(plan_id=plan.id, dia=d, tipo_comida="almuerzo", preparacion_id=prep.id,
                                 tamano=1.0, energia_kcal=0, costo=0))
    perfil = Perfil(usuario_id=1, edad=35, sexo="F", talla_cm=160, nivel_actividad="sedentario",
                    distrito=distrito, presupuesto_diario=15, preferencias=[], alergias=[])
    db.flush()
    return plan, perfil


def test_cp06_sugiere_el_mayorista_si_el_ahorro_supera_el_umbral(db, monkeypatch):
    monkeypatch.setattr(settings, "umbral_ahorro_semanal", 5.0)
    monkeypatch.setattr(settings, "costo_traslado_km", 0.30)
    plan, perfil = _plan_con_compras(db, "Santa Anita")
    r = lista_de_compras(db, plan, perfil)
    # Semana: 7 porciones -> cereal 0,7 kg, verdura 0,56/0,8 = 0,7 kg, proteína 0,84/0,7 = 1,2 kg, aceite 0,07 kg
    zona = 0.7 * 4 + 0.7 * 3 + 1.2 * 12 + 0.07 * 9
    assert r["costo_zona"] == pytest.approx(zona, abs=0.01)
    gmm = next(m for m in r["mercados_evaluados"] if m["mercado"] == "Gran Mercado Mayorista de Lima")
    assert gmm["ahorro"] == pytest.approx(r["costo_zona"] - gmm["costo_total"])
    assert gmm["ahorro"] > 5
    assert r["lugar_sugerido"] == "Gran Mercado Mayorista de Lima"
    lugares = {g["lugar"]: [i["alimento"] for i in g["items"]] for g in r["grupos"]}
    assert lugares[ZONA] == ["Aceite sintético"]  # el aceite no tiene precio en ese mercado
    assert "Proteína sintética" in lugares["Gran Mercado Mayorista de Lima"]


def test_cp06_sin_ahorro_suficiente_se_queda_en_la_zona(db, monkeypatch):
    monkeypatch.setattr(settings, "umbral_ahorro_semanal", 100.0)
    plan, perfil = _plan_con_compras(db, "Ventanilla")
    r = lista_de_compras(db, plan, perfil)
    assert r["lugar_sugerido"] == ZONA
    assert r["ahorro_estimado"] == 0
    assert [g["lugar"] for g in r["grupos"]] == [ZONA]


def test_api_genera_y_muestra_el_plan(cliente, db, monkeypatch):
    """Recorrido completo por la API con el catálogo sintético en lugar del de la base de datos."""
    from app.servicios import planes as servicio
    from app.models import Preparacion
    monkeypatch.setattr(servicio, "candidatos", lambda db, perfil, precios: (catalogo(), []))
    for c in catalogo():
        db.add(Preparacion(id=c.id, nombre=c.nombre, tipo_comida=c.tipo))
    db.commit()
    cab = registrar(cliente)
    cliente.post("/api/cribado", headers=cab, json=CRIBADO_APTO)
    cliente.put("/api/perfil", headers=cab, json=PERFIL_CP02)
    r = cliente.post("/api/planes", headers=cab)
    assert r.status_code == 201, r.text
    plan = r.json()
    assert plan["meta_kcal"] == 1550
    assert len(plan["dias"]) == 7 and all(len(d["comidas"]) == 4 for d in plan["dias"])
    assert all(d["costo"] <= 15 for d in plan["dias"])
    assert cliente.get("/api/planes/actual", headers=cab).json()["id"] == plan["id"]
    # Un segundo plan reemplaza al anterior
    otro = cliente.post("/api/planes", headers=cab).json()
    assert cliente.get("/api/planes/actual", headers=cab).json()["id"] == otro["id"]
    assert db.scalar(select(PlanAlimentario).where(PlanAlimentario.id == plan["id"])).vigente is False

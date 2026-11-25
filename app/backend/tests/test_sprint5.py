"""Sprint 5: HU16 recalibración (CP07), HU17 alzas de precio (CP08), HU18 alerta por pérdida rápida (CP09),
HU19 exportación anonimizada, RNF04 cifrado de los datos de salud y despliegue. Datos sintéticos."""
import csv
import io
from datetime import date, datetime, timedelta

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import select, text

from app import cifrado
from app.calculos.plan import TIPOS
from app.config import Settings
from app.main import montar_frontend
from app.models import (Alerta, ComidaPlanificada, MetaEnergetica, Notificacion, Perfil, PlanAlimentario, Precio,
                        Recalibracion, RegistroPeso, SuscripcionPush, Usuario)
from app.servicios import alzas as servicio_alzas
from app.servicios import investigacion as inv
from app.servicios import metas
from app.servicios import recalibracion as rc
from app.servicios.alertas import perdidas_semanales, revisar_perdida
from app.servicios.semanal import generar_planes_vencidos
from tests import datos_sinteticos as ds
from tests.conftest import CRIBADO_APTO, PERFIL_CP02, registrar
from tests.test_sprint4 import LUNES, Reloj, con_catalogo, dias, plan_sintetico, registrar_dias, reloj  # noqa: F401


def con_peso(db, usuario_id=1, peso=80.0, fecha=LUNES - timedelta(days=1)):
    db.add(RegistroPeso(usuario_id=usuario_id, fecha=fecha, peso_kg=peso))
    db.commit()


# --- Meta energética vigente (HU16, HU18) ---------------------------------------------------------------
def test_meta_se_recalcula_cada_dos_semanas_con_el_ultimo_peso(db):
    perfil, _ = plan_sintetico(db)
    con_peso(db, peso=80)
    m = metas.meta_vigente(db, perfil, LUNES)
    assert m.registro.motivo == "inicial" and round(m.registro.meta_kcal) == 2050   # CP02, sin déficit
    con_peso(db, peso=76, fecha=LUNES + timedelta(days=7))
    assert metas.meta_vigente(db, perfil, LUNES + timedelta(days=13)).registro.id == m.registro.id
    nueva = metas.meta_vigente(db, perfil, LUNES + timedelta(days=14)).registro
    assert nueva.motivo == "recalculo" and nueva.peso_kg == 76
    assert nueva.meta_kcal == pytest.approx(2050 - 40 * 1.4, abs=1)  # 4 kg menos: TMR −40 kcal, GET −56


def test_ajuste_por_alerta_no_supera_el_gasto_total(db):
    perfil, _ = plan_sintetico(db)
    con_peso(db, peso=80)
    metas.meta_vigente(db, perfil, LUNES)
    m = metas.nueva_meta(db, perfil, LUNES, "alerta", ajuste=250)
    assert m.meta_kcal == pytest.approx(m.get_kcal)             # sin déficit, la meta ya es el gasto total
    m = metas.nueva_meta(db, perfil, LUNES, "alerta", ajuste=1000)
    assert m.meta_kcal == pytest.approx(m.get_kcal)
    # el ajuste se conserva en el recálculo siguiente
    assert metas.meta_vigente(db, perfil, LUNES + timedelta(days=14)).registro.ajuste_kcal == 1000


# --- HU16: recalibración semanal (CP07) -------------------------------------------------------------------
def tres_semanas(db, cumplimiento: list[int]):
    """Planes de 3 semanas seguidas y, en cada una, `n` comidas registradas por día."""
    perfil, _ = plan_sintetico(db)
    con_peso(db)
    for k in range(1, len(cumplimiento)):
        plan_sintetico(db, inicio=LUNES + timedelta(days=7 * k))
    for k, n in enumerate(cumplimiento):
        registrar_dias(db, dias(LUNES + timedelta(days=7 * k), 7), tipos=TIPOS[:n])
    return perfil


def test_avanzar_con_adherencia_alta(db, con_catalogo):
    perfil = tres_semanas(db, [4])                                       # A = 1,00
    semana = rc.siguiente_plan(db, perfil, LUNES + timedelta(days=7))
    r = semana.recalibracion
    assert r.regla == "avanzar" and r.nivel_meta == 1 and not r.simplificado
    assert "28 de 28" in r.mensaje and rc.METAS_GRADUALES[1] in r.mensaje
    assert semana.plan is not None and not semana.plan.simplificado
    # la semana ya evaluada no se vuelve a evaluar
    assert rc.siguiente_plan(db, perfil, LUNES + timedelta(days=8)).recalibracion is None


def test_adherencia_media_pregunta_que_dificulto(db, con_catalogo):
    perfil = tres_semanas(db, [3])                                       # A = 0,75
    r = rc.recalibrar(db, perfil, LUNES + timedelta(days=7))
    assert r.regla == "preguntar" and r.nivel_meta == 0 and "dificultó" in r.mensaje


def test_cp07_dos_semanas_bajo_050_simplifican_el_plan(db, con_catalogo):
    perfil = tres_semanas(db, [1, 1])                                    # A = 0,25 y 0,25
    primera = rc.siguiente_plan(db, perfil, LUNES + timedelta(days=7))   # una sola semana baja: se pregunta
    assert primera.recalibracion.regla == "preguntar" and not primera.plan.simplificado
    segunda = rc.siguiente_plan(db, perfil, LUNES + timedelta(days=14))
    assert segunda.recalibracion.regla == "simplificar" and segunda.recalibracion.simplificado
    assert "simplificamos" in segunda.recalibracion.mensaje
    plan = segunda.plan
    assert plan.simplificado
    comidas = list(db.scalars(select(ComidaPlanificada).where(ComidaPlanificada.plan_id == plan.id)))
    for t in TIPOS:
        assert len({c.preparacion_id for c in comidas if c.tipo_comida == t}) <= 3
    normal = db.get(PlanAlimentario, primera.plan.id)
    distintas = len({c.preparacion_id for c in db.scalars(select(ComidaPlanificada)
                                                          .where(ComidaPlanificada.plan_id == normal.id))})
    assert len({c.preparacion_id for c in comidas}) < distintas
    # cuando vuelve a cumplir, el plan recupera la variedad
    registrar_dias(db, dias(LUNES + timedelta(days=14), 7))
    tercera = rc.siguiente_plan(db, perfil, LUNES + timedelta(days=21))
    assert tercera.recalibracion.regla == "avanzar" and not tercera.plan.simplificado
    assert "más variedad" in tercera.recalibracion.mensaje


def test_recalibracion_informa_el_cambio_de_meta(db, con_catalogo):
    perfil = tres_semanas(db, [4, 4])
    metas.meta_vigente(db, perfil, LUNES)                                 # meta del primer plan
    rc.siguiente_plan(db, perfil, LUNES + timedelta(days=7))
    con_peso(db, peso=76, fecha=LUNES + timedelta(days=13))
    r = rc.siguiente_plan(db, perfil, LUNES + timedelta(days=14)).recalibracion
    assert r.meta_kcal_despues < r.meta_kcal_antes and "pasó de 2 050 a" in r.mensaje


def test_dificultad_tiempo_prefiere_recetas_rapidas(db, monkeypatch, con_catalogo):
    perfil = tres_semanas(db, [3])
    r = rc.recalibrar(db, perfil, LUNES + timedelta(days=7))
    r.dificultad = "tiempo"
    db.commit()
    usados = {}
    monkeypatch.setattr(rc, "crear_plan", lambda *a, **k: (usados.update(k), (None, None))[1])
    rc.siguiente_plan(db, perfil, LUNES + timedelta(days=8))
    assert usados["preferir_rapidas"] is True and usados["simplificado"] is False


# --- HU17: alzas de precio (CP08) --------------------------------------------------------------------------
def test_cp08_alza_de_20_por_ciento_propone_un_sustituto_mas_barato(db):
    a = ds.todo(db)
    from app.models import Alimento, Equivalencia
    barata = Alimento(codigo="S07", nombre="Proteína económica sintética", grupo="carnes", energia_kcal=160,
                      proteinas_g=19, grasas_g=8, carbohidratos_g=0, fraccion_comestible=0.7)
    cara = Alimento(codigo="S08", nombre="Proteína cara sintética", grupo="carnes", energia_kcal=150,
                    proteinas_g=20, grasas_g=7, carbohidratos_g=0, fraccion_comestible=0.7)
    db.add_all([barata, cara])
    db.flush()
    db.add_all([Equivalencia(producto_sisap="Proteina Y", alimento_id=barata.id),
                Equivalencia(producto_sisap="Proteina Z", alimento_id=cara.id)])
    antes, despues = ds.HOY - timedelta(days=7), ds.HOY
    db.add(Precio(fecha=antes, fuente="minorista_ciudades", tipo="minorista", mercado="", ciudad="Lima",
                  ubigeo="150000", producto="Proteina X", unidad="Kilogramo", precio=12.0))
    db.scalar(select(Precio).where(Precio.producto == "Proteina X", Precio.fecha == despues)).precio = 14.4  # +20 %
    for prod, precio in [("Proteina Y", 9.0), ("Proteina Z", 20.0)]:
        db.add(Precio(fecha=despues, fuente="minorista_ciudades", tipo="minorista", mercado="", ciudad="Lima",
                      ubigeo="150000", producto=prod, unidad="Kilogramo", precio=precio))
    db.flush()
    resultado = servicio_alzas.alzas(db, [a["S04"].id, a["S01"].id], antes, despues)
    assert [x["alimento"] for x in resultado] == ["Proteína sintética"]           # el cereal no tiene precio previo
    x = resultado[0]
    assert x["alza"] == pytest.approx(0.20) and x["precio_antes"] == pytest.approx(12 / 0.7, abs=0.01)
    assert [s["alimento"] for s in x["sustitutos"]] == ["Proteína económica sintética"]  # la cara no
    # con un alza menor que 15 % no se propone nada: cereal de 3,60 a 4,00 (+11 %)
    db.add(Precio(fecha=antes, fuente="minorista_ciudades", tipo="minorista", mercado="", ciudad="Lima",
                  ubigeo="150000", producto="Cereal X", unidad="Kilogramo", precio=3.6))
    db.flush()
    assert servicio_alzas.alzas(db, [a["S01"].id], antes, despues) == []


# --- HU18: alerta por pérdida rápida (CP09) ----------------------------------------------------------------
def pesos(db, valores, usuario_id=1):
    for k, v in enumerate(valores):
        db.add(RegistroPeso(usuario_id=usuario_id, fecha=LUNES + timedelta(days=7 * k), peso_kg=v))
    db.commit()


def test_cp09_perdida_de_13_kg_por_semana_dos_semanas(db):
    perfil, _ = plan_sintetico(db)
    pesos(db, [80, 78.7, 77.4])
    hoy = LUNES + timedelta(days=14)
    assert perdidas_semanales(list(db.scalars(select(RegistroPeso)))) == pytest.approx([1.3, 1.3])
    alerta = revisar_perdida(db, perfil, hoy)
    assert alerta is not None and "1,3 y 1,3 kg por semana" in alerta.mensaje
    assert "profesional" in alerta.mensaje
    assert alerta.meta_kcal_despues == pytest.approx(alerta.meta_kcal_antes)   # ya cubre el gasto total
    assert "se mantiene" in alerta.mensaje
    assert metas.meta_vigente(db, perfil, hoy).registro.motivo == "alerta"
    assert revisar_perdida(db, perfil, hoy) is None                              # una sola vez por día
    # el mensaje queda cifrado en la base
    crudo = db.execute(text("SELECT mensaje FROM alertas")).scalar()
    assert "profesional" not in crudo


@pytest.mark.parametrize("valores", [[80, 79.2, 78.4], [80, 78.5, 78.0], [80, 78.7]])
def test_sin_alerta_si_no_son_dos_semanas_rapidas(db, valores):
    perfil, _ = plan_sintetico(db)
    pesos(db, valores)
    assert revisar_perdida(db, perfil, LUNES + timedelta(days=7 * (len(valores) - 1))) is None


# --- HU19: exportación anonimizada --------------------------------------------------------------------------
def test_verificar_plan_y_filas_de_exportacion(db, reloj):
    plan_sintetico(db)
    db.get(Usuario, 1).rol = "usuario"
    registrar_dias(db, dias(LUNES, 2), tipos=["almuerzo"])
    reloj.ir(datetime(2026, 11, 9, 9, 0))
    plan = db.scalar(select(PlanAlimentario))
    assert inv.verificar_plan(db, plan) == (None, True)  # plan sin macronutrientes guardados
    for c in db.scalars(select(ComidaPlanificada)):
        c.proteinas_g, c.grasas_g, c.carbohidratos_g = c.energia_kcal * 0.2 / 4, c.energia_kcal * 0.25 / 9, \
            c.energia_kcal * 0.55 / 4
    assert inv.verificar_plan(db, plan) == (True, True)
    filas = inv.filas(db, date(2026, 11, 9))
    assert filas[0]["codigo"] == "P0001" and filas[0]["comidas_cumplidas"] == 2
    assert filas[0]["planes_cumplen_energia_macros"] == 1 and filas[0]["activo"] == 1
    texto = inv.csv_exportacion(db, date(2026, 11, 9))
    assert texto.startswith("﻿codigo,semana,")
    assert "@" not in texto and "u1@example.com" not in texto
    ind = inv.indicadores(db, date(2026, 11, 9))
    assert ind["x1_1"] == 100 and ind["x1_2"] == 100 and ind["x2_2"] == 0   # llegó a la semana 2 (final) sin registros


def test_api_exportacion_solo_para_investigador(cliente, db):
    cab = registrar(cliente)
    assert cliente.get("/api/investigacion/exportacion.csv", headers=cab).status_code == 403
    db.scalar(select(Usuario)).rol = "admin"
    db.commit()
    assert cliente.get("/api/investigacion/indicadores", headers=cab).status_code == 403
    db.scalar(select(Usuario)).rol = "investigador"
    db.commit()
    r = cliente.get("/api/investigacion/exportacion.csv", headers=cab)
    assert r.status_code == 200 and r.headers["content-type"].startswith("text/csv")
    assert "attachment" in r.headers["content-disposition"]
    assert list(csv.reader(io.StringIO(r.text.lstrip("﻿"))))[0] == inv.COLUMNAS
    assert cliente.get("/api/investigacion/indicadores", headers=cab).json()["participantes"] == 0
    assert cliente.get("/api/auth/yo", headers=cab).json()["codigo"] == "P0001"


# --- RNF04: cifrado y configuración de producción ----------------------------------------------------------
def test_datos_de_salud_cifrados_en_la_base(cliente, db):
    cab = registrar(cliente)
    cliente.post("/api/cribado", headers=cab, json=CRIBADO_APTO)
    cliente.put("/api/perfil", headers=cab, json=PERFIL_CP02)
    peso, alergias = db.execute(text("SELECT r.peso_kg, p.alergias FROM registros_peso r "
                                     "JOIN perfiles p ON p.usuario_id = r.usuario_id")).one()
    respuestas = db.execute(text("SELECT respuestas FROM cribados")).scalar()
    # El texto cifrado es aleatorio y puede contener «80» por azar: se compara el valor completo
    assert peso not in ("80", "80.0") and "maní" not in alergias and "scoff" not in respuestas
    assert all(v.startswith("gAAAAA") for v in (peso, alergias, respuestas))  # formato Fernet
    assert cliente.get("/api/perfil", headers=cab).json()["alergias"] == ["maní"]


def test_produccion_exige_claves_y_postgresql(monkeypatch):
    s = Settings(entorno="produccion", clave_cifrado="", database_url="sqlite:///x.db")
    with pytest.raises(RuntimeError, match="CLAVE_SECRETA.*CLAVE_CIFRADO.*PostgreSQL"):
        s.revisar_despliegue()
    Settings(entorno="produccion", clave_secreta="x" * 40, clave_cifrado="k",
             database_url="postgresql+psycopg://u:c@h/db").revisar_despliegue()
    monkeypatch.setattr(cifrado.settings, "entorno", "produccion")
    monkeypatch.setattr(cifrado.settings, "clave_cifrado", "")
    cifrado._fernet.cache_clear()
    try:
        with pytest.raises(RuntimeError, match="CLAVE_CIFRADO"):
            cifrado.cifrar("80")
    finally:
        monkeypatch.undo()
        cifrado._fernet.cache_clear()


def test_rotacion_de_claves():
    from cryptography.fernet import Fernet
    vieja, nueva = Fernet.generate_key().decode(), Fernet.generate_key().decode()
    token = Fernet(vieja).encrypt(b"80.5").decode()
    s = cifrado.settings
    original = s.clave_cifrado
    try:
        s.clave_cifrado = f"{nueva},{vieja}"
        cifrado._fernet.cache_clear()
        assert cifrado.descifrar(token) == "80.5"
    finally:
        s.clave_cifrado = original
        cifrado._fernet.cache_clear()


# --- Despliegue: el servidor entrega la aplicación compilada ---------------------------------------------
def test_montar_frontend(tmp_path):
    (tmp_path / "index.html").write_text("<html>inicio</html>", encoding="utf-8")
    (tmp_path / "sw.js").write_text("// sw", encoding="utf-8")
    (tmp_path.parent / "secreto.txt").write_text("no", encoding="utf-8")
    app = FastAPI()
    montar_frontend(app, tmp_path)
    c = TestClient(app)
    assert c.get("/sw.js").text == "// sw"
    assert "inicio" in c.get("/plan").text and "inicio" in c.get("/").text   # rutas de React
    assert c.get("/api/no-existe").status_code == 404
    assert "no" != c.get("/../secreto.txt").text and "inicio" in c.get("/%2e%2e/secreto.txt").text


# --- Tarea semanal (HU16) ------------------------------------------------------------------------------------
def test_tarea_genera_el_plan_de_quien_termino_su_semana(db, con_catalogo):
    from app.models import Cribado
    perfil = tres_semanas(db, [4])
    db.add(Cribado(usuario_id=1, scoff_puntaje=0, respuestas={}, apto=True))
    db.add(SuscripcionPush(usuario_id=1, endpoint="https://push.example.com/a", p256dh="k", auth="a"))
    db.commit()
    assert generar_planes_vencidos(db, LUNES + timedelta(days=6)) == 0           # aún no termina
    assert generar_planes_vencidos(db, LUNES + timedelta(days=7)) == 1
    vigente = db.scalar(select(PlanAlimentario).where(PlanAlimentario.vigente))
    assert vigente.inicio == LUNES + timedelta(days=7)
    assert db.scalar(select(Recalibracion)).regla == "avanzar"
    aviso = db.scalar(select(Notificacion).where(Notificacion.clave == "plan_semanal"))
    assert aviso is not None and "28 de 28" in aviso.cuerpo
    assert generar_planes_vencidos(db, LUNES + timedelta(days=8)) == 0           # ya tiene plan
    assert perfil.usuario_id == 1


# --- Prueba integral por la API: tres semanas de un participante -------------------------------------------
def test_integral_tres_semanas(cliente, db, monkeypatch, con_catalogo):
    from tests.catalogo_sintetico import catalogo
    from app.models import Preparacion
    reloj = Reloj(monkeypatch, datetime(2026, 11, 2, 8, 0))
    for c in catalogo():
        db.add(Preparacion(id=c.id, nombre=c.nombre, tipo_comida=c.tipo))
    db.commit()
    cab = registrar(cliente)
    cliente.post("/api/cribado", headers=cab, json=CRIBADO_APTO)
    cliente.put("/api/perfil", headers=cab, json=PERFIL_CP02)
    assert cliente.get("/api/requerimientos", headers=cab).json()["meta_kcal"] == 2050
    plan = cliente.post("/api/planes", headers=cab).json()
    assert plan["recalibracion"] is None and plan["simplificado"] is False

    pesos_semana = [78.7, 77.4]
    for semana in range(2):
        for d in range(7):
            dia = date(2026, 11, 2) + timedelta(days=7 * semana + d)
            reloj.ir(datetime.combine(dia, datetime.min.time()).replace(hour=21))
            for t in ("desayuno", "almuerzo", "cena", "refrigerio"):
                assert cliente.post("/api/habitos/registros", headers=cab,
                                    json={"fecha": str(dia), "tipo_comida": t}).status_code == 201
        lunes = date(2026, 11, 9) + timedelta(days=7 * semana)
        reloj.ir(datetime.combine(lunes, datetime.min.time()).replace(hour=7))
        r = cliente.post("/api/habitos/peso", headers=cab, json={"peso_kg": pesos_semana[semana]})
        assert r.status_code == 201, r.text
        plan = cliente.post("/api/planes", headers=cab).json()
        assert f"semana {semana + 1} cumplió 28 de 28" in plan["recalibracion"]

    # la segunda semana con −1,3 kg activó la alerta (CP09); sin déficit, la meta ya es el gasto total
    assert r.json()["alerta"] is not None
    alertas = cliente.get("/api/habitos/alertas", headers=cab).json()
    # la meta se recalculó con 77,4 kg (14 días) y la alerta la mantiene en el gasto total
    assert len(alertas) == 1 and alertas[0]["meta_kcal_despues"] == alertas[0]["meta_kcal_antes"]
    assert plan["meta_kcal"] == alertas[0]["meta_kcal_despues"]
    assert cliente.post(f"/api/habitos/alertas/{alertas[0]['id']}/leida", headers=cab).status_code == 204
    assert cliente.get("/api/habitos/alertas", headers=cab).json() == []
    semana = cliente.get("/api/habitos/semana", headers=cab).json()
    assert semana["recalibracion"]["regla"] == "avanzar" and semana["meta_gradual"] == rc.METAS_GRADUALES[2]
    r = cliente.put(f"/api/habitos/recalibraciones/{semana['recalibracion']['id']}/dificultad", headers=cab,
                    json={"dificultad": "gusto"})
    assert "Cambiar" in r.json()["consejo"]
    assert "no se reduce" in cliente.get("/api/requerimientos", headers=cab).json()["explicacion"]

    # el investigador ve dos semanas completas con 100 % de adherencia
    db.add(Usuario(email="equipo@example.com", hash_clave="x", rol="investigador"))
    db.commit()
    from app.seguridad import crear_token
    inv_cab = {"Authorization": f"Bearer {crear_token(db.scalar(select(Usuario).where(Usuario.rol == 'investigador')))}"}
    ind = cliente.get("/api/investigacion/indicadores", headers=inv_cab).json()
    assert ind["participantes"] == 1 and ind["x2_1"] == pytest.approx(100 * 56 / 60, abs=0.1)
    assert ind["x1_1"] == 100 and ind["x1_2"] == 100 and len(ind["alertas"]) == 1
    assert db.scalar(select(MetaEnergetica).order_by(MetaEnergetica.id.desc())).motivo == "alerta"
    assert db.scalar(select(Alerta)).leida


def test_usa_el_plan_del_presupuesto_minimo_si_cabe(monkeypatch):
    """Si las dos primeras resoluciones se quedan sin tiempo, pero la del presupuesto mínimo encuentra un plan
    dentro del presupuesto, se usa ese plan en lugar de informar que no hay plan."""
    from app.calculos import plan as modelo
    from tests.catalogo_sintetico import catalogo
    original = modelo._resolver

    def sin_tiempo(*args, **kwargs):
        return original(*args, **kwargs) if kwargs.get("minimizar_presupuesto") else (None, None)
    monkeypatch.setattr(modelo, "_resolver", sin_tiempo)
    r = modelo.generar_plan(catalogo(), 1550, 15)
    assert r.factible and r.variedad_relajada and r.presupuesto_minimo is None
    assert all(sum(c.costo for c in r.dia(d)) <= 15 + 1e-6 for d in range(modelo.DIAS))

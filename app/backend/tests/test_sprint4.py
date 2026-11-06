"""Sprint 4: HU11 cambiar un plato, HU12 rutina «si-entonces», HU13 registro de un toque y peso semanal,
HU14 recordatorios y reenganche, HU15 progreso, rachas y logros. Datos sintéticos."""
from datetime import date, datetime, timedelta

import pytest
from pywebpush import WebPushException
from sqlalchemy import select

from app import tiempo
from app.calculos.plan import TIPOS, generar_plan
from app.models import (ComidaPlanificada, Logro, MomentoComida, Notificacion, Perfil, PlanAlimentario,
                        PlatoRechazado, Preparacion, RegistroComida, RegistroPeso, SuscripcionPush, Usuario)
from app.servicios import habitos as h
from app.servicios import planes as servicio_planes
from app.servicios import recordatorios as rec
from app.servicios import sustituciones as sus
from tests import datos_sinteticos as ds
from tests.catalogo_sintetico import catalogo
from tests.conftest import CRIBADO_APTO, PERFIL_CP02, registrar

LUNES = date(2026, 11, 2)  # semana del 2 al 8 de noviembre de 2026


class Reloj:
    """Fija la hora de Lima que ve la aplicación."""

    def __init__(self, monkeypatch, momento: datetime):
        self.momento = momento.replace(tzinfo=tiempo.ZONA_LIMA)
        monkeypatch.setattr(tiempo, "ahora", lambda: self.momento)

    def ir(self, momento: datetime):
        self.momento = momento.replace(tzinfo=tiempo.ZONA_LIMA)


@pytest.fixture
def reloj(monkeypatch):
    return Reloj(monkeypatch, datetime(2026, 11, 4, 12, 0))


def plan_sintetico(db, usuario_id=1, inicio=LUNES, presupuesto=15.0, meta=1550.0):
    """Usuario, perfil y plan semanal generado por el optimizador con el catálogo sintético."""
    if db.get(Usuario, usuario_id) is None:
        db.add(Usuario(id=usuario_id, email=f"u{usuario_id}@example.com", hash_clave="x"))
    for c in catalogo():
        if db.get(Preparacion, c.id) is None:
            db.add(Preparacion(id=c.id, nombre=c.nombre, tipo_comida=c.tipo))
    perfil = db.get(Perfil, usuario_id) or Perfil(
        usuario_id=usuario_id, edad=35, sexo="F", talla_cm=160, nivel_actividad="sedentario", distrito="Lima",
        presupuesto_diario=presupuesto, preferencias=[], alergias=[])
    db.add(perfil)
    r = generar_plan(catalogo(), meta, presupuesto)
    assert r.factible
    plan = PlanAlimentario(usuario_id=usuario_id, inicio=inicio, meta_kcal=meta, presupuesto_diario=presupuesto,
                           costo_semanal=sum(c.costo for c in r.comidas))
    db.add(plan)
    db.flush()
    for c in r.comidas:
        db.add(ComidaPlanificada(plan_id=plan.id, dia=c.dia, tipo_comida=c.tipo, preparacion_id=c.candidato.id,
                                 tamano=c.tamano, energia_kcal=c.energia, costo=c.costo))
    db.commit()
    return perfil, plan


def registrar_dias(db, fechas, usuario_id=1, tipos=TIPOS):
    for f in fechas:
        for t in tipos:
            db.add(RegistroComida(usuario_id=usuario_id, fecha=f, tipo_comida=t,
                                  registrado_en=datetime.combine(f, datetime.min.time())))
    db.commit()


# --- HU11: cambiar un plato --------------------------------------------------------------------------
@pytest.fixture
def con_catalogo(monkeypatch):
    """Los candidatos salen del catálogo sintético, sin los platos rechazados por el usuario."""
    def candidatos(db, perfil, precios):
        rechazados = set(db.scalars(select(PlatoRechazado.preparacion_id)
                                    .where(PlatoRechazado.usuario_id == perfil.usuario_id)))
        return [c for c in catalogo() if c.id not in rechazados], []
    monkeypatch.setattr(sus, "candidatos", candidatos)
    monkeypatch.setattr(servicio_planes, "candidatos", candidatos)


def test_hu11_alternativas_cumplen_energia_y_presupuesto(db, con_catalogo):
    perfil, plan = plan_sintetico(db)
    comidas = list(db.scalars(select(ComidaPlanificada).where(ComidaPlanificada.plan_id == plan.id)))
    probadas = 0
    for comida in comidas:
        resto = [c for c in comidas if c.dia == comida.dia and c.id != comida.id]
        alternativas = sus.alternativas(db, perfil, plan, comida)
        assert len(alternativas) <= sus.MAX_ALTERNATIVAS
        for a in alternativas:
            tipo = next(c.tipo for c in catalogo() if c.id == a.preparacion_id)
            assert tipo == comida.tipo_comida and a.preparacion_id != comida.preparacion_id
            assert abs(a.energia_kcal - comida.energia_kcal) <= 0.10 * comida.energia_kcal + 1e-6
            dia = sum(c.energia_kcal for c in resto) + a.energia_kcal
            assert 0.9 * plan.meta_kcal - 1e-6 <= dia <= 1.1 * plan.meta_kcal + 1e-6
            assert a.costo_dia == pytest.approx(sum(c.costo for c in resto) + a.costo)
            assert a.costo_dia <= plan.presupuesto_diario + 1e-6
            probadas += 1
    assert probadas > 0


def test_hu11_el_cambio_actualiza_el_plan_y_el_plato_no_vuelve(db, con_catalogo):
    perfil, plan = plan_sintetico(db)
    comida = db.scalars(select(ComidaPlanificada).where(ComidaPlanificada.plan_id == plan.id)).first()
    rechazado = comida.preparacion_id
    elegida = sus.alternativas(db, perfil, plan, comida)[0]
    costo_antes = plan.costo_semanal - comida.costo
    sus.cambiar(db, perfil, plan, comida, elegida.preparacion_id)
    assert comida.preparacion_id == elegida.preparacion_id and comida.tamano == elegida.tamano
    assert plan.costo_semanal == pytest.approx(costo_antes + elegida.costo)
    assert db.scalar(select(PlatoRechazado.preparacion_id)) == rechazado
    # el plato rechazado ya no aparece como alternativa en ninguna comida
    for c in db.scalars(select(ComidaPlanificada).where(ComidaPlanificada.plan_id == plan.id)):
        assert rechazado not in [a.preparacion_id for a in sus.alternativas(db, perfil, plan, c)]
    # ni en un plan nuevo
    nuevo, _ = servicio_planes.crear_plan(db, 1, perfil, 1550, inicio=LUNES + timedelta(days=7))
    usadas = db.scalars(select(ComidaPlanificada.preparacion_id).where(ComidaPlanificada.plan_id == nuevo.id))
    assert rechazado not in set(usadas)


def test_hu11_no_acepta_una_preparacion_que_no_es_alternativa(db, con_catalogo):
    perfil, plan = plan_sintetico(db)
    comida = db.scalars(select(ComidaPlanificada).where(ComidaPlanificada.tipo_comida == "desayuno")).first()
    almuerzo = next(c.id for c in catalogo() if c.tipo == "almuerzo")
    with pytest.raises(sus.CambioNoPermitido):
        sus.cambiar(db, perfil, plan, comida, almuerzo)


def test_hu11_los_platos_rechazados_se_excluyen_del_catalogo_real(db):
    a = ds.todo(db)
    p1 = ds.preparacion(db, a, nombre="Plato A", tipo="almuerzo")
    ds.preparacion(db, a, nombre="Plato B", tipo="almuerzo")
    db.add(Usuario(id=1, email="u@example.com", hash_clave="x"))
    db.add(PlatoRechazado(usuario_id=1, preparacion_id=p1.id))
    db.commit()
    perfil = Perfil(usuario_id=1, edad=35, sexo="F", talla_cm=160, nivel_actividad="sedentario", distrito="Lima",
                    presupuesto_diario=15, preferencias=[], alergias=[])
    from app.servicios.costos import Precios
    lista, _ = servicio_planes.candidatos(db, perfil, Precios(db, hoy=ds.HOY))
    assert [c.nombre for c in lista] == ["Plato B"]


# --- HU12: rutina «si-entonces» -----------------------------------------------------------------------
def test_hu12_momentos_por_defecto_y_guardados(db):
    db.add(Usuario(id=1, email="u@example.com", hash_clave="x"))
    m = {x["tipo_comida"]: x for x in h.momentos(db, 1)}
    assert set(m) == set(TIPOS) and not any(x["definido"] for x in m.values())
    h.guardar_momentos(db, 1, [{"tipo_comida": "almuerzo", "momento": "Al llegar a casa a mediodía",
                                "hora": "13:15", "recordatorio": True}])
    m = {x["tipo_comida"]: x for x in h.momentos(db, 1)}
    assert m["almuerzo"]["definido"] and m["almuerzo"]["hora"] == "13:15"
    assert (h.frase_si_entonces("Al llegar a casa a mediodía", "almuerzo", "Arroz con pollo")
            == "Si al llegar a casa a mediodía, entonces almuerzo: Arroz con pollo.")


# --- HU13: registro de un toque y peso semanal -------------------------------------------------------
def test_hu13_registro_de_comidas_hoy_y_ayer(db, reloj):
    plan_sintetico(db)
    hoy = reloj.momento.date()
    h.registrar_comida(db, 1, hoy, "almuerzo")
    h.registrar_comida(db, 1, hoy, "almuerzo")  # un segundo toque no duplica
    assert len(h.registros_de_fecha(db, 1, hoy)) == 1
    h.registrar_comida(db, 1, hoy - timedelta(days=1), "cena")
    with pytest.raises(h.RegistroNoPermitido, match="hoy y de ayer"):
        h.registrar_comida(db, 1, hoy - timedelta(days=2), "cena")
    with pytest.raises(h.RegistroNoPermitido, match="aún no llega"):
        h.registrar_comida(db, 1, hoy + timedelta(days=1), "cena")
    reloj.ir(datetime(2026, 11, 9, 12, 0))  # el plan cubría del 2 al 8 de noviembre
    with pytest.raises(h.RegistroNoPermitido, match="no está en su plan"):
        h.registrar_comida(db, 1, date(2026, 11, 9), "cena")


def test_hu13_deshacer_solo_el_mismo_dia(db, reloj):
    plan_sintetico(db)
    hoy = reloj.momento.date()
    h.registrar_comida(db, 1, hoy, "desayuno")
    h.deshacer_registro(db, 1, hoy, "desayuno")
    assert h.registros_de_fecha(db, 1, hoy) == {}
    h.registrar_comida(db, 1, hoy, "cena")
    reloj.ir(datetime(2026, 11, 5, 8, 0))
    with pytest.raises(h.RegistroNoPermitido, match="mismo día"):
        h.deshacer_registro(db, 1, hoy, "cena")


def test_hu13_peso_una_vez_por_semana_y_cambios_imposibles(db):
    db.add(Usuario(id=1, email="u@example.com", hash_clave="x"))
    db.add(RegistroPeso(usuario_id=1, fecha=LUNES, peso_kg=80))
    db.commit()
    r = h.registrar_peso(db, 1, 79.5, False, LUNES + timedelta(days=3))
    assert not r.registrado and "09/11" in r.mensaje
    assert h.registrar_peso(db, 1, 79.4, False, LUNES + timedelta(days=7)).registrado
    # el mismo día se puede corregir
    assert h.registrar_peso(db, 1, 79.2, False, LUNES + timedelta(days=7)).registrado
    pesos = list(db.scalars(select(RegistroPeso.peso_kg).order_by(RegistroPeso.fecha)))
    assert pesos == [80, 79.2]
    # más de 5 kg en una semana pide confirmación
    r = h.registrar_peso(db, 1, 73.0, False, LUNES + timedelta(days=14))
    assert r.requiere_confirmacion and "6,2 kg" in r.mensaje
    assert h.registrar_peso(db, 1, 73.0, True, LUNES + timedelta(days=14)).registrado
    # 6 kg en tres semanas no es un cambio imposible
    assert not h.registrar_peso(db, 1, 67.5, False, LUNES + timedelta(days=35)).requiere_confirmacion


# --- HU15: progreso, rachas y logros -----------------------------------------------------------------
def dias(desde: date, n: int) -> set[date]:
    return {desde + timedelta(days=k) for k in range(n)}


@pytest.mark.parametrize("fechas, hoy, esperado", [
    (set(), LUNES, 0),
    (dias(LUNES, 5), LUNES + timedelta(days=4), 5),                         # lunes a viernes
    (dias(LUNES, 3), LUNES + timedelta(days=3), 3),                         # hoy aún sin registro
    (dias(LUNES, 3) | dias(LUNES + timedelta(days=4), 2), LUNES + timedelta(days=5), 5),  # un comodín
    (dias(LUNES, 2) | {LUNES + timedelta(days=4)}, LUNES + timedelta(days=4), 1),        # dos faltas
    (dias(LUNES, 2) | dias(LUNES + timedelta(days=7), 3) - {LUNES + timedelta(days=8)},
     LUNES + timedelta(days=9), 2),
    (dias(LUNES, 5) | dias(LUNES + timedelta(days=6), 7) - {LUNES + timedelta(days=10)},
     LUNES + timedelta(days=12), 11),                                       # un comodín por semana
    (dias(LUNES, 3), LUNES + timedelta(days=5), 0),                         # dos días sin registro
])
def test_hu15_racha_con_comodin_semanal(fechas, hoy, esperado):
    assert h.racha(fechas, hoy) == esperado


def test_hu15_adherencia_semanal(db, reloj):
    plan_sintetico(db)
    plan_sintetico(db, inicio=LUNES + timedelta(days=7))
    registrar_dias(db, dias(LUNES, 7))                                   # semana 1: todo
    registrar_dias(db, dias(LUNES + timedelta(days=7), 2), tipos=["almuerzo", "cena"])
    reloj.ir(datetime(2026, 11, 11, 20, 0))                               # miércoles de la semana 2
    s = h.adherencia_semanal(db, 1, reloj.momento.date())
    assert [x["semana"] for x in s] == [1, 2]
    assert s[0]["planificadas"] == 28 and s[0]["cumplidas"] == 28 and s[0]["adherencia"] == 1.0
    assert s[0]["completa"] and not s[1]["completa"]
    assert s[1]["planificadas"] == 12 and s[1]["cumplidas"] == 4           # lunes a miércoles
    assert s[1]["adherencia"] == pytest.approx(0.333, abs=0.001)


def test_hu15_logros_se_conservan_y_nivel(db, reloj):
    plan_sintetico(db)
    plan_sintetico(db, inicio=LUNES + timedelta(days=7))
    registrar_dias(db, dias(LUNES, 7))
    hoy = LUNES + timedelta(days=7)
    nuevos = h.actualizar_logros(db, 1, hoy)
    assert {"primer_registro", "racha_3", "racha_7", "semana_80"} <= set(nuevos)
    assert "racha_14" not in nuevos
    # la racha se corta, pero los logros quedan
    assert h.actualizar_logros(db, 1, hoy + timedelta(days=5)) == []
    assert h.racha(h.fechas_con_registro(db, 1), hoy + timedelta(days=5)) == 0
    assert len(list(db.scalars(select(Logro)))) == len(nuevos)
    assert h.nivel(7) == {"nombre": "En marcha", "numero": 2, "siguiente": "Constante", "faltan_dias": 14}
    assert h.nivel(70)["nombre"] == "Hábito" and h.nivel(70)["siguiente"] is None


# --- HU14: recordatorios y reenganche ----------------------------------------------------------------
def suscribir(db, usuario_id=1, endpoint="https://push.example.com/abc"):
    db.add(SuscripcionPush(usuario_id=usuario_id, endpoint=endpoint, p256dh="clave", auth="auth"))
    db.commit()


def test_hu14_recordatorio_en_el_momento_elegido(db):
    plan_sintetico(db)
    suscribir(db)
    db.add(MomentoComida(usuario_id=1, tipo_comida="almuerzo", momento="Al llegar a casa a mediodía",
                         hora="13:00", recordatorio=True))
    db.add(MomentoComida(usuario_id=1, tipo_comida="cena", momento="Al llegar del trabajo",
                         hora="19:00", recordatorio=False))
    db.commit()
    enviados = []
    martes = datetime(2026, 11, 3, 12, 59)
    assert rec.revisar(db, martes, lambda s, d: enviados.append(d)) == 0
    assert rec.revisar(db, martes.replace(hour=13, minute=5), lambda s, d: enviados.append(d)) == 1
    assert "Si al llegar a casa a mediodía, entonces almuerzo:" in enviados[0]
    # no se repite en el mismo día
    assert rec.revisar(db, martes.replace(hour=13, minute=6), lambda s, d: enviados.append(d)) == 0
    # recordatorio desactivado: no se envía
    assert rec.recordatorios_pendientes(db, martes.replace(hour=19, minute=1)) == []
    # si la comida ya se registró, no hace falta recordarla
    registrar_dias(db, [LUNES + timedelta(days=2)], tipos=["almuerzo"])
    assert rec.recordatorios_pendientes(db, datetime(2026, 11, 4, 13, 1)) == []


def test_hu14_suscripcion_vencida_se_elimina(db):
    plan_sintetico(db)
    suscribir(db)

    class Respuesta:
        status_code = 410

    def falla(s, d):
        raise WebPushException("vencida", response=Respuesta())
    mensaje = rec.Mensaje(1, "almuerzo", "t", "c")
    assert rec.enviar(db, [mensaje], datetime(2026, 11, 3, 13, 0), falla) == 0
    assert db.scalar(select(SuscripcionPush)) is None
    assert db.scalar(select(Notificacion)).dispositivos == 0


def test_hu14_reenganche_tras_tres_dias_sin_registros(db, monkeypatch):
    monkeypatch.setattr(rec.settings, "hora_reenganche", "10:00")
    plan_sintetico(db)
    suscribir(db)
    registrar_dias(db, [LUNES])
    jueves = LUNES + timedelta(days=3)
    assert h.mensaje_reenganche(db, 1, jueves) is None                   # el lunes sí registró
    viernes = LUNES + timedelta(days=4)
    texto = h.mensaje_reenganche(db, 1, viernes, "10:00")
    assert texto and "3 días" in texto and "almuerzo" in texto            # siguiente comida del día
    enviados = []
    assert rec.revisar(db, datetime.combine(viernes, datetime.min.time()).replace(hour=10, minute=2),
                       lambda s, d: enviados.append(d)) == 1
    assert "¿Retomamos" in enviados[0]
    # como máximo un mensaje cada tres días
    sabado = datetime.combine(viernes + timedelta(days=1), datetime.min.time()).replace(hour=10)
    assert rec.reenganches_pendientes(db, sabado) == []
    # al registrar una comida, deja de proponerse
    registrar_dias(db, [viernes + timedelta(days=1)], tipos=["desayuno"])
    assert h.mensaje_reenganche(db, 1, viernes + timedelta(days=1)) is None


# --- Recorrido por la API ----------------------------------------------------------------------------
def test_api_sprint4(cliente, db, monkeypatch, con_catalogo):
    reloj = Reloj(monkeypatch, datetime(2026, 11, 2, 7, 30))
    for c in catalogo():
        db.add(Preparacion(id=c.id, nombre=c.nombre, tipo_comida=c.tipo))
    db.commit()
    cab = registrar(cliente)
    cliente.post("/api/cribado", headers=cab, json=CRIBADO_APTO)
    cliente.put("/api/perfil", headers=cab, json=PERFIL_CP02)
    plan = cliente.post("/api/planes", headers=cab).json()

    # HU11
    comida = plan["dias"][0]["comidas"][1]
    alt = cliente.get(f"/api/planes/actual/comidas/{comida['id']}/alternativas", headers=cab).json()
    assert 1 <= len(alt) <= 3
    r = cliente.put(f"/api/planes/actual/comidas/{comida['id']}", headers=cab,
                    json={"preparacion_id": alt[0]["preparacion_id"]})
    assert r.status_code == 200, r.text
    assert r.json()["dias"][0]["comidas"][1]["preparacion_id"] == alt[0]["preparacion_id"]
    assert cliente.put(f"/api/planes/actual/comidas/{comida['id']}", headers=cab,
                       json={"preparacion_id": comida["preparacion_id"]}).status_code == 422
    assert cliente.get("/api/planes/actual/comidas/99999/alternativas", headers=cab).status_code == 404

    # HU12
    momentos = [{"tipo_comida": t, "momento": f"Momento de {t}", "hora": hora, "recordatorio": True}
                for t, hora in [("desayuno", "07:00"), ("almuerzo", "13:00"), ("cena", "19:30"),
                                ("refrigerio", "16:30")]]
    r = cliente.put("/api/habitos/momentos", headers=cab, json=momentos)
    assert r.status_code == 200 and r.json()["logros_nuevos"] == ["Rutina definida"]
    assert cliente.put("/api/habitos/momentos", headers=cab,
                       json=[{**momentos[0], "hora": "25:00"}]).status_code == 422

    # HU13
    hoy = cliente.get("/api/habitos/hoy", headers=cab).json()
    assert [d["etiqueta"] for d in hoy["dias"]] == ["Hoy"]                     # el plan empieza hoy
    primera = hoy["dias"][0]["comidas"][0]
    assert primera["tipo_comida"] == "desayuno" and primera["frase"].startswith("Si momento de desayuno")
    r = cliente.post("/api/habitos/registros", headers=cab, json={"fecha": hoy["fecha"], "tipo_comida": "desayuno"})
    assert r.status_code == 201 and r.json()["racha"] == 1 and "Primer paso" in r.json()["logros_nuevos"]
    hoy = cliente.get("/api/habitos/hoy", headers=cab).json()
    assert hoy["dias"][0]["comidas"][0]["cumplida"] and hoy["dias"][0]["comidas"][0]["puede_deshacer"]
    assert cliente.delete(f"/api/habitos/registros/{hoy['fecha']}/desayuno", headers=cab).status_code == 204
    assert cliente.delete(f"/api/habitos/registros/{hoy['fecha']}/desayuno", headers=cab).status_code == 422
    assert hoy["peso"]["toca_registrar"] is False                             # el peso del perfil es de hoy
    assert cliente.post("/api/habitos/peso", headers=cab, json={"peso_kg": 79.8}).status_code == 201  # corrige

    # HU15
    p = cliente.get("/api/habitos/progreso", headers=cab).json()
    assert p["racha"] == 0 and p["nivel"]["nombre"] == "Inicio"
    assert [x["peso_kg"] for x in p["pesos"]] == [79.8]
    assert p["semanas"][0]["planificadas"] == 4
    assert {x["codigo"] for x in p["logros"] if x["obtenido_en"]} == {"primer_registro", "rutina"}

    # HU14
    monkeypatch.setattr(rec.settings, "vapid_clave_publica", "")
    assert cliente.get("/api/recordatorios/configuracion", headers=cab).json()["disponible"] is False
    sus_ = {"endpoint": "https://push.example.com/xyz", "p256dh": "k", "auth": "a"}
    assert cliente.post("/api/recordatorios/suscripcion", headers=cab, json=sus_).status_code == 201
    assert cliente.post("/api/recordatorios/suscripcion", headers=cab, json=sus_).status_code == 201
    assert cliente.get("/api/recordatorios/configuracion", headers=cab).json()["dispositivos"] == 1
    assert cliente.post("/api/recordatorios/suscripcion", headers=cab,
                        json={**sus_, "endpoint": "http://inseguro"}).status_code == 422
    assert cliente.delete("/api/recordatorios/suscripcion", headers=cab,
                          params={"endpoint": sus_["endpoint"]}).status_code == 204
    assert cliente.get("/api/recordatorios/configuracion", headers=cab).json()["dispositivos"] == 0

    # HU13: peso de la semana siguiente con un cambio imposible
    reloj.ir(datetime(2026, 11, 9, 8, 0))
    assert cliente.get("/api/habitos/hoy", headers=cab).json()["peso"]["toca_registrar"] is True
    r = cliente.post("/api/habitos/peso", headers=cab, json={"peso_kg": 70})
    assert r.status_code == 409 and r.json()["detail"]["requiere_confirmacion"]
    r = cliente.post("/api/habitos/peso", headers=cab, json={"peso_kg": 70, "confirmar": True})
    assert r.status_code == 201 and r.json()["peso"]["toca_registrar"] is False


def test_contenidos_breves_un_consejo_por_semana_de_uso(db):
    """Contenidos breves (BCT 5.1): el consejo cambia cada semana desde el primer plan y se repite tras el último."""
    from app.servicios.consejos import CONSEJOS, consejo_de_la_semana

    db.add(Usuario(id=1, email="u1@example.com", hash_clave="x"))
    db.commit()
    assert consejo_de_la_semana(db, 1, LUNES)["semana"] == 1               # sin plan todavía
    db.add(PlanAlimentario(usuario_id=1, inicio=LUNES, meta_kcal=1550, presupuesto_diario=15, costo_semanal=70))
    db.commit()
    primera = consejo_de_la_semana(db, 1, LUNES + timedelta(days=6))
    assert primera["semana"] == 1 and primera["texto"] == CONSEJOS[0][0] and primera["por_que"]
    assert consejo_de_la_semana(db, 1, LUNES + timedelta(days=7))["texto"] == CONSEJOS[1][0]
    assert consejo_de_la_semana(db, 1, LUNES + timedelta(days=7 * len(CONSEJOS)))["texto"] == CONSEJOS[0][0]

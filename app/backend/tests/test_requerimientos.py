"""Pruebas de los cálculos base. Caso de control CP02 del Anexo 3:
mujer, 35 años, 80 kg, 160 cm, sedentaria -> TMR 1 464 kcal; GET ≈ 2 050 kcal; meta = GET (sin déficit) ≈ 2 050 kcal.
"""
import pytest

from app.calculos import requerimientos as r


def test_caso_de_control_cp02():
    req = r.calcular_requerimientos("F", 80, 160, 35, "sedentario")
    assert req.tmr == pytest.approx(1464)
    assert req.get == pytest.approx(2049.6)
    assert round(req.get, -1) == 2050
    assert req.meta == pytest.approx(2049.6)
    assert round(req.meta, -1) == 2050


def test_hombre_activo():
    req = r.calcular_requerimientos("M", 95, 175, 40, "activo")
    assert req.tmr == pytest.approx(1848.75)
    assert req.get == pytest.approx(1848.75 * 1.70)
    assert req.meta == pytest.approx(1848.75 * 1.70)


@pytest.mark.parametrize("sexo, minimo", [("F", 1200), ("M", 1500)])
def test_la_meta_no_baja_del_minimo(sexo, minimo):
    assert r.meta_energetica(1100, sexo) == minimo


def test_rangos_de_macronutrientes():
    rangos = r.rangos_macronutrientes(1600)
    assert rangos["proteinas"] == pytest.approx((60, 100))       # 15-25 % / 4 kcal/g
    assert rangos["grasas"] == pytest.approx((1600 * 0.20 / 9, 1600 * 0.30 / 9))
    assert rangos["carbohidratos"] == pytest.approx((180, 240))  # 45-60 % / 4 kcal/g


@pytest.mark.parametrize("args", [
    ("X", 80, 160, 35),
    ("F", 0, 160, 35),
    ("F", 80, -1, 35),
])
def test_datos_invalidos(args):
    with pytest.raises(ValueError):
        r.tmr_mifflin(*args)


def test_nivel_de_actividad_desconocido():
    with pytest.raises(ValueError):
        r.gasto_energetico_total(1500, "extremo")

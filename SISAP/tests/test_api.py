"""Pruebas de la interfaz del modulo SISAP sin acceso a internet."""
import json
import os
from datetime import date

import pandas as pd
import pytest

from sisap import api
from sisap.helpers import DIR_SISAP
from sisap.minorista_ciudades_scraper import MinoristaCiudadesScraper


def test_formato_largo_descarta_sin_dato_y_convierte_fechas():
    ancho = pd.DataFrame({
        'Producto': ['Papa amarilla', 'Tomate'],
        '06/10/2026': ['3.90', 'n.d.'],
        '07/10/2026': ['nd', '3.40'],
    })
    largo = api.a_formato_largo(ancho, ['Producto'])
    assert len(largo) == 2
    assert set(largo['fecha']) == {date(2026, 10, 6), date(2026, 10, 7)}
    papa = largo[largo['Producto'] == 'Papa amarilla'].iloc[0]
    assert papa['precio'] == pytest.approx(3.90)
    assert papa['fecha'] == date(2026, 10, 6)


def test_unidad_de():
    assert api.unidad_de('Kilogramo/1.00') == 'Kilogramo'
    assert api.unidad_de('Lata/1.00') == 'Lata'


def test_ciudades_json_se_lee_en_utf8():
    with open(os.path.join(DIR_SISAP, 'ciudades.json'), encoding='utf-8') as f:
        ciudades = json.load(f)
    assert ciudades['100000'] == 'Huánuco'
    assert ciudades['150000'] == 'Lima'


def _scraper_vacio():
    return MinoristaCiudadesScraper(date(2026, 10, 1), date(2026, 10, 7))


def test_onepl_une_las_dos_filas_de_leche_en_lima():
    df = pd.DataFrame([
        ['Leche reconstituida (azul) 395 gr', 'Lata/1.00', 'Lima', 150000, '3.80', 'n.d.'],
        ['Leche reconstituida (azul) 395 gr', 'Tarro/1.00', 'Lima', 150000, 'n.d.', '3.85'],
        ['Arroz extra', 'Kilogramo/1.00', 'Lima', 150000, '4.60', '4.70'],
    ], columns=['Producto', 'Unidad medida', 'Ciudad', 'Ubigeo', '06/10/2026', '07/10/2026'])
    res = _scraper_vacio().OnePL(df)
    leche = res[res['Producto'].str.startswith('Leche')]
    assert len(leche) == 1
    assert leche.iloc[0]['Unidad medida'] == 'Lata/1.00'
    assert leche.iloc[0]['06/10/2026'] == pytest.approx(3.80)
    assert leche.iloc[0]['07/10/2026'] == pytest.approx(3.85)
    assert len(res) == 2


def test_onepl_sin_leche_no_cambia_nada():
    df = pd.DataFrame([['Arroz extra', 'Kilogramo/1.00', 'Lima', 150000, '4.60']],
                      columns=['Producto', 'Unidad medida', 'Ciudad', 'Ubigeo', '07/10/2026'])
    pd.testing.assert_frame_equal(_scraper_vacio().OnePL(df), df)


def test_obtener_precios_informa_fuentes_fallidas(monkeypatch):
    fila = pd.DataFrame([[date(2026, 10, 7), 'mayorista_lima', 'mayorista', 'Santa Anita', 'Lima',
                          '150000', 'Arroz extra', None, 2.8]], columns=api.COLUMNAS)

    def falla(*args, **kwargs):
        raise api.ErrorExtraccion('Sin datos minorista por ciudad')

    monkeypatch.setattr(api, 'precios_mayoristas_lima', lambda d, h: fila)
    monkeypatch.setattr(api, 'precios_ciudades', falla)

    df = api.obtener_precios(date(2026, 10, 1), date(2026, 10, 7),
                             fuentes=('mayorista_lima', 'minorista_ciudades'))
    assert len(df) == 1
    assert df.attrs['errores'] == ['Sin datos minorista por ciudad']

    with pytest.raises(api.ErrorExtraccion):
        api.obtener_precios(date(2026, 10, 1), date(2026, 10, 7),
                            fuentes=('minorista_ciudades',))
    with pytest.raises(api.ErrorExtraccion):
        api.obtener_precios(date(2026, 10, 1), date(2026, 10, 7),
                            fuentes=('mayorista_lima', 'minorista_ciudades'), estricto=True)


@pytest.mark.red
def test_extraccion_real_mayoristas_lima():
    """Consulta el portal real: pytest -m red"""
    hoy = date.today()
    df = api.precios_mayoristas_lima(date.fromordinal(hoy.toordinal() - 7), hoy)
    assert not df.empty
    assert set(df.columns) == set(api.COLUMNAS)

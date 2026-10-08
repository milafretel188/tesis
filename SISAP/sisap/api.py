"""Interfaz del modulo SISAP para otros sistemas (por ejemplo, el backend de la plataforma).

A diferencia de main.py, no escribe CSV: devuelve los precios en formato largo, una fila por
producto, mercado (o ciudad) y fecha. Si una fuente no devuelve datos, lo informa con
ErrorExtraccion en lugar de solo registrarlo en el log.

Uso:
    from datetime import date, timedelta
    from sisap.api import obtener_precios
    df = obtener_precios(date.today() - timedelta(days=10), date.today())
"""
import logging
import re

import pandas as pd

from .mayorista_scraper import MayoristaScraper
from .mayorista_ciudades_scraper import MayoristaCiudadesScraper
from .minorista_ciudades_scraper import MinoristaCiudadesScraper

logger = logging.getLogger('SISAP')


class ErrorExtraccion(RuntimeError):
    """Una fuente del SISAP no devolvio datos (portal caido, cambio de formato o sin datos)."""


# Clave interna de MayoristaScraper -> nombre del mercado
MERCADOS_LIMA = {
    'santa_anita_precios': 'Santa Anita',
    'verduras_precios': 'Gran Mercado Mayorista de Lima',
    'frutas_precios': 'Mercado Mayorista N.° 2 de Frutas',
    'pollos_precios': 'Aves vivas',
}

FUENTES = ('mayorista_lima', 'minorista_ciudades', 'mayorista_ciudades')

COLUMNAS = ['fecha', 'fuente', 'tipo', 'mercado', 'ciudad', 'ubigeo', 'producto', 'unidad', 'precio']

_FECHA = re.compile(r'^\d{2}/\d{2}/\d{4}$')


def a_formato_largo(df, id_cols):
    """Convierte una tabla ancha del SISAP (una columna por fecha dd/mm/aaaa) en formato largo.

    Los valores sin dato ('n.d.', 'nd', vacios) se descartan.
    """
    fechas = [c for c in df.columns if _FECHA.match(str(c))]
    largo = df.melt(id_vars=id_cols, value_vars=fechas, var_name='fecha', value_name='precio')
    largo['precio'] = pd.to_numeric(largo['precio'], errors='coerce')
    largo = largo.dropna(subset=['precio'])
    largo['fecha'] = pd.to_datetime(largo['fecha'], format='%d/%m/%Y').dt.date
    return largo.reset_index(drop=True)


def unidad_de(etiqueta):
    """'Kilogramo/1.00' -> 'Kilogramo'."""
    return str(etiqueta).split('/')[0].strip()


def precios_mayoristas_lima(desde, hasta, mercados=None):
    """Precio promedio diario en los mercados mayoristas de Lima.

    El portal no indica la unidad; la comparacion con los precios minoristas de Lima
    (docs/decisiones/ADR-003) muestra que corresponden a soles por kilogramo (litro en aceites).
    """
    frames, fallidos = [], []
    for clave, nombre in (mercados or MERCADOS_LIMA).items():
        scraper = MayoristaScraper(clave, desde, hasta)
        try:
            scraper.extraer_datos()
            scraper.procesar_datos()
        except Exception as err:
            logger.debug(f'Error en el mercado {nombre}: {err}')
        if scraper.data.empty:
            fallidos.append(nombre)
            continue
        largo = a_formato_largo(scraper.data, ['Producto']).rename(columns={'Producto': 'producto'})
        largo['fuente'] = 'mayorista_lima'
        largo['tipo'] = 'mayorista'
        largo['mercado'] = nombre
        largo['ciudad'] = 'Lima'
        largo['ubigeo'] = '150000'
        largo['unidad'] = None
        frames.append(largo)
    if not frames:
        raise ErrorExtraccion(f'Sin datos de los mercados mayoristas de Lima: {", ".join(fallidos)}')
    if fallidos:
        logger.info(f'Mercados sin datos: {", ".join(fallidos)}')
    return pd.concat(frames, ignore_index=True)[COLUMNAS]


def precios_ciudades(desde, hasta, tipo='minorista'):
    """Precios por ciudad (28 ambitos). tipo: 'minorista' o 'mayorista'.

    En el mayorista, el precio ya viene dividido entre la equivalencia (soles por kg o litro).
    Las ciudades sin datos se omiten; solo se informa error si no llega ninguna.
    """
    if tipo not in ('minorista', 'mayorista'):
        raise ValueError("tipo debe ser 'minorista' o 'mayorista'")
    clase = MinoristaCiudadesScraper if tipo == 'minorista' else MayoristaCiudadesScraper
    scraper = clase(desde, hasta)
    try:
        scraper.extraer_datos()
    except Exception as err:
        raise ErrorExtraccion(f'Fallo la extraccion {tipo} por ciudad: {err}') from err
    if scraper.data.empty:
        raise ErrorExtraccion(f'Sin datos {tipo} por ciudad')

    ids = [c for c in ('Producto', 'Unidad medida', 'Equivalencia', 'Ciudad', 'Ubigeo') if c in scraper.data.columns]
    largo = a_formato_largo(scraper.data, ids).rename(columns={
        'Producto': 'producto', 'Ciudad': 'ciudad', 'Ubigeo': 'ubigeo', 'Unidad medida': 'unidad'})
    largo['ubigeo'] = largo['ubigeo'].astype(str).str.zfill(6)
    largo['unidad'] = 'kg o litro' if tipo == 'mayorista' else largo['unidad'].map(unidad_de)
    largo['fuente'] = f'{tipo}_ciudades'
    largo['tipo'] = tipo
    largo['mercado'] = None
    return largo[COLUMNAS]


def obtener_precios(desde, hasta, fuentes=FUENTES, estricto=False):
    """Extrae las fuentes pedidas y devuelve un solo DataFrame en formato largo (COLUMNAS).

    Con estricto=True, cualquier fuente fallida lanza ErrorExtraccion. Con estricto=False,
    las fuentes fallidas se listan en df.attrs['errores'] y solo se lanza error si fallan todas.
    """
    funciones = {
        'mayorista_lima': lambda: precios_mayoristas_lima(desde, hasta),
        'minorista_ciudades': lambda: precios_ciudades(desde, hasta, 'minorista'),
        'mayorista_ciudades': lambda: precios_ciudades(desde, hasta, 'mayorista'),
    }
    frames, errores = [], []
    for fuente in fuentes:
        if fuente not in funciones:
            raise ValueError(f'Fuente desconocida: {fuente}')
        try:
            frames.append(funciones[fuente]())
        except ErrorExtraccion as err:
            if estricto:
                raise
            logger.info(str(err))
            errores.append(str(err))
    if not frames:
        raise ErrorExtraccion('Ninguna fuente devolvio datos: ' + ' | '.join(errores))
    df = pd.concat(frames, ignore_index=True)
    df.attrs['errores'] = errores
    return df

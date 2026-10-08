"""Configuracion de logging del proyecto (archivo en logs/ y consola)."""
import logging
import os
from datetime import datetime
from .helpers import DIR_LOGS


def obtener_logger(nombre, carpeta=DIR_LOGS, nivel=logging.DEBUG):
    """Devuelve un logger que escribe en logs/<nombre>_<YYYYMMDD>.log y en consola (INFO+)."""
    logger = logging.getLogger(nombre)
    if logger.handlers:
        return logger
    logger.setLevel(nivel)
    os.makedirs(carpeta, exist_ok=True)
    fmt = logging.Formatter('%(asctime)s | %(levelname)-7s | %(module)s | %(message)s')

    archivo = logging.FileHandler(
        os.path.join(carpeta, f'{nombre}_{datetime.now():%Y%m%d}.log'), encoding='utf-8')
    archivo.setLevel(logging.DEBUG)
    archivo.setFormatter(fmt)

    consola = logging.StreamHandler()
    consola.setLevel(logging.INFO)
    consola.setFormatter(fmt)

    logger.addHandler(archivo)
    logger.addHandler(consola)
    return logger

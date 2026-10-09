"""Cifrado en la base de datos de los datos de salud más sensibles (RNF04, Ley N.º 29733).

Se cifran, con Fernet (AES-128 en modo CBC con HMAC-SHA256), el peso registrado, las respuestas del
cribado y las alergias. La clave va en la variable de entorno CLAVE_CIFRADO (se genera con
«python -m app.cli generar-clave-cifrado») y debe respaldarse: sin ella, esos datos no se pueden leer.
En desarrollo y en las pruebas se usa una clave fija, que nunca debe usarse en el despliegue.
Para cambiar la clave sin perder datos, CLAVE_CIFRADO admite varias claves separadas por comas: la primera
cifra y todas descifran.
"""
import base64
import hashlib
import json
from functools import lru_cache

from cryptography.fernet import Fernet, MultiFernet
from sqlalchemy import Text
from sqlalchemy.types import TypeDecorator

from .config import settings

_CLAVE_DESARROLLO = base64.urlsafe_b64encode(hashlib.sha256(b"solo-desarrollo-y-pruebas").digest())


@lru_cache
def _fernet() -> MultiFernet:
    claves = [c.strip() for c in settings.clave_cifrado.split(",") if c.strip()]
    if not claves:
        if settings.entorno == "produccion":
            raise RuntimeError("Falta CLAVE_CIFRADO: los datos de salud no se pueden guardar sin cifrar")
        claves = [_CLAVE_DESARROLLO.decode()]
    return MultiFernet([Fernet(c) for c in claves])


def cifrar(texto: str) -> str:
    return _fernet().encrypt(texto.encode()).decode()


def descifrar(token: str) -> str:
    return _fernet().decrypt(token.encode()).decode()


class Cifrado(TypeDecorator):
    """Columna de texto cifrado que en Python se ve como un número (`tipo="real"`) o un JSON (`tipo="json"`)."""
    impl = Text
    cache_ok = True

    def __init__(self, tipo: str = "json"):
        super().__init__()
        self.tipo = tipo

    def process_bind_param(self, valor, dialect):
        if valor is None:
            return None
        texto = repr(float(valor)) if self.tipo == "real" else json.dumps(valor, ensure_ascii=False)
        return cifrar(texto)

    def process_result_value(self, valor, dialect):
        if valor is None:
            return None
        texto = descifrar(valor)
        return float(texto) if self.tipo == "real" else json.loads(texto)

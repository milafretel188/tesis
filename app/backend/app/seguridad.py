"""Contraseñas con hash argon2, tokens de sesión JWT y control de acceso por rol (RNF04)."""
from datetime import datetime, timedelta, timezone

import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pwdlib import PasswordHash
from sqlalchemy.orm import Session

from .config import settings
from .db import get_db
from .models import Usuario

_hasher = PasswordHash.recommended()
_bearer = HTTPBearer(auto_error=False)
_ALGORITMO = "HS256"


def hash_clave(clave: str) -> str:
    return _hasher.hash(clave)


def verificar_clave(clave: str, hash_guardado: str) -> bool:
    return _hasher.verify(clave, hash_guardado)


def crear_token(usuario: Usuario) -> str:
    ahora = datetime.now(timezone.utc)
    datos = {"sub": str(usuario.id), "rol": usuario.rol, "iat": ahora,
             "exp": ahora + timedelta(hours=settings.horas_sesion)}
    return jwt.encode(datos, settings.clave_secreta, algorithm=_ALGORITMO)


def usuario_actual(credenciales: HTTPAuthorizationCredentials | None = Depends(_bearer),
                   db: Session = Depends(get_db)) -> Usuario:
    """Dependencia de FastAPI: devuelve el usuario del token o responde 401."""
    no_autorizado = HTTPException(status.HTTP_401_UNAUTHORIZED, "Sesión no válida o vencida",
                                  headers={"WWW-Authenticate": "Bearer"})
    if credenciales is None:
        raise no_autorizado
    try:
        datos = jwt.decode(credenciales.credentials, settings.clave_secreta, algorithms=[_ALGORITMO])
    except jwt.PyJWTError:
        raise no_autorizado
    usuario = db.get(Usuario, int(datos["sub"]))
    if usuario is None:
        raise no_autorizado
    return usuario


def requiere_rol(*roles: str):
    """Dependencia que solo deja pasar a usuarios con alguno de los roles indicados."""
    def _verificar(usuario: Usuario = Depends(usuario_actual)) -> Usuario:
        if usuario.rol not in roles:
            raise HTTPException(status.HTTP_403_FORBIDDEN, "No tiene permiso para esta acción")
        return usuario
    return _verificar

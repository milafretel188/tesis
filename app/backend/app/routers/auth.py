"""HU01: registro, consentimiento informado e inicio de sesión (RF01, RF02)."""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..db import get_db
from ..models import Consentimiento, Usuario
from ..referencia import CONSENTIMIENTO_TEXTO, CONSENTIMIENTO_VERSION
from ..schemas import ConsentimientoSalida, Credenciales, Registro, Token, UsuarioSalida
from ..seguridad import crear_token, hash_clave, usuario_actual, verificar_clave
from ..servicios.investigacion import codigo

router = APIRouter(prefix="/api", tags=["HU01 registro y sesión"])


@router.get("/consentimiento", response_model=ConsentimientoSalida)
def consentimiento():
    return ConsentimientoSalida(version=CONSENTIMIENTO_VERSION, texto=CONSENTIMIENTO_TEXTO)


@router.post("/auth/registro", response_model=Token, status_code=status.HTTP_201_CREATED)
def registro(datos: Registro, db: Session = Depends(get_db)):
    if not datos.acepta_consentimiento:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "Debe aceptar el consentimiento informado para continuar")
    if datos.version_consentimiento != CONSENTIMIENTO_VERSION:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "La versión del consentimiento cambió; vuelva a leerlo")
    email = datos.email.lower()
    if db.scalar(select(Usuario).where(Usuario.email == email)):
        raise HTTPException(status.HTTP_409_CONFLICT, "Ese correo ya está registrado")

    usuario = Usuario(email=email, hash_clave=hash_clave(datos.clave))
    db.add(usuario)
    db.flush()
    db.add(Consentimiento(usuario_id=usuario.id, version=datos.version_consentimiento))
    db.commit()
    return Token(token=crear_token(usuario))


@router.post("/auth/login", response_model=Token)
def login(datos: Credenciales, db: Session = Depends(get_db)):
    usuario = db.scalar(select(Usuario).where(Usuario.email == datos.email.lower()))
    if usuario is None or not verificar_clave(datos.clave, usuario.hash_clave):
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Correo o contraseña incorrectos")
    return Token(token=crear_token(usuario))


@router.get("/auth/yo", response_model=UsuarioSalida)
def yo(usuario: Usuario = Depends(usuario_actual)):
    return UsuarioSalida(id=usuario.id, codigo=codigo(usuario.id), email=usuario.email, rol=usuario.rol)

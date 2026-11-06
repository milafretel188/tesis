"""Comandos de administración. Desde app/backend:

    .venv/Scripts/python -m app.cli crear-usuario correo@ejemplo.com admin
    .venv/Scripts/python -m app.cli actualizar-precios
    .venv/Scripts/python -m app.cli importar-alimentos datos/alimentos.csv
    .venv/Scripts/python -m app.cli importar-equivalencias datos/equivalencias.csv
    .venv/Scripts/python -m app.cli importar-preparaciones datos/preparaciones.csv datos/ingredientes.csv
    .venv/Scripts/python -m app.cli generar-claves-push
    .venv/Scripts/python -m app.cli generar-clave-cifrado

La contraseña se pide por teclado y no queda en el historial de la terminal.
Formatos de los CSV: docs/proyecto/FORMATOS_DATOS.md.
"""
import argparse
import base64
import getpass

from sqlalchemy import select

from .config import DIR_BACKEND, settings
from .db import SessionLocal
from .models import ROLES, Usuario
from .seguridad import hash_clave
from .servicios import importacion
from .servicios.precios import actualizar_precios, importar_relevo


def crear_usuario(email: str, rol: str) -> None:
    clave = getpass.getpass("Contraseña (mínimo 8 caracteres): ")
    if len(clave) < 8:
        raise SystemExit("La contraseña debe tener al menos 8 caracteres.")
    with SessionLocal() as db:
        if db.scalar(select(Usuario).where(Usuario.email == email.lower())):
            raise SystemExit("Ese correo ya existe.")
        db.add(Usuario(email=email.lower(), hash_clave=hash_clave(clave), rol=rol))
        db.commit()
    print(f"Usuario {email} creado con rol {rol}.")


def generar_claves_push() -> None:
    """Crea el par de claves VAPID de Web Push (HU14) y lo guarda en app/backend/.env (nunca en el repositorio)."""
    from cryptography.hazmat.primitives import serialization
    from py_vapid import Vapid01

    if settings.vapid_clave_privada:
        raise SystemExit("Ya hay claves VAPID configuradas; cambiarlas anula las suscripciones existentes.")
    v = Vapid01()
    v.generate_keys()

    def b64(datos: bytes) -> str:
        return base64.urlsafe_b64encode(datos).rstrip(b"=").decode()

    privada = b64(v.private_key.private_numbers().private_value.to_bytes(32, "big"))
    publica = b64(v.public_key.public_bytes(serialization.Encoding.X962,
                                            serialization.PublicFormat.UncompressedPoint))
    env = DIR_BACKEND / ".env"
    with env.open("a", encoding="utf-8") as f:
        f.write(f"\n# Web Push (HU14)\nVAPID_CLAVE_PUBLICA={publica}\nVAPID_CLAVE_PRIVADA={privada}\n")
    print(f"Claves VAPID guardadas en {env}. Defina también VAPID_CONTACTO y PROGRAMAR_RECORDATORIOS=true.")


def generar_clave_cifrado() -> None:
    """Muestra una clave nueva para CLAVE_CIFRADO (RNF04). Se copia en las variables del servicio de despliegue
    y se guarda en un lugar seguro: sin ella, los datos de salud cifrados no se pueden leer."""
    from cryptography.fernet import Fernet
    print(Fernet.generate_key().decode())
    print("Guárdela como CLAVE_CIFRADO en el servicio de despliegue y en un respaldo seguro (no en el repositorio).")


def main() -> None:
    p = argparse.ArgumentParser(description="Administración de la plataforma")
    sub = p.add_subparsers(dest="comando", required=True)
    c = sub.add_parser("crear-usuario", help="Crea un usuario con rol investigador o admin")
    c.add_argument("email")
    c.add_argument("rol", choices=ROLES)
    sub.add_parser("actualizar-precios", help="Ejecuta ahora la extracción de precios del SISAP")
    c = sub.add_parser("importar-precios", help="Registra los precios extraídos en otro equipo (relevo)")
    c.add_argument("csv")
    c.add_argument("--errores", default="", help="Errores parciales de la extracción, separados por « | »")
    sub.add_parser("importar-alimentos", help="Carga las Tablas peruanas de composición").add_argument("csv")
    sub.add_parser("importar-equivalencias", help="Carga el vínculo producto SISAP -> alimento").add_argument("csv")
    c = sub.add_parser("importar-preparaciones", help="Carga el catálogo de preparaciones")
    c.add_argument("preparaciones_csv")
    c.add_argument("ingredientes_csv")
    sub.add_parser("generar-claves-push", help="Crea las claves VAPID de los recordatorios y las guarda en .env")
    sub.add_parser("generar-clave-cifrado", help="Muestra una clave nueva para cifrar los datos de salud")
    args = p.parse_args()

    if args.comando == "crear-usuario":
        crear_usuario(args.email, args.rol)
        return
    if args.comando == "generar-claves-push":
        generar_claves_push()
        return
    if args.comando == "generar-clave-cifrado":
        generar_clave_cifrado()
        return
    with SessionLocal() as db:
        if args.comando == "actualizar-precios":
            corrida = actualizar_precios(db)
            print(f"Extracción: {corrida.estado}; {corrida.registros_nuevos} nuevos, "
                  f"{corrida.registros_actualizados} actualizados. {corrida.errores or ''}")
        elif args.comando == "importar-precios":
            errores = [e for e in args.errores.split(" | ") if e]
            corrida = importar_relevo(db, args.csv, errores)
            print(f"Relevo: {corrida.estado}; {corrida.registros_nuevos} nuevos, "
                  f"{corrida.registros_actualizados} actualizados. {corrida.errores or ''}")
        elif args.comando == "importar-alimentos":
            print(f"{importacion.importar_alimentos(db, args.csv)} alimentos cargados.")
        elif args.comando == "importar-equivalencias":
            print(f"{importacion.importar_equivalencias(db, args.csv)} equivalencias cargadas.")
        else:
            n = importacion.importar_preparaciones(db, args.preparaciones_csv, args.ingredientes_csv)
            print(f"{n} preparaciones cargadas.")


if __name__ == "__main__":
    main()

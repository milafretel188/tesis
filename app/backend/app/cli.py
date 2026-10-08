"""Comandos de administración. Desde app/backend:

    .venv/Scripts/python -m app.cli crear-usuario correo@ejemplo.com admin
    .venv/Scripts/python -m app.cli actualizar-precios
    .venv/Scripts/python -m app.cli importar-alimentos datos/alimentos.csv
    .venv/Scripts/python -m app.cli importar-equivalencias datos/equivalencias.csv
    .venv/Scripts/python -m app.cli importar-preparaciones datos/preparaciones.csv datos/ingredientes.csv

La contraseña se pide por teclado y no queda en el historial de la terminal.
Formatos de los CSV: docs/proyecto/FORMATOS_DATOS.md.
"""
import argparse
import getpass

from sqlalchemy import select

from .db import SessionLocal
from .models import ROLES, Usuario
from .seguridad import hash_clave
from .servicios import importacion
from .servicios.precios import actualizar_precios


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


def main() -> None:
    p = argparse.ArgumentParser(description="Administración de la plataforma")
    sub = p.add_subparsers(dest="comando", required=True)
    c = sub.add_parser("crear-usuario", help="Crea un usuario con rol investigador o admin")
    c.add_argument("email")
    c.add_argument("rol", choices=ROLES)
    sub.add_parser("actualizar-precios", help="Ejecuta ahora la extracción de precios del SISAP")
    sub.add_parser("importar-alimentos", help="Carga las Tablas peruanas de composición").add_argument("csv")
    sub.add_parser("importar-equivalencias", help="Carga el vínculo producto SISAP -> alimento").add_argument("csv")
    c = sub.add_parser("importar-preparaciones", help="Carga el catálogo de preparaciones")
    c.add_argument("preparaciones_csv")
    c.add_argument("ingredientes_csv")
    args = p.parse_args()

    if args.comando == "crear-usuario":
        crear_usuario(args.email, args.rol)
        return
    with SessionLocal() as db:
        if args.comando == "actualizar-precios":
            corrida = actualizar_precios(db)
            print(f"Extracción: {corrida.estado}; {corrida.registros_nuevos} nuevos, "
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

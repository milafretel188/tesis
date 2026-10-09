"""Punto de entrada de la API. Ejecutar desde app/backend:

    .venv/Scripts/python -m alembic upgrade head
    .venv/Scripts/python -m uvicorn app.main:app --reload

En el despliegue, el mismo proceso entrega la aplicación compilada (app/frontend/dist) y ejecuta las tareas
programadas; por eso corre con un solo proceso de uvicorn (ver docs/proyecto/DESPLIEGUE.md).
"""
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse

from . import __version__
from .config import settings
from .routers import (admin, auth, cribado, habitos, investigacion, perfil, planes, preparaciones, recordatorios,
                      requerimientos)


@asynccontextmanager
async def ciclo_de_vida(app: FastAPI):
    settings.revisar_despliegue()
    programador = None
    if settings.programar_extraccion or settings.programar_recordatorios or settings.programar_planes:
        from .tareas import crear_programador
        programador = crear_programador()
        programador.start()
    yield
    if programador:
        programador.shutdown(wait=False)


app = FastAPI(
    title="Plataforma de orientación alimentaria",
    version=__version__,
    description="API del MVP evaluado en la tesis (Scrum Solo, historias HU01–HU20).",
    lifespan=ciclo_de_vida,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origenes,
    allow_methods=["*"],
    allow_headers=["*"],
)

for modulo in (auth, cribado, perfil, requerimientos, preparaciones, planes, habitos, recordatorios, admin,
               investigacion):
    app.include_router(modulo.router)


@app.get("/api/salud", tags=["general"])
def salud():
    """Comprobación de que la API está en marcha."""
    return {"estado": "ok", "version": __version__, "entorno": settings.entorno}


def montar_frontend(aplicacion: FastAPI, carpeta: Path) -> None:
    """Entrega la aplicación compilada: los archivos que existen y, para cualquier otra ruta que no sea de la
    API, index.html (el enrutador de React decide la página)."""
    raiz = carpeta.resolve()

    @aplicacion.get("/{ruta:path}", include_in_schema=False)
    def aplicacion_web(ruta: str):
        if ruta == "api" or ruta.startswith("api/"):
            raise HTTPException(404, "No existe esa ruta de la API")
        archivo = (raiz / ruta).resolve()
        if ruta and archivo.is_file() and raiz in archivo.parents:
            return FileResponse(archivo)
        return FileResponse(raiz / "index.html", headers={"Cache-Control": "no-cache"})


if (settings.dir_frontend / "index.html").is_file():
    montar_frontend(app, settings.dir_frontend)

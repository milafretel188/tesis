"""Punto de entrada de la API. Ejecutar desde app/backend:

    .venv/Scripts/python -m alembic upgrade head
    .venv/Scripts/python -m uvicorn app.main:app --reload
"""
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from . import __version__
from .config import settings
from .routers import (admin, auth, cribado, habitos, perfil, planes, preparaciones, recordatorios,
                      requerimientos)


@asynccontextmanager
async def ciclo_de_vida(app: FastAPI):
    programador = None
    if settings.programar_extraccion or settings.programar_recordatorios:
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

for modulo in (auth, cribado, perfil, requerimientos, preparaciones, planes, habitos, recordatorios, admin):
    app.include_router(modulo.router)


@app.get("/api/salud", tags=["general"])
def salud():
    """Comprobación de que la API está en marcha."""
    return {"estado": "ok", "version": __version__, "entorno": settings.entorno}

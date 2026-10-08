"""Punto de entrada de la API. Ejecutar desde app/backend:

    .venv/Scripts/uvicorn app.main:app --reload
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from . import __version__
from .config import settings

app = FastAPI(
    title="Plataforma de orientación alimentaria",
    version=__version__,
    description="API del MVP evaluado en la tesis (Scrum Solo, historias HU01–HU20).",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origenes,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/salud")
def salud():
    """Comprobación de que la API está en marcha."""
    return {"estado": "ok", "version": __version__, "entorno": settings.entorno}

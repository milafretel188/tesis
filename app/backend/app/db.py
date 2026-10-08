"""Conexión a la base de datos con SQLAlchemy 2."""
from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

from .config import settings

# SQLite necesita este parámetro para usarse desde los hilos de FastAPI
_connect_args = {"check_same_thread": False} if settings.database_url.startswith("sqlite") else {}

engine = create_engine(settings.database_url, connect_args=_connect_args)
SessionLocal = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)


class Base(DeclarativeBase):
    """Clase base de los modelos."""


def get_db():
    """Dependencia de FastAPI: abre una sesión por solicitud."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

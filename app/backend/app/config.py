"""Configuración leída de variables de entorno o del archivo .env (ver .env.example)."""
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    # SQLite en desarrollo y pruebas; PostgreSQL en el despliegue (ADR-002)
    database_url: str = "sqlite:///./dev.db"
    entorno: str = "desarrollo"
    # Orígenes permitidos para el frontend en desarrollo (Vite)
    cors_origenes: list[str] = ["http://localhost:5173"]


settings = Settings()

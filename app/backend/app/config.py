"""Configuración leída de variables de entorno o del archivo .env (ver .env.example)."""
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

DIR_BACKEND = Path(__file__).resolve().parents[1]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=DIR_BACKEND / ".env", env_file_encoding="utf-8", extra="ignore")

    # SQLite en desarrollo y pruebas (app/backend/dev.db, sin importar desde dónde se ejecute);
    # PostgreSQL en el despliegue (ADR-002)
    database_url: str = f"sqlite:///{(DIR_BACKEND / 'dev.db').as_posix()}"
    entorno: str = "desarrollo"
    # Orígenes permitidos para el frontend en desarrollo (Vite)
    cors_origenes: list[str] = ["http://localhost:5173"]

    # Firma de los tokens de sesión. En el despliegue se define con una clave larga y aleatoria.
    clave_secreta: str = "solo-para-desarrollo-cambiar-en-despliegue"
    horas_sesion: int = 24 * 7

    # Extracción diaria del SISAP con APScheduler (HU05). Desactivada en desarrollo y pruebas.
    programar_extraccion: bool = False
    hora_extraccion: int = 6  # hora de Lima

    # Mercado sugerido (ADR-003). Valores PROVISIONALES, por validar (Anexo 3, sección 4.3):
    # costo de traslado por km de distancia al mercado (ida y vuelta) y ahorro semanal mínimo para sugerir
    # ir a un mercado mayorista.
    costo_traslado_km: float = 0.30
    umbral_ahorro_semanal: float = 10.0


settings = Settings()

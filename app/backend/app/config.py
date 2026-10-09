"""Configuración leída de variables de entorno o del archivo .env (ver .env.example)."""
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

DIR_BACKEND = Path(__file__).resolve().parents[1]
CLAVE_DESARROLLO = "solo-para-desarrollo-cambiar-en-despliegue"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=DIR_BACKEND / ".env", env_file_encoding="utf-8", extra="ignore")

    # SQLite en desarrollo y pruebas (app/backend/dev.db, sin importar desde dónde se ejecute);
    # PostgreSQL en el despliegue (ADR-002)
    database_url: str = f"sqlite:///{(DIR_BACKEND / 'dev.db').as_posix()}"
    entorno: str = "desarrollo"
    # Orígenes permitidos para el frontend en desarrollo (Vite)
    cors_origenes: list[str] = ["http://localhost:5173"]

    # Firma de los tokens de sesión. En el despliegue se define con una clave larga y aleatoria.
    clave_secreta: str = CLAVE_DESARROLLO
    horas_sesion: int = 24 * 7

    # Extracción diaria del SISAP con APScheduler (HU05). Desactivada en desarrollo y pruebas.
    programar_extraccion: bool = False
    hora_extraccion: int = 6  # hora de Lima

    # Mercado sugerido (ADR-003). Valores PROVISIONALES, por validar (Anexo 3, sección 4.3):
    # costo de traslado por km de distancia al mercado (ida y vuelta) y ahorro semanal mínimo para sugerir
    # ir a un mercado mayorista.
    costo_traslado_km: float = 0.30
    umbral_ahorro_semanal: float = 10.0

    # Recordatorios Web Push (HU14). Las claves VAPID se generan con «python -m app.cli generar-claves-push»
    # y van solo en el .env. Sin claves, los recordatorios se ven únicamente dentro de la aplicación.
    programar_recordatorios: bool = False
    vapid_clave_publica: str = ""
    vapid_clave_privada: str = ""
    vapid_contacto: str = "mailto:admin@example.com"
    hora_reenganche: str = "10:00"  # hora de Lima del mensaje tras tres días sin registros

    # Plan de cada semana con recalibración (HU16), generado de madrugada para quien terminó su semana
    programar_planes: bool = False
    hora_planes: int = 5

    # Cifrado de los datos de salud en la base (RNF04): «python -m app.cli generar-clave-cifrado»
    clave_cifrado: str = ""

    # Aplicación compilada (npm run build) que el mismo servidor entrega en el despliegue
    dir_frontend: Path = DIR_BACKEND.parent / "frontend" / "dist"

    def revisar_despliegue(self) -> None:
        """En producción no se arranca con valores de desarrollo."""
        if self.entorno != "produccion":
            return
        faltan = []
        if self.clave_secreta == CLAVE_DESARROLLO or len(self.clave_secreta) < 32:
            faltan.append("CLAVE_SECRETA (al menos 32 caracteres aleatorios)")
        if not self.clave_cifrado:
            faltan.append("CLAVE_CIFRADO")
        if self.database_url.startswith("sqlite"):
            faltan.append("DATABASE_URL de PostgreSQL")
        if faltan:
            raise RuntimeError("Configuración de producción incompleta: " + ", ".join(faltan))


settings = Settings()

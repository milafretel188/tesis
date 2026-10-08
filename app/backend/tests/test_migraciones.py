"""Las migraciones de Alembic crean exactamente las tablas de los modelos."""
from pathlib import Path

from alembic import command
from alembic.config import Config
from sqlalchemy import create_engine, inspect

from app.config import settings
from app.db import Base

RAIZ = Path(__file__).resolve().parents[1]


def test_migraciones_coinciden_con_los_modelos(tmp_path, monkeypatch):
    url = f"sqlite:///{(tmp_path / 'migra.db').as_posix()}"
    monkeypatch.setattr(settings, "database_url", url)
    cfg = Config(str(RAIZ / "alembic.ini"))
    cfg.set_main_option("script_location", str(RAIZ / "migraciones"))
    command.upgrade(cfg, "head")

    tablas = set(inspect(create_engine(url)).get_table_names()) - {"alembic_version"}
    assert tablas == set(Base.metadata.tables)

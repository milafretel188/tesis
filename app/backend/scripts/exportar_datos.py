"""Exporta a datos/ las partes de la base de datos que se versionan (ver datos/README.md):

  datos/insumos/precios_sisap.csv.gz       precios del SISAP guardados por la plataforma (fuente pública)
  datos/plataforma/esquema_postgresql.sql  estructura de la base de la plataforma (sin datos)
  datos/plataforma/diccionario.md          tablas, columnas, columnas cifradas y diagrama entidad-relación

    .venv/Scripts/python scripts/exportar_datos.py            # todo
    .venv/Scripts/python scripts/exportar_datos.py --sin-precios

Nunca exporta usuarios, perfiles, pesos, registros ni ninguna otra tabla con datos de personas.
"""
import argparse
import csv
import gzip
import io
import re
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ))
from sqlalchemy import select  # noqa: E402
from sqlalchemy.dialects import postgresql  # noqa: E402
from sqlalchemy.schema import CreateIndex, CreateTable  # noqa: E402

from app import models  # noqa: E402
from app.cifrado import Cifrado  # noqa: E402
from app.db import Base, SessionLocal  # noqa: E402

DIR_DATOS = RAIZ.parents[1] / "datos"
COLUMNAS_PRECIOS = ["fecha", "fuente", "tipo", "mercado", "ciudad", "ubigeo", "producto", "unidad", "precio"]


def exportar_precios(destino: Path) -> int:
    # mtime=0: el mismo contenido produce el mismo archivo (diferencias limpias en git)
    with SessionLocal() as db, gzip.GzipFile(destino, "wb", mtime=0) as comprimido,             io.TextIOWrapper(comprimido, encoding="utf-8", newline="") as archivo:
        escritor = csv.writer(archivo, lineterminator="\n")
        escritor.writerow(COLUMNAS_PRECIOS)
        n = 0
        consulta = select(*[getattr(models.Precio, c) for c in COLUMNAS_PRECIOS]).order_by(
            models.Precio.fecha, models.Precio.fuente, models.Precio.ubigeo, models.Precio.mercado, models.Precio.producto)
        for fila in db.execute(consulta):
            escritor.writerow(["" if v is None else v for v in fila])
            n += 1
    return n


def esquema_sql() -> str:
    partes = ["-- Estructura de la base de datos de la plataforma (PostgreSQL), generada desde app/models.py.",
              "-- En la plataforma se crea con las migraciones de Alembic; este archivo es solo de referencia.", ""]
    for tabla in Base.metadata.sorted_tables:
        partes.append(str(CreateTable(tabla).compile(dialect=postgresql.dialect())).strip() + ";")
        for indice in sorted(tabla.indexes, key=lambda i: i.name):
            partes.append(str(CreateIndex(indice).compile(dialect=postgresql.dialect())).strip() + ";")
        partes.append("")
    return "\n".join(partes)


def _comentarios() -> dict[tuple[str, str], str]:
    """Comentarios de cada columna en app/models.py (lo que va después de #)."""
    clase, salida = None, {}
    for linea in (RAIZ / "app" / "models.py").read_text(encoding="utf-8").splitlines():
        if m := re.match(r"class (\w+)\(Base\)", linea):
            clase = getattr(models, m.group(1)).__tablename__
        elif clase and (m := re.match(r"\s+(\w+): Mapped.*#\s*(.+)$", linea)):
            salida[(clase, m.group(1))] = m.group(2).strip()
    return salida


def diccionario() -> str:
    comentarios = _comentarios()
    clases = {c.class_.__tablename__: c.class_ for c in Base.registry.mappers}
    lineas = ["# Diccionario de la base de datos de la plataforma", "",
              "Generado por `app/backend/scripts/exportar_datos.py` desde `app/models.py`. Las columnas marcadas "
              "como **cifrada** se guardan con Fernet (RNF04).", "", "## Diagrama entidad-relación", "",
              "```mermaid", "erDiagram"]
    for tabla in Base.metadata.sorted_tables:
        for fk in sorted(tabla.foreign_keys, key=lambda f: f.parent.name):
            lineas.append(f"    {fk.column.table.name} ||--o{{ {tabla.name} : \"{fk.parent.name}\"")
    lineas += ["```", ""]
    for tabla in Base.metadata.sorted_tables:
        doc = " ".join((clases[tabla.name].__doc__ or "").split())
        lineas += [f"## `{tabla.name}`", "", doc, "", "| Columna | Tipo | Nulo | Notas |", "|---|---|---|---|"]
        for col in tabla.columns:
            if isinstance(col.type, Cifrado):
                tipo = f"texto (**cifrada**, {'número' if col.type.tipo == 'real' else 'JSON'})"
            else:
                tipo = str(col.type.compile(dialect=postgresql.dialect())).lower()
            notas = []
            if col.primary_key:
                notas.append("clave primaria")
            notas += [f"→ `{fk.column.table.name}.{fk.column.name}`" for fk in col.foreign_keys]
            if (tabla.name, col.name) in comentarios:
                notas.append(comentarios[(tabla.name, col.name)])
            lineas.append(f"| `{col.name}` | {tipo} | {'sí' if col.nullable else 'no'} | {'; '.join(notas)} |")
        unicas = [c for c in tabla.constraints if c.__class__.__name__ == "UniqueConstraint"]
        for u in unicas:
            lineas.append(f"\nÚnica: ({', '.join(c.name for c in u.columns)})")
        lineas.append("")
    return "\n".join(lineas)


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--sin-precios", action="store_true")
    args = p.parse_args()
    (DIR_DATOS / "plataforma").mkdir(parents=True, exist_ok=True)
    (DIR_DATOS / "plataforma" / "esquema_postgresql.sql").write_text(esquema_sql(), encoding="utf-8")
    (DIR_DATOS / "plataforma" / "diccionario.md").write_text(diccionario(), encoding="utf-8")
    print("Esquema y diccionario de la plataforma exportados.")
    if not args.sin_precios:
        (DIR_DATOS / "insumos").mkdir(parents=True, exist_ok=True)
        n = exportar_precios(DIR_DATOS / "insumos" / "precios_sisap.csv.gz")
        print(f"{n} precios del SISAP exportados.")


if __name__ == "__main__":
    main()

"""Carga de datos de referencia desde CSV (formatos en docs/proyecto/FORMATOS_DATOS.md).

- alimentos.csv: Tablas peruanas de composición (INS, 2017).
- equivalencias.csv: producto del SISAP -> código de alimento (HU06).
- preparaciones.csv e ingredientes.csv: catálogo revisado por el nutricionista (HU08).
Cada carga es idempotente: si el registro existe, se actualiza.
"""
import csv
from pathlib import Path

from sqlalchemy import select
from sqlalchemy.orm import Session

from ..models import TIPOS_COMIDA, Alimento, Equivalencia, Ingrediente, Preparacion

VERDADERO = {"1", "si", "sí", "true", "verdadero", "x"}


def _filas(ruta: str | Path):
    with open(ruta, encoding="utf-8-sig", newline="") as f:
        lector = csv.DictReader(f)
        for n, fila in enumerate(lector, start=2):
            yield n, {k.strip(): (v or "").strip() for k, v in fila.items()}


def _num(valor: str, linea: int, campo: str, opcional=False) -> float | None:
    if valor == "" and opcional:
        return None
    try:
        return float(valor.replace(",", "."))
    except ValueError:
        raise ValueError(f"línea {linea}: '{campo}' no es un número: {valor!r}")


def _alimento_por_codigo(db: Session, codigo: str, linea: int) -> Alimento:
    a = db.scalar(select(Alimento).where(Alimento.codigo == codigo))
    if a is None:
        raise ValueError(f"línea {linea}: no existe el alimento con código {codigo!r}")
    return a


def importar_alimentos(db: Session, ruta) -> int:
    n = 0
    for linea, f in _filas(ruta):
        datos = dict(
            nombre=f["nombre"], grupo=f["grupo"],
            energia_kcal=_num(f["energia_kcal"], linea, "energia_kcal"),
            proteinas_g=_num(f["proteinas_g"], linea, "proteinas_g"),
            grasas_g=_num(f["grasas_g"], linea, "grasas_g"),
            carbohidratos_g=_num(f["carbohidratos_g"], linea, "carbohidratos_g"),
            fibra_g=_num(f.get("fibra_g", ""), linea, "fibra_g", opcional=True),
            fraccion_comestible=_num(f.get("fraccion_comestible") or "1", linea, "fraccion_comestible"),
            fruta_o_verdura=f.get("fruta_o_verdura", "").lower() in VERDADERO,
        )
        if not 0 < datos["fraccion_comestible"] <= 1:
            raise ValueError(f"línea {linea}: fraccion_comestible debe estar entre 0 y 1")
        a = db.scalar(select(Alimento).where(Alimento.codigo == f["codigo"]))
        if a is None:
            db.add(Alimento(codigo=f["codigo"], **datos))
        else:
            for k, v in datos.items():
                setattr(a, k, v)
        n += 1
    db.commit()
    return n


def importar_equivalencias(db: Session, ruta) -> int:
    n = 0
    for linea, f in _filas(ruta):
        alimento = _alimento_por_codigo(db, f["alimento_codigo"], linea)
        datos = dict(alimento_id=alimento.id,
                     kg_por_unidad=_num(f.get("kg_por_unidad") or "1", linea, "kg_por_unidad"),
                     revisado=f.get("revisado", "").lower() in VERDADERO, nota=f.get("nota") or None)
        eq = db.scalar(select(Equivalencia).where(Equivalencia.producto_sisap == f["producto_sisap"]))
        if eq is None:
            db.add(Equivalencia(producto_sisap=f["producto_sisap"], **datos))
        else:
            for k, v in datos.items():
                setattr(eq, k, v)
        n += 1
    db.commit()
    return n


def importar_preparaciones(db: Session, ruta_preparaciones, ruta_ingredientes) -> int:
    n = 0
    for linea, f in _filas(ruta_preparaciones):
        if f["tipo_comida"] not in TIPOS_COMIDA:
            raise ValueError(f"línea {linea}: tipo_comida debe ser uno de {TIPOS_COMIDA}")
        datos = dict(tipo_comida=f["tipo_comida"], porciones=int(_num(f.get("porciones") or "1", linea, "porciones")),
                     pasos=f.get("pasos", "").replace(" | ", "\n"),
                     revisada=f.get("revisada", "").lower() in VERDADERO,
                     tiempo_min=int(_num(f["tiempo_min"], linea, "tiempo_min")) if f.get("tiempo_min") else None)
        p = db.scalar(select(Preparacion).where(Preparacion.nombre == f["nombre"]))
        if p is None:
            db.add(Preparacion(nombre=f["nombre"], **datos))
        else:
            for k, v in datos.items():
                setattr(p, k, v)
        n += 1
    db.flush()
    vistos: set[int] = set()
    for linea, f in _filas(ruta_ingredientes):
        p = db.scalar(select(Preparacion).where(Preparacion.nombre == f["preparacion"]))
        if p is None:
            raise ValueError(f"línea {linea}: la preparación {f['preparacion']!r} no está en preparaciones.csv")
        if p.id not in vistos:  # la receta se reemplaza completa
            for ing in db.scalars(select(Ingrediente).where(Ingrediente.preparacion_id == p.id)):
                db.delete(ing)
            db.flush()
            vistos.add(p.id)
        alimento = _alimento_por_codigo(db, f["alimento_codigo"], linea)
        db.add(Ingrediente(preparacion_id=p.id, alimento_id=alimento.id,
                           cantidad_g=_num(f["cantidad_g"], linea, "cantidad_g")))
    db.commit()
    return n

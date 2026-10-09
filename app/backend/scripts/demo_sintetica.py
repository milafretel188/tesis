"""Carga o borra un catálogo de DEMOSTRACIÓN SINTÉTICO en la base de desarrollo, solo para revisar las
pantallas del plan y de las compras mientras no exista el catálogo real. Nunca usar en producción.

    .venv/Scripts/python scripts/demo_sintetica.py cargar
    .venv/Scripts/python scripts/demo_sintetica.py borrar
"""
import sys
from datetime import date
from pathlib import Path

from sqlalchemy import delete, select

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ))
from app.db import SessionLocal  # noqa: E402
from app.models import (Alimento, ComidaPlanificada, Equivalencia, Ingrediente, PlanAlimentario,  # noqa: E402
                        PlatoRechazado, Precio, Preparacion, RegistroComida)
from tests.catalogo_sintetico import catalogo  # noqa: E402

PREFIJO = "DEMO "
MERCADO = "Gran Mercado Mayorista de Lima"


def cargar(db):
    fyv = Alimento(codigo="DEMO-FYV", nombre=f"{PREFIJO}verdura", grupo="demo", energia_kcal=0, proteinas_g=0,
                   grasas_g=0, carbohidratos_g=0, fraccion_comestible=0.8, fruta_o_verdura=True)
    db.add(fyv)
    db.flush()
    hoy = date.today()
    db.add(Precio(fecha=hoy, fuente="minorista_ciudades", tipo="minorista", mercado="", ciudad="Lima",
                  ubigeo="150000", producto=f"{PREFIJO}verdura", unidad="Kilogramo", precio=0.01))
    db.add(Equivalencia(producto_sisap=f"{PREFIJO}verdura", alimento_id=fyv.id))
    for c in catalogo():
        a = Alimento(codigo=f"DEMO-{c.id}", nombre=f"{PREFIJO}{c.nombre}", grupo="demo", energia_kcal=c.energia,
                     proteinas_g=c.proteinas, grasas_g=c.grasas, carbohidratos_g=c.carbohidratos)
        db.add(a)
        db.flush()
        producto = f"{PREFIJO}{c.nombre}"
        precio_kg = c.costo * 10  # 100 g por porción
        db.add(Precio(fecha=hoy, fuente="minorista_ciudades", tipo="minorista", mercado="", ciudad="Lima",
                      ubigeo="150000", producto=producto, unidad="Kilogramo", precio=precio_kg))
        db.add(Precio(fecha=hoy, fuente="mayorista_lima", tipo="mayorista", mercado=MERCADO, ciudad="Lima",
                      ubigeo="150000", producto=producto, unidad=None, precio=precio_kg / 2))
        db.add(Equivalencia(producto_sisap=producto, alimento_id=a.id))
        p = Preparacion(nombre=f"{PREFIJO}{c.nombre}", tipo_comida=c.tipo, porciones=1,
                        pasos="Preparación de demostración", revisada=False)
        db.add(p)
        db.flush()
        db.add(Ingrediente(preparacion_id=p.id, alimento_id=a.id, cantidad_g=100))
        db.add(Ingrediente(preparacion_id=p.id, alimento_id=fyv.id, cantidad_g=c.fruta_verdura * 80))
    db.commit()


def borrar(db):
    preps = list(db.scalars(select(Preparacion.id).where(Preparacion.nombre.like(f"{PREFIJO}%"))))
    planes = list(db.scalars(select(ComidaPlanificada.plan_id).where(ComidaPlanificada.preparacion_id.in_(preps))))
    db.execute(delete(RegistroComida).where(RegistroComida.preparacion_id.in_(preps)))
    db.execute(delete(PlatoRechazado).where(PlatoRechazado.preparacion_id.in_(preps)))
    db.execute(delete(ComidaPlanificada).where(ComidaPlanificada.plan_id.in_(planes)))
    db.execute(delete(PlanAlimentario).where(PlanAlimentario.id.in_(planes)))
    db.execute(delete(Ingrediente).where(Ingrediente.preparacion_id.in_(preps)))
    db.execute(delete(Preparacion).where(Preparacion.id.in_(preps)))
    db.execute(delete(Equivalencia).where(Equivalencia.producto_sisap.like(f"{PREFIJO}%")))
    db.execute(delete(Precio).where(Precio.producto.like(f"{PREFIJO}%")))
    db.execute(delete(Alimento).where(Alimento.codigo.like("DEMO-%")))
    db.commit()


if __name__ == "__main__":
    with SessionLocal() as sesion:
        {"cargar": cargar, "borrar": borrar}[sys.argv[1]](sesion)
    print("listo:", sys.argv[1])

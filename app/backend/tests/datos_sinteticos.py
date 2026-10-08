"""Datos SINTÉTICOS solo para pruebas automatizadas.

Los nombres son genéricos y los valores nutricionales son números redondos inventados para verificar
los cálculos; NO provienen de las Tablas peruanas de composición y no deben usarse en la plataforma.
"""
from datetime import date

from app.models import Alimento, Equivalencia, Ingrediente, Precio, Preparacion

HOY = date(2026, 10, 8)


def alimentos(db):
    datos = [
        # codigo, nombre, grupo, kcal, prot, grasa, cho, fraccion comestible, fruta/verdura
        ("S01", "Cereal sintético", "cereales", 350, 8, 1, 78, 1.0, False),
        ("S02", "Verdura sintética", "verduras", 25, 1, 0, 5, 0.8, True),
        ("S03", "Fruta sintética", "frutas", 60, 1, 0, 15, 0.5, True),
        ("S04", "Proteína sintética", "carnes", 150, 20, 7, 0, 0.7, False),
        ("S05", "Aceite sintético", "grasas", 900, 0, 100, 0, 1.0, False),
        ("S06", "Lácteo sintético", "lácteos", 130, 7, 7, 10, 1.0, False),
    ]
    objetos = {}
    for c, n, g, kcal, p, gr, cho, f, fv in datos:
        a = Alimento(codigo=c, nombre=n, grupo=g, energia_kcal=kcal, proteinas_g=p, grasas_g=gr,
                     carbohidratos_g=cho, fraccion_comestible=f, fruta_o_verdura=fv)
        db.add(a)
        objetos[c] = a
    db.flush()
    return objetos


def precios(db, fecha=HOY):
    """Minorista de Lima para casi todo; el lácteo solo tiene precio mayorista (se estima con la razón)."""
    filas = [
        ("minorista_ciudades", "minorista", "", "Cereal X", "Kilogramo", 4.0),
        ("minorista_ciudades", "minorista", "", "Verdura X", "Kilogramo", 3.0),
        ("minorista_ciudades", "minorista", "", "Fruta X", "Kilogramo", 5.0),
        ("minorista_ciudades", "minorista", "", "Proteina X", "Kilogramo", 12.0),
        ("minorista_ciudades", "minorista", "", "Aceite X", "Litro", 9.0),
        # productos para calcular la razón minorista/mayorista del mercado M (2,0 exacta)
        ("minorista_ciudades", "minorista", "", "Comun A", "Kilogramo", 4.0),
        ("minorista_ciudades", "minorista", "", "Comun B", "Kilogramo", 6.0),
        ("minorista_ciudades", "minorista", "", "Comun C", "Kilogramo", 8.0),
        ("mayorista_lima", "mayorista", "Mercado M", "Comun A", None, 2.0),
        ("mayorista_lima", "mayorista", "Mercado M", "Comun B", None, 3.0),
        ("mayorista_lima", "mayorista", "Mercado M", "Comun C", None, 4.0),
        ("mayorista_lima", "mayorista", "Mercado M", "Lacteo X", None, 2.5),
    ]
    for fuente, tipo, mercado, prod, unidad, p in filas:
        db.add(Precio(fecha=fecha, fuente=fuente, tipo=tipo, mercado=mercado, ciudad="Lima", ubigeo="150000",
                      producto=prod, unidad=unidad, precio=p))
    db.flush()


def equivalencias(db, a):
    for prod, cod in [("Cereal X", "S01"), ("Verdura X", "S02"), ("Fruta X", "S03"), ("Proteina X", "S04"),
                      ("Aceite X", "S05"), ("Lacteo X", "S06")]:
        db.add(Equivalencia(producto_sisap=prod, alimento_id=a[cod].id, revisado=True))
    db.flush()


def preparacion(db, a, nombre="Plato sintético", tipo="almuerzo", porciones=2, ingredientes=None):
    p = Preparacion(nombre=nombre, tipo_comida=tipo, porciones=porciones, pasos="Paso 1\nPaso 2", revisada=True)
    db.add(p)
    db.flush()
    for cod, g in (ingredientes or [("S01", 200), ("S02", 160), ("S04", 240), ("S05", 20)]):
        db.add(Ingrediente(preparacion_id=p.id, alimento_id=a[cod].id, cantidad_g=g))
    db.flush()
    return p


def todo(db):
    a = alimentos(db)
    precios(db)
    equivalencias(db, a)
    return a

"""Catálogo SINTÉTICO de candidatos para probar el optimizador (no son recetas ni valores reales).

Cada preparación tiene un reparto de energía razonable (≈ 20 % proteínas, 25 % grasas, 55 % carbohidratos)
con pequeñas variaciones, para que el modelo tenga soluciones factibles con metas de 1 200 a 2 600 kcal.
"""
from app.calculos.plan import Candidato


def _cand(i, tipo, kcal, costo, fyv, p=0.20, g=0.25):
    cho = 1 - p - g
    return Candidato(id=i, nombre=f"{tipo} {i}", tipo=tipo, energia=kcal, proteinas=kcal * p / 4,
                     grasas=kcal * g / 9, carbohidratos=kcal * cho / 4, costo=costo, fruta_verdura=fyv)


def catalogo():
    c, i = [], 1
    for tipo, kcal, costo, fyv, n in [("desayuno", 350, 2.0, 1.0, 6), ("almuerzo", 550, 4.5, 2.0, 8),
                                      ("cena", 450, 3.5, 1.5, 8), ("refrigerio", 180, 1.2, 1.0, 6)]:
        for k in range(n):
            # variaciones en costo, energía y macros para que el modelo tenga que elegir
            c.append(_cand(i, tipo, kcal * (0.9 + 0.04 * k), costo * (0.85 + 0.06 * k), fyv * (0.8 + 0.1 * (k % 3)),
                           p=0.17 + 0.01 * (k % 4), g=0.23 + 0.01 * (k % 3)))
            i += 1
    # opciones ligeras y ricas en frutas y verduras (como ensaladas o frutas enteras)
    for tipo, kcal, costo, fyv in [("refrigerio", 90, 1.5, 2.0), ("refrigerio", 110, 1.8, 2.0),
                                   ("cena", 300, 4.0, 3.0), ("almuerzo", 420, 5.0, 3.0), ("desayuno", 260, 2.5, 2.0)]:
        c.append(_cand(i, tipo, kcal, costo, fyv))
        i += 1
    return c

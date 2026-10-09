"""Verificación de los planes generados (Anexo 3, sección 5.3; indicadores X1.1 a X1.3 y RNF02).

Genera un plan para N perfiles de prueba que combinan sexo, edad, talla, IMC de 25 a 39,9, nivel de
actividad y presupuesto, y comprueba en cada día la energía (±10 %), los macronutrientes y el presupuesto.

    .venv/Scripts/python scripts/verificar_planes.py                 # catálogo de la base de datos
    .venv/Scripts/python scripts/verificar_planes.py --sintetico     # catálogo sintético de las pruebas
    .venv/Scripts/python scripts/verificar_planes.py --n 100 --csv resultados.csv

Los perfiles son sintéticos (semilla fija, reproducibles); no son datos de participantes.
"""
import argparse
import csv
import random
import statistics
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ))
from app.calculos.plan import DIAS, MACROS, TOLERANCIA_ENERGIA, generar_plan  # noqa: E402
from app.calculos.requerimientos import NAF, calcular_requerimientos  # noqa: E402

PRESUPUESTOS = [8, 10, 12, 15, 18, 20, 25]


def perfiles(n: int, semilla: int) -> list[dict]:
    azar = random.Random(semilla)
    salida = []
    for i in range(n):
        sexo = azar.choice("MF")
        talla = azar.uniform(155, 182) if sexo == "M" else azar.uniform(145, 168)
        imc = azar.uniform(25, 39.9)
        salida.append({"perfil": i + 1, "sexo": sexo, "edad": azar.randint(18, 59), "talla_cm": round(talla),
                       "peso_kg": round(imc * (talla / 100) ** 2, 1), "nivel_actividad": azar.choice(sorted(NAF)),
                       "presupuesto": azar.choice(PRESUPUESTOS)})
    return salida


def verificar(resultado, meta: float, presupuesto: float) -> tuple[bool, bool]:
    nutricion, costo = True, True
    for d in range(DIAS):
        dia = resultado.dia(d)
        energia = sum(c.energia for c in dia)
        nutricion &= abs(energia - meta) <= TOLERANCIA_ENERGIA * meta + 1e-6
        for nombre, (minimo, maximo, kcal_g) in MACROS.items():
            aporte = kcal_g * sum(c.gramos(nombre) for c in dia)
            nutricion &= minimo * energia - 1e-6 <= aporte <= maximo * energia + 1e-6
        costo &= sum(c.costo for c in dia) <= presupuesto + 1e-6
    return nutricion, costo


def candidatos_de_la_base():
    from app.db import SessionLocal
    from app.models import Perfil
    from app.servicios.costos import Precios
    from app.servicios.planes import candidatos
    with SessionLocal() as db:
        perfil = Perfil(usuario_id=0, edad=30, sexo="F", talla_cm=160, nivel_actividad="sedentario", distrito="Lima",
                        presupuesto_diario=15, preferencias=[], alergias=[])
        lista, sin_precio = candidatos(db, perfil, Precios(db))
    if sin_precio:
        print(f"Aviso: {len(sin_precio)} preparaciones sin precio vigente no se usaron.")
    return lista


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--n", type=int, default=100)
    p.add_argument("--semilla", type=int, default=2026)
    p.add_argument("--sintetico", action="store_true", help="usa el catálogo sintético de las pruebas")
    p.add_argument("--csv", help="guarda el resultado de cada perfil")
    args = p.parse_args()

    if args.sintetico:
        from tests.catalogo_sintetico import catalogo
        lista = catalogo()
    else:
        lista = candidatos_de_la_base()
    if not lista:
        raise SystemExit("No hay preparaciones con precio en la base de datos.")

    filas = []
    for perfil in perfiles(args.n, args.semilla):
        req = calcular_requerimientos(perfil["sexo"], perfil["peso_kg"], perfil["talla_cm"], perfil["edad"],
                                      perfil["nivel_actividad"])
        r = generar_plan(lista, req.meta, perfil["presupuesto"])
        nutricion, costo = verificar(r, req.meta, perfil["presupuesto"]) if r.factible else (False, False)
        filas.append({**perfil, "meta_kcal": round(req.meta), "factible": r.factible,
                      "variedad_relajada": r.variedad_relajada, "cumple_energia_macros": nutricion,
                      "dentro_presupuesto": costo,
                      "costo_diario": round(sum(c.costo for c in r.comidas) / DIAS, 2) if r.factible else None,
                      "presupuesto_minimo": r.presupuesto_minimo, "segundos": round(r.segundos, 2)})
        print(f"perfil {perfil['perfil']:3d}: meta {round(req.meta):5d} kcal, S/ {perfil['presupuesto']:>2} -> "
              f"{'plan' if r.factible else 'sin plan'} ({r.segundos:.1f} s)", flush=True)

    factibles = [f for f in filas if f["factible"]]
    n = len(filas)
    print("\nResumen")
    print(f"  Perfiles: {n}; con plan: {len(factibles)} ({100 * len(factibles) / n:.1f} %)")
    if factibles:  # X1.1 y X1.2 se calculan sobre los planes generados
        g = len(factibles)
        print(f"  X1.1 planes que cumplen energía y macronutrientes: "
              f"{100 * sum(f['cumple_energia_macros'] for f in factibles) / g:.1f} %")
        print(f"  X1.2 planes dentro del presupuesto: {100 * sum(f['dentro_presupuesto'] for f in factibles) / g:.1f} %")
        print(f"  X1.3 costo diario promedio: S/ {statistics.mean(f['costo_diario'] for f in factibles):.2f}")
    por_presupuesto = sorted({(f["presupuesto"], f["presupuesto_minimo"]) for f in filas
                              if not f["factible"] and f["presupuesto_minimo"] is not None})
    if por_presupuesto:
        print("  Sin plan por presupuesto (presupuesto, mínimo informado): " + ", ".join(map(str, por_presupuesto)))
    por_catalogo = sorted(f["meta_kcal"] for f in filas if not f["factible"] and f["presupuesto_minimo"] is None)
    if por_catalogo:
        print(f"  Sin plan porque el catálogo no alcanza la meta (kcal): {por_catalogo}")
    tiempos = [f["segundos"] for f in filas]
    print(f"  RNF02 tiempo por plan: mediana {statistics.median(tiempos):.1f} s, máximo {max(tiempos):.1f} s")
    if args.csv:
        with open(args.csv, "w", newline="", encoding="utf-8-sig") as archivo:
            escritor = csv.DictWriter(archivo, fieldnames=list(filas[0]))
            escritor.writeheader()
            escritor.writerows(filas)
        print(f"  Detalle: {args.csv}")


if __name__ == "__main__":
    main()

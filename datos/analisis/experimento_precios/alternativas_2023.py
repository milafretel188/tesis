"""Prueba de viabilidad (no modifica el repositorio): alternativas de planificación con precios REALES del SISAP
(Lima, minorista, 52 semanas de 2023) y el optimizador de la app. Sin personas: un requerimiento de referencia."""
import random
import re
import statistics as st
import sys
import time
import unicodedata

import pandas as pd

sys.dont_write_bytecode = True
R = r"C:\Users\dahsa\OneDrive\Desktop\BCRP\sisap_mila"
sys.path.insert(0, R + r"\app\backend")
from app.calculos import plan as P  # noqa: E402

META = float(sys.argv[1]) if len(sys.argv) > 1 else 2000.0
CAT = R + r"\datos\insumos\catalogo"


def n(s):
    s = unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode().lower()
    return re.sub(r"\s+", " ", re.sub(r"[().]", " ", s)).strip()


# Vínculo producto -> (alimento, kg por unidad). Los nombres de 2023 difieren de los de 2026 en algunos productos.
eq = {n(r.producto_sisap): (r.alimento_codigo, r.kg_por_unidad)
      for r in pd.read_csv(CAT + r"\equivalencias.csv").itertuples() if r.kg_por_unidad == 1}
eq.update({"choclo tipo cusco": ("A34", 1), "granadilla selva": ("C20", 1), "pina criolla": ("C69", 1),
           "carne de pollo eviscerado": ("F26", 1), "carne de vacuno bistec": ("F35", 1),
           "carne fresca de vacuno bistec": ("F35", 1), "pescado bonito": ("E27", 1), "pescado jurel": ("E50", 1),
           "leche evaporada azul 400 gramos": ("G7", 0.4), "aceite clasico botella 900 mililitros": ("D9", 0.83),
           "azucar rubia nacional granel": ("K2", 1)})

d = pd.read_csv(R + r"\SISAP\build_hist_minorista_ciudades\hist_min_prueba.csv", sep=";", encoding="utf-8-sig",
                dtype=str)
L = d[d["Ciudad"] == "lima"]
fechas = [c for c in d.columns if c.endswith("/2023") or c.endswith("/12/2022")]
m = L.melt(id_vars=["Producto"], value_vars=fechas, var_name="f", value_name="p")
m["p"] = pd.to_numeric(m["p"], errors="coerce")
m = m.dropna(subset=["p"])
m["k"] = m["Producto"].map(n)
m = m[m["k"].isin(eq)].copy()
m["a"] = m["k"].map(lambda k: eq[k][0])
m["kg"] = m["p"] / m["k"].map(lambda k: eq[k][1])
m["fecha"] = pd.to_datetime(m["f"], format="%d/%m/%Y")
m = m.sort_values("fecha")

al = {r.codigo: r for r in pd.read_csv(CAT + r"\alimentos.csv").itertuples()}
ing = pd.read_csv(CAT + r"\ingredientes.csv")
recetas = list(pd.read_csv(CAT + r"\preparaciones.csv").itertuples())
# Sustituciones para el histórico: el SISAP de 2023 no publica estos alimentos en Lima
SUST = {"B53": ("B79", 1.0), "B69": ("B85", 1.0), "B45": ("B84", 1.0), "B21": ("B84", 1.0),
        "B87": ("B89", 1.0), "U31": ("B85", 1.0), "G11": ("G7", 0.46)}
ing = ing[ing["alimento_codigo"] != "B39"].copy()  # culantro: condimento de 3 a 10 g
ing["cantidad_g"] = [g * SUST.get(a, (a, 1.0))[1] for a, g in zip(ing["alimento_codigo"], ing["cantidad_g"])]
ing["alimento_codigo"] = [SUST.get(a, (a, 1.0))[0] for a in ing["alimento_codigo"]]
por_receta = {k: list(g.itertuples()) for k, g in ing.groupby("preparacion")}


def precios(corte):  # misma regla de la app: último precio con hasta 14 días, mediana entre productos
    v = m[(m["fecha"] <= corte) & (m["fecha"] >= corte - pd.Timedelta("14D"))]
    return v.groupby(["a", "k"])["kg"].last().groupby(level=0).median().to_dict()


def candidatos(p):
    salida = []
    for i, r in enumerate(recetas):
        its = por_receta[r.nombre]
        if any(x.alimento_codigo not in p for x in its):
            continue
        f = lambda campo: sum(x.cantidad_g / 100 * getattr(al[x.alimento_codigo], campo) for x in its)
        salida.append(P.Candidato(
            id=i, nombre=r.nombre, tipo=r.tipo_comida,
            costo=sum(x.cantidad_g / 1000 * p[x.alimento_codigo] / al[x.alimento_codigo].fraccion_comestible for x in its),
            energia=f("energia_kcal"), proteinas=f("proteinas_g"), grasas=f("grasas_g"),
            carbohidratos=f("carbohidratos_g"),
            fruta_verdura=sum(x.cantidad_g for x in its if al[x.alimento_codigo].fruta_o_verdura == "sí") / 80,
            tiempo_min=r.tiempo_min))
    return salida


def resolver(cand):
    return P._resolver(cand, META, None, P.MAX_REPETICIONES, limite=5)[0]


def costo(comidas, ahora):
    return sum(x.tamano * ahora[x.candidato.id].costo for x in comidas) / 7


def cumple(comidas):
    for dia in range(7):
        cs = [x for x in comidas if x.dia == dia]
        s = lambda a: sum(x.tamano * getattr(x.candidato, a) for x in cs)
        e = s("energia")
        if abs(e - META) > 0.1 * META + 1e-6 or s("fruta_verdura") < 5 - 1e-6:
            return False
        for a, (lo, hi, k) in P.MACROS.items():
            if not lo * e - 1e-6 <= k * s(a) <= hi * e + 1e-6:
                return False
    return True


print("campos Candidato:", list(P.Candidato.__dataclass_fields__), "| Comida:", list(P.Comida.__dataclass_fields__),
      flush=True)
semanas = pd.date_range("2023-01-02", periods=52, freq="7D")
primero = candidatos(precios(semanas[0]))
print("alimentos con precio:", len(precios(semanas[0])), "de", len(al), "| recetas:", len(primero), "de", len(recetas),
      {t: sum(c.tipo == t for c in primero) for t in P.TIPOS}, flush=True)

fijo = None
filas, inicio = [], time.perf_counter()
for i, s in enumerate(semanas):
    cand = candidatos(precios(s))
    ahora = {c.id: c for c in cand}
    opt = resolver(cand)
    fijo = fijo or opt
    azar = random.Random(i)
    # planificación válida que no mira precios: mismo modelo, objetivo aleatorio
    sin = resolver([P.Candidato(**{**c.__dict__, "costo": azar.random()}) for c in cand])
    # regla simple: los platos más baratos de cada comida, hasta dos veces por semana, porción 1
    simple = []
    for t in P.TIPOS:
        baratos = sorted((c for c in cand if c.tipo == t), key=lambda c: c.costo)[:4]
        simple += [P.Comida(dia, t, baratos[dia // 2 % len(baratos)], 1.0) for dia in range(7)]
    fila = {"semana": s.date(), "recetas": len(cand)}
    for nombre, pl in (("opt", opt), ("fijo", fijo), ("sin", sin), ("simple", simple)):
        ok = bool(pl) and all(x.candidato.id in ahora for x in pl)
        fila[nombre] = costo(pl, ahora) if ok else None
        fila[nombre + "_cumple"] = ok and cumple(pl)
    filas.append(fila)
    if i % 10 == 0:
        print(i, fila, flush=True)

f = pd.DataFrame(filas)
f.to_csv(__file__.replace(".py", f"_{int(META)}kcal.csv"), index=False)
print("segundos", round(time.perf_counter() - inicio))
for k in ("opt", "fijo", "sin", "simple"):
    print(f"{k}: n={f[k].notna().sum()} media={f[k].mean():.2f} cumple={f[k + '_cumple'].sum()}/52")

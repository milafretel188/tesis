"""Plan semanal por programación lineal entera (Anexo 3, sección 4.3; HU09).

Variables: x[d, t, r, s] ∈ {0, 1}: el día d, en la comida t, se sirve la preparación r en el tamaño s
(fracción de la porción estándar). El tamaño de porción permite ajustar la energía a metas distintas
sin multiplicar el catálogo.

Minimizar Σ (s·c_r − λ·g_r)·x  sujeto a, cada día:
  (a) una preparación por comida, del tipo de comida correspondiente;
  (b) energía entre 0,9E y 1,1E;
  (c) proteínas 15–25 %, grasas 20–30 % y carbohidratos 45–60 % de la energía del día;
  (d) costo ≤ presupuesto B;
  (e) al menos 5 porciones de frutas y verduras;
  (f) variedad: cada preparación, como máximo 2 veces por semana;
  (g) sin alérgenos ni preparaciones rechazadas (se excluyen antes, al armar los candidatos).
Si no hay solución, se relaja la variedad; si sigue sin haberla, se calcula el presupuesto mínimo.

Plan simplificado (HU16, adherencia < 0,50 dos semanas): como máximo 3 preparaciones distintas por tipo de
comida en la semana, que pueden repetirse, y recetas de hasta 30 minutos cuando el catálogo las tiene.
"""
import math
import time
from dataclasses import dataclass, field

import pulp

TIPOS = ("desayuno", "almuerzo", "cena", "refrigerio")
TAMANOS = (0.75, 1.0, 1.25, 1.5)
DIAS = 7
TOLERANCIA_ENERGIA = 0.10
MIN_FRUTA_VERDURA = 5.0
MAX_REPETICIONES = 2
LAMBDA_PREFERENCIA = 0.5  # soles que equivale un punto de valoración
LIMITE_SEGUNDOS = 2.5     # por resolución; RNF02 exige el plan en menos de 10 s (hasta 3 resoluciones)
LIMITE_SEGUNDOS_MINIMO = 2  # estimar el presupuesto mínimo (tercera resolución, solo si no hubo plan)
BRECHA_OPTIMALIDAD = 0.01  # se acepta un plan a menos del 1 % del costo óptimo
MAX_DISTINTAS_SIMPLIFICADO = 3  # preparaciones distintas por tipo de comida en el plan simplificado
MINUTOS_RECETA_RAPIDA = 30
MACROS = {  # (fracción mínima, fracción máxima, kcal por gramo)
    "proteinas": (0.15, 0.25, 4.0),
    "grasas": (0.20, 0.30, 9.0),
    "carbohidratos": (0.45, 0.60, 4.0),
}


def soles(monto: float) -> str:
    return f"S/ {monto:.2f}".replace(".", ",")


@dataclass(frozen=True)
class Candidato:
    id: int
    nombre: str
    tipo: str
    energia: float  # por porción estándar
    proteinas: float
    grasas: float
    carbohidratos: float
    costo: float
    fruta_verdura: float
    valoracion: float = 0.0
    tiempo_min: int | None = None


@dataclass
class Comida:
    dia: int
    tipo: str
    candidato: Candidato
    tamano: float

    @property
    def energia(self) -> float:
        return self.candidato.energia * self.tamano

    @property
    def costo(self) -> float:
        return self.candidato.costo * self.tamano

    def gramos(self, nutriente: str) -> float:
        return getattr(self.candidato, nutriente) * self.tamano


@dataclass
class ResultadoPlan:
    factible: bool
    comidas: list[Comida] = field(default_factory=list)
    variedad_relajada: bool = False
    presupuesto_minimo: float | None = None  # si no alcanza el presupuesto
    mensaje: str = ""
    segundos: float = 0.0
    simplificado: bool = False

    def dia(self, d: int) -> list[Comida]:
        return [c for c in self.comidas if c.dia == d]


def _resolver(candidatos: list[Candidato], meta: float, presupuesto: float | None,
              max_repeticiones: int, minimizar_presupuesto=False, max_distintas: int | None = None,
              limite: float = LIMITE_SEGUNDOS):
    por_tipo = {t: [c for c in candidatos if c.tipo == t] for t in TIPOS}
    if any(not v for v in por_tipo.values()):
        return None, None
    prob = pulp.LpProblem("plan_semanal", pulp.LpMinimize)
    x = {(d, t, c.id, s): pulp.LpVariable(f"x_{d}_{t}_{c.id}_{int(s * 100)}", cat="Binary")
         for d in range(DIAS) for t in TIPOS for c in por_tipo[t] for s in TAMANOS}
    cand = {c.id: c for c in candidatos}
    tope = pulp.LpVariable("presupuesto_minimo", lowBound=0) if minimizar_presupuesto else None

    def suma(d, f):
        return pulp.lpSum(s * f(cand[r]) * v for (dd, _, r, s), v in x.items() if dd == d)

    costo_total = pulp.lpSum(s * cand[r].costo * v - LAMBDA_PREFERENCIA * cand[r].valoracion * v
                             for (_, _, r, s), v in x.items())
    prob += (tope * 1000 + costo_total) if minimizar_presupuesto else costo_total

    for d in range(DIAS):
        for t in TIPOS:
            prob += pulp.lpSum(v for (dd, tt, _, _), v in x.items() if dd == d and tt == t) == 1
        energia = suma(d, lambda c: c.energia)
        prob += energia >= (1 - TOLERANCIA_ENERGIA) * meta
        prob += energia <= (1 + TOLERANCIA_ENERGIA) * meta
        for nombre, (minimo, maximo, kcal_g) in MACROS.items():
            aporte = suma(d, lambda c, n=nombre: kcal_g * getattr(c, n))
            prob += aporte >= minimo * energia
            prob += aporte <= maximo * energia
        costo_dia = suma(d, lambda c: c.costo)
        if minimizar_presupuesto:
            prob += costo_dia <= tope
        elif presupuesto is not None:
            prob += costo_dia <= presupuesto
        prob += suma(d, lambda c: c.fruta_verdura) >= MIN_FRUTA_VERDURA
    for c in candidatos:
        prob += pulp.lpSum(v for (_, _, r, _), v in x.items() if r == c.id) <= max_repeticiones
    if max_distintas is not None:  # plan simplificado: pocas preparaciones distintas por tipo de comida
        usa = {c.id: pulp.LpVariable(f"usa_{c.id}", cat="Binary") for c in candidatos}
        for (_, _, r, _), v in x.items():
            prob += v <= usa[r]
        for t in TIPOS:
            prob += pulp.lpSum(usa[c.id] for c in por_tipo[t]) <= max_distintas

    prob.solve(pulp.PULP_CBC_CMD(msg=False, timeLimit=limite, gapRel=BRECHA_OPTIMALIDAD))
    if pulp.LpStatus[prob.status] != "Optimal":
        return None, None
    comidas = [Comida(d, t, cand[r], s) for (d, t, r, s), v in x.items() if v.value() and v.value() > 0.5]
    return sorted(comidas, key=lambda c: (c.dia, TIPOS.index(c.tipo))), (tope.value() if tope else None)


def solo_rapidas(candidatos: list[Candidato]) -> list[Candidato]:
    """Las recetas rápidas, si hay al menos 3 por tipo de comida; si no, todo el catálogo."""
    rapidas = [c for c in candidatos if c.tiempo_min is not None and c.tiempo_min <= MINUTOS_RECETA_RAPIDA]
    suficientes = all(sum(c.tipo == t for c in rapidas) >= MAX_DISTINTAS_SIMPLIFICADO for t in TIPOS)
    return rapidas if suficientes else candidatos


def generar_plan(candidatos: list[Candidato], meta: float, presupuesto: float, simplificado: bool = False,
                 preferir_rapidas: bool = False) -> ResultadoPlan:
    inicio = time.perf_counter()
    if simplificado or preferir_rapidas:
        rapidas = solo_rapidas(candidatos)
        if simplificado:
            comidas, _ = _resolver(rapidas, meta, presupuesto, DIAS, max_distintas=MAX_DISTINTAS_SIMPLIFICADO)
            if comidas is not None:
                return ResultadoPlan(True, comidas, simplificado=True, segundos=time.perf_counter() - inicio,
                                     mensaje="Esta semana su plan tiene menos platos distintos y recetas más sencillas.")
        elif rapidas is not candidatos:
            comidas, _ = _resolver(rapidas, meta, presupuesto, MAX_REPETICIONES)
            if comidas is not None:
                return ResultadoPlan(True, comidas, segundos=time.perf_counter() - inicio,
                                     mensaje="Su plan prioriza recetas rápidas.")
    comidas, _ = _resolver(candidatos, meta, presupuesto, MAX_REPETICIONES)
    resultado = ResultadoPlan(factible=comidas is not None, comidas=comidas or [])
    if comidas is None:
        comidas, _ = _resolver(candidatos, meta, presupuesto, DIAS)
        if comidas is not None:
            resultado = ResultadoPlan(True, comidas, variedad_relajada=True,
                                      mensaje="Para respetar su presupuesto, algunas preparaciones se repiten más veces.")
    if not resultado.factible:
        comidas, minimo = _resolver(candidatos, meta, None, DIAS, minimizar_presupuesto=True,
                                    limite=LIMITE_SEGUNDOS_MINIMO)
        if minimo is not None and minimo <= presupuesto + 1e-6:
            # La búsqueda anterior se quedó sin tiempo, pero esta encontró un plan dentro del presupuesto
            resultado = ResultadoPlan(True, comidas, variedad_relajada=True,
                                      mensaje="Para respetar su presupuesto, algunas preparaciones se repiten más veces.")
        elif minimo is not None:
            resultado.presupuesto_minimo = math.ceil(minimo * 2) / 2  # redondeado a S/ 0,50
            resultado.mensaje = (f"Con {soles(presupuesto)} diarios no es posible cumplir su meta y los requisitos "
                                 f"nutricionales. El presupuesto mínimo es de {soles(resultado.presupuesto_minimo)} diarios.")
        else:
            resultado.mensaje = ("El catálogo actual no permite armar un plan que cumpla su meta y los requisitos "
                                 "nutricionales. El equipo revisará las preparaciones disponibles.")
    resultado.segundos = time.perf_counter() - inicio
    return resultado

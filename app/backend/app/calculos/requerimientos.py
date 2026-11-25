"""Requerimiento energético, meta y rangos de macronutrientes (Anexo 3, sección 4.1).

- TMR: ecuación de Mifflin et al. (1990).
- GET = TMR × NAF, con el límite inferior de cada rango de FAO et al. (2004).
- Meta: E = max(GET, Emin), Emin = 1 500 kcal hombres / 1 200 kcal mujeres. La plataforma busca hábitos
  alimentarios saludables, no bajar de peso: el plan cubre el gasto estimado (sin déficit), para que nadie
  coma de menos.
- Macronutrientes: rangos del Institute of Medicine (2005).

Parámetros pendientes de validación con el nutricionista colaborador.
"""
from dataclasses import dataclass

SEXOS = ("M", "F")

# Nivel de actividad física (NAF) según el estilo de vida declarado
NAF = {
    "sedentario": 1.40,
    "ligero": 1.40,
    "activo": 1.70,
    "vigoroso": 2.00,
}

DEFICIT_KCAL = 0.0  # sin déficit: el objetivo es la alimentación suficiente y variada
ENERGIA_MINIMA = {"M": 1500.0, "F": 1200.0}

# (fracción mínima de la energía, fracción máxima, kcal por gramo)
MACRONUTRIENTES = {
    "proteinas": (0.15, 0.25, 4.0),
    "grasas": (0.20, 0.30, 9.0),
    "carbohidratos": (0.45, 0.60, 4.0),
}


def _validar_sexo(sexo: str) -> None:
    if sexo not in SEXOS:
        raise ValueError(f"sexo debe ser 'M' o 'F', no {sexo!r}")


def tmr_mifflin(sexo: str, peso_kg: float, talla_cm: float, edad: int) -> float:
    """Tasa metabólica en reposo (kcal/día)."""
    _validar_sexo(sexo)
    if peso_kg <= 0 or talla_cm <= 0 or edad <= 0:
        raise ValueError("peso, talla y edad deben ser positivos")
    base = 10 * peso_kg + 6.25 * talla_cm - 5 * edad
    return base + 5 if sexo == "M" else base - 161


def gasto_energetico_total(tmr: float, nivel_actividad: str) -> float:
    """GET (kcal/día) = TMR × NAF."""
    if nivel_actividad not in NAF:
        raise ValueError(f"nivel de actividad desconocido: {nivel_actividad!r}; use {sorted(NAF)}")
    return tmr * NAF[nivel_actividad]


def meta_energetica(get_kcal: float, sexo: str, deficit: float = DEFICIT_KCAL) -> float:
    """Meta diaria: el gasto estimado menos el déficit (cero por defecto), sin bajar del mínimo de ingesta."""
    _validar_sexo(sexo)
    return max(get_kcal - deficit, ENERGIA_MINIMA[sexo])


def rangos_macronutrientes(energia_kcal: float) -> dict[str, tuple[float, float]]:
    """Gramos mínimos y máximos por día de cada macronutriente para una energía dada."""
    return {
        nombre: (energia_kcal * minimo / kcal_g, energia_kcal * maximo / kcal_g)
        for nombre, (minimo, maximo, kcal_g) in MACRONUTRIENTES.items()
    }


@dataclass(frozen=True)
class Requerimientos:
    tmr: float
    get: float
    meta: float
    macronutrientes: dict[str, tuple[float, float]]


def calcular_requerimientos(sexo: str, peso_kg: float, talla_cm: float, edad: int,
                            nivel_actividad: str) -> Requerimientos:
    """Calcula TMR, GET, meta energética y rangos de macronutrientes de un perfil."""
    tmr = tmr_mifflin(sexo, peso_kg, talla_cm, edad)
    get = gasto_energetico_total(tmr, nivel_actividad)
    meta = meta_energetica(get, sexo)
    return Requerimientos(tmr=tmr, get=get, meta=meta, macronutrientes=rangos_macronutrientes(meta))

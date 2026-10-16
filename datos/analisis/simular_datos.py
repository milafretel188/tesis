"""Genera DATOS SIMULADOS de los participantes del estudio, con el formato de las plantillas de
datos/estudio/plantillas/. No son datos reales: sirven para mostrar la estructura de la base de datos del
estudio, probar el análisis y compartir un ejemplo completo. Nunca deben reportarse como resultados.

    python simular_datos.py                      # escribe en datos/estudio/simulado/fuentes/
    python simular_datos.py --semilla 7 --salida carpeta

Supuestos (declarados, no medidos):
  - 43 inscritos (tamaño de muestra de la tesis) y 8 abandonos (~19 %, cerca del 20 % previsto).
  - 70 % mujeres, como en los ensayos de salud digital revisados (p. ej., 71 % en Lee y Park, 2026).
  - Distritos ponderados por la población de Lima Metropolitana (INEI, nota de prensa del 17/01/2025: los
    diez distritos más poblados con su población; el resto, con el mismo peso).
  - Talla supuesta: mujeres 155 ± 6 cm, hombres 167 ± 7 cm. IMC inicial entre 25 y 39,9 (criterio de inclusión).
  - Cintura a partir del IMC y el sexo; grasa corporal con la ecuación de Deurenberg et al. (1991):
    %G = 1,2·IMC + 0,23·edad − 10,8·sexo(1 = hombre) − 5,4, más el error propio de la bioimpedancia.
  - Adherencia individual Beta(3; 2,5) (media ≈ 0,55) que decae levemente cada semana.
  - Pérdida de peso en 10 semanas = 0,2 + 3·adherencia + ruido (DE 1,5 kg): con la adherencia simulada, la
    media queda entre los 1,5 kg en ocho semanas de Payne et al. (2022) y los 1,99 kg a 3 meses del metaanálisis
    de Antoun et al. (2022).
"""
import argparse
from datetime import date, timedelta
from pathlib import Path

import numpy as np
import pandas as pd

from puntajes import HABITOS_INVERSOS

DIR_SALIDA = Path(__file__).resolve().parents[1] / "estudio" / "simulado" / "fuentes"
N_INSCRITOS = 43
N_ABANDONOS = 8
SEMANAS = 10
TIPOS_COMIDA = 4

DISTRITOS = [
    "Ancón", "Ate", "Barranco", "Breña", "Carabayllo", "Chaclacayo", "Chorrillos", "Cieneguilla", "Comas",
    "El Agustino", "Independencia", "Jesús María", "La Molina", "La Victoria", "Lima", "Lince", "Los Olivos",
    "Lurigancho", "Lurín", "Magdalena del Mar", "Miraflores", "Pachacámac", "Pucusana", "Pueblo Libre",
    "Puente Piedra", "Punta Hermosa", "Punta Negra", "Rímac", "San Bartolo", "San Borja", "San Isidro",
    "San Juan de Lurigancho", "San Juan de Miraflores", "San Luis", "San Martín de Porres", "San Miguel",
    "Santa Anita", "Santa María del Mar", "Santa Rosa", "Santiago de Surco", "Surquillo", "Villa El Salvador",
    "Villa María del Triunfo",
]
POBLACION = {  # INEI (2025), habitantes al 30/06/2025
    "San Juan de Lurigancho": 1_282_635, "San Martín de Porres": 802_774, "Ate": 743_517, "Comas": 600_307,
    "Villa María del Triunfo": 462_141, "Carabayllo": 458_341, "Villa El Salvador": 442_292,
    "Santiago de Surco": 437_028, "Puente Piedra": 435_888, "San Juan de Miraflores": 433_709,
}
TOTAL_LIMA = 10_432_133
OCUPACIONES = (["Empleado(a)", "Independiente", "Estudiante universitario(a)", "Docente", "Ama(o) de casa",
                "Desempleado(a)"], [0.38, 0.22, 0.16, 0.08, 0.10, 0.06])
LUGARES = (["Mercado del barrio", "Mercado mayorista", "Supermercado", "Bodega"], [0.52, 0.12, 0.24, 0.12])
ACTIVIDAD = (["sedentario", "ligero", "activo", "vigoroso"], [0.45, 0.35, 0.17, 0.03])
PRESUPUESTOS = ([10, 12, 15, 18, 20, 25], [0.12, 0.20, 0.30, 0.18, 0.12, 0.08])
EVALUADOR = "E1"


def pesos_distritos() -> np.ndarray:
    resto = (TOTAL_LIMA - sum(POBLACION.values())) / (len(DISTRITOS) - len(POBLACION))
    w = np.array([POBLACION.get(d, resto) for d in DISTRITOS], dtype=float)
    return w / w.sum()


def items_likert(rng, nivel: float, n: int, minimo: int, maximo: int, inversos=frozenset(), dispersion=0.7):
    """Respuestas de un cuestionario a partir de un nivel latente (en la escala del instrumento)."""
    sesgos = np.linspace(-0.4, 0.4, n)  # ítems más fáciles y más difíciles
    salida = {}
    for k in range(1, n + 1):
        valor = nivel + sesgos[k - 1] + rng.normal(0, dispersion)
        valor = (minimo + maximo) - valor if k in inversos else valor
        salida[k] = int(np.clip(round(valor), minimo, maximo))
    return salida


def sus_items(rng, puntaje: float) -> dict[int, int]:
    """Diez ítems del SUS coherentes con un puntaje objetivo de 0 a 100."""
    acuerdo = 1 + 4 * puntaje / 100  # nivel de acuerdo con los ítems positivos (impares)
    salida = {}
    for k in range(1, 11):
        v = acuerdo + rng.normal(0, 0.55) if k % 2 else (6 - acuerdo) + rng.normal(0, 0.55)
        salida[k] = int(np.clip(round(v), 1, 5))
    return salida


def cintura(rng, imc: float, sexo: str) -> float:
    return (2.0 * imc + 33 if sexo == "F" else 2.2 * imc + 35) + rng.normal(0, 4.5)


def grasa(rng, imc: float, edad: int, sexo: str) -> float:
    """Ecuación de Deurenberg et al. (1991) más el error de la bioimpedancia."""
    return 1.2 * imc + 0.23 * edad - 10.8 * (sexo == "M") - 5.4 + rng.normal(0, 2.5)


def mediciones_cintura(rng, valor: float) -> tuple[float, float, float | None]:
    m1 = round(valor + rng.normal(0, 0.35), 1)
    m2 = round(valor + rng.normal(0, 0.35), 1)
    m3 = round(valor + rng.normal(0, 0.2), 1) if abs(m1 - m2) > 1.0 else None
    return m1, m2, m3


def simular(semilla: int = 2026) -> dict[str, pd.DataFrame]:
    rng = np.random.default_rng(semilla)
    generales, ficha, cuest, registro = [], [], [], []
    abandonos = set(rng.choice(np.arange(1, N_INSCRITOS + 1), N_ABANDONOS, replace=False).tolist())
    inicio_base = date(2026, 10, 16)  # semana 0: inscripción y pre-test, viernes 16/10 y sábado 17/10
    inicio_intervencion = date(2026, 10, 19)  # semana 1: lunes 19/10; semana 10 termina el 27/12
    pd_w = pesos_distritos()
    for i in range(1, N_INSCRITOS + 1):
        codigo = f"P{i:04d}"
        sexo = "F" if rng.random() < 0.70 else "M"
        edad = int(np.clip(round(rng.normal(36, 10)), 18, 59))
        talla = float(np.clip(rng.normal(155 if sexo == "F" else 167, 6 if sexo == "F" else 7), 140, 190))
        imc0 = float(np.clip(rng.normal(30.5, 3.6), 25.2, 39.6))
        peso0 = imc0 * (talla / 100) ** 2
        fecha_pre = inicio_base + timedelta(days=int(rng.integers(0, 2)))
        generales.append({
            "codigo": codigo, "fecha": fecha_pre, "edad": edad, "sexo": sexo,
            "distrito": rng.choice(DISTRITOS, p=pd_w), "ocupacion": rng.choice(OCUPACIONES[0], p=OCUPACIONES[1]),
            "presupuesto_diario": int(rng.choice(PRESUPUESTOS[0], p=PRESUPUESTOS[1])),
            "lugar_compra": rng.choice(LUGARES[0], p=LUGARES[1]),
            "nivel_actividad": rng.choice(ACTIVIDAD[0], p=ACTIVIDAD[1]),
        })
        abandona = i in abandonos
        ultima_semana = int(rng.integers(2, 6)) if abandona else SEMANAS
        adherencia_base = float(rng.beta(3, 2.5)) * (0.6 if abandona else 1.0)

        # Registro del sistema: una fila por semana con plan
        cumplidas_total = planificadas_total = 0
        semanas_bajas = 0
        for semana in range(1, ultima_semana + 1):
            p_semana = float(np.clip(adherencia_base * np.exp(-0.025 * (semana - 1)) + rng.normal(0, 0.06), 0, 0.98))
            planificadas = 7 * TIPOS_COMIDA
            cumplidas = int(rng.binomial(planificadas, p_semana))
            simplificado = int(semanas_bajas >= 2)
            semanas_bajas = semanas_bajas + 1 if cumplidas / planificadas < 0.5 else 0
            planes = 2 if (semana == 1 and rng.random() < 0.25) else 1
            presupuesto = generales[-1]["presupuesto_diario"]
            desde = inicio_intervencion + timedelta(days=7 * (semana - 1))
            registro.append({
                "codigo": codigo, "semana": semana, "desde": desde, "hasta": desde + timedelta(days=6),
                "planes_generados": planes, "planes_cumplen_energia_macros": planes,
                "planes_dentro_presupuesto": planes,
                "costo_diario_promedio": round(float(np.clip(rng.normal(0.78, 0.07), 0.55, 0.99)) * presupuesto, 2),
                "comidas_planificadas": planificadas, "comidas_cumplidas": cumplidas,
                "adherencia": round(cumplidas / planificadas, 3), "activo": int(cumplidas > 0),
                "plan_simplificado": simplificado, "cambios_de_plato": int(rng.poisson(0.6)),
                "alertas_perdida_rapida": 0,
            })
            cumplidas_total += cumplidas
            planificadas_total += planificadas
        adherencia = cumplidas_total / planificadas_total

        # Ficha antropométrica: pre-test y, si completa, post-test (semana 11)
        cint0, grasa0 = cintura(rng, imc0, sexo), grasa(rng, imc0, edad, sexo)
        m1, m2, m3 = mediciones_cintura(rng, cint0)
        hora = f"{int(rng.integers(7, 10)):02d}:{int(rng.choice([0, 15, 30, 45])):02d}"
        ficha.append({"codigo": codigo, "momento": "pre", "fecha": fecha_pre, "hora": hora, "evaluador": EVALUADOR,
                      "peso_kg": round(peso0, 1), "talla_cm": round(talla, 1), "cintura_1_cm": m1, "cintura_2_cm": m2,
                      "cintura_3_cm": m3, "grasa_pct": round(grasa0, 1)})
        perdida = 0.2 + 3.0 * adherencia + rng.normal(0, 1.5)
        if not abandona:
            peso1 = peso0 - perdida
            cint1 = cint0 - (0.9 * perdida + rng.normal(0, 1.2))
            grasa1 = grasa0 - (0.45 * perdida + rng.normal(0, 1.0))
            m1, m2, m3 = mediciones_cintura(rng, cint1)
            ficha.append({"codigo": codigo, "momento": "post", "fecha": date(2026, 12, 28) + timedelta(days=int(rng.integers(0, 3))), "hora": hora,
                          "evaluador": EVALUADOR, "peso_kg": round(peso1, 1), "talla_cm": None, "cintura_1_cm": m1,
                          "cintura_2_cm": m2, "cintura_3_cm": m3, "grasa_pct": round(grasa1, 1)})
            # Pérdida mayor de 1 kg por semana dos semanas seguidas: la plataforma habría emitido una alerta
            if perdida / SEMANAS > 0.6 and rng.random() < 0.5:
                semana_alerta = int(rng.integers(4, 8))
                for fila in registro:
                    if fila["codigo"] == codigo and fila["semana"] == semana_alerta:
                        fila["alertas_perdida_rapida"] = 1

        # Cuestionarios: hábitos (1–5) y SRBAI (1–7) en el pre-test y el post-test; SUS (1–5) en el post-test
        habitos0 = rng.normal(2.9, 0.4)
        srbai0 = rng.normal(2.6, 0.8)
        momentos = [("pre", habitos0, srbai0)]
        if not abandona:
            momentos.append(("post", habitos0 + 0.9 * adherencia + rng.normal(0, 0.25),
                             srbai0 + 3.2 * adherencia + rng.normal(0, 0.6)))
        for momento, hab, sr in momentos:
            for k, v in items_likert(rng, hab, 16, 1, 5, HABITOS_INVERSOS).items():
                cuest.append({"codigo": codigo, "momento": momento, "instrumento": "habitos", "item": k, "respuesta": v})
            for k, v in items_likert(rng, sr, 4, 1, 7, dispersion=0.45).items():
                cuest.append({"codigo": codigo, "momento": momento, "instrumento": "srbai", "item": k, "respuesta": v})
        if not abandona:
            for k, v in sus_items(rng, float(np.clip(rng.normal(70 + 12 * adherencia, 10), 30, 100))).items():
                cuest.append({"codigo": codigo, "momento": "post", "instrumento": "sus", "item": k, "respuesta": v})

    return {"ficha_datos_generales": pd.DataFrame(generales), "ficha_antropometrica": pd.DataFrame(ficha),
            "cuestionarios": pd.DataFrame(cuest), "registro_sistema": pd.DataFrame(registro),
            "validacion_expertos": validacion_expertos(rng), "cuestionarios_piloto": piloto(rng)}


def validacion_expertos(rng) -> pd.DataFrame:
    """Cinco expertos valoran cada ítem en tres criterios (1–4). Dos ítems quedan por debajo de V = 0,80."""
    filas = []
    debiles = {("habitos", 8, "claridad"), ("habitos", 15, "claridad")}  # octógonos y «mitad del plato»
    for instrumento, n in (("habitos", 16), ("srbai", 4)):
        for item in range(1, n + 1):
            for criterio in ("pertinencia", "relevancia", "claridad"):
                for e in range(1, 6):
                    p = [0.05, 0.25, 0.45, 0.25] if (instrumento, item, criterio) in debiles else [0, 0.03, 0.22, 0.75]
                    filas.append({"experto": f"E{e}", "instrumento": instrumento, "item": item, "criterio": criterio,
                                  "valor": int(rng.choice([1, 2, 3, 4], p=p))})
    return pd.DataFrame(filas)


def piloto(rng, n: int = 18) -> pd.DataFrame:
    """Prueba piloto con 18 personas que no participan en el estudio."""
    filas = []
    for i in range(1, n + 1):
        codigo = f"PIL{i:02d}"
        for k, v in items_likert(rng, rng.normal(3.0, 0.65), 16, 1, 5, HABITOS_INVERSOS, dispersion=0.8).items():
            filas.append({"codigo": codigo, "instrumento": "habitos", "item": k, "respuesta": v})
        for k, v in items_likert(rng, rng.normal(3.5, 1.4), 4, 1, 7, dispersion=0.6).items():
            filas.append({"codigo": codigo, "instrumento": "srbai", "item": k, "respuesta": v})
    return pd.DataFrame(filas)


def main() -> None:
    p = argparse.ArgumentParser(description="Genera datos simulados del estudio")
    p.add_argument("--semilla", type=int, default=2026)
    p.add_argument("--salida", type=Path, default=DIR_SALIDA)
    args = p.parse_args()
    args.salida.mkdir(parents=True, exist_ok=True)
    for nombre, df in simular(args.semilla).items():
        df.to_csv(args.salida / f"{nombre}.csv", index=False, encoding="utf-8-sig")
    print(f"Datos simulados en {args.salida}")


if __name__ == "__main__":
    main()

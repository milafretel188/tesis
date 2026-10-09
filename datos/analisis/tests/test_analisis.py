"""Pruebas de la construcción y el análisis de la base de datos del estudio, con datos SINTÉTICOS generados
aquí mismo (no son datos de participantes ni resultados de la tesis)."""
import io
import random
import subprocess
import sys
from pathlib import Path

import pandas as pd
import pytest

import analizar as an
import construir_matriz as cm
import empaquetar_bd as eb
import puntajes as pt
import simular_datos as sim
import validacion as va

DIR = Path(__file__).resolve().parents[1]


# --- Puntajes ------------------------------------------------------------------------------------------------
def test_imc_y_cintura():
    assert pt.imc(80, 160) == pytest.approx(31.25)
    assert pt.cintura(90.0, 90.6) == pytest.approx(90.3)
    assert pt.cintura(90.0, 91.5, 90.4) == pytest.approx(90.6333, abs=1e-4)
    with pytest.raises(ValueError, match="tercera"):
        pt.cintura(90.0, 91.5)


def test_habitos_srbai_y_sus():
    ideal = {k: (1 if k in pt.HABITOS_INVERSOS else 5) for k in range(1, 17)}
    assert pt.habitos(ideal) == 100
    assert pt.habitos({k: 3 for k in range(1, 17)}) == 50
    assert pt.habitos({k: (5 if k in pt.HABITOS_INVERSOS else 1) for k in range(1, 17)}) == 0
    assert pt.srbai({1: 7, 2: 5, 3: 6, 4: 2}) == 5
    assert pt.sus({k: 3 for k in range(1, 11)}) == 50
    assert pt.sus({k: (5 if k % 2 else 1) for k in range(1, 11)}) == 100
    with pytest.raises(ValueError, match="faltan"):
        pt.sus({k: 3 for k in range(1, 10)})
    with pytest.raises(ValueError, match="fuera de la escala"):
        pt.srbai({1: 8, 2: 5, 3: 6, 4: 2})


# --- Datos sintéticos -----------------------------------------------------------------------------------------
def sinteticos(n=40, reduccion=1.5, semilla=7, abandonos=3):
    """Fuentes con el formato de las plantillas. `reduccion`: kg perdidos en promedio."""
    azar = random.Random(semilla)
    generales, ficha, cuest, registro = [], [], [], []
    for i in range(1, n + 1):
        codigo = f"P{i:04d}"
        sexo = azar.choice("MF")
        talla = azar.uniform(150, 180)
        peso = azar.uniform(25, 35) * (talla / 100) ** 2
        generales.append({"codigo": codigo, "fecha": "2027-01-10", "edad": azar.randint(18, 59), "sexo": sexo,
                          "distrito": "Lima", "ocupacion": "Empleado", "presupuesto_diario": 15,
                          "lugar_compra": "Mercado", "nivel_actividad": "sedentario"})
        cint = azar.uniform(90, 110)
        filas = [("pre", peso, talla, cint, azar.uniform(30, 40))]
        if i > abandonos:
            perdida = azar.gauss(reduccion, 1.0)
            filas.append(("post", peso - perdida, None, cint - perdida * 1.2, filas[0][4] - perdida * 0.5))
        for momento, p, t, c, g in filas:
            ficha.append({"codigo": codigo, "momento": momento, "fecha": "2027-01-10", "hora": "08:00",
                          "evaluador": "E1", "peso_kg": round(p, 1), "talla_cm": round(t, 1) if t else None,
                          "cintura_1_cm": round(c, 1), "cintura_2_cm": round(c + 0.4, 1), "cintura_3_cm": None,
                          "grasa_pct": round(g, 1)})
            for item in range(1, 17):
                cuest.append({"codigo": codigo, "momento": momento, "instrumento": "habitos", "item": item,
                              "respuesta": azar.randint(1, 5)})
            for item in range(1, 5):
                cuest.append({"codigo": codigo, "momento": momento, "instrumento": "srbai", "item": item,
                              "respuesta": azar.randint(1, 7)})
            if momento == "post":
                for item in range(1, 11):
                    cuest.append({"codigo": codigo, "momento": "post", "instrumento": "sus", "item": item,
                                  "respuesta": azar.randint(1, 5)})
        for semana in range(1, 13 if i > abandonos else 4):
            cumplidas = azar.randint(10, 28)
            registro.append({"codigo": codigo, "semana": semana, "desde": "", "hasta": "", "planes_generados": 1,
                             "planes_cumplen_energia_macros": 1, "planes_dentro_presupuesto": 1,
                             "costo_diario_promedio": 12.0, "comidas_planificadas": 28,
                             "comidas_cumplidas": cumplidas, "adherencia": cumplidas / 28, "activo": 1,
                             "plan_simplificado": 0, "cambios_de_plato": 0, "alertas_perdida_rapida": 0})
    return tuple(pd.DataFrame(x) for x in (generales, ficha, cuest, registro))


# --- Construcción de la matriz -----------------------------------------------------------------------------------
def test_construir_matriz():
    m = cm.construir(*sinteticos())
    assert len(m) == 40 and m["codigo"].is_unique
    assert m["completo"].sum() == 37                                    # 3 abandonos sin post-test
    fila = m.iloc[10]
    assert fila["imc_pre"] == pytest.approx(pt.imc(fila["peso_pre"], fila["talla_cm"]))
    assert fila["imc_post"] == pytest.approx(pt.imc(fila["peso_post"], fila["talla_cm"]))  # talla del pre-test
    assert fila["dif_imc"] == pytest.approx(fila["imc_post"] - fila["imc_pre"])
    assert m.iloc[0]["activo_semana_12"] == 0 and m.iloc[10]["activo_semana_12"] == 1
    assert m.iloc[0]["planes_generados"] == 3 and m.iloc[10]["x1_1_pct"] == 100
    assert pd.isna(m.iloc[0]["sus"]) and 0 <= m.iloc[10]["sus"] <= 100
    anonima = cm.anonimizar(m)
    assert not {"edad", "distrito", "ocupacion", "lugar_compra"} & set(anonima.columns)
    assert "grupo_edad" in anonima.columns


def test_construir_rechaza_duplicados():
    generales, ficha, cuest, registro = sinteticos(n=5)
    with pytest.raises(ValueError, match="repetidas"):
        cm.construir(generales, pd.concat([ficha, ficha.iloc[[0]]]), cuest, registro)


# --- Análisis ----------------------------------------------------------------------------------------------------
def test_con_reduccion_se_aceptan_las_hipotesis():
    m = cm.construir(*sinteticos(reduccion=1.5))
    r = an.inferencial(m).set_index("hipotesis")
    assert (r["n"] == 37).all()
    assert (r["media_dif"] < 0).all() and (r["p_unilateral"] < 0.05).all()
    assert (r["decision"] == "Se acepta la hipótesis").all()
    assert set(r["prueba"]) <= {"t de Student para muestras relacionadas", "Rangos con signo de Wilcoxon"}


def test_sin_reduccion_no_se_aceptan():
    m = cm.construir(*sinteticos(reduccion=0.0, semilla=3))
    r = an.inferencial(m)
    assert (r.loc[r["hipotesis"] == "H1", "decision"] == "No se acepta la hipótesis").all()


def test_wilcoxon_si_no_hay_normalidad():
    d = pd.Series([-0.1] * 20 + [-5, -6, -7, -8])                       # muy asimétrica
    r = an.contrastar(d)
    assert not r["normal"] and r["prueba"].startswith("Rangos") and 0 < r["tamano_efecto"] <= 1
    from scipy.stats import norm
    r = an.contrastar(pd.Series([norm.ppf((i + 0.5) / 30) - 1 for i in range(30)]))  # normal exacta
    assert r["normal"] and r["efecto"] == "d_z"


def test_descriptivos_frecuencias_y_complementarios():
    m = cm.construir(*sinteticos())
    d = an.descriptivos(m)
    assert set(d["momento"]) == {"pre", "post"} and (d.loc[d["momento"] == "pre", "n"] == 40).any()
    f = an.frecuencias(m)
    assert f.groupby(["variable", "momento"])["porcentaje"].sum().round(6).eq(100).all()
    c = an.complementarios(m)
    assert c["completaron"] == 37 and c["x1_1_pct"] == 100 and c["x1_3_costo"] == 12
    assert c["x2_2_pct"] == pytest.approx(100 * 37 / 40)
    assert an.riesgo_cintura(95, "M") == "Aumentado" and an.riesgo_cintura(88, "F") == "Sustancialmente aumentado"
    assert an.clase_imc(31.2) == "Obesidad I"


def test_linea_de_comandos(tmp_path):
    for df, nombre in zip(sinteticos(), ["ficha_datos_generales.csv", "ficha_antropometrica.csv",
                                         "cuestionarios.csv", "registro_sistema.csv"]):
        df.to_csv(tmp_path / nombre, index=False)
    for script in ("construir_matriz.py", "analizar.py"):
        argumentos = ["--fuentes", tmp_path, "--salida", tmp_path] if script.startswith("construir") else \
            ["--matriz", tmp_path / "matriz_estudio.csv", "--salida", tmp_path / "resultados"]
        subprocess.run([sys.executable, DIR / script, *map(str, argumentos)], check=True, cwd=DIR,
                       capture_output=True)
    assert (tmp_path / "matriz_estudio_anonimizada.csv").exists()
    assert "## Inferencial" in (tmp_path / "resultados" / "resultados.md").read_text(encoding="utf-8")


# --- Validación de instrumentos ------------------------------------------------------------------------------------
def test_v_aiken():
    assert va.v_aiken(pd.Series([4, 4, 4, 4, 4])) == 1
    assert va.v_aiken(pd.Series([4, 3, 4, 4, 3])) == pytest.approx(13 / 15)
    expertos = pd.DataFrame([{"experto": e, "instrumento": "habitos", "item": 1, "criterio": "claridad", "valor": v}
                             for e, v in enumerate([2, 3, 3, 2, 3])])
    t = va.tabla_aiken(expertos)
    assert t.loc[0, "v_aiken"] == pytest.approx(8 / 15) and not t.loc[0, "se_conserva"]


def test_alfa_cronbach():
    # ítems idénticos: alfa = 1; ejemplo con valor conocido
    assert va.alfa_cronbach(pd.DataFrame({1: [1, 2, 3, 4], 2: [1, 2, 3, 4]})) == pytest.approx(1)
    datos = pd.DataFrame({1: [2, 3, 3, 4, 5], 2: [3, 3, 4, 4, 5], 3: [2, 2, 3, 5, 4]})
    k, var_items, var_total = 3, datos.var(ddof=1).sum(), datos.sum(axis=1).var(ddof=1)
    assert va.alfa_cronbach(datos) == pytest.approx(k / (k - 1) * (1 - var_items / var_total))


# --- Datos simulados y zip de la base de datos -------------------------------------------------------------------
def test_simulacion_respeta_plantillas_y_criterios():
    datos = sim.simular(2026)
    for nombre, df in datos.items():
        plantilla = pd.read_csv(DIR.parent / "estudio" / "plantillas" / f"{nombre}.csv", encoding="utf-8-sig")
        assert list(df.columns) == list(plantilla.columns), nombre
    generales, ficha = datos["ficha_datos_generales"], datos["ficha_antropometrica"]
    assert len(generales) == sim.N_INSCRITOS and generales["edad"].between(18, 59).all()
    pre = ficha[ficha["momento"] == "pre"]
    imc = pre["peso_kg"] / (pre["talla_cm"] / 100) ** 2
    assert imc.between(25, 40).all()  # criterio de inclusión
    assert (ficha["momento"] == "post").sum() == sim.N_INSCRITOS - sim.N_ABANDONOS
    sin_tercera = ficha["cintura_3_cm"].isna()
    assert ((ficha["cintura_1_cm"] - ficha["cintura_2_cm"]).abs()[sin_tercera] <= 1.0).all()
    assert sim.simular(2026)["cuestionarios"].equals(datos["cuestionarios"])  # reproducible


def test_empaquetar_zip(tmp_path):
    import zipfile
    ruta = eb.empaquetar(2026, tmp_path / "bd.zip", tmp_path / "simulado")
    with zipfile.ZipFile(ruta) as z:
        assert sorted(z.namelist()) == [f"{eb.NOMBRE}/{eb.NOMBRE}.csv", f"{eb.NOMBRE}/{eb.NOMBRE}.xlsx"]
        bd = pd.read_csv(io.BytesIO(z.read(f"{eb.NOMBRE}/{eb.NOMBRE}.csv")), encoding="utf-8-sig")
    assert len(bd) == sim.N_INSCRITOS
    assert list(bd.columns) == [c[1] for c in eb.COLUMNAS]
    assert bd["y1_imc_post"].notna().sum() == sim.N_INSCRITOS - sim.N_ABANDONOS
    # el mismo archivo con la misma semilla
    assert eb.empaquetar(2026, tmp_path / "bd2.zip", tmp_path / "simulado").read_bytes() == ruta.read_bytes()

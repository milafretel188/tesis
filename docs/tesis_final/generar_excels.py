"""Genera los Excel del portafolio digital de la tesis (versión final):

- Fretel_Calderon_Milagros_tratamiento_variables.xlsx: variables X, F(x) e Y, dimensiones, indicadores, fórmulas,
  instrumentos, fuente en la base de datos, análisis y matriz de consistencia; con un cálculo de ejemplo.
- Fretel_Calderon_Milagros_portafolio.xlsx: datos generales, cronograma, entregables, antecedentes, instrumentos,
  software, versiones y pendientes.

    python docs/tesis_final/generar_excels.py

Los archivos quedan en entregas/version_final/. Ningún dato de participantes: el cálculo de ejemplo usa valores
ficticios rotulados como tales.
"""
import json
import re
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parents[1]
SALIDA = RAIZ / "entregas" / "version_final"
EXTRACCIONES = RAIZ / "docs" / "antecedentes" / "extracciones"

TITULO = ("Plataforma web de planificación de menús con optimización de costos para mejorar los hábitos alimentarios "
          "de estudiantes de la FIIS-UNI, 2026")
VI = "plataforma web de planificación de menús con optimización de costos"
UNIDAD = "de estudiantes de la FIIS-UNI, 2026"

ARIAL = "Arial"
F_N = Font(name=ARIAL, size=10)
F_B = Font(name=ARIAL, size=10, bold=True)
F_T = Font(name=ARIAL, size=13, bold=True, color="1F4E3D")
F_NOTA = Font(name=ARIAL, size=9, italic=True, color="595959")
F_CAB = Font(name=ARIAL, size=10, bold=True, color="FFFFFF")
F_AZUL = Font(name=ARIAL, size=10, color="0000FF")
R_CAB = PatternFill("solid", fgColor="2D6A4F")
R_X = PatternFill("solid", fgColor="DDEBF7")
R_F = PatternFill("solid", fgColor="FCE4D6")
R_Y = PatternFill("solid", fgColor="E2EFDA")
R_EJ = PatternFill("solid", fgColor="FFF2CC")
R_PEND = PatternFill("solid", fgColor="EDEDED")
LADO = Side(style="thin", color="BFBFBF")
BORDE = Border(left=LADO, right=LADO, top=LADO, bottom=LADO)
ENV = Alignment(wrap_text=True, vertical="top")
CEN = Alignment(horizontal="center", vertical="center", wrap_text=True)


def c(ws, ref, valor=None, fuente=F_N, relleno=None, alin=ENV, borde=True, fmt=None):
    celda = ws[ref]
    if valor is not None:
        celda.value = valor
    celda.font, celda.alignment = fuente, alin
    if relleno:
        celda.fill = relleno
    if borde:
        celda.border = BORDE
    if fmt:
        celda.number_format = fmt
    return celda


def titulo(ws, texto, hasta, sub=None):
    ws.merge_cells(f"A1:{hasta}1")
    c(ws, "A1", texto, F_T, borde=False)
    if sub:
        ws.merge_cells(f"A2:{hasta}2")
        c(ws, "A2", sub, F_NOTA, borde=False)
        ws.row_dimensions[2].height = 30


def tabla(ws, fila, cabeceras, filas, anchos, rellenos=None, congelar=True):
    for i, a in enumerate(anchos, 1):
        ws.column_dimensions[get_column_letter(i)].width = a
    for i, t in enumerate(cabeceras, 1):
        c(ws, f"{get_column_letter(i)}{fila}", t, F_CAB, R_CAB, CEN)
    ws.row_dimensions[fila].height = 30
    for k, valores in enumerate(filas, fila + 1):
        for i, v in enumerate(valores, 1):
            c(ws, f"{get_column_letter(i)}{k}", v, relleno=rellenos[k - fila - 1] if rellenos else None)
    if congelar:  # no se desactiva después: openpyxl dejaría selecciones de paneles inválidas para Excel
        ws.freeze_panes = f"B{fila + 1}"
    return fila + len(filas)


def imprimir(wb):
    for h in wb.worksheets:
        h.page_setup.orientation = "landscape"
        h.page_setup.fitToWidth = 1
        h.page_setup.fitToHeight = 0
        h.sheet_properties.pageSetUpPr.fitToPage = True
    wb.active = 0
    wb.calculation.fullCalcOnLoad = True


# ============================================================================================ variables
OPERACIONALIZACION = [
    # código, variable, rol, def. conceptual, def. operacional, dimensión, indicador, fórmula, escala, técnica,
    # instrumento, fuente en la BD, momento, población, muestra, hipótesis
    ("X1.1", "X: Plataforma web de planificación de menús con optimización de costos (componentes)", "VI (entrada)",
     "Sistema de información que genera un plan semanal de comidas que cumple los requerimientos del usuario al menor "
     "costo, con los precios de los mercados de Lima, y acompaña su cumplimiento.",
     "Se mide con el registro del sistema de cada participante durante las dos semanas de intervención.",
     "X1. Planificación de menús", "Porcentaje de planes que cumplen los requerimientos",
     "Planes que cumplen la energía (±10 %) y los macronutrientes todos los días ÷ planes generados × 100",
     "Razón (%)", "Análisis de registros", "Registro del sistema (exportación HU19)",
     "planes_cumplen_energia_macros ÷ planes_generados × 100 (sumados por participante)",
     "Fin de la intervención (10/12/2026)", "Planes generados por los participantes", "Todos los planes (censo)",
     "Describe X (no tiene hipótesis propia)"),
    ("X2.1", "", "VI (entrada)", "", "", "X2. Optimización de costos", "Porcentaje de planes dentro del presupuesto",
     "Planes con costo diario ≤ presupuesto todos los días ÷ planes generados × 100", "Razón (%)",
     "Análisis de registros", "Registro del sistema (exportación HU19)",
     "planes_dentro_presupuesto ÷ planes_generados × 100; además costo_diario_promedio (S/)",
     "Fin de la intervención (10/12/2026)", "Planes generados por los participantes", "Todos los planes (censo)",
     "Describe X (no tiene hipótesis propia)"),
    ("X3.1", "", "VI (entrada)", "", "", "X3. Seguimiento", "Adherencia al plan",
     "Comidas registradas como cumplidas ÷ comidas planificadas × 100", "Razón (%)", "Análisis de registros",
     "Registro del sistema (exportación HU19)", "comidas_cumplidas ÷ comidas_planificadas × 100",
     "Fin de la intervención (10/12/2026)", "Comidas planificadas para los participantes",
     "Todas las comidas planificadas (censo)", "Entra en F(x)"),
    ("F1", "F(x): Relación entre el uso de la plataforma y el cambio de los hábitos", "Procesamiento",
     "Transformación que la plataforma produce en los hábitos a través de su uso.",
     "Cambio de cada dimensión entre el pre-test y el post-test y su correlación con la adherencia.",
     "F1. Cambio en el consumo de alimentos recomendados", "ΔY1.1 y su relación con X3.1",
     "ΔY1.1 = Y1.1 post − Y1.1 pre; rho de Spearman (X3.1, ΔY1.1)", "Razón",
     "Encuesta y análisis de registros", "Cuestionario y registro del sistema", "dif_y1 = y1_post − y1_pre",
     "Pre-test y post-test", "Estudiantes de la FIIS-UNI", "Participantes con pre-test y post-test", "HE1"),
    ("F2", "", "Procesamiento", "", "", "F2. Cambio en la moderación de alimentos no recomendados",
     "ΔY2.1 y su relación con X3.1", "ΔY2.1 = Y2.1 post − Y2.1 pre; rho de Spearman (X3.1, ΔY2.1)", "Razón",
     "Encuesta y análisis de registros", "Cuestionario y registro del sistema", "dif_y2 = y2_post − y2_pre",
     "Pre-test y post-test", "Estudiantes de la FIIS-UNI", "Participantes con pre-test y post-test", "HE2"),
    ("F3", "", "Procesamiento", "", "", "F3. Cambio en las prácticas de alimentación", "ΔY3.1 y su relación con X3.1",
     "ΔY3.1 = Y3.1 post − Y3.1 pre; rho de Spearman (X3.1, ΔY3.1)", "Razón", "Encuesta y análisis de registros",
     "Cuestionario y registro del sistema", "dif_y3 = y3_post − y3_pre", "Pre-test y post-test",
     "Estudiantes de la FIIS-UNI", "Participantes con pre-test y post-test", "HE3"),
    ("Y1.1", "Y: Hábitos alimentarios", "VD (resultado)",
     "Conductas recurrentes de selección, preparación y consumo de alimentos (MINSA, 2019).",
     "Puntaje de 0 a 100 en cada dimensión del cuestionario de hábitos alimentarios.",
     "Y1. Consumo de alimentos recomendados", "Puntaje de consumo de alimentos recomendados",
     "(Suma de los ítems 1 a 6 − 6) ÷ 24 × 100", "Intervalo (0 a 100)", "Encuesta",
     "Cuestionario de hábitos alimentarios", "Ítems 1–6 (respuestas_pre_post.xlsx, hojas Pre-test y Post-test)",
     "Pre-test (26/11) y post-test (10/12)", "[1 500] estudiantes de la FIIS-UNI (por confirmar)",
     "Mínimo 34 con pre-test y post-test (40 convocados)", "HE1"),
    ("Y2.1", "", "VD (resultado)", "", "", "Y2. Moderación de alimentos no recomendados",
     "Puntaje de moderación de alimentos no recomendados", "(Suma de (6 − respuesta) en los ítems 7 a 12 − 6) ÷ 24 × 100",
     "Intervalo (0 a 100)", "Encuesta", "Cuestionario de hábitos alimentarios",
     "Ítems 7–12, inversos (respuestas_pre_post.xlsx)", "Pre-test (26/11) y post-test (10/12)",
     "[1 500] estudiantes de la FIIS-UNI (por confirmar)", "Mínimo 34 con pre-test y post-test (40 convocados)", "HE2"),
    ("Y3.1", "", "VD (resultado)", "", "", "Y3. Prácticas de alimentación", "Puntaje de prácticas de alimentación",
     "(Suma de los ítems 13 a 16 − 4) ÷ 16 × 100", "Intervalo (0 a 100)", "Encuesta",
     "Cuestionario de hábitos alimentarios", "Ítems 13–16 (respuestas_pre_post.xlsx)",
     "Pre-test (26/11) y post-test (10/12)", "[1 500] estudiantes de la FIIS-UNI (por confirmar)",
     "Mínimo 34 con pre-test y post-test (40 convocados)", "HE3"),
]

ITEMS = [  # versión 2: reformulada según el juicio de la experta (25/11/2026)
    ('Y1', 'Incluyo verduras (crudas o cocidas) en el almuerzo y en la cena.'),
    ('Y1', 'Como fruta entera (no en jugo).'),
    ('Y1', 'Consumo menestras, como frejol, lentejas, garbanzos o pallares.'),
    ('Y1', 'Como pescado, fresco o en conserva, en el almuerzo o en la cena.'),
    ('Y1', 'Elijo cereales integrales (avena, quinua, arroz integral) o tubérculos (papa, camote, yuca) en lugar de pan blanco, fideos o galletas.'),
    ('Y1', 'Tomo de 6 a 8 vasos de agua natural al día.'),
    ('Y2', 'Tomo gaseosas, jugos envasados u otras bebidas azucaradas.'),
    ('Y2', 'Consumo alimentos o bebidas envasados que llevan octógonos de advertencia, como «Alto en azúcar», «Alto en sodio» o «Alto en grasas saturadas».'),
    ('Y2', 'Consumo golosinas, galletas dulces o snacks salados de bolsa (por ejemplo, papitas fritas o chizitos).'),
    ('Y2', 'Consumo alimentos fritos, como pollo broaster, salchipapas o papas fritas.'),
    ('Y2', 'Agrego azúcar a mis bebidas, como café, té, infusiones o jugos.'),
    ('Y2', 'Agrego sal a la comida ya servida.'),
    ('Y3', 'Tomo desayuno, aunque la hora varíe según mis clases.'),
    ('Y3', 'Hago mis comidas principales (desayuno, almuerzo y cena) a horas parecidas cada día, con una diferencia de una hora como máximo.'),
    ('Y3', 'Sirvo mis platos como en la imagen: la mitad de verduras, un cuarto de cereales o tubérculos y un cuarto de carnes, huevos o menestras.'),
    ('Y3', 'Como preparaciones caseras hechas con ingredientes frescos (preparadas por mí, por mi familia o en un menú casero).'),
]


def problema(conector, que):
    return f"¿De qué manera la {VI} mejora {que} {UNIDAD}?"


DIMS_Y = [("los hábitos alimentarios", "General"), ("el consumo de alimentos recomendados", "1"),
          ("la moderación de alimentos no recomendados", "2"), ("las prácticas de alimentación", "3")]


def libro_variables(destino: Path) -> None:
    wb = Workbook()
    ws = wb.active
    ws.title = "Léeme"
    titulo(ws, "Tratamiento de las variables, dimensiones e indicadores", "B")
    filas = [
        ("Tesis", TITULO),
        ("Autora", "Milagros Valeria Fretel Calderon (ORCID 0009-0005-9181-1312)"),
        ("Asesor", "Juan Carlos Sotelo Villena (ORCID 0000-0003-1449-6505)"),
        ("Modelo", "La plataforma (VI) se descompone en sus componentes X1, X2 y X3; F(x) es la relación entre el uso de "
                   "la plataforma y el cambio de los hábitos; Y son los hábitos alimentarios (VD) con sus dimensiones "
                   "Y1, Y2 e Y3. Cada indicador sale de una columna de la base de datos del estudio."),
        ("Hojas", "Operacionalización · Ítems del cuestionario · Cálculo de ejemplo · Análisis · Matriz de consistencia"),
        ("Colores", "Azul = X (componentes) · Naranja = F(x) · Verde = Y (hábitos) · Amarillo = valores de ejemplo "
                    "ficticios que se pueden cambiar para ver el cálculo"),
        ("Datos reales", "Este archivo no contiene datos de participantes. Las respuestas reales se registran en "
                         "respuestas_pre_post.xlsx, guardado fuera del repositorio (Ley N.° 29733)."),
    ]
    tabla(ws, 3, ["Aspecto", "Descripción"], filas, [16, 110], congelar=False)
    for r in range(4, 4 + len(filas)):
        ws.row_dimensions[r].height = 34

    # --- Operacionalización
    ws = wb.create_sheet("Operacionalización")
    titulo(ws, "Operacionalización de las variables", "P", "Una fila por indicador. «Fuente en la BD» indica la columna "
           "o los ítems de los que sale el indicador.")
    cab = ["Código", "Variable", "Rol", "Definición conceptual", "Definición operacional", "Dimensión", "Indicador",
           "Fórmula", "Escala", "Técnica", "Instrumento", "Fuente en la BD", "Momento", "Población", "Muestra",
           "Hipótesis"]
    rell = [R_X] * 3 + [R_F] * 3 + [R_Y] * 3
    tabla(ws, 4, cab, OPERACIONALIZACION, [8, 22, 12, 28, 26, 22, 24, 32, 12, 14, 20, 30, 18, 20, 20, 14], rell)
    for r in range(5, 5 + len(OPERACIONALIZACION)):
        ws.row_dimensions[r].height = 92

    # --- Ítems
    ws = wb.create_sheet("Ítems del cuestionario")
    titulo(ws, "Ítems del cuestionario de hábitos alimentarios", "F",
           "Escala: 1 = Nunca; 2 = Rara vez; 3 = A veces; 4 = Frecuentemente; 5 = Siempre (últimas dos semanas).")
    filas = []
    for n, (dim, txt) in enumerate(ITEMS, 1):
        inverso = dim == "Y2"
        filas.append((n, dim, {"Y1": "Y1.1", "Y2": "Y2.1", "Y3": "Y3.1"}[dim], txt, "Inverso" if inverso else "Directo",
                      "6 − respuesta" if inverso else "Respuesta"))
    tabla(ws, 4, ["N.º", "Dimensión", "Indicador", "Ítem", "Sentido", "Valor que entra al puntaje"], filas,
          [6, 11, 11, 80, 10, 20], [{"Y1": R_Y, "Y2": R_Y, "Y3": R_Y}[f[1]] for f in filas])

    # --- Cálculo de ejemplo (fórmulas)
    ws = wb.create_sheet("Cálculo de ejemplo")
    titulo(ws, "Cálculo de los indicadores con un participante de ejemplo (valores ficticios)", "H",
           "Las celdas amarillas son valores inventados para mostrar el cálculo; no son datos del estudio. Cámbielas y "
           "las fórmulas se recalculan.")
    for i, a in enumerate([10, 70, 12, 12, 4, 30, 14, 14], 1):
        ws.column_dimensions[get_column_letter(i)].width = a
    for col, t in zip("ABCD", ["N.º", "Ítem", "Pre-test", "Post-test"]):
        c(ws, f"{col}4", t, F_CAB, R_CAB, CEN)
    pre = [3, 2, 2, 1, 3, 4, 4, 4, 3, 4, 3, 2, 3, 2, 2, 3]
    post = [4, 3, 3, 2, 3, 5, 3, 3, 3, 3, 2, 2, 4, 3, 3, 3]
    for k, ((dim, txt), a, b) in enumerate(zip(ITEMS, pre, post)):
        r = 5 + k
        c(ws, f"A{r}", k + 1, alin=CEN)
        c(ws, f"B{r}", f"[{dim}] {txt}")
        c(ws, f"C{r}", a, F_AZUL, R_EJ, CEN)
        c(ws, f"D{r}", b, F_AZUL, R_EJ, CEN)
    # puntajes: directos 1-6 (filas 5-10), inversos 7-12 (11-16), directos 13-16 (17-20)
    for col, t in zip("FGH", ["Indicador", "Pre-test", "Post-test"]):
        c(ws, f"{col}4", t, F_CAB, R_CAB, CEN)
    defs = [("Y1.1 Consumo de alimentos recomendados", "(SUM({c}5:{c}10)-6)/24*100"),
            ("Y2.1 Moderación de alimentos no recomendados", "(36-SUM({c}11:{c}16)-6)/24*100"),
            ("Y3.1 Prácticas de alimentación", "(SUM({c}17:{c}20)-4)/16*100")]
    for k, (nom, f) in enumerate(defs):
        r = 5 + k
        c(ws, f"F{r}", nom, F_B, R_Y)
        c(ws, f"G{r}", "=" + f.format(c="C"), alin=CEN, fmt="0.0")
        c(ws, f"H{r}", "=" + f.format(c="D"), alin=CEN, fmt="0.0")
    c(ws, "F9", "F(x): cambio post − pre", F_CAB, R_CAB, CEN)
    for k, nom in enumerate(["ΔY1.1", "ΔY2.1", "ΔY3.1"]):
        r = 10 + k
        c(ws, f"F{r}", nom, F_B, R_F)
        c(ws, f"G{r}", f"=H{5 + k}-G{5 + k}", alin=CEN, fmt="+0.0;-0.0;0.0")
    c(ws, "F14", "Registro del sistema (2 semanas)", F_CAB, R_CAB, CEN)
    c(ws, "G14", "Semana 1", F_CAB, R_CAB, CEN)
    c(ws, "H14", "Semana 2", F_CAB, R_CAB, CEN)
    registro = [("planes_generados", 1, 1), ("planes_cumplen_energia_macros", 1, 1), ("planes_dentro_presupuesto", 1, 1),
                ("comidas_planificadas", 28, 28), ("comidas_cumplidas", 21, 24)]
    for k, (nom, a, b) in enumerate(registro):
        r = 15 + k
        c(ws, f"F{r}", nom)
        c(ws, f"G{r}", a, F_AZUL, R_EJ, CEN)
        c(ws, f"H{r}", b, F_AZUL, R_EJ, CEN)
    c(ws, "F21", "Indicador de X", F_CAB, R_CAB, CEN)
    c(ws, "G21", "Valor (%)", F_CAB, R_CAB, CEN)
    for k, (nom, f) in enumerate([("X1.1 Planes que cumplen los requerimientos", "=SUM(G16:H16)/SUM(G15:H15)*100"),
                                  ("X2.1 Planes dentro del presupuesto", "=SUM(G17:H17)/SUM(G15:H15)*100"),
                                  ("X3.1 Adherencia al plan", "=SUM(G19:H19)/SUM(G18:H18)*100")]):
        r = 22 + k
        c(ws, f"F{r}", nom, F_B, R_X)
        c(ws, f"G{r}", f, alin=CEN, fmt="0.0")
    ws.merge_cells("A23:D24")
    c(ws, "A23", "Leyenda: amarillo = valores de ejemplo ficticios (texto azul); el resto se calcula con fórmulas.",
      F_NOTA, borde=False)

    # --- Análisis
    ws = wb.create_sheet("Análisis")
    titulo(ws, "Del indicador a la prueba de hipótesis", "H")
    filas = [
        ("Y1.1", "HE1", "Shapiro-Wilk de ΔY1.1", "t para muestras relacionadas si ΔY1.1 es normal; si no, Wilcoxon",
         "dz = media de ΔY1.1 ÷ DE de ΔY1.1", "Rechazar H0 si p < 0,05 y la diferencia media > 0",
         "Tablas 14 a 16 del Capítulo V", "respuestas_pre_post.xlsx, hoja Resumen, columna Y1"),
        ("Y2.1", "HE2", "Shapiro-Wilk de ΔY2.1", "t para muestras relacionadas o Wilcoxon",
         "dz = media de ΔY2.1 ÷ DE de ΔY2.1", "Rechazar H0 si p < 0,05 y la diferencia media > 0",
         "Tablas 14 a 16 del Capítulo V", "respuestas_pre_post.xlsx, hoja Resumen, columna Y2"),
        ("Y3.1", "HE3", "Shapiro-Wilk de ΔY3.1", "t para muestras relacionadas o Wilcoxon",
         "dz = media de ΔY3.1 ÷ DE de ΔY3.1", "Rechazar H0 si p < 0,05 y la diferencia media > 0",
         "Tablas 14 a 16 del Capítulo V", "respuestas_pre_post.xlsx, hoja Resumen, columna Y3"),
        ("Y (general)", "HG", "—", "Se acepta si se rechaza H0 en las tres dimensiones", "—", "—", "Capítulo V, 5.2.2",
         "—"),
        ("F1 a F3", "Relación F(x)", "—", "Correlación de Spearman entre X3.1 y cada ΔY", "rho", "p < 0,05",
         "Capítulo V, 5.2.2", "Script de análisis (Python)"),
        ("X1.1, X2.1, X3.1", "Descriptivo", "—", "Media, DE, mínimo y máximo por participante", "—", "—",
         "Tabla 13 del Capítulo V", "Exportación del registro del sistema"),
        ("Cuestionario", "Validez y confiabilidad", "—", "V de Aiken por ítem y criterio; alfa de Cronbach por dimensión",
         "—", "V ≥ 0,80; alfa ≥ 0,70", "Capítulo III, 3.5", "consolidado_v_aiken.xlsx y respuestas_pre_post.xlsx"),
    ]
    tabla(ws, 3, ["Indicador", "Hipótesis", "Supuesto", "Prueba", "Tamaño del efecto", "Decisión",
                  "Dónde se informa", "Dónde se calcula"], filas, [14, 16, 20, 36, 26, 28, 22, 34])
    for r in range(4, 4 + len(filas)):
        ws.row_dimensions[r].height = 42

    # --- Matriz de consistencia
    ws = wb.create_sheet("Matriz de consistencia")
    titulo(ws, "Matriz de consistencia", "F")
    filas = []
    for (que, n), ind in zip(DIMS_Y, ["Y1.1, Y2.1 e Y3.1", "Y1.1", "Y2.1", "Y3.1"]):
        et = "General" if n == "General" else f"Específico {n}"
        filas.append((et, problema("mejora", que),
                      f"Determinar de qué manera la {VI} mejora {que} {UNIDAD}.",
                      f"La {VI} mejora significativamente {que} {UNIDAD}.", ind,
                      "Aplicada; explicativa; pre-experimental con pre-test y post-test" if n == "General" else ""))
    tabla(ws, 3, ["Nivel", "Problema", "Objetivo", "Hipótesis", "Indicadores", "Metodología"], filas,
          [14, 46, 46, 46, 16, 28])
    for r in range(4, 4 + len(filas)):
        ws.row_dimensions[r].height = 62
    imprimir(wb)
    wb.save(destino)


# ============================================================================================ portafolio
ANTECEDENTES = ["zhou2026", "vanwinkelen2026", "shatwan2023", "atalaya2026", "marporras2024", "veramendi2023",
                "garcia2021", "cohen2023", "li2026", "vasiloglou2026", "wang2024", "germino2023", "yoshioka2025",
                "masters2025", "donkor2023"]
LINEA = {"zhou2026": "Intervenciones digitales y hábitos", "vanwinkelen2026": "Intervenciones digitales y hábitos",
         "shatwan2023": "Intervenciones digitales y hábitos", "atalaya2026": "Intervenciones digitales y hábitos",
         "marporras2024": "Intervenciones digitales y hábitos", "veramendi2023": "Intervenciones digitales y hábitos",
         "garcia2021": "Planificación con precios", "cohen2023": "Planificación con precios",
         "li2026": "Intervenciones digitales y hábitos", "vasiloglou2026": "Intervenciones digitales y hábitos",
         "wang2024": "Intervenciones digitales y hábitos", "germino2023": "Planificación con precios",
         "yoshioka2025": "Planificación con precios", "masters2025": "Planificación con precios",
         "donkor2023": "Planificación con precios"}


def libro_portafolio(destino: Path) -> None:
    wb = Workbook()
    ws = wb.active
    ws.title = "Datos generales"
    titulo(ws, "Portafolio digital de la tesis", "B")
    filas = [
        ("Título", TITULO), ("Autora", "Milagros Valeria Fretel Calderon"),
        ("ORCID de la autora", "https://orcid.org/0009-0005-9181-1312"), ("Asesor", "Juan Carlos Sotelo Villena"),
        ("ORCID del asesor", "https://orcid.org/0000-0003-1449-6505"),
        ("Universidad y facultad", "Universidad Nacional de Ingeniería, Facultad de Ingeniería Industrial y de Sistemas"),
        ("Grado", "Bachiller en Ingeniería de Sistemas"), ("Año", 2026),
        ("Variable independiente", "Plataforma web de planificación de menús con optimización de costos"),
        ("Variable dependiente", "Hábitos alimentarios"),
        ("Diseño", "Pre-experimental con pre-test y post-test en un solo grupo"),
        ("Población", "[1 500] estudiantes de la FIIS-UNI (cifra por confirmar)"),
        ("Muestra", "Mínimo 34 participantes con pre-test y post-test; 40 convocados"),
        ("Plataforma", "https://planalimentario.duckdns.org"),
        ("Repositorio del código", "https://github.com/milafretel188/tesis (privado; acceso a cargo de la autora)"),
    ]
    tabla(ws, 3, ["Campo", "Valor"], filas, [26, 100], congelar=False)

    ws = wb.create_sheet("Cronograma")
    titulo(ws, "Cronograma real de la investigación", "D")
    filas = [
        ("8 de octubre de 2026", "Inicio del repositorio: sprint 0 (alcance, arquitectura, entorno)", "Terminado",
         "Historial de git"),
        ("Octubre de 2026", "Sprints 1 a 5: HU01 a HU20 (99 puntos)", "Terminado", "Historial de git"),
        ("5 de noviembre de 2026", "Despliegue en el servidor y relevo diario de precios del SISAP", "Terminado",
         "Historial de git"),
        ("6 de noviembre de 2026", "Catálogo con las Tablas peruanas de composición de alimentos", "Terminado",
         "Historial de git"),
        ("22 de noviembre de 2026", "Revisión del profesor: replanteo a hábitos alimentarios", "Terminado", "—"),
        ("24 de noviembre de 2026", "Plataforma sin déficit calórico y consentimiento 2.0", "Terminado",
         "Historial de git"),
        ("24 y 25 de noviembre de 2026", "Juicio de expertos del cuestionario", "[Por registrar]", "Constancias firmadas"),
        ("26 de noviembre de 2026", "Pre-test", "[Por registrar]", "Formulario y lista de asistencia"),
        ("27 de noviembre al 9 de diciembre de 2026", "Uso de la plataforma (intervención)", "[Por registrar]",
         "Registro del sistema"),
        ("10 de diciembre de 2026", "Post-test y escala SUS; exportación del registro", "[Por registrar]",
         "Formulario y CSV"),
        ("11 de diciembre de 2026", "Exposición", "[Por registrar]", "—"),
    ]
    tabla(ws, 3, ["Fecha", "Actividad", "Estado", "Evidencia"], filas, [30, 60, 16, 30],
          [None] * 6 + [R_PEND] * 5)

    ws = wb.create_sheet("Entregables")
    titulo(ws, "Entregables solicitados", "D")
    filas = [
        ("Tesis en Word", "entregas/version_final/Fretel_Calderon_Milagros_versionFinal.docx",
         "Versión final en edición", "La autora completa los pendientes en gris"),
        ("Tesis en PDF", "entregas/version_final/Fretel_Calderon_Milagros_versionFinal.pdf", "Se exporta al final", ""),
        ("Presentación (PPT)", "[por elaborar]", "Pendiente", "Resultados del 10/12"),
        ("Excel de tratamiento de variables", "entregas/version_final/Fretel_Calderon_Milagros_tratamiento_variables.xlsx",
         "Listo", ""),
        ("Excel del portafolio", "entregas/version_final/Fretel_Calderon_Milagros_portafolio.xlsx", "Listo", ""),
        ("Artículos de los antecedentes (PDF)", "Hoja «Antecedentes» de este archivo", "Pendiente de descarga", ""),
        ("Instrumento y validación", "docs/estudio_habitos/validacion_expertos.docx y .pdf", "Listo", ""),
        ("Código y accesos", "Repositorio de GitHub", "A cargo de la autora", ""),
        ("Versiones y reportes Turnitin", "Carpeta de control de versiones del Drive", "A cargo de la autora", ""),
    ]
    tabla(ws, 3, ["Entregable", "Archivo o ubicación", "Estado", "Observación"], filas, [32, 70, 22, 34])

    ws = wb.create_sheet("Antecedentes")
    titulo(ws, "Antecedentes citados en la tesis", "J", "Datos tomados de las extracciones verificadas "
           "(docs/antecedentes/extracciones). «Archivo PDF» es el nombre sugerido para la carpeta del portafolio.")
    filas = []
    for k in ANTECEDENTES:
        d = json.loads((EXTRACCIONES / f"{k}.json").read_text(encoding="utf-8"))
        cita = d["cita_apa_completa"]
        doi = re.search(r"https?://\S+", cita)
        res = d["resultados_clave"]
        res = res if isinstance(res, str) else " | ".join(res[:2])
        filas.append((k, LINEA[k], cita, d.get("pais_contexto", ""), d.get("tipo_estudio", ""), d.get("muestra", ""),
                      res, d.get("aporte_a_la_tesis", ""), doi.group(0).rstrip(".") if doi else "Repositorio institucional",
                      f"{k}.pdf"))
    tabla(ws, 4, ["ID", "Línea", "Referencia (APA 7)", "País / contexto", "Tipo de estudio", "Muestra",
                  "Resultados clave", "Aporte a la tesis", "DOI o enlace", "Archivo PDF"], filas,
          [15, 18, 50, 20, 26, 30, 50, 40, 30, 18])
    for r in range(5, 5 + len(filas)):
        ws.row_dimensions[r].height = 110

    ws = wb.create_sheet("Instrumentos")
    titulo(ws, "Instrumentos y plantillas", "D")
    filas = [
        ("Cuestionario de hábitos alimentarios (16 ítems)", "Y1.1, Y2.1, Y3.1",
         "docs/estudio_habitos/protocolo_pretest.md (sección 4); Anexo 4 de la tesis", "Formulario en línea"),
        ("Documento de validación por expertos", "Validez del cuestionario", "docs/estudio_habitos/validacion_expertos.docx",
         "Firmado por 3 expertos"),
        ("Consolidado de la V de Aiken", "Validez", "datos/estudio/plantillas/excel/consolidado_v_aiken.xlsx", ""),
        ("Base de respuestas pre/post", "Y, alfa, prueba t, SUS", "datos/estudio/plantillas/excel/respuestas_pre_post.xlsx",
         "La copia con datos reales va en datos/estudio/privado/"),
        ("Registro del sistema", "X1.1, X2.1, X3.1", "Panel del investigador de la plataforma (HU19), CSV", ""),
        ("Escala SUS", "Usabilidad (complementario)", "Anexo 4 de la tesis", "Post-test"),
        ("Consentimiento informado 2.0", "Ética", "Plataforma (registro) y Anexo 4", ""),
    ]
    tabla(ws, 3, ["Instrumento", "Indicadores", "Archivo", "Observación"], filas, [42, 26, 62, 36])

    ws = wb.create_sheet("Software")
    titulo(ws, "Plataforma desarrollada", "B")
    filas = [
        ("Metodología", "Scrum Solo (Pagotto et al., 2016): sprint 0 y sprints 1 a 5 de una semana"),
        ("Historias de usuario", "20 (HU01 a HU20), 99 puntos de historia"),
        ("Cliente", "Aplicación web progresiva: React 19, TypeScript, Vite"),
        ("Servidor", "Python 3.12, FastAPI, SQLAlchemy, PostgreSQL"),
        ("Optimización", "Programación lineal entera con PuLP y CBC; límite de 2,5 s por resolución"),
        ("Precios", "SISAP del MIDAGRI, extracción diaria a las 7:00 desde una computadora en Lima"),
        ("Catálogo", "58 preparaciones y 49 alimentos de las Tablas peruanas de composición de alimentos"),
        ("Pruebas", "113 pruebas automatizadas (pytest), todas aprobadas en la versión desplegada"),
        ("Despliegue", "Servidor virtual privado en Alemania; https://planalimentario.duckdns.org"),
        ("Resultado técnico", "Precios reales de 2023: plan optimizado S/ 10,05 diarios, 30,5 % menos que un plan "
                              "válido sin considerar precios; cumple los requerimientos 52 de 52 semanas"),
    ]
    tabla(ws, 3, ["Aspecto", "Detalle"], filas, [24, 100], congelar=False)

    ws = wb.create_sheet("Versiones")
    titulo(ws, "Control de versiones (completar)", "F", "Una fila por versión entregada; los reportes de Turnitin se "
           "guardan en la carpeta de control de versiones.")
    filas = [("Versión final", "Fretel_Calderon_Milagros_versionFinal", "[fecha]", "[%]", "[%]", "")]
    tabla(ws, 3, ["Versión", "Archivo", "Fecha de entrega", "Similitud Turnitin (máx. 12 %)", "IA (0–19 %)",
                  "Observaciones del asesor"], filas, [16, 40, 16, 22, 14, 40], [R_EJ])

    ws = wb.create_sheet("Pendientes")
    titulo(ws, "Pendientes de la versión final", "C")
    filas = [
        ("Confirmar la población (1 500 matriculados) y citar la fuente", "Autora", "Capítulo III"),
        ("Registrar el juicio de expertos (V de Aiken) y anexar las constancias", "Autora", "Capítulo III y Anexo 4"),
        ("Aplicar el pre-test (26/11) y el post-test (10/12)", "Autora", "Capítulo V"),
        ("Completar los resultados, la discusión y las conclusiones 1 a 4", "Autora (con apoyo)", "Capítulo V y conclusiones"),
        ("Cifra de hábitos en universitarios de Lima con fuente verificada", "Autora (con apoyo)", "Capítulo I"),
        ("Confirmar las fechas de cada sprint", "Autora", "Capítulo IV"),
        ("Actualizar textos de la app y las capturas del Anexo 5", "Autora (con apoyo)", "Anexo 5"),
        ("Descargar los PDF de los antecedentes", "Autora (con apoyo)", "Portafolio"),
        ("Elaborar la presentación", "Con apoyo", "Exposición del 11/12"),
    ]
    tabla(ws, 3, ["Pendiente", "Responsable", "Dónde"], filas, [70, 22, 30], [R_PEND] * len(filas))
    imprimir(wb)
    wb.save(destino)


if __name__ == "__main__":
    SALIDA.mkdir(parents=True, exist_ok=True)
    libro_variables(SALIDA / "Fretel_Calderon_Milagros_tratamiento_variables.xlsx")
    libro_portafolio(SALIDA / "Fretel_Calderon_Milagros_portafolio.xlsx")
    print("ok")

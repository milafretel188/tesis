"""Genera los Excel para el juicio de expertos (Anexo 4.6) y la prueba piloto (Anexos 4.3 y 4.4).

    python datos/estudio/plantillas/excel/generar_fichas.py

Las celdas amarillas son las que se llenan. Los ítems son los de la versión final del Anexo 4 de la tesis.
"""
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation

DIR = Path(__file__).resolve().parent
TITULO = ("Plataforma digital integral de orientación alimentaria personalizada enfocada en la adopción de "
          "hábitos saludables para reducir el exceso de peso en adultos de Lima Metropolitana, 2026")
INVESTIGADORA = "Milagros Valeria Fretel Calderon — Facultad de Ingeniería Industrial y de Sistemas, UNI"

HABITOS = [  # (ítem, sentido)
    ("Incluyo verduras en el almuerzo y en la cena.", "Directo"),
    ("Como fruta entera (no en jugo).", "Directo"),
    ("Consumo menestras, como frejol, lentejas, garbanzos o pallares.", "Directo"),
    ("Como pescado, fresco o en conserva, en el almuerzo o en la cena.", "Directo"),
    ("En lugar de pan blanco, fideos o galletas, como cereales integrales (avena, quinua, arroz integral) o "
     "tubérculos (papa, camote, yuca).", "Directo"),
    ("Tomo agua natural durante el día.", "Directo"),
    ("Tomo gaseosas, jugos envasados u otras bebidas azucaradas.", "Inverso"),
    ("Consumo alimentos o bebidas envasados que llevan octógonos de advertencia, como «Alto en azúcar», "
     "«Alto en sodio» o «Alto en grasas saturadas».", "Inverso"),
    ("Consumo galletas, golosinas o snacks envasados.", "Inverso"),
    ("Consumo frituras o comida rápida.", "Inverso"),
    ("Agrego azúcar a mis bebidas, como café, té, infusiones o jugos.", "Inverso"),
    ("Agrego sal a la comida ya servida.", "Inverso"),
    ("Tomo desayuno antes de iniciar mis actividades.", "Directo"),
    ("Como en horarios regulares.", "Directo"),
    ("Sirvo mis platos con la mitad de verduras, un cuarto de cereales o tubérculos y un cuarto de carnes, "
     "huevos o menestras.", "Directo"),
    ("Preparo mis comidas en casa con ingredientes frescos.", "Directo"),
]
SRBAI_RAIZ = "«Comer verduras en el almuerzo y en la cena es algo que…»"
SRBAI = ["…hago automáticamente.", "…hago sin tener que recordarlo conscientemente.", "…hago sin pensar.",
         "…empiezo a hacer antes de darme cuenta de que lo estoy haciendo."]

ARIAL = "Arial"
F_NORMAL = Font(name=ARIAL, size=10)
F_NEGRITA = Font(name=ARIAL, size=10, bold=True)
F_TITULO = Font(name=ARIAL, size=13, bold=True, color="1F4E3D")
F_SUBTITULO = Font(name=ARIAL, size=11, bold=True, color="1F4E3D")
F_NOTA = Font(name=ARIAL, size=9, italic=True, color="595959")
F_CABECERA = Font(name=ARIAL, size=10, bold=True, color="FFFFFF")
RELLENO_CABECERA = PatternFill("solid", fgColor="2D6A4F")
RELLENO_SECCION = PatternFill("solid", fgColor="E2EFDA")
RELLENO_ENTRADA = PatternFill("solid", fgColor="FFF2CC")   # amarillo: celdas que se llenan
RELLENO_EJEMPLO = PatternFill("solid", fgColor="F2F2F2")
DELGADO = Side(style="thin", color="BFBFBF")
BORDE = Border(left=DELGADO, right=DELGADO, top=DELGADO, bottom=DELGADO)
ENVOLVER = Alignment(wrap_text=True, vertical="top")
CENTRO = Alignment(horizontal="center", vertical="center", wrap_text=True)


def celda(ws, ref, valor=None, fuente=F_NORMAL, relleno=None, alineacion=ENVOLVER, borde=True):
    c = ws[ref]
    if valor is not None:
        c.value = valor
    c.font = fuente
    c.alignment = alineacion
    if relleno:
        c.fill = relleno
    if borde:
        c.border = BORDE
    return c


def texto(ws, fila, valor, fuente=F_NORMAL, hasta="H"):
    ws.merge_cells(f"A{fila}:{hasta}{fila}")
    celda(ws, f"A{fila}", valor, fuente, borde=False)


def cabecera(ws, fila, titulos):
    for i, t in enumerate(titulos, 1):
        celda(ws, f"{get_column_letter(i)}{fila}", t, F_CABECERA, RELLENO_CABECERA, CENTRO)


def anchos(ws, valores):
    for i, a in enumerate(valores, 1):
        ws.column_dimensions[get_column_letter(i)].width = a


def leyenda(ws, fila, hasta="H"):
    texto(ws, fila, "Leyenda: llene solo las celdas de fondo amarillo. Las celdas grises son un ejemplo y no se "
                    "modifican. Las demás se calculan solas.", F_NOTA, hasta)


# =====================================================================================================
def ficha_expertos() -> None:
    wb = Workbook()

    # --- Instrucciones
    ws = wb.active
    ws.title = "Instrucciones"
    anchos(ws, [12, 7, 52, 12, 12, 12, 10, 34])
    texto(ws, 1, "Ficha de validación por juicio de expertos", F_TITULO)
    texto(ws, 2, f"Estudio: {TITULO}")
    ws.row_dimensions[2].height = 30
    texto(ws, 3, f"Investigadora: {INVESTIGADORA}")
    texto(ws, 5, "Qué se le pide", F_SUBTITULO)
    texto(ws, 6, "Le agradecemos valorar cada ítem de dos cuestionarios que se aplicarán a adultos con exceso de peso "
                 "de Lima Metropolitana: el cuestionario de hábitos alimentarios (16 ítems) y el índice de "
                 "automaticidad SRBAI (4 ítems). Complete sus datos en la hoja «Datos del experto» y valore cada "
                 "ítem en la hoja «Valoración». Al terminar, guarde el archivo y devuélvalo por correo.")
    ws.row_dimensions[6].height = 54
    texto(ws, 8, "Criterios", F_SUBTITULO)
    for i, (c, d) in enumerate([("Pertinencia", "El ítem corresponde al indicador que pretende medir."),
                                ("Relevancia", "El ítem es importante para medir el indicador."),
                                ("Claridad", "El ítem se entiende sin dificultad; su redacción es precisa y sencilla.")], 9):
        ws.merge_cells(f"A{i}:B{i}")
        celda(ws, f"A{i}", c, F_NEGRITA)
        ws.merge_cells(f"C{i}:H{i}")
        celda(ws, f"C{i}", d)
    texto(ws, 13, "Escala", F_SUBTITULO)
    for i, (v, d) in enumerate([(1, "No cumple con el criterio"), (2, "Bajo nivel"), (3, "Nivel moderado"),
                                (4, "Alto nivel")], 14):
        celda(ws, f"A{i}", v, F_NEGRITA, alineacion=CENTRO)
        ws.merge_cells(f"B{i}:H{i}")
        celda(ws, f"B{i}", d)
    texto(ws, 19, "Ejemplo de una fila llenada", F_SUBTITULO)
    cabecera(ws, 20, ["Instrumento", "N.º", "Ítem", "Pertinencia", "Relevancia", "Claridad", "Promedio",
                      "Observaciones"])
    for col, v in zip("ABCDEFGH", ["Hábitos", 2, "Como fruta entera (no en jugo).", 4, 4, 3, 3.67,
                                    "Precisar si cuenta la fruta en ensalada."]):
        celda(ws, f"{col}21", v, relleno=RELLENO_EJEMPLO,
              alineacion=CENTRO if col in "BDEFG" else ENVOLVER)
    leyenda(ws, 23)

    # --- Datos del experto
    ws = wb.create_sheet("Datos del experto")
    anchos(ws, [34, 60])
    ws.merge_cells("A1:B1")
    celda(ws, "A1", "Datos del experto", F_TITULO, borde=False)
    campos = ["Nombres y apellidos", "Profesión y especialidad", "Grado académico", "Institución donde labora",
              "Años de experiencia profesional", "Correo electrónico", "Fecha de la validación"]
    for i, c in enumerate(campos, 3):
        celda(ws, f"A{i}", c, F_NEGRITA)
        celda(ws, f"B{i}", None, relleno=RELLENO_ENTRADA)
        ws.row_dimensions[i].height = 22
    dv = DataValidation(type="list", formula1='"Bachiller,Licenciado(a),Maestro(a),Doctor(a)"', allow_blank=True)
    ws.add_data_validation(dv)
    dv.add("B5")
    dva = DataValidation(type="whole", operator="between", formula1="0", formula2="60", allow_blank=True,
                         error="Ingrese un número de años entre 0 y 60.")
    ws.add_data_validation(dva)
    dva.add("B7")
    ws["B9"].number_format = "dd/mm/yyyy"
    ws.merge_cells("A11:B11")
    celda(ws, "A11", "Leyenda: llene solo las celdas de fondo amarillo.", F_NOTA, borde=False)

    # --- Valoración
    ws = wb.create_sheet("Valoración")
    anchos(ws, [12, 6, 58, 12, 12, 12, 10, 38])
    texto(ws, 1, "Valoración de los ítems (escala de 1 a 4)", F_TITULO)
    cabecera(ws, 3, ["Instrumento", "N.º", "Ítem", "Pertinencia", "Relevancia", "Claridad", "Promedio",
                     "Observaciones"])
    ws.freeze_panes = "D4"
    dv = DataValidation(type="whole", operator="between", formula1="1", formula2="4", allow_blank=True,
                        showErrorMessage=True, errorTitle="Valor no válido",
                        error="Ingrese un número entero del 1 al 4.")
    ws.add_data_validation(dv)

    def seccion(fila, titulo):
        ws.merge_cells(f"A{fila}:H{fila}")
        celda(ws, f"A{fila}", titulo, F_NEGRITA, RELLENO_SECCION)

    def item(fila, instrumento, n, txt):
        celda(ws, f"A{fila}", instrumento)
        celda(ws, f"B{fila}", n, alineacion=CENTRO)
        celda(ws, f"C{fila}", txt)
        for col in "DEF":
            celda(ws, f"{col}{fila}", None, relleno=RELLENO_ENTRADA, alineacion=CENTRO)
            dv.add(f"{col}{fila}")
        celda(ws, f"G{fila}", f'=IF(COUNT(D{fila}:F{fila})=3,AVERAGE(D{fila}:F{fila}),"")', alineacion=CENTRO)
        ws[f"G{fila}"].number_format = "0.00"
        celda(ws, f"H{fila}", None, relleno=RELLENO_ENTRADA)

    seccion(4, "Cuestionario de hábitos alimentarios (indicador X2.4). Pregunta: ¿con qué frecuencia realizó cada "
               "conducta durante las últimas dos semanas? Respuesta: 1 = Nunca; 2 = Rara vez; 3 = A veces; "
               "4 = Frecuentemente; 5 = Siempre.")
    ws.row_dimensions[4].height = 42
    fila = 5
    for n, (txt, sentido) in enumerate(HABITOS, 1):
        item(fila, "Hábitos", n, txt + (" (ítem inverso)" if sentido == "Inverso" else ""))
        fila += 1
    seccion(fila, f"Índice de automaticidad SRBAI (indicador X2.3). Raíz: {SRBAI_RAIZ} Respuesta: 1 = Totalmente "
                  "en desacuerdo … 7 = Totalmente de acuerdo.")
    ws.row_dimensions[fila].height = 30
    fila += 1
    for n, txt in enumerate(SRBAI, 1):
        item(fila, "SRBAI", n, txt)
        fila += 1
    fila += 1
    ws.merge_cells(f"A{fila}:C{fila}")
    celda(ws, f"A{fila}", "Opinión de aplicabilidad", F_NEGRITA)
    ws.merge_cells(f"D{fila}:H{fila}")
    celda(ws, f"D{fila}", None, relleno=RELLENO_ENTRADA)
    dvo = DataValidation(type="list", formula1='"Aplicable,Aplicable después de corregir,No aplicable"',
                         allow_blank=True)
    ws.add_data_validation(dvo)
    dvo.add(f"D{fila}")
    fila += 1
    ws.merge_cells(f"A{fila}:C{fila}")
    celda(ws, f"A{fila}", "Observaciones generales", F_NEGRITA)
    ws.merge_cells(f"D{fila}:H{fila}")
    celda(ws, f"D{fila}", None, relleno=RELLENO_ENTRADA)
    ws.row_dimensions[fila].height = 60
    leyenda(ws, fila + 2)
    for hoja in wb.worksheets:
        hoja.page_setup.orientation = "landscape"
        hoja.page_setup.fitToWidth = 1
        hoja.page_setup.fitToHeight = 0
        hoja.sheet_properties.pageSetUpPr.fitToPage = True
    wb.active = 0
    wb.calculation.fullCalcOnLoad = True
    wb.save(DIR / "ficha_validacion_expertos.xlsx")


# =====================================================================================================
def piloto() -> None:
    wb = Workbook()
    n_personas = 20
    primera, ultima = 5, 5 + n_personas - 1

    # --- Instrucciones
    ws = wb.active
    ws.title = "Instrucciones"
    anchos(ws, [14, 14, 70])
    ws.merge_cells("A1:C1")
    celda(ws, "A1", "Prueba piloto de los cuestionarios", F_TITULO, borde=False)
    filas = [
        ("Estudio", TITULO),
        ("Quiénes", "De 15 a 20 adultos con características parecidas a las de la muestra que NO participarán en el "
                    "estudio."),
        ("Cómo", "Cada persona responde los dos cuestionarios de la hoja «Ítems» en papel o en un formulario. "
                 "Luego se transcriben sus respuestas en la hoja «Respuestas», una fila por persona."),
        ("Hábitos", "16 ítems, escala de 1 a 5 (1 = Nunca; 2 = Rara vez; 3 = A veces; 4 = Frecuentemente; "
                    "5 = Siempre), referida a las últimas dos semanas. Los ítems 7 a 12 son inversos: se escribe "
                    "la respuesta tal como la dio la persona; la hoja los invierte al calcular."),
        ("SRBAI", "4 ítems, escala de 1 a 7 (1 = Totalmente en desacuerdo; 7 = Totalmente de acuerdo)."),
        ("Resultado", "La hoja calcula el puntaje de hábitos (0 a 100), el promedio del SRBAI y, en «Resumen», el "
                      "alfa de Cronbach de cada cuestionario (aceptable si es 0,70 o más). Solo cuentan las filas "
                      "completas."),
    ]
    for i, (k, v) in enumerate(filas, 3):
        celda(ws, f"A{i}", k, F_NEGRITA)
        ws.merge_cells(f"B{i}:C{i}")
        celda(ws, f"B{i}", v)
        ws.row_dimensions[i].height = 44
    celda(ws, "A10", "Ejemplo", F_SUBTITULO, borde=False)
    ws.merge_cells("B10:C10")
    celda(ws, "B10", "Código PIL01, 12/11/2026. Hábitos: 4 4 3 2 3 5 2 3 2 2 3 1 5 4 3 4. SRBAI: 3 2 3 2. "
                     "Resultado: puntaje de hábitos 68,8 y SRBAI 2,50.", relleno=RELLENO_EJEMPLO)
    ws.row_dimensions[10].height = 30
    ws.merge_cells("A12:C12")
    celda(ws, "A12", "Leyenda: llene solo las celdas de fondo amarillo de la hoja «Respuestas». Las celdas grises "
                     "son un ejemplo. Las demás se calculan solas.", F_NOTA, borde=False)

    # --- Ítems
    ws = wb.create_sheet("Ítems")
    anchos(ws, [9, 6, 80, 10])
    ws.merge_cells("A1:D1")
    celda(ws, "A1", "Ítems de los cuestionarios", F_TITULO, borde=False)
    cabecera(ws, 3, ["Cuestionario", "N.º", "Ítem", "Sentido"])
    fila = 4
    for n, (txt, sentido) in enumerate(HABITOS, 1):
        for col, v in zip("ABCD", ["Hábitos", n, txt, sentido]):
            celda(ws, f"{col}{fila}", v, alineacion=CENTRO if col in "BD" else ENVOLVER)
        fila += 1
    for n, txt in enumerate(SRBAI, 1):
        for col, v in zip("ABCD", ["SRBAI", n, f"{SRBAI_RAIZ} {txt}", "Directo"]):
            celda(ws, f"{col}{fila}", v, alineacion=CENTRO if col in "BD" else ENVOLVER)
        fila += 1

    # --- Respuestas
    ws = wb.create_sheet("Respuestas")
    titulos = (["Código", "Fecha"] + [f"H{i}" for i in range(1, 17)] + [f"S{i}" for i in range(1, 5)]
               + ["Puntaje de hábitos (0–100)", "SRBAI (1–7)", "Suma hábitos recodificada", "Suma SRBAI"])
    anchos(ws, [9, 12] + [5] * 20 + [14, 10, 13, 10])
    ws.merge_cells("A1:Z1")
    celda(ws, "A1", "Respuestas de la prueba piloto (una fila por persona)", F_TITULO, borde=False)
    ws.merge_cells("A2:Z2")
    celda(ws, "A2", "H1–H16: hábitos (1 a 5; escriba la respuesta tal como la dio la persona). S1–S4: SRBAI (1 a 7).",
          F_NOTA, borde=False)
    cabecera(ws, 4, titulos)
    ws.row_dimensions[4].height = 42
    ws.freeze_panes = "C5"
    dvh = DataValidation(type="whole", operator="between", formula1="1", formula2="5", allow_blank=True,
                         showErrorMessage=True, error="Hábitos: número entero del 1 al 5.")
    dvs = DataValidation(type="whole", operator="between", formula1="1", formula2="7", allow_blank=True,
                         showErrorMessage=True, error="SRBAI: número entero del 1 al 7.")
    ws.add_data_validation(dvh)
    ws.add_data_validation(dvs)
    dvh.add(f"C{primera}:R{ultima}")
    dvs.add(f"S{primera}:V{ultima}")
    for r in range(primera, ultima + 1):
        celda(ws, f"A{r}", f"PIL{r - primera + 1:02d}", alineacion=CENTRO)
        celda(ws, f"B{r}", None, relleno=RELLENO_ENTRADA, alineacion=CENTRO)
        ws[f"B{r}"].number_format = "dd/mm/yyyy"
        for c in range(3, 23):
            celda(ws, f"{get_column_letter(c)}{r}", None, relleno=RELLENO_ENTRADA, alineacion=CENTRO)
        # Ítems directos: H1–H6 (C:H) y H13–H16 (O:R); inversos H7–H12 (I:N) se recodifican como 6 - x
        celda(ws, f"Y{r}", f'=IF(COUNT(C{r}:R{r})=16,SUM(C{r}:H{r})+SUM(O{r}:R{r})+36-SUM(I{r}:N{r}),"")',
              alineacion=CENTRO)
        celda(ws, f"W{r}", f'=IF(Y{r}="","",(Y{r}-16)/64*100)', alineacion=CENTRO)
        ws[f"W{r}"].number_format = "0.0"
        celda(ws, f"Z{r}", f'=IF(COUNT(S{r}:V{r})=4,SUM(S{r}:V{r}),"")', alineacion=CENTRO)
        celda(ws, f"X{r}", f'=IF(Z{r}="","",Z{r}/4)', alineacion=CENTRO)
        ws[f"X{r}"].number_format = "0.00"

    # --- Resumen: alfa de Cronbach = k/(k-1) * (1 - suma de varianzas de los ítems / varianza del total)
    rs = wb.create_sheet("Resumen")
    anchos(rs, [42, 16, 16])
    rs.merge_cells("A1:C1")
    celda(rs, "A1", "Resumen de la prueba piloto", F_TITULO, borde=False)
    cabecera(rs, 3, ["Indicador", "Hábitos", "SRBAI"])
    rango = lambda col: f"Respuestas!{col}{primera}:{col}{ultima}"
    var_h = "+".join(f"VAR({rango(get_column_letter(c))})" for c in range(3, 19))
    var_s = "+".join(f"VAR({rango(get_column_letter(c))})" for c in range(19, 23))
    filas = [
        ("Personas con el cuestionario completo", f"=COUNT({rango('Y')})", f"=COUNT({rango('Z')})", "0"),
        ("Número de ítems", 16, 4, "0"),
        ("Promedio del puntaje", f'=IFERROR(AVERAGE({rango("W")}),"")', f'=IFERROR(AVERAGE({rango("X")}),"")', "0.00"),
        ("Alfa de Cronbach", f'=IFERROR(B5/(B5-1)*(1-({var_h})/VAR({rango("Y")})),"")',
         f'=IFERROR(C5/(C5-1)*(1-({var_s})/VAR({rango("Z")})),"")', "0.000"),
        ("¿Aceptable? (alfa ≥ 0,70)", '=IF(B7="","",IF(B7>=0.7,"Sí","No"))', '=IF(C7="","",IF(C7>=0.7,"Sí","No"))', None),
    ]
    for i, (k, b, c, fmt) in enumerate(filas, 4):
        celda(rs, f"A{i}", k, F_NEGRITA)
        for col, v in (("B", b), ("C", c)):
            celda(rs, f"{col}{i}", v, alineacion=CENTRO)
            if fmt:
                rs[f"{col}{i}"].number_format = fmt
    rs.merge_cells("A10:C10")
    celda(rs, "A10", "El alfa usa solo las filas completas; complete todos los ítems de cada persona. La varianza de "
                     "un ítem inverso no cambia al recodificarlo.", F_NOTA, borde=False)
    rs["A10"].alignment = ENVOLVER
    rs.row_dimensions[10].height = 30
    for hoja in wb.worksheets:
        hoja.page_setup.orientation = "landscape"
        hoja.sheet_properties.pageSetUpPr.fitToPage = True
        hoja.page_setup.fitToWidth = 1
        hoja.page_setup.fitToHeight = 0
    wb.active = 0
    wb.calculation.fullCalcOnLoad = True
    wb.save(DIR / "cuestionarios_piloto.xlsx")


if __name__ == "__main__":
    ficha_expertos()
    piloto()
    print("ok")

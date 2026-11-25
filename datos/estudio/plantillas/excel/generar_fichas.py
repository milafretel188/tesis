"""Genera los Excel del instrumento del estudio de hábitos alimentarios (Anexo 4 de la tesis):

- ficha_validacion_expertos.xlsx: la llena cada experto (pertinencia, relevancia y claridad de 1 a 4).
- consolidado_v_aiken.xlsx: la investigadora copia las valoraciones de los expertos y obtiene la V de Aiken.
- respuestas_pre_post.xlsx: base del pre-test y del post-test; calcula puntajes por dimensión, alfa de Cronbach,
  la prueba t para muestras relacionadas y el puntaje SUS.

    python datos/estudio/plantillas/excel/generar_fichas.py

Las celdas amarillas son las que se llenan. Las copias con respuestas reales se guardan en datos/estudio/privado/
(ignorada por git, Ley N.° 29733); en el repositorio solo quedan las plantillas vacías.
"""
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation

DIR = Path(__file__).resolve().parent
TITULO = ("Plataforma web de planificación de menús con optimización de costos para mejorar los hábitos "
          "alimentarios de estudiantes de la FIIS-UNI, 2026")
INVESTIGADORA = "Milagros Valeria Fretel Calderon, Facultad de Ingeniería Industrial y de Sistemas, UNI"
ESCALA_HABITOS = ("1 = Nunca; 2 = Rara vez (una vez por semana o menos); 3 = A veces (dos o tres veces por "
                  "semana); 4 = Frecuentemente (cuatro a seis veces por semana); 5 = Siempre (todos los días)")

# (código, dimensión, indicador, [(ítem, sentido)])
DIMENSIONES = [
    ("Y1", "Consumo de alimentos recomendados", "Puntaje de consumo de alimentos recomendados (0 a 100)", [
        ("Incluyo verduras en el almuerzo y en la cena.", "Directo"),
        ("Como fruta entera (no en jugo).", "Directo"),
        ("Consumo menestras, como frejol, lentejas, garbanzos o pallares.", "Directo"),
        ("Como pescado, fresco o en conserva, en el almuerzo o en la cena.", "Directo"),
        ("En lugar de pan blanco, fideos o galletas, como cereales integrales (avena, quinua, arroz integral) o "
         "tubérculos (papa, camote, yuca).", "Directo"),
        ("Tomo agua natural durante el día.", "Directo"),
    ]),
    ("Y2", "Moderación de alimentos no recomendados",
     "Puntaje de moderación de alimentos no recomendados (0 a 100)", [
        ("Tomo gaseosas, jugos envasados u otras bebidas azucaradas.", "Inverso"),
        ("Consumo alimentos o bebidas envasados que llevan octógonos de advertencia, como «Alto en azúcar», "
         "«Alto en sodio» o «Alto en grasas saturadas».", "Inverso"),
        ("Consumo galletas, golosinas o snacks envasados.", "Inverso"),
        ("Consumo frituras o comida rápida.", "Inverso"),
        ("Agrego azúcar a mis bebidas, como café, té, infusiones o jugos.", "Inverso"),
        ("Agrego sal a la comida ya servida.", "Inverso"),
    ]),
    ("Y3", "Prácticas de alimentación", "Puntaje de prácticas de alimentación (0 a 100)", [
        ("Tomo desayuno antes de iniciar mis actividades.", "Directo"),
        ("Como en horarios regulares.", "Directo"),
        ("Sirvo mis platos con la mitad de verduras, un cuarto de cereales o tubérculos y un cuarto de carnes, "
         "huevos o menestras.", "Directo"),
        ("Preparo mis comidas en casa con ingredientes frescos.", "Directo"),
    ]),
]
# (n.º de ítem, dimensión, texto, sentido), numerados del 1 al 16 en el orden del cuestionario
ITEMS = [(i, cod, txt, sentido) for i, (cod, txt, sentido) in
         enumerate([(cod, txt, s) for cod, _, _, its in DIMENSIONES for txt, s in its], 1)]
N_ITEMS = len(ITEMS)  # 16
SUS = [  # Brooke (1996), versión en español
    "Creo que me gustaría usar esta plataforma con frecuencia.",
    "Encontré la plataforma innecesariamente compleja.",
    "Pensé que la plataforma era fácil de usar.",
    "Creo que necesitaría el apoyo de un técnico para poder usar la plataforma.",
    "Encontré que las funciones de la plataforma estaban bien integradas.",
    "Pensé que había demasiada inconsistencia en la plataforma.",
    "Imagino que la mayoría de las personas aprendería a usar la plataforma muy rápido.",
    "Encontré la plataforma muy incómoda de usar.",
    "Me sentí muy seguro(a) usando la plataforma.",
    "Necesité aprender muchas cosas antes de poder usar la plataforma.",
]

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


def texto(ws, fila, valor, fuente=F_NORMAL, hasta="H", alto=None):
    ws.merge_cells(f"A{fila}:{hasta}{fila}")
    celda(ws, f"A{fila}", valor, fuente, borde=False)
    if alto:
        ws.row_dimensions[fila].height = alto


def cabecera(ws, fila, titulos, col0=1):
    for i, t in enumerate(titulos, col0):
        celda(ws, f"{get_column_letter(i)}{fila}", t, F_CABECERA, RELLENO_CABECERA, CENTRO)


def anchos(ws, valores):
    for i, a in enumerate(valores, 1):
        ws.column_dimensions[get_column_letter(i)].width = a


def leyenda(ws, fila, hasta="H"):
    texto(ws, fila, "Leyenda: llene solo las celdas de fondo amarillo. Las celdas grises son un ejemplo y no se "
                    "modifican. Las demás se calculan solas.", F_NOTA, hasta)


def imprimir(wb):
    for hoja in wb.worksheets:
        hoja.page_setup.orientation = "landscape"
        hoja.page_setup.fitToWidth = 1
        hoja.page_setup.fitToHeight = 0
        hoja.sheet_properties.pageSetUpPr.fitToPage = True
    wb.active = 0
    wb.calculation.fullCalcOnLoad = True


# =====================================================================================================
def ficha_expertos() -> None:
    wb = Workbook()
    ws = wb.active
    ws.title = "Instrucciones"
    anchos(ws, [8, 7, 52, 12, 12, 12, 10, 34])
    texto(ws, 1, "Ficha de validación por juicio de expertos", F_TITULO)
    texto(ws, 2, f"Estudio: {TITULO}", alto=30)
    texto(ws, 3, f"Investigadora: {INVESTIGADORA}")
    texto(ws, 5, "Qué se le pide", F_SUBTITULO)
    texto(ws, 6, "Le agradecemos valorar cada ítem del cuestionario de hábitos alimentarios (16 ítems), que se "
                 "aplicará a estudiantes de la Facultad de Ingeniería Industrial y de Sistemas de la UNI antes y "
                 "después de dos semanas de uso de la plataforma. Complete sus datos en la hoja «Datos del "
                 "experto» y valore cada ítem en la hoja «Valoración». Al terminar, guarde el archivo y devuélvalo "
                 "por correo.", alto=54)
    texto(ws, 8, "Criterios", F_SUBTITULO)
    for i, (c, d) in enumerate([("Pertinencia", "El ítem corresponde a la dimensión y al indicador que pretende "
                                                "medir."),
                                ("Relevancia", "El ítem es importante para medir la dimensión."),
                                ("Claridad", "El ítem se entiende sin dificultad; su redacción es precisa y "
                                             "sencilla.")], 9):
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
    cabecera(ws, 20, ["Dim.", "N.º", "Ítem", "Pertinencia", "Relevancia", "Claridad", "Promedio",
                      "Observaciones"])
    for col, v in zip("ABCDEFGH", ["Y1", 2, "Como fruta entera (no en jugo).", 4, 4, 3, 3.67,
                                    "Precisar si cuenta la fruta en ensalada."]):
        celda(ws, f"{col}21", v, relleno=RELLENO_EJEMPLO, alineacion=CENTRO if col in "ABDEFG" else ENVOLVER)
    leyenda(ws, 23)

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

    ws = wb.create_sheet("Valoración")
    anchos(ws, [8, 6, 58, 12, 12, 12, 10, 38])
    texto(ws, 1, "Valoración de los ítems (escala de 1 a 4)", F_TITULO)
    texto(ws, 2, f"Pregunta del cuestionario: ¿con qué frecuencia realizó cada conducta durante las últimas dos "
                 f"semanas? Respuesta: {ESCALA_HABITOS}.", F_NOTA, alto=28)
    cabecera(ws, 3, ["Dim.", "N.º", "Ítem", "Pertinencia", "Relevancia", "Claridad", "Promedio",
                     "Observaciones"])
    ws.freeze_panes = "D4"
    dv = DataValidation(type="whole", operator="between", formula1="1", formula2="4", allow_blank=True,
                        showErrorMessage=True, errorTitle="Valor no válido",
                        error="Ingrese un número entero del 1 al 4.")
    ws.add_data_validation(dv)
    fila = 4
    for cod, dim, ind, _ in DIMENSIONES:
        ws.merge_cells(f"A{fila}:H{fila}")
        celda(ws, f"A{fila}", f"Dimensión {cod}: {dim}. Indicador: {ind}.", F_NEGRITA, RELLENO_SECCION)
        fila += 1
        for n, c, txt, sentido in ITEMS:
            if c != cod:
                continue
            celda(ws, f"A{fila}", cod, alineacion=CENTRO)
            celda(ws, f"B{fila}", n, alineacion=CENTRO)
            celda(ws, f"C{fila}", txt + (" (ítem inverso)" if sentido == "Inverso" else ""))
            for col in "DEF":
                celda(ws, f"{col}{fila}", None, relleno=RELLENO_ENTRADA, alineacion=CENTRO)
                dv.add(f"{col}{fila}")
            celda(ws, f"G{fila}", f'=IF(COUNT(D{fila}:F{fila})=3,AVERAGE(D{fila}:F{fila}),"")', alineacion=CENTRO)
            ws[f"G{fila}"].number_format = "0.00"
            celda(ws, f"H{fila}", None, relleno=RELLENO_ENTRADA)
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
    imprimir(wb)
    wb.save(DIR / "ficha_validacion_expertos.xlsx")


# =====================================================================================================
def consolidado_aiken(max_jueces: int = 5) -> None:
    """V de Aiken por ítem y criterio: V = S / (n (c − 1)), S = Σ (valoración − 1), c = 4 valores (Aiken, 1985)."""
    wb = Workbook()
    ws = wb.active
    ws.title = "Instrucciones"
    anchos(ws, [18, 90])
    texto(ws, 1, "Consolidado del juicio de expertos: V de Aiken", F_TITULO, hasta="B")
    filas = [
        ("Qué se hace", "Copie en la hoja «Valoraciones» lo que cada experto puso en su ficha: una columna por "
                        "experto (J1 a J5) en cada criterio. Deje vacías las columnas de los expertos que no "
                        "participaron."),
        ("Fórmula", "V = S / (n × (c − 1)), donde S es la suma de (valoración − 1) de los expertos, n el número de "
                    "expertos que valoraron el ítem y c = 4 los valores de la escala (Aiken, 1985)."),
        ("Criterio", "Se conserva el ítem si su V es igual o mayor que 0,80 en los tres criterios (Escurra, 1988). "
                     "Si no, se reformula con las observaciones de los expertos y se usa la versión reformulada en "
                     "el pre-test y en el post-test."),
        ("Ejemplo", "Ítem 2, claridad, tres expertos con 4, 4 y 3: S = 3 + 3 + 2 = 8; V = 8 / (3 × 3) = 0,89, "
                    "se conserva."),
    ]
    for i, (k, v) in enumerate(filas, 3):
        celda(ws, f"A{i}", k, F_NEGRITA)
        celda(ws, f"B{i}", v, relleno=RELLENO_EJEMPLO if k == "Ejemplo" else None)
        ws.row_dimensions[i].height = 44
    celda(ws, "A8", "Leyenda: llene solo las celdas de fondo amarillo de «Valoraciones». Las demás se calculan solas.",
          F_NOTA, borde=False)

    ws = wb.create_sheet("Valoraciones")
    criterios = ["Pertinencia", "Relevancia", "Claridad"]
    bloque = max_jueces + 1  # jueces + V
    titulos = ["Dim.", "N.º", "Ítem"]
    for c in criterios:
        titulos += [f"{c[:4]}. J{j}" for j in range(1, max_jueces + 1)] + [f"V {c.lower()}"]
    titulos += ["V mínima", "¿Se conserva?"]
    anchos(ws, [6, 5, 46] + ([5] * max_jueces + [9]) * 3 + [9, 11])
    ultima_col = get_column_letter(len(titulos))
    ws.merge_cells(f"A1:{ultima_col}1")
    celda(ws, "A1", "Valoraciones de los expertos (1 a 4) y V de Aiken", F_TITULO, borde=False)
    cabecera(ws, 3, titulos)
    ws.row_dimensions[3].height = 36
    ws.freeze_panes = "D4"
    dv = DataValidation(type="whole", operator="between", formula1="1", formula2="4", allow_blank=True,
                        showErrorMessage=True, error="Ingrese un número entero del 1 al 4.")
    ws.add_data_validation(dv)
    primera = 4
    for k, (n, cod, txt, _) in enumerate(ITEMS):
        r = primera + k
        celda(ws, f"A{r}", cod, alineacion=CENTRO)
        celda(ws, f"B{r}", n, alineacion=CENTRO)
        celda(ws, f"C{r}", txt)
        vs = []
        for b in range(3):
            c0 = 4 + b * bloque
            ini, fin = get_column_letter(c0), get_column_letter(c0 + max_jueces - 1)
            for c in range(c0, c0 + max_jueces):
                celda(ws, f"{get_column_letter(c)}{r}", None, relleno=RELLENO_ENTRADA, alineacion=CENTRO)
            dv.add(f"{ini}{r}:{fin}{r}")
            vcol = get_column_letter(c0 + max_jueces)
            rango = f"{ini}{r}:{fin}{r}"
            celda(ws, f"{vcol}{r}", f'=IF(COUNT({rango})=0,"",(SUM({rango})-COUNT({rango}))/(COUNT({rango})*3))',
                  F_NEGRITA, alineacion=CENTRO)
            ws[f"{vcol}{r}"].number_format = "0.00"
            vs.append(f"{vcol}{r}")
        cmin = get_column_letter(4 + 3 * bloque)
        cdec = get_column_letter(5 + 3 * bloque)
        celda(ws, f"{cmin}{r}", f'=IF(COUNT({",".join(vs)})<3,"",MIN({",".join(vs)}))', alineacion=CENTRO)
        ws[f"{cmin}{r}"].number_format = "0.00"
        celda(ws, f"{cdec}{r}", f'=IF({cmin}{r}="","",IF({cmin}{r}>=0.8,"Sí","Reformular"))', alineacion=CENTRO)
    ultima = primera + N_ITEMS - 1

    rs = wb.create_sheet("Resumen")
    anchos(rs, [44, 14, 14, 14, 14])
    rs.merge_cells("A1:E1")
    celda(rs, "A1", "Resumen de la validez de contenido", F_TITULO, borde=False)
    cabecera(rs, 3, ["Dimensión", "V pertinencia", "V relevancia", "V claridad", "Ítems a reformular"])
    vcols = [get_column_letter(4 + b * bloque + max_jueces) for b in range(3)]
    cdec = get_column_letter(5 + 3 * bloque)
    fila = 4
    for cod, dim, _, _ in DIMENSIONES:
        celda(rs, f"A{fila}", f"{cod}. {dim}", F_NEGRITA)
        for j, vc in enumerate(vcols):
            col = "BCD"[j]
            celda(rs, f"{col}{fila}", f'=IFERROR(AVERAGEIF(Valoraciones!$A${primera}:$A${ultima},"{cod}",'
                                      f'Valoraciones!{vc}${primera}:{vc}${ultima}),"")', alineacion=CENTRO)
            rs[f"{col}{fila}"].number_format = "0.00"
        celda(rs, f"E{fila}", f'=COUNTIFS(Valoraciones!$A${primera}:$A${ultima},"{cod}",'
                              f'Valoraciones!{cdec}${primera}:{cdec}${ultima},"Reformular")', alineacion=CENTRO)
        fila += 1
    celda(rs, f"A{fila}", "Cuestionario completo (16 ítems)", F_NEGRITA)
    for j, vc in enumerate(vcols):
        col = "BCD"[j]
        celda(rs, f"{col}{fila}", f'=IFERROR(AVERAGE(Valoraciones!{vc}{primera}:{vc}{ultima}),"")',
              F_NEGRITA, alineacion=CENTRO)
        rs[f"{col}{fila}"].number_format = "0.00"
    celda(rs, f"E{fila}", f'=COUNTIF(Valoraciones!{cdec}{primera}:{cdec}{ultima},"Reformular")', F_NEGRITA,
          alineacion=CENTRO)
    fila += 1
    celda(rs, f"A{fila}", "Número de expertos con valoraciones", F_NEGRITA)
    jueces = []
    for j in range(max_jueces):
        col = get_column_letter(4 + j)
        jueces.append(f'IF(COUNT(Valoraciones!{col}{primera}:{col}{ultima})>0,1,0)')
    celda(rs, f"B{fila}", "=" + "+".join(jueces), alineacion=CENTRO)
    imprimir(wb)
    wb.save(DIR / "consolidado_v_aiken.xlsx")


# =====================================================================================================
def respuestas(n_filas: int = 50) -> None:
    """Base del pre-test y del post-test. Puntaje por dimensión = (suma − k) / (4k) × 100, con los ítems inversos
    recodificados como 6 − respuesta. Alfa de Cronbach por dimensión con el pre-test; t para muestras
    relacionadas con los participantes que tienen ambos cuestionarios."""
    wb = Workbook()
    ws = wb.active
    ws.title = "Instrucciones"
    anchos(ws, [16, 92])
    texto(ws, 1, "Base de respuestas del pre-test y del post-test", F_TITULO, hasta="B")
    filas = [
        ("Estudio", TITULO),
        ("Privacidad", "Use el código del participante (P0001, P0002…), nunca el nombre. La copia con respuestas "
                       "reales se guarda en datos/estudio/privado/, que no se sube al repositorio (Ley N.° 29733)."),
        ("Pre-test", "Una fila por participante con lo que respondió en el formulario del 26/11. Escriba los ítems "
                     "tal como los marcó (1 a 5): la hoja invierte sola los ítems 7 a 12."),
        ("Post-test", "Una fila por participante con lo que respondió el 10/12: los mismos 16 ítems y la escala SUS "
                      "(1 a 5). El orden de las filas puede ser distinto: la hoja «Pareado» empareja por código."),
        ("Puntajes", "Cada dimensión va de 0 a 100: (suma de sus ítems − n.º de ítems) ÷ (4 × n.º de ítems) × 100. "
                     "Y1 = ítems 1 a 6; Y2 = ítems 7 a 12 (inversos); Y3 = ítems 13 a 16."),
        ("Resultados", "La hoja «Resumen» da el alfa de Cronbach de cada dimensión (pre-test), las medias antes y "
                       "después, la diferencia, la t para muestras relacionadas, su valor p bilateral y el tamaño "
                       "del efecto dz. La normalidad de las diferencias se revisa con Shapiro-Wilk en el script de "
                       "análisis; si no se cumple, se informa también la prueba de Wilcoxon."),
        ("Ejemplo", "Código P0001. Ítems 1 a 16: 3 4 2 2 3 5 | 4 3 4 3 2 1 | 5 3 2 4. Resultado: Y1 = 54,2; "
                    "Y2 = 70,8 (tras invertir 7 a 12: 2 3 2 3 4 5); Y3 = 62,5."),
    ]
    for i, (k, v) in enumerate(filas, 3):
        celda(ws, f"A{i}", k, F_NEGRITA)
        celda(ws, f"B{i}", v, relleno=RELLENO_EJEMPLO if k == "Ejemplo" else None)
        ws.row_dimensions[i].height = 46
    celda(ws, "A11", "Leyenda: llene solo las celdas de fondo amarillo de «Pre-test» y «Post-test». Las demás se "
                     "calculan solas.", F_NOTA, borde=False)

    primera, ultima = 5, 5 + n_filas - 1
    item_col = {n: get_column_letter(5 + n - 1) for n in range(1, N_ITEMS + 1)}  # E..T
    dims_cols = {}

    def hoja(nombre, con_sus):
        h = wb.create_sheet(nombre)
        cols = ["Código", "Fecha", "Edad", "Sexo"] + [f"Í{n}" for n in range(1, N_ITEMS + 1)]
        if con_sus:
            cols += [f"SUS{n}" for n in range(1, 11)]
        cols += ["Y1 (0–100)", "Y2 (0–100)", "Y3 (0–100)", "Hábitos (0–100)"] + (["SUS (0–100)"] if con_sus else [])
        anchos(h, [9, 11, 6, 6] + [4.5] * N_ITEMS + ([5] * 10 if con_sus else []) + [9, 9, 9, 10]
               + ([9] if con_sus else []))
        h.merge_cells(f"A1:{get_column_letter(len(cols))}1")
        celda(h, "A1", f"{nombre}: una fila por participante", F_TITULO, borde=False)
        h.merge_cells(f"A2:{get_column_letter(len(cols))}2")
        celda(h, "A2", f"Í1–Í16: {ESCALA_HABITOS}. Escriba la respuesta tal como la marcó el participante."
              + (" SUS1–SUS10: 1 = Totalmente en desacuerdo … 5 = Totalmente de acuerdo." if con_sus else ""),
              F_NOTA, borde=False)
        h.row_dimensions[2].height = 28
        cabecera(h, 4, cols)
        h.row_dimensions[4].height = 30
        h.freeze_panes = "B5"
        dv15 = DataValidation(type="whole", operator="between", formula1="1", formula2="5", allow_blank=True,
                              showErrorMessage=True, error="Número entero del 1 al 5.")
        dvs = DataValidation(type="list", formula1='"F,M"', allow_blank=True)
        dve = DataValidation(type="whole", operator="between", formula1="16", formula2="80", allow_blank=True)
        for d in (dv15, dvs, dve):
            h.add_data_validation(d)
        n_sus = 10 if con_sus else 0
        c_res = 5 + N_ITEMS + n_sus  # primera columna de resultados
        dv15.add(f"E{primera}:{get_column_letter(4 + N_ITEMS + n_sus)}{ultima}")
        dvs.add(f"D{primera}:D{ultima}")
        dve.add(f"C{primera}:C{ultima}")
        for r in range(primera, ultima + 1):
            for c in range(1, c_res):
                celda(h, f"{get_column_letter(c)}{r}", None, relleno=RELLENO_ENTRADA, alineacion=CENTRO)
            h[f"B{r}"].number_format = "dd/mm/yyyy"
            totales = []
            for j, (cod, _, _, _) in enumerate(DIMENSIONES):
                its = [(n, s) for n, c, _, s in ITEMS if c == cod]
                k = len(its)
                suma = "+".join(f"6-{item_col[n]}{r}" if s == "Inverso" else f"{item_col[n]}{r}" for n, s in its)
                rango = f"{item_col[its[0][0]]}{r}:{item_col[its[-1][0]]}{r}"
                col = get_column_letter(c_res + j)
                dims_cols.setdefault(nombre, {})[cod] = col
                celda(h, f"{col}{r}", f'=IF(COUNT({rango})={k},(({suma})-{k})/{4 * k}*100,"")', alineacion=CENTRO)
                h[f"{col}{r}"].number_format = "0.0"
                totales.append(col)
            col = get_column_letter(c_res + 3)
            dims_cols[nombre]["TOT"] = col
            todos = f"E{r}:T{r}"
            inv = f"{item_col[7]}{r}:{item_col[12]}{r}"
            celda(h, f"{col}{r}", f'=IF(COUNT({todos})=16,(SUM({todos})-2*SUM({inv})+36-16)/64*100,"")',
                  F_NEGRITA, alineacion=CENTRO)
            h[f"{col}{r}"].number_format = "0.0"
            if con_sus:
                s = [f"{get_column_letter(5 + N_ITEMS + i)}{r}" for i in range(10)]
                impares = "+".join(f"({x}-1)" for x in s[0::2])
                pares = "+".join(f"(5-{x})" for x in s[1::2])
                col = get_column_letter(c_res + 4)
                ini, fin = s[0][:-len(str(r))], s[-1][:-len(str(r))]
                celda(h, f"{col}{r}", f'=IF(COUNT({ini}{r}:{fin}{r})=10,({impares}+{pares})*2.5,"")',
                      F_NEGRITA, alineacion=CENTRO)
                h[f"{col}{r}"].number_format = "0.0"
                dims_cols[nombre]["SUS"] = col
        return h

    hoja("Pre-test", False)
    hoja("Post-test", True)

    # --- Pareado: por cada código del post-test, busca su pre-test
    pw = wb.create_sheet("Pareado")
    claves = ["Y1", "Y2", "Y3", "TOT"]
    nombres = {"Y1": "Y1", "Y2": "Y2", "Y3": "Y3", "TOT": "Hábitos"}
    cols = ["Código"]
    for k in claves:
        cols += [f"{nombres[k]} pre", f"{nombres[k]} post", f"{nombres[k]} dif."]
    anchos(pw, [9] + [9] * len(cols))
    pw.merge_cells(f"A1:{get_column_letter(len(cols))}1")
    celda(pw, "A1", "Participantes con pre-test y post-test (se llena sola)", F_TITULO, borde=False)
    cabecera(pw, 4, cols)
    pw.row_dimensions[4].height = 30
    for i, r in enumerate(range(primera, ultima + 1)):
        celda(pw, f"A{r}", f"=IF('Post-test'!A{r}=\"\",\"\",'Post-test'!A{r})", alineacion=CENTRO)
        for j, k in enumerate(claves):
            cpre, cpost, cdif = (get_column_letter(2 + 3 * j + d) for d in range(3))
            pre_col, post_col = dims_cols["Pre-test"][k], dims_cols["Post-test"][k]
            buscar = (f"INDEX('Pre-test'!${pre_col}${primera}:${pre_col}${ultima},"
                      f"MATCH($A{r},'Pre-test'!$A${primera}:$A${ultima},0))")
            celda(pw, f"{cpre}{r}", f'=IF($A{r}="","",IFERROR(IF({buscar}="","",{buscar}),""))', alineacion=CENTRO)
            celda(pw, f"{cpost}{r}", f"=IF($A{r}=\"\",\"\",'Post-test'!{post_col}{r})", alineacion=CENTRO)
            celda(pw, f"{cdif}{r}", f'=IF(OR({cpre}{r}="",{cpost}{r}=""),"",{cpost}{r}-{cpre}{r})',
                  F_NEGRITA, alineacion=CENTRO)
            for c in (cpre, cpost, cdif):
                pw[f"{c}{r}"].number_format = "0.0"

    # --- Resumen
    rs = wb.create_sheet("Resumen")
    anchos(rs, [46, 13, 13, 13, 13])
    rs.merge_cells("A1:E1")
    celda(rs, "A1", "Resultados del estudio (se calculan solos)", F_TITULO, borde=False)
    cabecera(rs, 3, ["Indicador", "Y1", "Y2", "Y3", "Hábitos (total)"])
    filas_res = ["Participantes con pre-test", "Participantes con pre-test y post-test", "Alfa de Cronbach (pre-test)",
                 "Media pre-test", "Media post-test", "Diferencia media (post − pre)", "Desviación estándar de la "
                 "diferencia", "t para muestras relacionadas", "Valor p (bilateral)", "Tamaño del efecto dz",
                 "¿Mejora significativa? (p < 0,05 y diferencia > 0)"]
    for i, t in enumerate(filas_res, 4):
        celda(rs, f"A{i}", t, F_NEGRITA)
    for j, k in enumerate(claves):
        col = "BCDE"[j]
        pre = f"'Pre-test'!{dims_cols['Pre-test'][k]}{primera}:{dims_cols['Pre-test'][k]}{ultima}"
        cpre, cpost, cdif = (get_column_letter(2 + 3 * j + d) for d in range(3))
        dif = f"Pareado!{cdif}{primera}:{cdif}{ultima}"
        if k == "TOT":
            its = list(range(1, N_ITEMS + 1))
        else:
            its = [n for n, c, _, _ in ITEMS if c == k]
        var_items = "+".join(f"VAR('Pre-test'!{item_col[n]}{primera}:{item_col[n]}{ultima})" for n in its)
        f = {
            4: f"=COUNT({pre})",
            5: f"=COUNT({dif})",
            # el puntaje es la suma escalada por 100/(4k): la varianza de la suma es VAR(puntaje)·(4k/100)²
            6: f'=IFERROR({len(its)}/({len(its)}-1)*(1-({var_items})/(VAR({pre})*({4 * len(its)}/100)^2)),"")',
            7: f'=IFERROR(AVERAGE(Pareado!{cpre}{primera}:{cpre}{ultima}),"")',
            8: f'=IFERROR(AVERAGE(Pareado!{cpost}{primera}:{cpost}{ultima}),"")',
            9: f'=IFERROR(AVERAGE({dif}),"")',
            10: f'=IFERROR(STDEV({dif}),"")',
            11: f'=IFERROR({col}9/({col}10/SQRT({col}5)),"")',
            12: f'=IFERROR(TDIST(ABS({col}11),{col}5-1,2),"")',
            13: f'=IFERROR({col}9/{col}10,"")',
            14: f'=IF({col}12="","",IF(AND({col}12<0.05,{col}9>0),"Sí","No"))',
        }
        fmt = {6: "0.000", 7: "0.0", 8: "0.0", 9: "0.0", 10: "0.0", 11: "0.000", 12: "0.0000", 13: "0.00"}
        for r, v in f.items():
            celda(rs, f"{col}{r}", v, alineacion=CENTRO)
            if r in fmt:
                rs[f"{col}{r}"].number_format = fmt[r]
    sus = f"'Post-test'!{dims_cols['Post-test']['SUS']}{primera}:{dims_cols['Post-test']['SUS']}{ultima}"
    celda(rs, "A16", "Usabilidad SUS (post-test): media de 0 a 100", F_NEGRITA)
    celda(rs, "B16", f'=IFERROR(AVERAGE({sus}),"")', alineacion=CENTRO)
    rs["B16"].number_format = "0.0"
    celda(rs, "A17", "Participantes con SUS completo", F_NEGRITA)
    celda(rs, "B17", f"=COUNT({sus})", alineacion=CENTRO)
    rs.merge_cells("A19:E19")
    celda(rs, "A19", "El alfa usa solo los participantes con todos los ítems de la dimensión; es aceptable desde "
                     "0,70. La varianza de un ítem inverso no cambia al recodificarlo. La t y el valor p usan solo "
                     "a quienes tienen los dos cuestionarios.", F_NOTA, borde=False)
    rs.row_dimensions[19].height = 40
    imprimir(wb)
    wb.save(DIR / "respuestas_pre_post.xlsx")


if __name__ == "__main__":
    ficha_expertos()
    consolidado_aiken()
    respuestas()
    print("ok")

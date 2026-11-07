"""Genera trazabilidad_variables.xlsx: derivación de las variables X, F(x) e Y, sus dimensiones e
indicadores, cómo se miden y su trazabilidad con la tesis, el software y la base de datos.
Documento de apoyo, aparte de la tesis. Uso: python generar_trazabilidad.py"""
import math
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

SALIDA = Path(__file__).with_name("trazabilidad_variables.xlsx")
FUENTE = "Arial"
VERDE = "2F6B4F"
VERDE_CLARO = "E5EFE8"
MOSTAZA_CLARO = "F6ECD2"
TERRACOTA_CLARO = "F6E3DA"
GRIS = "F2F2F2"
COLOR_COMP = {"X": MOSTAZA_CLARO, "F": VERDE_CLARO, "Y": TERRACOTA_CLARO}
borde = Border(*(Side(style="thin", color="C9C2B6"),) * 4)
TITULO = ("Plataforma digital integral de orientación alimentaria personalizada enfocada en la adopción de hábitos "
          "saludables para reducir el exceso de peso en adultos de Lima Metropolitana, 2026")
VI = "Plataforma digital integral de orientación alimentaria personalizada enfocada en la adopción de hábitos saludables"

wb = Workbook()


def hoja(nombre, titulo, subtitulo, encabezados, anchos, filas, color_col=None):
    """Crea una hoja con título, encabezado y filas; color_col = índice de la columna que define el color."""
    ws = wb.create_sheet(nombre)
    ws.sheet_view.showGridLines = False
    n = len(encabezados)
    ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=n)
    ws.merge_cells(start_row=2, start_column=1, end_row=2, end_column=n)
    ws["A1"] = titulo
    ws["A1"].font = Font(name=FUENTE, size=14, bold=True, color=VERDE)
    ws["A2"] = subtitulo
    ws["A2"].font = Font(name=FUENTE, size=10, italic=True, color="5B6760")
    ws["A2"].alignment = Alignment(wrap_text=True, vertical="top")
    ws.row_dimensions[2].height = 15 * max(1, math.ceil(len(subtitulo) / (sum(anchos) * 1.1)))
    for j, (enc, ancho) in enumerate(zip(encabezados, anchos), 1):
        c = ws.cell(row=4, column=j, value=enc)
        c.font = Font(name=FUENTE, size=10, bold=True, color="FFFFFF")
        c.fill = PatternFill("solid", fgColor=VERDE)
        c.alignment = Alignment(wrap_text=True, vertical="center", horizontal="center")
        c.border = borde
        ws.column_dimensions[get_column_letter(j)].width = ancho
    ws.row_dimensions[4].height = 15 * max(math.ceil(len(e) / (a * 1.05)) for e, a in zip(encabezados, anchos)) + 6
    for i, fila in enumerate(filas, 5):
        relleno = None
        if color_col is not None and len(fila) > color_col:
            relleno = COLOR_COMP.get(str(fila[color_col])[:1])
        if fila and str(fila[0]).startswith("§"):  # fila de grupo
            ws.merge_cells(start_row=i, start_column=1, end_row=i, end_column=n)
            c = ws.cell(row=i, column=1, value=str(fila[0])[1:].strip())
            c.font = Font(name=FUENTE, size=10, bold=True, color=VERDE)
            c.fill = PatternFill("solid", fgColor=GRIS)
            c.border = borde
            ws.row_dimensions[i].height = 18
            continue
        lineas = 1
        for j, valor in enumerate(fila, 1):
            c = ws.cell(row=i, column=j, value=valor)
            c.font = Font(name=FUENTE, size=10, bold=(j == 1))
            c.alignment = Alignment(wrap_text=True, vertical="top")
            c.border = borde
            if relleno:
                c.fill = PatternFill("solid", fgColor=relleno)
            texto = "" if valor is None else str(valor)
            lineas = max(lineas, sum(max(1, math.ceil(len(p) / (anchos[j - 1] * 1.05))) for p in texto.split("\n")))
        ws.row_dimensions[i].height = 14 * lineas + 4
    ws.freeze_panes = "B5"
    ws.print_options.horizontalCentered = True
    ws.page_setup.orientation = "landscape"
    ws.page_setup.fitToWidth = 1
    ws.page_setup.fitToHeight = 0
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    return ws


# ------------------------------------------------------------------ 0. Guía
guia = wb.active
guia.title = "Guía"
guia.sheet_view.showGridLines = False
guia.column_dimensions["A"].width = 26
guia.column_dimensions["B"].width = 110
contenido = [
    ("Trazabilidad de las variables de la tesis", None),
    ("Tesis", TITULO),
    ("Autora", "Milagros Valeria Fretel Calderon · Facultad de Ingeniería Industrial y de Sistemas, UNI"),
    ("Qué es este archivo", "Documento de apoyo, aparte de la tesis. Muestra cómo se derivan las variables a partir del "
     "título, cómo se descompone la variable independiente en X (entradas) y F(x) (procesamiento), cómo se llega a "
     "cada dimensión e indicador, cómo se mide cada uno y dónde aparece en la tesis, en el software y en la base de "
     "datos (trazabilidad)."),
    ("Hojas", "1 Esquema Y=F(X): las tres partes y su papel.\n"
     "2 Derivación: de la variable a la dimensión y de la dimensión al indicador, con el porqué y la fórmula.\n"
     "3 Medición: unidad de análisis, población, muestra, técnica, instrumento, momento, validez y resultado.\n"
     "4 Trazabilidad: cada indicador conectado con el problema, objetivo, hipótesis, base teórica, requisito, "
     "historia de usuario, instrumento, columna de la base de datos, prueba y resultado.\n"
     "5 Consistencia: problemas, objetivos e hipótesis con su indicador y decisión.\n"
     "6 HU × Indicador: qué historias de usuario del software producen o influyen en cada indicador."),
    ("Colores", "Mostaza = X (entradas) · Verde = F(x) (procesamiento de la plataforma) · Terracota = Y (exceso de peso)."),
    ("Regla del asesor", "Título = VI + «para reducir el» + VD + unidad de análisis + lugar + año. De la VD salen las "
     "dimensiones y de cada dimensión un indicador; de cada indicador, un problema, un objetivo y una hipótesis "
     "específicos. La VI se operacionaliza como sistema: Y = F(X), con tres dimensiones en cada componente."),
    ("Páginas", "Las páginas citadas corresponden a latex/tesis_entregable.pdf."),
    ("Valores", "Los resultados son los reportados en el Capítulo V de la tesis."),
]
for i, (a, b) in enumerate(contenido, 1):
    ca = guia.cell(row=i, column=1, value=a)
    if b is None:
        ca.font = Font(name=FUENTE, size=16, bold=True, color=VERDE)
        continue
    ca.font = Font(name=FUENTE, size=10, bold=True, color=VERDE)
    ca.alignment = Alignment(vertical="top")
    cb = guia.cell(row=i, column=2, value=b)
    cb.font = Font(name=FUENTE, size=10)
    cb.alignment = Alignment(wrap_text=True, vertical="top")
    guia.row_dimensions[i].height = 14 * sum(max(1, math.ceil(len(p) / 115)) for p in b.split("\n")) + 6

# ------------------------------------------------------------------ 1. Esquema
hoja("1 Esquema Y=F(X)", "Esquema Y = F(X)",
     "La variable independiente (la plataforma) se presenta como un sistema: recibe entradas (X), las procesa (F) y "
     "produce un resultado (Y). La plataforma sigue siendo la VI del título; X y F(x) son sus dos partes.",
     ["Componente", "Variable a la que pertenece", "Qué es", "Pregunta que responde", "Dimensiones", "Indicadores",
      "¿Lleva hipótesis?", "Papel en la investigación"],
     [16, 22, 34, 28, 30, 24, 14, 38],
     [
         ["X · Entradas", "Variable independiente", "Lo que la plataforma recibe para generar el plan de cada usuario.",
          "¿Con qué datos trabaja la plataforma?", "X1 Perfil del usuario\nX2 Presupuesto y ubicación\nX3 Precios de mercado",
          "X1.1 · X2.1 · X2.2 · X3.1", "No", "Describe las condiciones de entrada; verifica que la plataforma tuvo los "
          "datos necesarios (por ejemplo, precio vigente para todos los alimentos)."],
         ["F(x) · Procesamiento", "Variable independiente", "Lo que la plataforma hace con las entradas: personaliza el "
          "plan, acompaña la adopción de hábitos y debe ser fácil de usar.", "¿La plataforma funcionó como se diseñó?",
          "F1 Personalización del plan alimentario\nF2 Adopción de hábitos saludables\nF3 Usabilidad",
          "F1.1 a F1.3 · F2.1 a F2.4 · F3.1", "No", "Mide la fidelidad de la intervención: planes correctos y "
          "asequibles, uso sostenido, hábitos y usabilidad."],
         ["Y = F(X) · Resultado", "Variable dependiente", "El exceso de peso: el problema que se busca reducir y el "
          "resultado esperado del sistema.", "¿Se redujo el exceso de peso?",
          "Y1 Masa corporal\nY2 Adiposidad abdominal\nY3 Composición corporal", "Y1.1 · Y2.1 · Y3.1",
          "Sí: una por indicador", "Responde al problema general; de cada indicador sale un problema, un objetivo y "
          "una hipótesis específicos."],
     ], color_col=0)

# ------------------------------------------------------------------ 2. Derivación
filas_der = [
    ["§ VARIABLE INDEPENDIENTE: " + VI],
    ["X1", "X · Entradas", "Perfil del usuario", "Características de la persona que determinan cuánta energía necesita: "
     "edad, sexo, peso, talla y nivel de actividad.", "X1.1", "Requerimiento energético diario",
     "Resume el perfil en un solo número: el gasto que la plataforma usa para fijar la meta (GET − 500 kcal).",
     "kcal/día", "Razón", "Promedio del GET de los participantes; GET = TMR (Mifflin) × NAF (1,40; 1,70; 2,00)."],
    ["X2", "X · Entradas", "Presupuesto y ubicación", "Condiciones económicas y geográficas del usuario que restringen "
     "el plan y la sugerencia de dónde comprar.", "X2.1", "Presupuesto diario declarado",
     "Es el límite de costo que cada plan debe respetar (restricción d del modelo).", "S/", "Razón",
     "Promedio del presupuesto diario declarado en la ficha de datos generales."],
    ["X2", "X · Entradas", "Presupuesto y ubicación", "", "X2.2", "Distritos de residencia de los usuarios",
     "La ubicación define el mercado de la zona que se compara con los mayoristas; X2.2 muestra la cobertura geográfica.",
     "Número", "Razón", "Número de distritos distintos de residencia."],
    ["X3", "X · Entradas", "Precios de mercado", "Información de mercado que da el costo de cada alimento y preparación.",
     "X3.1", "Alimentos del catálogo con precio de mercado vigente",
     "Si un alimento no tiene precio, sus preparaciones no entran al plan; X3.1 verifica que el insumo de precios "
     "estuvo completo.", "%", "Razón",
     "(Alimentos con precio vigente según la regla de imputación / alimentos del catálogo) × 100, cada semana."],
    ["F1", "F(x) · Procesamiento", "Personalización del plan alimentario", "Grado en que el plan se ajusta a la meta "
     "energética, a los nutrientes y al presupuesto de cada persona.", "F1.1",
     "Planes que cumplen la meta energética ±10 % y los rangos de macronutrientes",
     "Verifica que el plan es nutricionalmente adecuado para esa persona.", "%", "Razón",
     "(Planes que cumplen energía ±10 % y macros / planes generados) × 100."],
    ["F1", "F(x) · Procesamiento", "Personalización del plan alimentario", "", "F1.2",
     "Planes que respetan el presupuesto diario", "Verifica que el plan es asequible para esa persona.", "%", "Razón",
     "(Planes con costo diario ≤ presupuesto / planes generados) × 100."],
    ["F1", "F(x) · Procesamiento", "Personalización del plan alimentario", "", "F1.3", "Costo diario medio del plan",
     "Cuantifica el costo que la personalización logra con precios reales.", "S/", "Razón",
     "Promedio del costo diario de los planes; costo de cada preparación = Σ cantidad × precio ÷ fracción comestible."],
    ["F2", "F(x) · Procesamiento", "Adopción de hábitos saludables", "Incorporación sostenida de las conductas del plan, "
     "visible en su cumplimiento, en la permanencia y en su automaticidad.", "F2.1",
     "Comidas planificadas registradas como cumplidas (adherencia)", "Mide cuánto se sigue el plan.", "%", "Razón",
     "(Comidas registradas como cumplidas / comidas planificadas) × 100."],
    ["F2", "F(x) · Procesamiento", "Adopción de hábitos saludables", "", "F2.2", "Usuarios activos en la semana 10",
     "Mide la permanencia, el principal problema de las intervenciones digitales.", "%", "Razón",
     "(Participantes con al menos un registro en la semana 10 / participantes que iniciaron) × 100."],
    ["F2", "F(x) · Procesamiento", "Adopción de hábitos saludables", "", "F2.3",
     "Automaticidad de la conducta alimentaria objetivo", "Mide si comer verduras en almuerzo y cena se volvió "
     "automático, que es lo que define un hábito (Lally et al., 2010).", "1 a 7", "Intervalo",
     "Promedio de los 4 ítems del SRBAI, en el pre-test y el post-test."],
    ["F2", "F(x) · Procesamiento", "Adopción de hábitos saludables", "", "F2.4", "Puntaje de hábitos alimentarios",
     "Mide la frecuencia de las conductas recomendadas por las Guías alimentarias del MINSA.", "0 a 100", "Intervalo",
     "(Σ 16 ítems, con los inversos recodificados como 6 − x, − 16) ÷ 64 × 100."],
    ["F3", "F(x) · Procesamiento", "Usabilidad", "Grado en que la plataforma se puede usar con eficacia, eficiencia y "
     "satisfacción.", "F3.1", "Usabilidad percibida (SUS)", "Escala estandarizada; 68 es el promedio de referencia.",
     "0 a 100", "Intervalo", "2,5 × [Σ(ítems impares − 1) + Σ(5 − ítems pares)]."],
    ["§ VARIABLE DEPENDIENTE: Exceso de peso · Y = F(X)"],
    ["Y1", "Y = F(X) · Resultado", "Masa corporal", "Cantidad de peso corporal en relación con la talla; base de la "
     "definición de sobrepeso y obesidad de la OMS.", "Y1.1", "Índice de masa corporal",
     "Es el criterio de la OMS para clasificar el exceso de peso.", "kg/m²", "Razón",
     "Peso (kg) ÷ talla (m)²; la talla se mide en el pre-test."],
    ["Y2", "Y = F(X) · Resultado", "Adiposidad abdominal", "Acumulación de grasa en el abdomen, la de mayor riesgo "
     "cardiometabólico.", "Y2.1", "Circunferencia de cintura",
     "Mide directamente la grasa abdominal; puntos de corte de riesgo por sexo.", "cm", "Razón",
     "Promedio de 2 mediciones (3 si difieren en más de 1 cm), en el punto medio entre la última costilla y la cresta ilíaca."],
    ["Y3", "Y = F(X) · Resultado", "Composición corporal", "Proporción del peso que es masa grasa frente a masa libre "
     "de grasa.", "Y3.1", "Porcentaje de grasa corporal",
     "Indica si lo que se pierde es grasa (deseable) o músculo.", "%", "Razón",
     "Valor que reporta el analizador de bioimpedancia (Omron HBF-514C) con talla, edad, sexo y peso."],
]
hoja("2 Derivación", "Derivación: variable → componente → dimensión → indicador",
     "Origen: el título de la tesis. VI = la solución (plataforma); VD = el problema (exceso de peso). La VD se "
     "descompone en tres dimensiones con un indicador cada una; la VI, en entradas (X) y procesamiento (F), con tres "
     "dimensiones cada uno.",
     ["Código dimensión", "Componente", "Dimensión", "Definición de la dimensión", "Código indicador", "Indicador",
      "Por qué este indicador mide la dimensión", "Unidad", "Escala", "Fórmula o regla de cálculo"],
     [11, 18, 22, 36, 11, 30, 40, 10, 10, 44], filas_der, color_col=1)

# ------------------------------------------------------------------ 3. Medición
filas_med = [
    ["X1.1", "Participante", "43 participantes inscritos", "43 (todos)", "Análisis de registros del sistema",
     "Registro del sistema (perfil)", "Anexo 4.9", "Inicio de la intervención", "Cálculo verificado con el caso de control (TMR 1 464; GET ≈ 2 050)",
     "2 199 ± 476 kcal (mediana 2 074)"],
    ["X2.1", "Participante", "43 participantes inscritos", "43 (todos)", "Encuesta", "Ficha de datos generales",
     "Anexo 4.1", "Pre-test", "Dato declarativo", "S/ 15,14 ± 3,91 (mediana 15,00)"],
    ["X2.2", "Participante", "43 participantes inscritos", "43 (todos)", "Encuesta", "Ficha de datos generales",
     "Anexo 4.1", "Pre-test", "Dato declarativo", "25 distritos"],
    ["X3.1", "Alimento del catálogo", "49 alimentos del catálogo", "49 (censo)", "Análisis de registros del sistema",
     "Registro del sistema (precios)", "Anexo 4.9", "Semanal", "Regla de imputación del Anexo 3, sección 4.2",
     "100 % (79,6 % con precio minorista de Lima)"],
    ["F1.1", "Plan semanal", "384 planes generados", "384 (censo)", "Análisis de registros del sistema",
     "Registro del sistema", "Anexo 4.9", "Continuo", "Pruebas automatizadas y plan de pruebas (Cap. IV)", "100 %"],
    ["F1.2", "Plan semanal", "384 planes generados", "384 (censo)", "Análisis de registros del sistema",
     "Registro del sistema", "Anexo 4.9", "Continuo", "Pruebas automatizadas y plan de pruebas (Cap. IV)", "100 %"],
    ["F1.3", "Participante", "43 participantes inscritos", "43 (todos)", "Análisis de registros del sistema",
     "Registro del sistema", "Anexo 4.9", "Continuo", "Pruebas automatizadas y plan de pruebas (Cap. IV)",
     "S/ 11,84 ± 3,08 (78,3 % del presupuesto)"],
    ["F2.1", "Participante", "43 participantes inscritos", "35 que completaron", "Análisis de registros del sistema",
     "Registro del sistema", "Anexo 4.9", "Continuo", "Pruebas automatizadas y plan de pruebas (Cap. IV)",
     "48,1 % ± 20,5 (43,6 % entre los 43 inscritos)"],
    ["F2.2", "Participante", "43 participantes inscritos", "43 (todos)", "Análisis de registros del sistema",
     "Registro del sistema", "Anexo 4.9", "Semana 10", "Pruebas automatizadas y plan de pruebas (Cap. IV)", "81,4 %"],
    ["F2.3", "Participante", "43 participantes inscritos", "35 que completaron", "Encuesta", "SRBAI", "Anexo 4.4",
     "Pre-test y post-test", "V de Aiken 0,97; alfa 0,93 (piloto)", "2,84 → 4,33"],
    ["F2.4", "Participante", "43 participantes inscritos", "35 que completaron", "Encuesta",
     "Cuestionario de hábitos alimentarios", "Anexo 4.3", "Pre-test y post-test", "V de Aiken 0,90; alfa 0,89 (piloto)",
     "47,8 → 54,9"],
    ["F3.1", "Participante", "43 participantes inscritos", "35 que completaron", "Encuesta", "Cuestionario SUS",
     "Anexo 4.5", "Post-test", "Escala estandarizada; alfa 0,81", "73,1 ± 11,3 (mediana 75,0)"],
    ["Y1.1", "Adulto de 18 a 59 años con exceso de peso", "≈ 4 150 000 adultos de Lima Metropolitana, 2026",
     "43 inscritos; contraste con 35", "Medición antropométrica", "Ficha antropométrica (balanza y tallímetro)",
     "Anexo 4.2", "Pre-test y post-test", "Equipos verificados con patrones", "31,63 → 30,95 kg/m²"],
    ["Y2.1", "Adulto de 18 a 59 años con exceso de peso", "≈ 4 150 000 adultos de Lima Metropolitana, 2026",
     "43 inscritos; contraste con 35", "Medición antropométrica", "Ficha antropométrica (cinta métrica)", "Anexo 4.2",
     "Pre-test y post-test", "Error técnico de medida 0,38 cm (0,39 %)", "97,51 → 96,44 cm"],
    ["Y3.1", "Adulto de 18 a 59 años con exceso de peso", "≈ 4 150 000 adultos de Lima Metropolitana, 2026",
     "43 inscritos; contraste con 35", "Medición antropométrica", "Ficha antropométrica (bioimpedancia)", "Anexo 4.2",
     "Pre-test y post-test", "Mismas condiciones de ayuno, hidratación y horario", "37,84 % → 36,84 %"],
]
hoja("3 Medición", "Cómo se mide cada indicador",
     "Cada indicador tiene su unidad de análisis, población, muestra, técnica e instrumento (Tablas 12, 13 y 14 de la "
     "tesis, págs. 47 a 51). El censo analiza todos los elementos de la población.",
     ["Indicador", "Unidad de análisis", "Población", "Muestra", "Técnica", "Instrumento", "Dónde está el instrumento",
      "Momento", "Validez o confiabilidad", "Resultado"],
     [10, 22, 26, 20, 22, 26, 14, 16, 30, 28], filas_med,
     color_col=None)
ws3 = wb["3 Medición"]
for fila in ws3.iter_rows(min_row=5):
    clave = str(fila[0].value or "")[:1]
    for c in fila:
        if clave in COLOR_COMP:
            c.fill = PatternFill("solid", fgColor=COLOR_COMP[clave])

# ------------------------------------------------------------------ 4. Trazabilidad
PE = {"Y1.1": ("PE1", "OE1", "HE1", "el índice de masa corporal"),
      "Y2.1": ("PE2", "OE2", "HE2", "la circunferencia de cintura"),
      "Y3.1": ("PE3", "OE3", "HE3", "el porcentaje de grasa corporal")}
filas_traz = [
    ["X1.1", "Problema general (descripción de la intervención)", "2.3.2 Personalización del plan alimentario (F1): "
     "Mifflin, NAF, déficit", "RF04, RF05", "HU03, HU04", "Anexo 3, 4.1 y 4.4", "Anexo 4.9 Registro del sistema",
     "Perfil del usuario en la plataforma (sexo, edad, peso, talla, nivel de actividad)", "Descriptiva",
     "Tabla 23, pág. 71", "Discusión 6.1 (intervención entregada)"],
    ["X2.1", "Problema general (descripción de la intervención)", "2.3.2 Precios de los alimentos y asequibilidad",
     "RF04", "HU03", "Anexo 3, 4.4", "Anexo 4.1 Ficha de datos generales", "presupuesto_diario", "Descriptiva",
     "Tabla 23, pág. 71", "Discusión 6.1"],
    ["X2.2", "Problema general (descripción de la intervención)", "2.3.2 Precios de los alimentos, extracción web y "
     "ubicación", "RF04, RF10", "HU03, HU10", "Anexo 3, 4.3 y 4.4", "Anexo 4.1 Ficha de datos generales", "distrito",
     "Descriptiva", "Tabla 23, pág. 71", "Discusión 6.1"],
    ["X3.1", "Problema general (descripción de la intervención)", "2.3.2 Precios de los alimentos, extracción web y "
     "ubicación (SISAP, ETL)", "RF06, RF07", "HU05, HU06, HU07", "Anexo 3, 4.2 (imputación) y 4.4",
     "Anexo 4.9 Registro del sistema", "Registro de precios de la plataforma", "Descriptiva", "Tabla 23, pág. 71",
     "Discusión 6.3 (datos públicos de precios)"],
    ["F1.1", "Problema general (fidelidad de la intervención)", "2.3.2 Personalización del plan (F1); problema de la "
     "dieta", "RF05, RF08, RF16", "HU04, HU09, HU16", "Anexo 3, 4.3 y 4.4", "Anexo 4.9 Registro del sistema",
     "x1_1_planes_cumplen_meta", "Descriptiva", "Tabla 23, pág. 71", "Discusión 6.1"],
    ["F1.2", "Problema general (fidelidad de la intervención)", "2.3.2 Problema de la dieta; precios y asequibilidad",
     "RF08, RF11", "HU09, HU17", "Anexo 3, 4.3 y 4.4", "Anexo 4.9 Registro del sistema", "x1_2_planes_en_presupuesto",
     "Descriptiva", "Tabla 23, pág. 71", "Discusión 6.1 y 6.2 (planes de bajo costo)"],
    ["F1.3", "Problema general (fidelidad de la intervención)", "2.3.2 Problema de la dieta; precios y asequibilidad",
     "RF07, RF08, RF09", "HU06, HU08, HU09", "Anexo 3, 4.3 (costo de preparaciones)", "Anexo 4.9 Registro del sistema",
     "x1_3_costo_diario", "Descriptiva", "Tabla 23, pág. 71", "Discusión 6.2 (planes de bajo costo)"],
    ["F2.1", "Problema general (fidelidad de la intervención)", "2.3.2 Adopción de hábitos (F2); adherencia y "
     "compromiso", "RF12, RF13, RF14, RF16", "HU11 a HU14, HU16", "Anexo 3, 4.4 (índice de adherencia)",
     "Anexo 4.9 Registro del sistema", "x2_1_adherencia", "Spearman con el cambio del IMC (complementario)",
     "Tabla 23 y Figura 14, págs. 71 y 78", "Discusión 6.1 y 6.3; recomendación 6"],
    ["F2.2", "Problema general (fidelidad de la intervención)", "2.3.2 Adherencia y compromiso (Fogg, gamificación, "
     "JITAI)", "RF14, RF15", "HU14, HU15, HU20", "Anexo 3, 4.4", "Anexo 4.9 Registro del sistema",
     "x2_2_activo_semana_10", "Descriptiva", "Tabla 23, pág. 71", "Discusión 6.2 (retención)"],
    ["F2.3", "Problema general (fidelidad de la intervención)", "2.3.2 Adopción de hábitos (F2): Lally, COM-B, "
     "si–entonces", "RF12, RF13", "HU12, HU13, HU15", "Anexo 3, 4.4", "Anexo 4.4 SRBAI",
     "x2_3_automaticidad_pre / _post", "t para muestras relacionadas (descriptiva); Spearman con el IMC",
     "Tabla 23, págs. 71 y 72", "Discusión 6.1 y 6.2 (hábitos y automaticidad); recomendación 7"],
    ["F2.4", "Problema general (fidelidad de la intervención)", "2.3.2 Alimentación saludable en el contexto peruano "
     "(Guías del MINSA)", "RF08, RF09", "HU08, HU09", "Anexo 3, 4.4", "Anexo 4.3 Cuestionario de hábitos",
     "x2_4_habitos_pre / _post", "t para muestras relacionadas (descriptiva)", "Tabla 23, pág. 72",
     "Discusión 6.2 (hábitos en el Perú)"],
    ["F3.1", "Problema general (fidelidad de la intervención)", "2.3.2 Usabilidad y calidad del software (F3): ISO "
     "25010, SUS", "RNF01", "HU20 (y el diseño de la interfaz, Cap. IV 4.6)", "Anexo 3, 5.4", "Anexo 4.5 SUS",
     "x3_1_usabilidad_sus", "Descriptiva (referencia 68)", "Tabla 23, pág. 72", "Discusión 6.2 (usabilidad)"],
]
for cod, base, inst in (("Y1.1", "2.3.1 Definición del exceso de peso y masa corporal (Y1.1)", "balanza y tallímetro"),
                        ("Y2.1", "2.3.1 Adiposidad abdominal y circunferencia de cintura (Y2.1)", "cinta métrica"),
                        ("Y3.1", "2.3.1 Composición corporal y porcentaje de grasa (Y3.1)", "bioimpedancia")):
    pe, oe, he, txt = PE[cod]
    tabla = {"Y1.1": "Tablas 24, 25 y 30; Figura 13; págs. 72 a 76", "Y2.1": "Tablas 26, 27 y 30; págs. 74 y 76",
             "Y3.1": "Tablas 28 y 30; págs. 75 y 76"}[cod]
    concl = {"Y1.1": "Conclusión 2", "Y2.1": "Conclusión 3", "Y3.1": "Conclusión 4"}[cod]
    col = {"Y1.1": "y1_imc_pre / _post", "Y2.1": "y2_cintura_pre / _post", "Y3.1": "y3_grasa_pre / _post"}[cod]
    filas_traz.append([cod, f"{pe}: ¿De qué manera la plataforma… reduce {txt}…?  ·  {oe}  ·  {he}", base,
                       "— (se mide fuera de la plataforma)", "Todas, de forma indirecta (la intervención completa)",
                       "Anexo 4.2 (fórmula de " + cod + ")", f"Anexo 4.2 Ficha antropométrica ({inst})", col,
                       "Shapiro-Wilk → t de Student para muestras relacionadas, unilateral, α = 0,05; dz",
                       tabla, concl])
hoja("4 Trazabilidad", "Trazabilidad de cada indicador",
     "Lectura por fila: de dónde nace el indicador (problema e hipótesis), en qué teoría se apoya, qué requisito e "
     "historia de usuario del software lo producen, con qué instrumento se mide, en qué columna de la base de datos "
     "queda, con qué prueba se analiza y dónde está su resultado y su conclusión.",
     ["Indicador", "Problema · objetivo · hipótesis", "Base teórica (Cap. II)", "Requisito funcional (Anexo 3)",
      "Historia de usuario", "Fórmula o regla (Anexo 3)", "Instrumento (Anexo 4)", "Columna en la base de datos",
      "Prueba estadística", "Resultado (Cap. V)", "Discusión o conclusión (Cap. VI)"],
     [10, 34, 32, 16, 18, 20, 24, 24, 28, 22, 26], filas_traz)
ws4 = wb["4 Trazabilidad"]
for fila in ws4.iter_rows(min_row=5):
    clave = str(fila[0].value or "")[:1]
    for c in fila:
        if clave in COLOR_COMP:
            c.fill = PatternFill("solid", fgColor=COLOR_COMP[clave])

# ------------------------------------------------------------------ 5. Consistencia
base_p = "¿De qué manera la plataforma digital integral de orientación alimentaria personalizada enfocada en la adopción de hábitos saludables reduce "
base_o = "Determinar de qué manera la plataforma digital integral de orientación alimentaria personalizada enfocada en la adopción de hábitos saludables reduce "
base_h = "La plataforma digital integral de orientación alimentaria personalizada enfocada en la adopción de hábitos saludables reduce significativamente "
lugar = " en adultos de Lima Metropolitana, 2026"
filas_con = [
    ["General", base_p + "el exceso de peso" + lugar + "?", base_o + "el exceso de peso" + lugar + ".",
     base_h + "el exceso de peso" + lugar + ".", "Y (exceso de peso)", "Y1.1, Y2.1 e Y3.1",
     "Se acepta si se rechaza H₀ en las tres específicas.", "Se rechaza H₀: se acepta la hipótesis general."],
    ["Específico 1", base_p + "el índice de masa corporal" + lugar + "?", base_o + "el índice de masa corporal" + lugar + ".",
     base_h + "el índice de masa corporal" + lugar + ".", "Y1 Masa corporal", "Y1.1 IMC (kg/m²)",
     "t(34) = −6,47; p < 0,001; dz = 1,09", "Se rechaza H₀"],
    ["Específico 2", base_p + "la circunferencia de cintura" + lugar + "?", base_o + "la circunferencia de cintura" + lugar + ".",
     base_h + "la circunferencia de cintura" + lugar + ".", "Y2 Adiposidad abdominal", "Y2.1 Cintura (cm)",
     "t(34) = −3,27; p = 0,001; dz = 0,55", "Se rechaza H₀"],
    ["Específico 3", base_p + "el porcentaje de grasa corporal" + lugar + "?",
     base_o + "el porcentaje de grasa corporal" + lugar + ".", base_h + "el porcentaje de grasa corporal" + lugar + ".",
     "Y3 Composición corporal", "Y3.1 % de grasa", "t(34) = −4,31; p < 0,001; dz = 0,73", "Se rechaza H₀"],
]
hoja("5 Consistencia", "Problemas, objetivos e hipótesis",
     "Estructura del asesor: Problema = VI + «reduce» + VD o indicador; Objetivo = «Determinar» + problema; Hipótesis = "
     "VI + «reduce significativamente» + VD o indicador. Anexo 2, págs. 98 y 99.",
     ["Nivel", "Problema", "Objetivo", "Hipótesis", "Dimensión", "Indicador", "Resultado de la prueba", "Decisión"],
     [13, 44, 44, 44, 20, 16, 26, 22], filas_con)

# ------------------------------------------------------------------ 6. HU × Indicador
indicadores = ["X1.1", "X2.1", "X2.2", "X3.1", "F1.1", "F1.2", "F1.3", "F2.1", "F2.2", "F2.3", "F2.4", "F3.1", "Y"]
mapa = {
    "HU01": ("Registrarse y aceptar el consentimiento", 1, []),
    "HU02": ("Responder el cribado inicial", 1, []),
    "HU03": ("Ingresar datos y presupuesto diario", 1, ["X1.1", "X2.1", "X2.2"]),
    "HU04": ("Conocer la meta de calorías", 1, ["X1.1", "F1.1"]),
    "HU05": ("Actualizar los precios del SISAP automáticamente", 1, ["X3.1", "F1.3"]),
    "HU06": ("Vincular productos del SISAP con las Tablas peruanas", 2, ["X3.1", "F1.3"]),
    "HU07": ("Ver el estado de la última extracción", 2, ["X3.1"]),
    "HU08": ("Ver receta, porciones y costo de cada plato", 2, ["F1.3", "F2.4"]),
    "HU09": ("Recibir un plan semanal dentro del presupuesto", 3, ["F1.1", "F1.2", "F1.3", "F2.4"]),
    "HU10": ("Saber dónde conviene comprar; lista de compras", 3, ["X2.2", "F1.3"]),
    "HU11": ("Cambiar un plato por otro equivalente", 4, ["F2.1"]),
    "HU12": ("Asociar cada comida a un momento de la rutina", 4, ["F2.1", "F2.3"]),
    "HU13": ("Registrar con un toque comidas y peso semanal", 4, ["F2.1", "F2.2", "F2.3"]),
    "HU14": ("Recibir recordatorios", 4, ["F2.1", "F2.2"]),
    "HU15": ("Ver progreso, rachas y logros", 4, ["F2.2", "F2.3"]),
    "HU16": ("Ajustar el plan según lo cumplido", 5, ["F1.1", "F2.1"]),
    "HU17": ("Sustituto ante alza de precio", 5, ["F1.2", "F1.3"]),
    "HU18": ("Alerta por pérdida de peso rápida", 5, ["F1.1"]),
    "HU19": ("Exportar datos anonimizados (indicadores)", 5, ["F1.1", "F1.2", "F1.3", "F2.1", "F2.2"]),
    "HU20": ("Instalar la plataforma en el teléfono", 2, ["F2.2", "F3.1"]),
}
filas_hu = []
for hu, (desc, sprint, marcas) in mapa.items():
    filas_hu.append([hu, desc, sprint] + ["●" if i in marcas else "" for i in indicadores[:-1]] + ["○"])
hoja("6 HU × Indicador", "Historias de usuario × indicadores",
     "● = la historia produce el dato del indicador o influye directamente en él. ○ = influencia indirecta: toda la "
     "intervención busca reducir Y. HU01 y HU02 habilitan el uso seguro (consentimiento y cribado).",
     ["HU", "Historia de usuario", "Sprint"] + indicadores,
     [8, 46, 8] + [7] * len(indicadores), filas_hu)
ws6 = wb["6 HU × Indicador"]
for fila in ws6.iter_rows(min_row=4, min_col=4):
    for c in fila:
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
for j, ind in enumerate(indicadores, 4):
    color = COLOR_COMP.get(ind[0])
    for i in range(5, 5 + len(filas_hu)):
        if color:
            ws6.cell(row=i, column=j).fill = PatternFill("solid", fgColor=color)

wb.save(SALIDA)
print("ok", SALIDA)

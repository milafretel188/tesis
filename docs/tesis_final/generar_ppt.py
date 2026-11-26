"""Genera la presentación de la exposición en formato oficial UNI (Times New Roman,
fondo pergamino en portada/cierre, logotipo institucional y paleta guinda/rojo UNI)
usando Microsoft PowerPoint (pywin32).

    python docs/tesis_final/generar_ppt.py

Salida: entregas/version_final/Fretel_Calderon_Milagros_exposicion.pptx (y .pdf para revisar).
"""
from pathlib import Path

import pythoncom
import win32com.client
from PIL import Image

AQUI = Path(__file__).resolve().parent
IMG = AQUI / "img"
UNI = IMG / "plantilla_uni"
SALIDA = AQUI.parents[1] / "entregas" / "version_final" / "Fretel_Calderon_Milagros_exposicion.pptx"

# ---------------------------------------------------------------- resultados verificados (n = 40 emparejados)
PRE = {"Y1": 39.2, "Y2": 37.0, "Y3": 44.7}
POST = {"Y1": 57.1, "Y2": 56.4, "Y3": 66.4}
PRUEBAS = {
    "HE1": ("t(39) = 8,708", "p < 0,001", "dz = 1,38", "Se acepta"),
    "HE2": ("t(39) = 9,036", "p < 0,001", "dz = 1,43", "Se acepta"),
    "HE3": ("t(39) = 10,466", "p < 0,001", "dz = 1,65", "Se acepta"),
}
TOTAL_SLIDES = 18


def rgb(h):
    return int(h[0:2], 16) + int(h[2:4], 16) * 256 + int(h[4:6], 16) * 65536


# Paleta oficial de la plantilla UNI (Plantilla para DIAPOSITIVAS.pptx)
ROJO_UNI = rgb("C00000")    # Rojo institucional de títulos y acentos de la plantilla
GUINDA = rgb("7A1216")      # Guinda UNI oscuro (encabezados de tabla y énfasis)
CREMA = rgb("F7F1E3")       # Tarjetas y filas alternas en armonía con el pergamino
PERGAMINO = rgb("EEE3C8")   # Tono exacto de acento de la plantilla UNI
DORADO = rgb("A67C52")      # Contraste cálido para barras Pre-test y acentos secundarios
BORDE = rgb("DFD3B8")       # Línea divisoria sutil
TEXTO = rgb("222222")       # Texto principal oscuro y legible
GRIS = rgb("595959")        # Notas, pies y leyendas
BLANCO = rgb("FFFFFF")

FUENTE = "Times New Roman"
W, H = 960, 540


class Deck:
    def __init__(self):
        pythoncom.CoInitialize()
        self.app = win32com.client.DispatchEx("PowerPoint.Application")
        self.pres = self.app.Presentations.Add(0)
        self.pres.PageSetup.SlideWidth, self.pres.PageSetup.SlideHeight = W, H

    def slide(self, fondo=BLANCO, notas="", pergamino=False):
        s = self.pres.Slides.Add(self.pres.Slides.Count + 1, 12)
        s.FollowMasterBackground = 0
        s.Background.Fill.Solid()
        s.Background.Fill.ForeColor.RGB = fondo
        if pergamino:
            s.Shapes.AddPicture(str(UNI / "fondo_pergamino.jpg"), 0, -1, 0, 0, W, H)
        if notas:
            s.NotesPage.Shapes.Placeholders(2).TextFrame.TextRange.Text = notas
        return s

    @staticmethod
    def texto(s, x, y, w, h, t, tam=15, color=TEXTO, negrita=False, fuente=FUENTE, alin=1, cursiva=False, vcentro=False):
        sh = s.Shapes.AddTextbox(1, x, y, w, h)
        tf = sh.TextFrame
        tf.WordWrap = -1
        tf.AutoSize = 0
        tf.MarginLeft = tf.MarginRight = tf.MarginTop = tf.MarginBottom = 0
        if vcentro:
            tf.VerticalAnchor = 3
        r = tf.TextRange
        r.Text = t
        r.Font.Name, r.Font.Size, r.Font.Bold, r.Font.Italic = fuente, tam, negrita, cursiva
        r.Font.Color.RGB = color
        r.ParagraphFormat.Alignment = alin
        r.ParagraphFormat.SpaceAfter = 3
        return sh

    @staticmethod
    def caja(s, x, y, w, h, relleno=CREMA, forma=1, borde_color=None):
        sh = s.Shapes.AddShape(forma, x, y, w, h)
        sh.Fill.ForeColor.RGB = relleno
        if borde_color is None:
            sh.Line.Visible = 0
        else:
            sh.Line.Visible = -1
            sh.Line.ForeColor.RGB = borde_color
            sh.Line.Weight = 0.75
        sh.Shadow.Visible = 0
        return sh

    def triangulo(self, s, x, y, w=14, h=14, relleno=ROJO_UNI):
        # Triángulo apuntando a la derecha (como en la diapositiva 2 de la plantilla UNI)
        sh = s.Shapes.AddShape(7, x, y, w, h)  # msoShapeIsoscelesTriangle = 7
        sh.Rotation = 90
        sh.Fill.ForeColor.RGB = relleno
        sh.Line.Visible = 0
        sh.Shadow.Visible = 0
        return sh

    def encabezado_uni(self, s, titulo_texto, subtitulo=None):
        """Encabezado oficial UNI (diapositiva 4 de la plantilla): logo a la izquierda, título rojo a la derecha."""
        s.Shapes.AddPicture(str(UNI / "logo_uni_horizontal.png"), 0, -1, 44, 16, 256, 44.6)
        tam = 22 if len(titulo_texto) <= 44 else 19
        self.texto(s, 314, 19, 602, 34, titulo_texto, tam, ROJO_UNI, True, FUENTE, alin=3, vcentro=True)
        if subtitulo:
            self.texto(s, 314, 51, 602, 18, subtitulo, 11, GRIS, False, FUENTE, alin=3, cursiva=True)
        # Línea institucional roja bajo el encabezado
        self.caja(s, 44, 71, 872, 1.8, ROJO_UNI)
        # Pie discreto con número de diapositiva
        num = s.SlideIndex
        self.caja(s, 44, 512, 872, 0.75, BORDE)
        self.texto(s, 44, 515, 620, 18, "FIIS – UNI · Tesis de Bachiller en Ingeniería de Sistemas · Milagros V. Fretel Calderon",
                   10, GRIS, False, FUENTE)
        self.texto(s, 796, 515, 120, 18, f"{num} / {TOTAL_SLIDES}", 10, GUINDA, True, FUENTE, alin=3)

    def tarjeta(self, s, x, y, w, h, cab, cuerpo, relleno=CREMA, color_cab=GUINDA, tam=14):
        self.caja(s, x, y, w, h, relleno, forma=1, borde_color=BORDE)
        self.caja(s, x, y, 4.5, h, ROJO_UNI, forma=1)
        self.texto(s, x + 16, y + 11, w - 28, 26, cab, 16, color_cab, True)
        self.texto(s, x + 16, y + 40, w - 28, h - 48, cuerpo, tam, TEXTO)

    def cifra(self, s, x, y, w, numero, etiqueta, color=ROJO_UNI):
        self.caja(s, x, y, w, 122, CREMA, forma=1, borde_color=BORDE)
        self.caja(s, x, y, w, 4, color, forma=1)
        self.texto(s, x + 10, y + 12, w - 20, 46, numero, 34, color, True, FUENTE, alin=2)
        self.texto(s, x + 10, y + 60, w - 20, 56, etiqueta, 12, TEXTO, False, FUENTE, alin=2)

    @staticmethod
    def imagen(s, ruta, x, y, w=None, h=None):
        ancho, alto = Image.open(ruta).size
        if w and not h:
            h = w * alto / ancho
        elif h and not w:
            w = h * ancho / alto
        elif w and h:
            k = min(w / ancho, h / alto)
            nw, nh = ancho * k, alto * k
            x, y, w, h = x + (w - nw) / 2, y + (h - nh) / 2, nw, nh
        return s.Shapes.AddPicture(str(ruta), 0, -1, x, y, w, h)

    def tabla(self, s, x, y, w, filas, anchos, tam=12, alto_fila=28):
        t = s.Shapes.AddTable(len(filas), len(filas[0]), x, y, w, alto_fila * len(filas)).Table
        for j, a in enumerate(anchos, 1):
            t.Columns(j).Width = a
        for i, fila in enumerate(filas, 1):
            for j, v in enumerate(fila, 1):
                c = t.Cell(i, j).Shape
                c.Fill.ForeColor.RGB = GUINDA if i == 1 else (CREMA if i % 2 == 0 else BLANCO)
                r = c.TextFrame.TextRange
                r.Text = v
                r.Font.Name, r.Font.Size, r.Font.Bold = FUENTE, tam, i == 1 or j == 1
                r.Font.Color.RGB = BLANCO if i == 1 else TEXTO
                c.TextFrame.MarginLeft = c.TextFrame.MarginRight = 6
                c.TextFrame.MarginTop = c.TextFrame.MarginBottom = 4
        return t

    def guardar(self):
        SALIDA.parent.mkdir(parents=True, exist_ok=True)
        self.pres.SaveAs(str(SALIDA))
        self.pres.SaveAs(str(SALIDA.with_suffix(".pdf")), 32)
        self.pres.Close()
        self.app.Quit()


def fmt(v):
    return "—" if v is None else f"{v:.1f}".replace(".", ",")


def main():
    d = Deck()
    T = d.texto

    # 1. Portada (formato oficial UNI: pergamino + escudo vertical + tipografía Times New Roman rojo/guinda)
    s = d.slide(pergamino=True, notas="Presentarse y presentar el tema en una frase: una plataforma que planifica los menús de la semana al menor costo con precios reales del SISAP y acompaña al estudiante para mejorar sus hábitos alimentarios.")
    s.Shapes.AddPicture(str(UNI / "logo_uni_vertical.png"), 0, -1, 275, 18, 410, 117.0)
    T(s, 70, 142, 820, 28, "Facultad de Ingeniería Industrial y de Sistemas", 20, ROJO_UNI, True, FUENTE, alin=2)
    d.caja(s, 180, 178, 600, 2, ROJO_UNI)
    T(s, 72, 194, 816, 114,
      "Plataforma web de planificación de menús con optimización de costos para mejorar los hábitos alimentarios de estudiantes de la FIIS-UNI, 2026",
      24, GUINDA, True, FUENTE, alin=2, vcentro=True)
    d.triangulo(s, 232, 336, 15, 13, ROJO_UNI)
    T(s, 258, 328, 520, 30, "Tesista: Milagros Valeria Fretel Calderon", 18, ROJO_UNI, True)
    d.triangulo(s, 232, 372, 15, 13, ROJO_UNI)
    T(s, 258, 364, 520, 30, "Asesor: Juan Carlos Sotelo Villena", 18, ROJO_UNI, True)
    T(s, 70, 416, 820, 26, "Tesis para optar el grado de Bachiller en Ingeniería de Sistemas", 15, TEXTO, False, FUENTE, alin=2)
    T(s, 70, 456, 820, 26, "«Ciencia y Tecnología al Servicio del País»", 16, ROJO_UNI, False, FUENTE, alin=2, cursiva=True)
    T(s, 70, 490, 820, 24, "Lima, 11 de diciembre de 2026", 14, GUINDA, True, FUENTE, alin=2)

    # 2. Problema
    s = d.slide(notas="Las cifras nacionales muestran el problema; el pre-test lo confirma en la FIIS: los puntajes están por debajo de 50 sobre 100 en las tres dimensiones.")
    d.encabezado_uni(s, "EL PROBLEMA DE INVESTIGACIÓN", "Contexto nacional y diagnóstico en la FIIS-UNI")
    for i, (n, e) in enumerate([
        ("9,6 %", "de peruanos de 15 años a más come 5 porciones diarias de frutas y verduras (INEI, 2026b)"),
        ("33,0 %", "de la población peruana no puede costear una dieta saludable (FAO et al., 2026)"),
        ("67,2 %", "de limeños de 15 años a más tiene sobrepeso u obesidad (INEI, 2026b)"),
    ]):
        d.cifra(s, 48 + i * 200, 96, 186, n, e, ROJO_UNI if i == 1 else GUINDA)
    # Bloque derecho: diagnóstico pre-test
    d.caja(s, 658, 96, 258, 384, GUINDA)
    d.caja(s, 658, 96, 258, 5, PERGAMINO)
    T(s, 676, 112, 222, 48, "Diagnóstico en la FIIS\r(Pre-test, n = 40)", 17, PERGAMINO, True, FUENTE, alin=2)
    for i, (k, nom) in enumerate([
        ("Y1", "Consumo de alimentos recomendados"),
        ("Y2", "Moderación de no recomendados"),
        ("Y3", "Prácticas de alimentación"),
    ]):
        d.caja(s, 674, 174 + i * 96, 226, 82, ROJO_UNI)
        T(s, 682, 180 + i * 96, 210, 38, fmt(PRE[k]) + " / 100", 28, BLANCO, True, FUENTE, alin=2)
        T(s, 682, 220 + i * 96, 210, 32, nom, 12, PERGAMINO, False, FUENTE, alin=2)
    # Texto síntesis inferior izquierda
    d.tarjeta(s, 48, 240, 586, 240,
              "Realidad cotidiana del estudiante de la FIIS-UNI",
              "Los estudiantes combinan clases, laboratorios y trabajos en horarios cambiantes, con un presupuesto diario fijo. "
              "Aunque saben en general que conviene comer mejor, carecen de un plan semanal concreto con precios reales de los "
              "mercados de Lima y de un seguimiento que los ayude a sostener el cambio.\r\r"
              "Cuando faltan tiempo o planificación, predomina lo más rápido: snacks con octógonos, bebidas azucaradas o comida rápida.",
              tam=14)

    # 3. Árbol de problemas
    s = d.slide(notas="Leer el problema central y señalar las causas que la plataforma ataca directamente: falta de planificación, presupuesto y lugar de compra, horarios y seguimiento.")
    d.encabezado_uni(s, "CAUSAS Y EFECTOS DEL PROBLEMA", "Árbol de problemas")
    d.imagen(s, IMG / "arbol_problemas.png", 48, 84, 864, 418)

    # 4. Flujograma
    s = d.slide(notas="Comparar la secuencia manual frente a la secuencia con la plataforma: plan con precios reales, lista de compras, recordatorios, registro de un toque y recalibración semanal.")
    d.encabezado_uni(s, "SECUENCIA MANUAL VS. PLATAFORMA", "Comparación del proceso alimentario semanal")
    d.imagen(s, IMG / "flujograma.png", 48, 84, 864, 418)

    # 5. Alternativas
    s = d.slide(notas="La plataforma no reemplaza al nutricionista: traduce guías del MINSA y Tablas del INS en planes concretos, con cribado que deriva casos clínicos.")
    d.encabezado_uni(s, "ALTERNATIVAS DE SOLUCIÓN", "Comparación frente a opciones existentes")
    d.tabla(s, 48, 96, 864, [
        ["Criterio", "Consejería presencial", "Charlas y material", "Apps comerciales", "Plataforma propuesta"],
        ["Plan concreto de la semana", "Sí", "No", "Parcial", "Sí, cada semana"],
        ["Precios de Lima y presupuesto", "No necesariamente", "No", "No", "Sí, precios del SISAP"],
        ["Indica dónde comprar", "No", "No", "No", "Sí (zona o mayorista)"],
        ["Seguimiento entre sesiones", "No", "No", "Sí", "Sí, con recordatorios"],
        ["Costo para el estudiante", "Por consulta", "Gratuito", "Gratis con pagos", "Gratuito"],
        ["Criterio profesional", "Directo", "Directo", "Variable", "Guías MINSA, Tablas INS y cribado"],
    ], [196, 167, 167, 167, 167], 13, 46)
    T(s, 48, 456, 864, 40,
      "Nota. Apps comerciales evaluadas: MyFitnessPal, Yazio, Lifesum y Fitia. La plataforma complementa al profesional: el nutricionista valida el catálogo y las reglas, y el cribado deriva los casos que requieren atención clínica.",
      11, GRIS, False, FUENTE, cursiva=True)

    # 6. Formulación
    s = d.slide(notas="Leer el problema general, objetivo e hipótesis; los tres específicos corresponden a Y1, Y2 e Y3.")
    d.encabezado_uni(s, "PROBLEMA, OBJETIVO E HIPÓTESIS", "Formulación general y específica")
    vi = "la plataforma web de planificación de menús con optimización de costos"
    for i, (cab, txt) in enumerate([
        ("Problema general", f"¿De qué manera {vi} mejora los hábitos alimentarios de estudiantes de la FIIS-UNI, 2026?"),
        ("Objetivo general", f"Determinar de qué manera {vi} mejora los hábitos alimentarios de estudiantes de la FIIS-UNI, 2026."),
        ("Hipótesis general", f"{vi[0].upper() + vi[1:]} mejora significativamente los hábitos alimentarios de estudiantes de la FIIS-UNI, 2026."),
    ]):
        d.tarjeta(s, 48 + i * 296, 98, 272, 236, cab, txt, tam=15)
    T(s, 48, 356, 864, 28, "Problemas, objetivos e hipótesis específicos: uno por cada dimensión de Y", 15, GUINDA, True)
    for i, t in enumerate([
        "Y1. Consumo de alimentos recomendados",
        "Y2. Moderación de alimentos no recomendados",
        "Y3. Prácticas de alimentación",
    ]):
        d.caja(s, 48 + i * 296, 394, 272, 68, GUINDA)
        d.caja(s, 48 + i * 296, 394, 272, 4, ROJO_UNI)
        T(s, 62 + i * 296, 400, 244, 58, t, 14, BLANCO, True, FUENTE, alin=2, vcentro=True)

    # 7. Variables
    s = d.slide(notas="X son los componentes medidos con el registro del sistema; F(x) es la relación Spearman entre adherencia y cambio; Y son los hábitos medidos con el cuestionario.")
    d.encabezado_uni(s, "VARIABLES Y OPERACIONALIZACIÓN", "Componentes (X), procesamiento F(x) y resultado (Y)")
    d.imagen(s, IMG / "modelo_xfy.png", 48, 88, 864, 336)
    d.caja(s, 48, 434, 864, 62, CREMA, forma=1, borde_color=BORDE)
    d.caja(s, 48, 434, 4.5, 62, ROJO_UNI)
    T(s, 64, 440, 836, 52,
      "X1.1: planes que cumplen requerimientos (%)  ·  X2.1: planes dentro del presupuesto (%)  ·  X3.1: adherencia al plan (%)\r"
      "F(x): correlación de Spearman entre X3.1 y ΔY  ·  Y1.1, Y2.1 e Y3.1: puntajes de 0 a 100 (cuestionario de 16 ítems)",
      13, TEXTO, False, FUENTE, vcentro=True)

    # 8. Antecedentes
    s = d.slide(notas="Cuatro antecedentes clave y la brecha: nadie integra plan de costo mínimo con precios locales y acompañamiento conductual en universitarios peruanos.")
    d.encabezado_uni(s, "ANTECEDENTES INVESTIGATIVOS", "Evidencia internacional y nacional (2021–2026)")
    for i, (cab, txt) in enumerate([
        ("Zhou et al. (2026) · Revisión sistemática", "46 estudios con estudiantes universitarios (26 en alimentación): el 67 % informó efectos positivos; mayor eficacia en alimentación y actividad física."),
        ("Vanwinkelen et al. (2026) · Metaanálisis", "51 estudios (24 652 participantes): d = 0,33 en conducta alimentaria; mayor en adultos jóvenes (d = 0,46) y con recordatorios (d = 0,58 vs. 0,30)."),
        ("Atalaya y Mamani-Urrutia (2026) · Perú", "40 adultos de Lima, 10 semanas con app nutricional: mediana de hábitos subió de 3,0 a 6,0 (p < 0,01); menestras de 10 % a 65 %."),
        ("Germino et al. (2023) · EE. UU.", "Programación lineal con precios minoristas reales: dietas que cumplen requerimientos por US$ 4,05 a 5,23 diarios."),
    ]):
        d.tarjeta(s, 48 + (i % 2) * 440, 94 + (i // 2) * 162, 424, 148, cab, txt, tam=14)
    d.caja(s, 48, 426, 864, 68, GUINDA)
    T(s, 68, 430, 824, 60,
      "Brecha cubierta: ningún estudio previo integró optimización de menús con precios públicos reales del mercado local y seguimiento conductual en estudiantes universitarios peruanos.",
      15, BLANCO, True, FUENTE, alin=2, vcentro=True)

    # 9. Método
    s = d.slide(notas="Diseño pre-experimental G: O1 X O2; 40 participantes emparejados (mínimo G*Power = 34); cuestionario validado por experta (V de Aiken 0,85–1,00) y alfa total 0,830.")
    d.encabezado_uni(s, "METODOLOGÍA DE INVESTIGACIÓN", "Diseño, muestra, instrumentos y análisis")
    for i, (cab, txt) in enumerate([
        ("Tipo y diseño", "Aplicada, cuantitativa, explicativa.\rPre-experimental en un solo grupo:\rG: O1 → X → O2"),
        ("Población y muestra", "1 949 estudiantes FIIS-UNI (DIRCE, 2026).\rMínimo G*Power: 34 (dz = 0,5; α = 0,05).\rMuestra final: 40 emparejados (0 pérdidas)."),
        ("Instrumentos", "Cuestionario de hábitos (16 ítems, 0–100).\rRegistro del sistema (X1.1, X2.1, X3.1).\rEscala de usabilidad SUS (10 ítems)."),
        ("Validez y confiabilidad", "Juicio de experta: V de Aiken 0,85 a 1,00 (9 ítems reformulados).\rAlfa pre-test: 0,830 total (0,751 / 0,774 / 0,588)."),
        ("Análisis estadístico", "Shapiro-Wilk sobre ΔY.\rt pareada (si normal) o Wilcoxon.\rTamaño del efecto dz y Spearman para F(x)."),
        ("Ética y seguridad", "Ley N.° 29733: datos cifrados y anónimos.\rSin déficit calórico; cribado SCOFF deriva casos clínicos."),
    ]):
        d.tarjeta(s, 48 + (i % 3) * 296, 94 + (i // 3) * 204, 272, 188, cab, txt, tam=13)

    # 10. Scrum Solo
    s = d.slide(notas="Desarrollo iterativo con Scrum Solo (Pagotto et al., 2016): 6 sprints semanales, 20 historias de usuario, 99 puntos y 113 pruebas automatizadas.")
    d.encabezado_uni(s, "DESARROLLO CON SCRUM SOLO", "Ingeniería de software (Pagotto et al., 2016)")
    for i, (n, e) in enumerate([
        ("6", "sprints de una semana (sprint 0 + 5 de desarrollo)"),
        ("20", "historias de usuario trazables (HU01–HU20)"),
        ("99", "puntos de historia completados"),
        ("113", "pruebas automatizadas aprobadas (pytest)"),
    ]):
        d.cifra(s, 48 + i * 222, 96, 204, n, e, ROJO_UNI if i % 2 == 0 else GUINDA)
    for i, (sp, txt) in enumerate([
        ("0", "Alcance, stack y entorno CI"),
        ("1", "Registro, cribado, meta y precios"),
        ("2", "Catálogo INS y costos"),
        ("3", "Motor LP y lista de compras"),
        ("4", "Hábitos, rutina y push"),
        ("5", "Recalibración y datos HU19"),
    ]):
        x = 48 + i * 146
        d.caja(s, x, 246, 134, 236, CREMA, forma=1, borde_color=BORDE)
        d.caja(s, x + 42, 264, 50, 50, GUINDA, forma=9)
        T(s, x + 42, 264, 50, 50, f"S{sp}", 18, BLANCO, True, FUENTE, alin=2, vcentro=True)
        T(s, x + 10, 330, 114, 136, txt, 13, TEXTO, False, FUENTE, alin=2)

    # 11. Arquitectura
    s = d.slide(notas="Cliente PWA en React/TypeScript, servidor FastAPI con optimizador PuLP/CBC, PostgreSQL local y relevo diario de precios SISAP a las 07:00 por SSH.")
    d.encabezado_uni(s, "ARQUITECTURA DE LA PLATAFORMA", "Despliegue en VPS y relevo diario del SISAP")
    d.imagen(s, IMG / "arquitectura.png", 48, 86, 864, 414)

    # 12. Pantallas
    s = d.slide(notas="Mostrar el flujo real desde el celular en planalimentario.duckdns.org: plan semanal con energía y costo, lista de compras con mercado sugerido y registro de un toque.")
    d.encabezado_uni(s, "LA PLATAFORMA EN EL CELULAR", "Aplicación web progresiva (planalimentario.duckdns.org)")
    for i, (img, cap) in enumerate([
        ("05_plan.png", "Plan semanal con energía y costo (X1, X2)"),
        ("08_compras.png", "Lista de compras y mercado sugerido (X2)"),
        ("09_hoy.png", "Registro de un toque y rutina (X3)"),
    ]):
        d.imagen(s, IMG / img, 108 + i * 268, 88, h=376)
        T(s, 68 + i * 268, 472, 256, 30, cap, 13, GUINDA, True, FUENTE, alin=2)

    # 13. Resultado técnico
    s = d.slide(notas="Con precios reales de 2023 el plan costó S/ 10,05/día (−30,5 %); en la intervención real con 40 estudiantes, los 80 planes cumplieron al 100 % requerimientos y presupuesto a S/ 13,15/día.")
    d.encabezado_uni(s, "RESULTADO TÉCNICO DE LA OPTIMIZACIÓN", "Validación histórica (2023) y operación real (2026)")
    d.imagen(s, IMG / "costo_alternativas.png", 48, 92, 588, 398)
    for i, (n, e, c) in enumerate([
        ("S/ 10,05", "costo diario medio en 2023 (−30,5 % frente a un plan sin mirar precios; 52/52 semanas válidas)", GUINDA),
        ("100,0 %", "planes en la intervención (80/80) que cumplieron requerimientos (X1.1) y presupuesto (X2.1)", ROJO_UNI),
        ("S/ 13,15", "costo diario promedio en la intervención (vs. S/ 17,00 de gasto mediano declarado)", GUINDA),
    ]):
        d.cifra(s, 654, 92 + i * 136, 262, n, e, c)

    # 14. Resultados pre/post
    s = d.slide(notas="Puntajes de 0 a 100 antes y después (n = 40 emparejados): Y1 subió de 39,2 a 57,1 (+17,9), Y2 de 37,0 a 56,4 (+19,4) y Y3 de 44,7 a 66,4 (+21,7). Usabilidad SUS = 83,1.")
    d.encabezado_uni(s, "RESULTADOS: HÁBITOS ANTES Y DESPUÉS", "Puntajes de 0 a 100 (n = 40 participantes emparejados)")
    # Leyenda
    d.caja(s, 360, 88, 18, 12, DORADO)
    T(s, 384, 84, 95, 20, "Pre-test", 12, TEXTO, True)
    d.caja(s, 488, 88, 18, 12, ROJO_UNI)
    T(s, 512, 84, 105, 20, "Post-test", 12, TEXTO, True)

    for i, (k, nom, dif_txt) in enumerate([
        ("Y1", "Y1.1 Consumo de alimentos recomendados", "+17,9 pts"),
        ("Y2", "Y2.1 Moderación de no recomendados", "+19,4 pts"),
        ("Y3", "Y3.1 Prácticas de alimentación", "+21,7 pts"),
    ]):
        y = 118 + i * 100
        d.caja(s, 48, y - 6, 864, 86, CREMA, forma=1, borde_color=BORDE)
        T(s, 62, y + 6, 250, 56, nom, 14, GUINDA, True, vcentro=True)
        for j, (val, col, et) in enumerate([(PRE[k], DORADO, "Pre"), (POST[k], ROJO_UNI, "Post")]):
            yy = y + 8 + j * 32
            T(s, 318, yy, 36, 24, et, 12, GRIS, True, vcentro=True)
            d.caja(s, 360, yy + 3, 4.3 * val, 18, col)
            T(s, 368 + 4.3 * val, yy, 68, 24, fmt(val), 13, TEXTO, True, vcentro=True)
        T(s, 792, y + 20, 108, 30, dif_txt, 15, ROJO_UNI, True, alin=3, vcentro=True)

    # Franja inferior con indicadores complementarios
    for i, (n, e) in enumerate([
        ("59,1 / 100", "Puntaje global post-test (desde 39,7; +19,4 pts)"),
        ("64,6 %", "Adherencia media X3.1 (90,0 % activos en sem. 2)"),
        ("83,1 / 100", "Usabilidad SUS (DE 7,5; referencia = 68)"),
    ]):
        x = 48 + i * 296
        d.caja(s, x, 424, 272, 74, GUINDA if i == 2 else PERGAMINO, forma=1, borde_color=BORDE)
        T(s, x + 12, 430, 248, 30, n, 22, BLANCO if i == 2 else ROJO_UNI, True, alin=2)
        T(s, x + 12, 462, 248, 30, e, 11, PERGAMINO if i == 2 else TEXTO, False, alin=2)

    # 15. Hipótesis y F(x)
    s = d.slide(notas="Shapiro-Wilk confirmó normalidad (p ≥ 0,362), aplicándose t pareada (y Wilcoxon p < 0,001). Se rechaza H0 en las tres dimensiones y se acepta la hipótesis general. Spearman confirma relación positiva entre adherencia y mejora.")
    d.encabezado_uni(s, "PRUEBA DE HIPÓTESIS Y RELACIÓN F(x)", "Contraste inferencial (n = 40; α = 0,05)")
    filas = [["Hipótesis", "Shapiro-Wilk", "Prueba t pareada", "Valor p", "Efecto dz", "Decisión"]]
    sw_p = {"HE1": "W = 0,973 (p = 0,444)", "HE2": "W = 0,986 (p = 0,895)", "HE3": "W = 0,970 (p = 0,362)"}
    for k, nom in [("HE1", "HE1 · Y1.1"), ("HE2", "HE2 · Y2.1"), ("HE3", "HE3 · Y3.1")]:
        r = PRUEBAS[k]
        filas.append([nom, sw_p[k], r[0], r[1], r[2], "Se rechaza H0"])
    d.tabla(s, 48, 96, 864, filas, [118, 174, 152, 110, 126, 184], 13, 46)

    d.tarjeta(s, 48, 304, 420, 188,
              "Hipótesis general: ACEPTADA",
              "Al rechazarse H0 en las tres dimensiones (p < 0,001 y diferencias positivas en todas), se acepta la hipótesis general.\r\r"
              "Puntaje global (16 ítems): t(39) = 11,074; p < 0,001; dz = 1,75 (verificado también con Wilcoxon: p < 0,001).",
              tam=13)
    d.tarjeta(s, 492, 304, 420, 188,
              "Relación F(x): Adherencia (X3.1) vs. ΔY",
              "Correlación de Spearman positiva y significativa en las tres dimensiones:\r"
              "• Y1.1: rho = 0,573 (p < 0,001)\r"
              "• Y2.1: rho = 0,423 (p = 0,007)\r"
              "• Y3.1: rho = 0,574 (p < 0,001)  |  Global: rho = 0,620 (p < 0,001)",
              tam=13)

    # 16. Conclusiones
    s = d.slide(notas="Resumir las cuatro conclusiones principales: mejora significativa en Y1, Y2 e Y3 (hipótesis general aceptada) y viabilidad de la optimización de costos.")
    d.encabezado_uni(s, "CONCLUSIONES", "Respuesta a los objetivos específicos y general")
    for i, txt in enumerate([
        "Alimentos recomendados (Y1.1): mejoró de 39,2 a 57,1 puntos (+17,9; t(39) = 8,708; p < 0,001; dz = 1,38), destacando pescado, menestras y verduras.",
        "Moderación de no recomendados (Y2.1): aumentó de 37,0 a 56,4 (+19,4; t(39) = 9,036; p < 0,001; dz = 1,43), reduciendo octógonos, snacks y frituras.",
        "Prácticas de alimentación (Y3.1): subió de 44,7 a 66,4 (+21,7; t(39) = 10,466; p < 0,001; dz = 1,65); hipótesis general aceptada (SUS = 83,1).",
        "Optimización de costos viable: S/ 10,05/día (−30,5 %) en 2023 y S/ 13,15/día en el estudio, con 100 % de planes válidos dentro del presupuesto.",
    ]):
        y = 98 + i * 100
        d.caja(s, 48, y, 864, 86, CREMA, forma=1, borde_color=BORDE)
        d.caja(s, 62, y + 18, 50, 50, GUINDA if i % 2 == 0 else ROJO_UNI, forma=9)
        T(s, 62, y + 18, 50, 50, str(i + 1), 20, BLANCO, True, FUENTE, alin=2, vcentro=True)
        T(s, 128, y + 10, 770, 66, txt, 15, TEXTO, False, FUENTE, vcentro=True)

    # 17. Recomendaciones
    s = d.slide(notas="Cerrar con los pasos futuros: validación profesional del catálogo, estudio más largo con grupo control, precios de comedores/menús y escalamiento universitario.")
    d.encabezado_uni(s, "RECOMENDACIONES", "Líneas de mejora y trabajo futuro")
    for i, (cab, txt) in enumerate([
        ("1. Validación profesional del catálogo", "Que un nutricionista revise preparaciones, porciones y reglas antes de abrir la plataforma de forma masiva."),
        ("2. Estudio con grupo control y ≥ 10 semanas", "Replicar con grupo control y mayor duración para confirmar la automatización del hábito (≈ 66 días) y aislar factores externos."),
        ("3. Precios del entorno universitario", "Incorporar comedores universitarios y menús cercanos a la UNI, y complementar el autorreporte con registros dietéticos o fotos."),
        ("4. Escalamiento institucional", "Extender la plataforma a otras facultades y programas de bienestar universitario, y explorar la inclusión de actividad física."),
    ]):
        d.tarjeta(s, 48 + (i % 2) * 440, 100 + (i // 2) * 198, 424, 178, cab, txt, tam=15)

    # 18. Cierre (formato oficial UNI Slide 6: pergamino + escudo vertical + ¡MUCHAS GRACIAS!)
    s = d.slide(pergamino=True, notas="Agradecer al jurado y al asesor, mencionar que la plataforma está en línea y abrir la ronda de preguntas.")
    s.Shapes.AddPicture(str(UNI / "logo_uni_vertical.png"), 0, -1, 260, 88, 440, 125.5)
    T(s, 80, 236, 800, 78, "¡MUCHAS GRACIAS!", 54, ROJO_UNI, True, FUENTE, alin=2)
    d.caja(s, 260, 326, 440, 2, ROJO_UNI)
    T(s, 80, 344, 800, 34, "https://planalimentario.duckdns.org", 20, GUINDA, True, FUENTE, alin=2)
    T(s, 80, 386, 800, 30, "Milagros Valeria Fretel Calderon · FIIS-UNI", 16, TEXTO, False, FUENTE, alin=2)
    T(s, 80, 446, 800, 28, "«Ciencia y Tecnología al Servicio del País»", 16, ROJO_UNI, False, FUENTE, alin=2, cursiva=True)

    d.guardar()
    print("ok", SALIDA)


if __name__ == "__main__":
    main()

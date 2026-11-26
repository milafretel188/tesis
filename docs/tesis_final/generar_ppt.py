"""Genera la presentación de la exposición con Microsoft PowerPoint (pywin32), sin dependencias nuevas.

    python docs/tesis_final/generar_ppt.py

Salida: entregas/version_final/Fretel_Calderon_Milagros_exposicion.pptx (y .pdf para revisar).
Los resultados del post-test se completan en RESULTADOS (None = pendiente) y se vuelve a generar.
"""
from pathlib import Path

import pythoncom
import win32com.client
from PIL import Image

AQUI = Path(__file__).resolve().parent
IMG = AQUI / "img"
SALIDA = AQUI.parents[1] / "entregas" / "version_final" / "Fretel_Calderon_Milagros_exposicion.pptx"

# ---------------------------------------------------------------- resultados (pre-test real; post-test el 10/12)
PRE = {"Y1": 39.2, "Y2": 37.0, "Y3": 44.7}
POST = {"Y1": 57.1, "Y2": 56.4, "Y3": 66.4}
PRUEBAS = {
    "HE1": ("t(39) = 8,708", "p < 0,001", "dz = 1,38", "Se acepta"),
    "HE2": ("t(39) = 9,036", "p < 0,001", "dz = 1,43", "Se acepta"),
    "HE3": ("t(39) = 10,466", "p < 0,001", "dz = 1,65", "Se acepta"),
}
PEND = "Se completa con el post-test del 10/12"


def rgb(h):
    return int(h[0:2], 16) + int(h[2:4], 16) * 256 + int(h[4:6], 16) * 65536


OSCURO, VERDE, SALVIA, TINTE = rgb("1F4E3D"), rgb("2D6A4F"), rgb("95B8A6"), rgb("EEF4F0")
TERRA, MOSTAZA, TEXTO, GRIS, BLANCO = rgb("C8553D"), rgb("E9C46A"), rgb("263238"), rgb("5F6B66"), rgb("FFFFFF")
TIT, CUERPO = "Cambria", "Calibri"
W, H = 960, 540


class Deck:
    def __init__(self):
        pythoncom.CoInitialize()
        self.app = win32com.client.DispatchEx("PowerPoint.Application")
        self.pres = self.app.Presentations.Add(0)
        self.pres.PageSetup.SlideWidth, self.pres.PageSetup.SlideHeight = W, H

    def slide(self, fondo=BLANCO, notas=""):
        s = self.pres.Slides.Add(self.pres.Slides.Count + 1, 12)
        s.FollowMasterBackground = 0
        s.Background.Fill.Solid()
        s.Background.Fill.ForeColor.RGB = fondo
        if notas:
            s.NotesPage.Shapes.Placeholders(2).TextFrame.TextRange.Text = notas
        return s

    @staticmethod
    def texto(s, x, y, w, h, t, tam=16, color=TEXTO, negrita=False, fuente=CUERPO, alin=1, cursiva=False, vcentro=False):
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
        r.ParagraphFormat.SpaceAfter = 4
        return sh

    def titulo(self, s, t, color=OSCURO):
        self.texto(s, 48, 30, 864, 50, t, 30, color, True, TIT)

    @staticmethod
    def caja(s, x, y, w, h, relleno=TINTE, forma=5, radio=0.08):
        sh = s.Shapes.AddShape(forma, x, y, w, h)
        sh.Fill.ForeColor.RGB = relleno
        sh.Line.Visible = 0
        sh.Shadow.Visible = 0
        return sh

    def tarjeta(self, s, x, y, w, h, cab, cuerpo, relleno=TINTE, color_cab=VERDE, tam=14):
        self.caja(s, x, y, w, h, relleno)
        self.texto(s, x + 16, y + 14, w - 32, 26, cab, 17, color_cab, True)
        self.texto(s, x + 16, y + 46, w - 32, h - 56, cuerpo, tam, TEXTO)

    def cifra(self, s, x, y, w, numero, etiqueta, color=VERDE):
        self.texto(s, x, y, w, 56, numero, 44, color, True, TIT)
        self.texto(s, x, y + 60, w, 60, etiqueta, 13, GRIS)

    @staticmethod
    def imagen(s, ruta, x, y, w=None, h=None):
        ancho, alto = Image.open(ruta).size
        if w and not h:
            h = w * alto / ancho
        elif h and not w:
            w = h * ancho / alto
        elif w and h:  # encajar sin deformar
            k = min(w / ancho, h / alto)
            nw, nh = ancho * k, alto * k
            x, y, w, h = x + (w - nw) / 2, y + (h - nh) / 2, nw, nh
        return s.Shapes.AddPicture(str(ruta), 0, -1, x, y, w, h)

    def tabla(self, s, x, y, w, filas, anchos, tam=12, alto_fila=26):
        t = s.Shapes.AddTable(len(filas), len(filas[0]), x, y, w, alto_fila * len(filas)).Table
        for j, a in enumerate(anchos, 1):
            t.Columns(j).Width = a
        for i, fila in enumerate(filas, 1):
            for j, v in enumerate(fila, 1):
                c = t.Cell(i, j).Shape
                c.Fill.ForeColor.RGB = VERDE if i == 1 else (TINTE if i % 2 == 0 else BLANCO)
                r = c.TextFrame.TextRange
                r.Text = v
                r.Font.Name, r.Font.Size, r.Font.Bold = CUERPO, tam, i == 1 or j == 1
                r.Font.Color.RGB = BLANCO if i == 1 else (GRIS if v.startswith("[") else TEXTO)
                c.TextFrame.MarginLeft = c.TextFrame.MarginRight = 6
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

    # 1. Portada
    s = d.slide(OSCURO, "Presentarse y presentar el tema en una frase: una plataforma que planifica los menús de la "
                        "semana al menor costo y acompaña al estudiante para mejorar sus hábitos alimentarios.")
    T(s, 60, 70, 840, 40, "UNIVERSIDAD NACIONAL DE INGENIERÍA · FACULTAD DE INGENIERÍA INDUSTRIAL Y DE SISTEMAS",
      13, SALVIA, True)
    T(s, 60, 130, 840, 190, "Plataforma web de planificación de menús con optimización de costos para mejorar los "
                            "hábitos alimentarios de estudiantes de la FIIS-UNI, 2026", 36, BLANCO, True, TIT)
    T(s, 60, 360, 840, 90, "Milagros Valeria Fretel Calderon\rAsesor: Juan Carlos Sotelo Villena", 18, BLANCO)
    T(s, 60, 470, 840, 30, "Lima, 11 de diciembre de 2026", 14, SALVIA)

    # 2. Problema
    s = d.slide(notas="Las cifras nacionales muestran el problema; el pre-test lo confirma en la FIIS: los puntajes están "
                      "por debajo de 50 sobre 100 en las tres dimensiones.")
    d.titulo(s, "Saben qué comer, pero no lo logran")
    for i, (n, e) in enumerate([("9,6 %", "de peruanos de 15 años a más come 5 porciones diarias de frutas y verduras "
                                           "(INEI, 2026b)"),
                                ("33,0 %", "de la población no puede costear una dieta saludable (FAO et al., 2026)"),
                                ("67,2 %", "de limeños de 15 años a más tiene sobrepeso u obesidad (INEI, 2026b)")]):
        d.cifra(s, 48 + i * 200, 120, 180, n, e, TERRA if i == 1 else VERDE)
    d.caja(s, 660, 110, 252, 330, OSCURO)
    T(s, 680, 128, 212, 50, "Diagnóstico en la FIIS\r(pre-test, n = 40)", 15, MOSTAZA, True)
    for i, (k, nom) in enumerate([("Y1", "Consumo de alimentos recomendados"), ("Y2", "Moderación de no recomendados"),
                                  ("Y3", "Prácticas de alimentación")]):
        T(s, 680, 190 + i * 80, 212, 40, fmt(PRE[k]) + " / 100", 28, BLANCO, True, TIT)
        T(s, 680, 228 + i * 80, 212, 30, nom, 12, SALVIA)
    T(s, 48, 300, 580, 150, "En la FIIS, los estudiantes deciden qué comer en el momento, con un presupuesto fijo y "
                            "horarios que cambian. Cuando no alcanza el tiempo o el dinero, eligen lo más rápido: snacks, "
                            "bebidas azucaradas o comida rápida.", 16, TEXTO)

    # 3. Árbol de problemas
    s = d.slide(notas="Leer el problema central y señalar dos causas que la plataforma ataca directamente: no planificar "
                      "y no conocer el costo ni dónde comprar.")
    d.titulo(s, "Causas y efectos del problema")
    d.imagen(s, IMG / "arbol_problemas.png", 48, 95, 864, 420)

    # 4. Flujograma
    s = d.slide(notas="Comparar las dos secuencias: en la manual nada indica si se mejora; con la plataforma hay plan, "
                      "costo, lista de compras, recordatorios y un resumen semanal que ajusta el plan.")
    d.titulo(s, "Secuencia manual frente a secuencia con la plataforma")
    d.imagen(s, IMG / "flujograma.png", 48, 90, 864, 435)

    # 5. Alternativas
    s = d.slide(notas="La plataforma no reemplaza al nutricionista: lleva su criterio, a través de las guías del MINSA y "
                      "las Tablas del INS, a muchos estudiantes de forma continua.")
    d.titulo(s, "Alternativas de solución")
    d.tabla(s, 48, 100, 864, [
        ["Criterio", "Consejería presencial", "Charlas y material", "Apps comerciales", "Plataforma propuesta"],
        ["Plan concreto de la semana", "Sí", "No", "Parcial", "Sí, cada semana"],
        ["Precios de Lima y presupuesto", "No necesariamente", "No", "No", "Sí, precios del SISAP"],
        ["Indica dónde comprar", "No", "No", "No", "Sí"],
        ["Seguimiento entre sesiones", "No", "No", "Sí", "Sí, con recordatorios"],
        ["Costo para el estudiante", "Por consulta", "Gratuito", "Gratis con pagos", "Gratuito"],
        ["Criterio profesional", "Directo", "Directo", "Variable", "Guías MINSA, Tablas INS y cribado"],
    ], [196, 167, 167, 167, 167], 13, 46)

    # 6. Formulación
    s = d.slide(notas="Leer el problema general; los específicos cambian solo la dimensión de los hábitos.")
    d.titulo(s, "Problema, objetivo e hipótesis")
    vi = "la plataforma web de planificación de menús con optimización de costos"
    for i, (cab, txt) in enumerate([
            ("Problema general", f"¿De qué manera {vi} mejora los hábitos alimentarios de estudiantes de la FIIS-UNI, 2026?"),
            ("Objetivo general", f"Determinar de qué manera {vi} mejora los hábitos alimentarios de estudiantes de la "
                                 f"FIIS-UNI, 2026."),
            ("Hipótesis general", f"{vi[0].upper() + vi[1:]} mejora significativamente los hábitos alimentarios de "
                                  f"estudiantes de la FIIS-UNI, 2026.")]):
        d.tarjeta(s, 48 + i * 296, 100, 272, 250, cab, txt, tam=15)
    T(s, 48, 380, 864, 30, "Específicos: uno por cada dimensión de los hábitos", 16, VERDE, True)
    for i, t in enumerate(["Y1. Consumo de alimentos recomendados", "Y2. Moderación de alimentos no recomendados",
                           "Y3. Prácticas de alimentación"]):
        d.caja(s, 48 + i * 296, 420, 272, 56, OSCURO)
        T(s, 64 + i * 296, 420, 240, 56, t, 14, BLANCO, True, vcentro=True)

    # 7. Variables
    s = d.slide(notas="X son los componentes de la plataforma, medidos con su registro; F(x) es la relación entre el uso "
                      "de la plataforma y el cambio; Y son los hábitos, medidos con el cuestionario.")
    d.titulo(s, "Variables: componentes (X), relación F(x) y resultado (Y)")
    d.imagen(s, IMG / "modelo_xfy.png", 48, 95, 864, 330)
    T(s, 48, 440, 864, 70, "X1.1 planes que cumplen los requerimientos · X2.1 planes dentro del presupuesto · X3.1 "
                           "adherencia al plan · Y1.1, Y2.1 e Y3.1 puntajes de 0 a 100", 14, GRIS)

    # 8. Antecedentes
    s = d.slide(notas="Cuatro antecedentes y la brecha: nadie une el plan de costo mínimo con precios reales y el "
                      "seguimiento, ni hay estudios así con universitarios peruanos.")
    d.titulo(s, "Antecedentes")
    for i, (cab, txt) in enumerate([
            ("Zhou et al. (2026)", "46 estudios con universitarios: el 67 % de las intervenciones digitales tuvo "
                                   "efectos positivos, sobre todo en alimentación."),
            ("Vanwinkelen et al. (2026)", "Metaanálisis de 51 estudios: d = 0,33; mayor en adultos jóvenes (0,46) y "
                                          "con recordatorios (0,58)."),
            ("Atalaya y Mamani-Urrutia (2026)", "Perú: una app de nutrición subió la mediana de hábitos de 3,0 a 6,0 "
                                               "en 10 semanas (p < 0,01)."),
            ("Germino et al. (2023)", "Programación lineal con precios reales: dietas que cumplen los requerimientos "
                                      "por US$ 4 a 5 al día.")]):
        d.tarjeta(s, 48 + (i % 2) * 440, 95 + (i // 2) * 165, 424, 150, cab, txt, tam=15)
    d.caja(s, 48, 435, 864, 70, OSCURO)
    T(s, 68, 435, 824, 70, "Brecha: ningún estudio une el plan de costo mínimo con precios reales y el seguimiento "
                           "de la conducta, ni con universitarios peruanos.", 15, BLANCO, True, vcentro=True)

    # 9. Método
    s = d.slide(notas="Diseño pre-experimental: el mismo grupo antes y después de dos semanas. La muestra mínima de 34 "
                      "se calculó con G*Power; se convocó a 40.")
    d.titulo(s, "Método")
    for i, (cab, txt) in enumerate([
            ("Diseño", "Aplicada, explicativa, pre-experimental:\rG: O1 → X → O2"),
            ("Población y muestra", "1 949 estudiantes de la FIIS (DIRCE, 2026)\r40 participantes; mínimo 34 "
                                    "(G*Power, dz = 0,5)"),
            ("Instrumentos", "Cuestionario de hábitos: 16 ítems, 3 dimensiones\rRegistro del sistema (X)\rEscala SUS"),
            ("Validez y confiabilidad", "Juicio de una experta: V de Aiken 0,85 a 1,00\rAlfa de Cronbach: 0,830 (total)"),
            ("Análisis", "Shapiro-Wilk; t para muestras relacionadas o Wilcoxon; dz; Spearman para F(x)"),
            ("Fechas", "Pre-test: 26/11 · Uso: 27/11 al 9/12\rPost-test: 10/12/2026")]):
        d.tarjeta(s, 48 + (i % 3) * 296, 95 + (i // 3) * 210, 272, 195, cab, txt, tam=14)

    # 10. Scrum Solo
    s = d.slide(notas="Scrum Solo: una sola desarrolladora, sprints de una semana; 20 historias de usuario y 113 "
                      "pruebas automatizadas.")
    d.titulo(s, "Desarrollo con Scrum Solo")
    for i, (n, e) in enumerate([("6", "sprints de una semana"), ("20", "historias de usuario"),
                                ("99", "puntos de historia"), ("113", "pruebas automatizadas")]):
        d.cifra(s, 48 + i * 225, 105, 205, n, e)
    for i, (sp, txt) in enumerate([("0", "Alcance y entorno"), ("1", "Registro, cribado, meta y precios"),
                                   ("2", "Catálogo y costos"), ("3", "Plan y compras"),
                                   ("4", "Hábitos y recordatorios"), ("5", "Recalibración y datos")]):
        x = 48 + i * 146
        d.caja(s, x, 270, 132, 200, TINTE)
        d.caja(s, x + 44, 284, 44, 44, VERDE, 9)
        T(s, x + 44, 284, 44, 44, sp, 18, BLANCO, True, alin=2, vcentro=True)
        T(s, x + 10, 342, 112, 110, txt, 14, TEXTO, alin=2)

    # 11. Arquitectura
    s = d.slide(notas="Cliente web progresivo en React; servidor en FastAPI con el optimizador PuLP/CBC; PostgreSQL; "
                      "precios del SISAP cada día a las 7:00 desde una PC en Lima.")
    d.titulo(s, "Arquitectura de la plataforma")
    d.imagen(s, IMG / "arquitectura.png", 48, 90, 864, 430)

    # 12. Pantallas
    s = d.slide(notas="Mostrar el flujo: el plan del día con su costo, la lista de compras con el mercado sugerido y el "
                      "registro de un toque.")
    d.titulo(s, "La plataforma en el celular")
    for i, (img, cap) in enumerate([("05_plan.png", "Plan con energía y costo (X1, X2)"),
                                    ("08_compras.png", "Lista de compras y mercado (X2)"),
                                    ("09_hoy.png", "Registro de un toque (X3)")]):
        d.imagen(s, IMG / img, 120 + i * 260, 90, h=380)
        T(s, 80 + i * 260, 478, 250, 30, cap, 13, GRIS, alin=2)

    # 13. Resultado técnico
    s = d.slide(notas="Con precios reales de 2023, el plan optimizado cumplió los requerimientos todas las semanas y costó "
                      "30,5 % menos que un plan que no mira los precios.")
    d.titulo(s, "La optimización con precios reales funciona")
    d.imagen(s, IMG / "costo_alternativas.png", 48, 95, 590, 400)
    for i, (n, e, c) in enumerate([("S/ 10,05", "costo diario promedio del plan optimizado", VERDE),
                                   ("−30,5 %", "frente a un plan válido que no mira los precios", TERRA),
                                   ("52 de 52", "semanas cumpliendo los requerimientos", VERDE)]):
        d.cifra(s, 670, 100 + i * 135, 250, n, e, c)

    # 14. Resultados pre/post
    s = d.slide(notas="Puntajes de 0 a 100 antes y después (n = 40 emparejados): Y1 subió de 39,2 a 57,1 (+17,9), Y2 de 37,0 a 56,4 (+19,4) y Y3 de 44,7 a 66,4 (+21,7). Usabilidad SUS = 83,1.")
    d.titulo(s, "Hábitos antes y después de usar la plataforma")
    for i, (k, nom) in enumerate([("Y1", "Consumo de alimentos recomendados"), ("Y2", "Moderación de no recomendados"),
                                  ("Y3", "Prácticas de alimentación")]):
        y = 120 + i * 120
        T(s, 48, y, 260, 60, nom, 15, TEXTO, True, vcentro=True)
        for j, (val, col, et) in enumerate([(PRE[k], SALVIA, "Pre"), (POST[k], VERDE, "Post")]):
            yy = y + j * 32
            T(s, 320, yy, 40, 26, et, 12, GRIS, vcentro=True)
            if val is None:
                T(s, 370, yy, 460, 26, "[" + PEND + "]", 12, GRIS, cursiva=True, vcentro=True)
            else:
                d.caja(s, 370, yy + 3, 4.6 * val, 20, col, 1)
                T(s, 378 + 4.6 * val, yy, 70, 26, fmt(val), 14, TEXTO, True, vcentro=True)

    # 15. Hipótesis
    s = d.slide(notas="Las diferencias fueron normales (Shapiro-Wilk p ≥ 0,362), por lo que se aplicó t pareada: se rechaza H0 en las tres dimensiones (p < 0,001) y se acepta la hipótesis general. Adherencia media 64,6 %, correlacionada con la mejora (rho = 0,620; p < 0,001).")
    d.titulo(s, "Prueba de hipótesis")
    filas = [["Hipótesis", "Prueba", "Valor p", "Tamaño del efecto", "Decisión"]]
    for k, nom in [("HE1", "HE1 · Y1.1"), ("HE2", "HE2 · Y2.1"), ("HE3", "HE3 · Y3.1")]:
        r = PRUEBAS[k]
        filas.append([nom] + (list(r) if r else ["[" + PEND + "]", "", "", ""]))
    d.tabla(s, 48, 110, 864, filas, [180, 256, 140, 148, 140], 14, 50)
    T(s, 48, 350, 864, 60, "Criterio: se acepta la hipótesis si p < 0,05 y la diferencia media (post − pre) es "
                           "positiva. Normalidad con Shapiro-Wilk.", 15, GRIS)

    # 16. Conclusiones
    s = d.slide(notas="Resumir las cuatro conclusiones principales: mejora significativa en Y1, Y2 e Y3 (hipótesis general aceptada) y viabilidad de la optimización de costos.")
    d.titulo(s, "Conclusiones")
    for i, txt in enumerate([
            "Alimentos recomendados (Y1.1): subió de 39,2 a 57,1 puntos (+17,9; t(39) = 8,708; p < 0,001; dz = 1,38).",
            "Moderación de no recomendados (Y2.1): aumentó de 37,0 a 56,4 (+19,4; t(39) = 9,036; p < 0,001; dz = 1,43).",
            "Prácticas de alimentación (Y3.1): subió de 44,7 a 66,4 (+21,7; t(39) = 10,466; p < 0,001; dz = 1,65); hipótesis general aceptada (SUS = 83,1).",
            "Optimización de costos viable: en 2023 promedió S/ 10,05/día (−30,5 %) y en el estudio S/ 13,15/día con 100 % de planes válidos y dentro del presupuesto."]):
        d.caja(s, 48, 100 + i * 100, 50, 50, VERDE, 9)
        T(s, 48, 100 + i * 100, 50, 50, str(i + 1), 20, BLANCO, True, alin=2, vcentro=True)
        T(s, 116, 100 + i * 100, 796, 80, txt, 16, GRIS if txt.startswith("[") else TEXTO,
          cursiva=txt.startswith("["), vcentro=True)

    # 17. Recomendaciones
    s = d.slide(notas="Cerrar con lo que sigue: validación profesional, más tiempo y grupo control, y escalar.")
    d.titulo(s, "Recomendaciones")
    for i, (cab, txt) in enumerate([
            ("Validación profesional", "Que un nutricionista revise el catálogo y las reglas antes de abrir la "
                                       "plataforma a más estudiantes."),
            ("Estudio más largo", "Repetir con grupo control y al menos diez semanas, el tiempo para formar hábitos."),
            ("Precios del entorno", "Incluir comedores universitarios y menús cercanos a la UNI."),
            ("Escalar", "Ofrecerla a otras facultades y a los programas de bienestar universitario.")]):
        d.tarjeta(s, 48 + (i % 2) * 440, 100 + (i // 2) * 200, 424, 180, cab, txt, tam=16)

    # 18. Cierre
    s = d.slide(OSCURO, "Agradecer y abrir las preguntas.")
    T(s, 60, 190, 840, 80, "Gracias", 54, BLANCO, True, TIT, alin=2)
    T(s, 60, 290, 840, 40, "https://planalimentario.duckdns.org", 20, MOSTAZA, alin=2)
    T(s, 60, 340, 840, 40, "Milagros Valeria Fretel Calderon · FIIS-UNI", 16, SALVIA, alin=2)
    d.guardar()
    print("ok", SALIDA)


if __name__ == "__main__":
    main()

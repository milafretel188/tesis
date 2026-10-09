"""Genera tesis_avance.tex: copia de tesis.tex con lo posterior al diseño y lo pendiente comentado.

Ejecutar después de cada cambio en tesis.tex:  python generar_avance.py && latexmk -pdf tesis_avance.tex
"""
import pathlib

RAIZ = pathlib.Path(__file__).resolve().parent
lineas = (RAIZ / "tesis.tex").read_text(encoding="utf-8").split("\n")


def indice(texto, desde=0):
    for i in range(desde, len(lineas)):
        if texto in lineas[i]:
            return i
    raise ValueError(texto)


def comentar(inicio, fin, motivo):
    """Comenta las líneas [inicio, fin) y marca el bloque."""
    for i in range(inicio, fin):
        lineas[i] = "% " + lineas[i]
    lineas[inicio] = f"% >>> OMITIDO EN EL AVANCE: {motivo}\n" + lineas[inicio]
    lineas[fin - 1] = lineas[fin - 1] + "\n% <<< FIN DE LO OMITIDO"


# Se calculan los cortes antes de modificar, de atrás hacia adelante para no mover los índices.
cortes = []
a5 = indice(r"\subsubsection*{5.2 Casos de prueba}")
fin_a5 = indice(r"\section*{Anexo 4: Instrumentos de medición}") - 2  # deja «% ====» y \clearpage
cortes.append((a5, fin_a5, "resultados de las pruebas del software (casos de prueba ejecutados, verificación de planes y evaluación de los RNF)."))
cap5 = indice(r"\chapter{Análisis y discusión de resultados}")
refs = indice(r"\capitulosinnumero{Referencias bibliográficas}")
cortes.append((cap5, refs, "Capítulos V y VI (resultados, discusión, conclusiones y recomendaciones); se completan tras la intervención."))
ejec = indice(r"\section{Ejecución de los sprints}")
gest = indice(r"\section{Gestión del proyecto y riesgos}")
cortes.append((ejec, gest, "ejecución de los sprints (resultado de la implementación del código)."))
for inicio, fin, motivo in sorted(cortes, reverse=True):
    comentar(inicio, fin, motivo)

texto = "\n".join(lineas)
frase = (" La integración continua ejecuta en cada cambio 127 pruebas automatizadas: 110 del servidor, 6 del extractor "
         "de precios y 11 del análisis de datos del estudio, además de la compilación de la aplicación.")
assert texto.count(frase) == 1
texto = texto.replace(frase, "\n% [OMITIDO EN EL AVANCE: resultado de la implementación]" + frase + "\n")


# --- Versión limpia: se comenta lo que aún falta completar ---------------------------------------------
lineas = texto.split("\n")


def comentar_bloque(inicio, fin):
    """Comenta las líneas [inicio, fin] (ambas incluidas) que no lo estén ya."""
    for i in range(inicio, fin + 1):
        if not lineas[i].lstrip().startswith("%"):
            lineas[i] = "% " + lineas[i]


def reemplazar(viejo, nuevo):
    global lineas
    t = "\n".join(lineas)
    assert t.count(viejo) == 1, viejo[:60]
    lineas = t.replace(viejo, nuevo).split("\n")


# Portada: logo real y sin los datos que faltan (ORCID y asesores)
reemplazar("  % Reemplazar por el logo oficial:\n  % \\includegraphics[width=4.5cm]{logo_uni.png}\\par\n"
           "  \\fbox{\\parbox[c][4.5cm][c]{4.5cm}{\\centering Logo UNI}}\\par",
           "  \\includegraphics[width=4.5cm]{img/logo_uni.png}\\par")
autor = indice("  Milagros Valeria Fretel Calderon\\par")
comentar_bloque(autor + 1, indice("  \\vfill", autor) - 1)
# Dedicatoria y agradecimientos (vacíos), resumen y abstract (se redactan al final)
comentar_bloque(indice("%  DEDICATORIA") - 1, indice("\\noindent Keywords"))
# Comparación con las aplicaciones existentes: está por verificar
reemplazar("limitaciones para el adulto limeño con exceso de peso, que se resumen en la Tabla~\\ref{tab:benchmark}:",
           "limitaciones para el adulto limeño con exceso de peso:")
reemplazar(" (Tabla~\\ref{tab:benchmark})", "")
caption = indice("\\caption{Comparación preliminar de soluciones existentes")
inicio = max(i for i in range(caption) if lineas[i] == "\\begingroup")
comentar_bloque(inicio, indice("[v] = por verificar", caption))
comentar_bloque(indice("\\textbf{Revisión ética.} \\pendiente"), indice("\\textbf{Revisión ética.} \\pendiente"))
# Ficha antropométrica: casillas en blanco en lugar de «[ ]»
for i, l in enumerate(lineas):
    if "[ ]" in l and not l.lstrip().startswith("%"):
        lineas[i] = l.replace("[ ]", "\\rule{1.5cm}{0.4pt}")


def sin_pendientes(linea):
    """Pasa cada \\pendiente{...} de la línea a un comentario, sin cortar el párrafo ni la celda."""
    desde = 0
    while (k := linea.find("\\pendiente{", desde)) >= 0:
        nivel, j = 0, k + len("\\pendiente")
        while True:
            nivel += {"{": 1, "}": -1}.get(linea[j], 0)
            if nivel == 0:
                break
            j += 1
        antes, marca, despues = linea[:k], linea[k:j + 1], linea[j + 1:]
        if not antes.strip() and not despues.strip():
            return "% " + linea
        linea = f"{antes}%\n% {marca}\n{despues}"
        desde = len(antes) + len(marca) + 4  # sigue después del comentario recién creado
    return linea


lineas = [l if l.lstrip().startswith("%") else sin_pendientes(l) for l in lineas]
texto = "\n".join(lineas)
assert not any("\\pendiente{" in l and not l.lstrip().startswith("%") for l in texto.split("\n"))

cabecera = r"""% =====================================================================
%  AVANCE DE TESIS — Capítulos I a IV
%  Se comentan (sin borrarse) los resultados de la implementación y del
%  trabajo de campo y lo que aún está por completar.
%  Compilar: latexmk -pdf tesis_avance.tex
% =====================================================================
"""
(RAIZ / "tesis_avance.tex").write_text(cabecera + texto, encoding="utf-8")
print("ok", sum(1 for l in texto.split("\n") if l.startswith("% ")), "líneas comentadas")

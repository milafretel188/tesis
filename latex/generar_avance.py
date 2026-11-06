"""Genera versiones limpias de tesis.tex, con lo pendiente comentado (sin borrarlo).

  python generar_avance.py              -> tesis_avance.tex: Capítulos I a IV (sin V y VI ni resumen)
  python generar_avance.py --entregable -> tesis_entregable.tex: documento completo, con resultados,
                                           discusión, conclusiones, resumen y abstract

Ejecutar después de cada cambio en tesis.tex y compilar con latexmk -pdf <archivo>.tex
"""
import pathlib
import sys

RAIZ = pathlib.Path(__file__).resolve().parent
ENTREGABLE = "--entregable" in sys.argv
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
    lineas[inicio] = f"% >>> OMITIDO: {motivo}\n" + lineas[inicio]
    lineas[fin - 1] = lineas[fin - 1] + "\n% <<< FIN DE LO OMITIDO"


# En el avance, el Capítulo IV va completo y se omiten los Capítulos V y VI, que dependen del trabajo de campo.
if not ENTREGABLE:
    cap5 = indice(r"\chapter{Resultados}")
    refs = indice(r"\capitulosinnumero{Referencias bibliográficas}")
    comentar(cap5, refs, "Capítulos V y VI (resultados, discusión, conclusiones y recomendaciones); se completan tras la intervención.")
texto = "\n".join(lineas)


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


# Portada: sin los datos que faltan (ORCID y asesores)
autor = indice("  Milagros Valeria Fretel Calderon\\par")
comentar_bloque(autor + 1, indice("  \\vfill", autor) - 1)
# Dedicatoria y agradecimientos (vacíos); en el avance, también el resumen y el abstract
if ENTREGABLE:
    comentar_bloque(indice("%  DEDICATORIA") - 1, indice("%  RESUMEN") - 2)
else:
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

if ENTREGABLE:
    cabecera = r"""% =====================================================================
%  ENTREGABLE — documento completo (Capítulos I a VI, conclusiones,
%  recomendaciones, resumen y abstract)
%  Se comenta (sin borrarse) lo que aún está por completar.
%  Compilar: latexmk -pdf tesis_entregable.tex
% =====================================================================
"""
    salida = "tesis_entregable.tex"
else:
    cabecera = r"""% =====================================================================
%  AVANCE DE TESIS — Capítulos I a IV
%  Se comentan (sin borrarse) los resultados del trabajo de campo
%  (Capítulos V y VI) y lo que aún está por completar.
%  Compilar: latexmk -pdf tesis_avance.tex
% =====================================================================
"""
    salida = "tesis_avance.tex"
(RAIZ / salida).write_text(cabecera + texto, encoding="utf-8")
print("ok", salida, sum(1 for l in texto.split("\n") if l.startswith("% ")), "líneas comentadas")

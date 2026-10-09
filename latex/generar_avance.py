"""Genera tesis_avance.tex: copia de tesis.tex con lo posterior al diseño comentado.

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

cabecera = r"""% =====================================================================
%  AVANCE DE TESIS — hasta el Capítulo IV, antes de la implementación
%  Copia de tesis.tex. Se comentó (no se borró) lo que corresponde a la
%  implementación del código y a los resultados: buscar «OMITIDO EN EL AVANCE».
%  Se conservan el diseño (requisitos, casos de uso, arquitectura,
%  componentes, despliegue, modelo de datos, secuencias) y las pantallas
%  del Anexo 5 como prototipo de la interfaz.
%  Compilar: latexmk -pdf tesis_avance.tex
% =====================================================================
"""
(RAIZ / "tesis_avance.tex").write_text(cabecera + texto, encoding="utf-8")
print("ok", sum(1 for l in texto.split("\n") if l.startswith("% ")), "líneas comentadas")

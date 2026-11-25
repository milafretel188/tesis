"""Convierte las figuras TikZ en imágenes PNG para la versión en Word de la tesis.

- Figuras que siguen vigentes en latex/tesis.tex: se buscan por el texto de su \\caption.
- Figuras nuevas: un archivo .tex por figura en docs/tesis_final/figuras/ (solo el entorno tikzpicture).

    python docs/tesis_final/figuras.py

Requiere pdflatex (MiKTeX) y pdftoppm. Las imágenes quedan en docs/tesis_final/img/.
"""
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
TEX = RAIZ / "latex" / "tesis.tex"
AQUI = Path(__file__).resolve().parent
NUEVAS = AQUI / "figuras"
IMG = AQUI / "img"
MIKTEX = Path.home() / "AppData/Local/Programs/MiKTeX/miktex/bin/x64"
PDFLATEX = shutil.which("pdflatex") or str(MIKTEX / "pdflatex.exe")
PDFTOPPM = shutil.which("pdftoppm") or str(MIKTEX / "pdftoppm.exe")

DE_LA_TESIS = {  # nombre de la imagen: texto del caption en latex/tesis.tex
    "scrum_solo": "Proceso de Scrum Solo.",
    "arquitectura": "Arquitectura general de la plataforma.",
    "componentes": "Diagrama de componentes de la plataforma.",
    "despliegue": "Diagrama de despliegue de la plataforma.",
    "casos_uso": "Diagrama de casos de uso de la plataforma.",
    "entidad_relacion": "Diagrama entidad-relación de la base de datos de la plataforma.",
    "secuencia_precios": "Diagrama de secuencia de la extracción diaria de precios (HU05 y HU07).",
    "secuencia_plan": "Diagrama de secuencia de la generación del plan semanal con recalibración (HU09, HU16 y HU17).",
    "secuencia_recordatorio": "Diagrama de secuencia de un recordatorio y del registro de un toque (HU12 a HU15).",
}


def preambulo() -> str:
    """Paquetes, estilos y comandos de los diagramas, tomados de la tesis."""
    lineas = TEX.read_text(encoding="utf-8").split("\n")
    ini = next(i for i, l in enumerate(lineas) if l.startswith("\\usepackage{amsmath}"))
    fin = next(i for i, l in enumerate(lineas) if l.startswith("\\definecolor{general}"))
    bloque = "\n".join(l for l in lineas[ini:fin + 1]
                       if not re.match(r"\\usepackage(\[[^]]*\])?\{(longtable|needspace|float|afterpage|pdflscape|"
                                       r"subcaption|caption)\}", l))
    return ("\\documentclass[border=6pt]{standalone}\n\\usepackage[utf8]{inputenc}\n\\usepackage[T1]{fontenc}\n"
            "\\usepackage[spanish,es-nodecimaldot]{babel}\n\\usepackage{helvet}\n"
            "\\renewcommand{\\familydefault}{\\sfdefault}\n" + bloque + "\n")


def tikz_de_la_tesis(caption: str) -> str:
    s = TEX.read_text(encoding="utf-8")
    k = s.index("\\caption{" + caption + "}")
    ini = s.rfind("\\begin{figure}", 0, k)
    fin = s.index("\\end{figure}", k)
    fig = s[ini:fin]
    m = re.search(r"\\begin\{tikzpicture\}.*\\end\{tikzpicture\}", fig, flags=re.S)
    assert m, caption
    return m.group(0)


def compilar(nombre: str, cuerpo: str, pre: str) -> Path:
    with tempfile.TemporaryDirectory() as tmp:
        src = Path(tmp) / f"{nombre}.tex"
        src.write_text(pre + "\\begin{document}\n" + cuerpo + "\n\\end{document}\n", encoding="utf-8")
        r = subprocess.run([PDFLATEX, "-interaction=nonstopmode", "-halt-on-error", src.name], cwd=tmp,
                           capture_output=True, text=True, encoding="utf-8", errors="replace")
        pdf = src.with_suffix(".pdf")
        if not pdf.exists():
            raise RuntimeError(f"{nombre}: {r.stdout[-1500:]}")
        destino = IMG / nombre
        subprocess.run([PDFTOPPM, "-r", "220", "-png", "-singlefile", str(pdf), str(destino)], check=True)
        return destino.with_suffix(".png")


def main() -> None:
    IMG.mkdir(exist_ok=True)
    pre = preambulo()
    for nombre, caption in DE_LA_TESIS.items():
        print("tesis ", compilar(nombre, tikz_de_la_tesis(caption), pre).name)
    for f in sorted(NUEVAS.glob("*.tex")):
        print("nueva ", compilar(f.stem, f.read_text(encoding="utf-8"), pre).name)
    pantallas = RAIZ / "latex" / "img" / "pantallas"
    for p in pantallas.glob("*.png"):
        shutil.copy(p, IMG / p.name)
    shutil.copy(RAIZ / "latex" / "img" / "logo_uni.png", IMG / "logo_uni.png")


if __name__ == "__main__":
    main()

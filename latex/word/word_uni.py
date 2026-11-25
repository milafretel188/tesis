"""Herramientas para entregar en Word con el formato del índice oficial (Arial 11, A4, márgenes de 3,0 cm a la
izquierda y 2,5 cm en los demás lados).

- referencia(destino, interlineado): crea la plantilla de estilos que usa pandoc (--reference-doc).
  interlineado 2.0 para la tesis (interlineado doble) y 1.15 para documentos de apoyo.
- a_docx(md_o_tex, destino, interlineado): convierte con pandoc usando esa plantilla.
- a_pdf(docx, pdf): exporta a PDF con Microsoft Word (mismo aspecto que el .docx).

    python latex/word/word_uni.py entrada.md salida.docx [1.15|2.0] [--grilla] [--pdf]
"""
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

PANDOC = shutil.which("pandoc") or str(Path.home() / "AppData/Local/Pandoc/pandoc.exe")
CM = 567  # twips por centímetro (aprox.)
ARIAL = '<w:rFonts w:ascii="Arial" w:hAnsi="Arial" w:eastAsia="Arial" w:cs="Arial" />'


GRILLA = ("<w:tblBorders>" + "".join(f'<w:{b} w:val="single" w:sz="4" w:space="0" w:color="000000" />'
                                    for b in ("top", "left", "bottom", "right", "insideH", "insideV"))
          + "</w:tblBorders>")
APA = ('<w:tblBorders><w:top w:val="single" w:sz="8" w:space="0" w:color="000000" />'
       '<w:bottom w:val="single" w:sz="8" w:space="0" w:color="000000" /></w:tblBorders>')


def _parrafo(sid, nombre, ppr="", rpr="", base="Normal"):
    return (f'<w:style w:type="paragraph" w:customStyle="1" w:styleId="{sid}"><w:name w:val="{nombre}" />'
            f'<w:basedOn w:val="{base}" /><w:qFormat /><w:pPr>{ppr}</w:pPr><w:rPr>{rpr}</w:rPr></w:style>')


SIMPLE = '<w:spacing w:before="0" w:after="0" w:line="240" w:lineRule="auto" />'
# Estilos propios de la tesis (pandoc los usa con ::: {custom-style="..."} y [texto]{custom-style="..."})
ESTILOS_TESIS = (
    _parrafo("Portada", "Portada", '<w:spacing w:before="0" w:after="120" w:line="276" w:lineRule="auto" /><w:jc w:val="center" />')
    + _parrafo("Centrado", "Centrado", '<w:keepNext /><w:jc w:val="center" />')
    + _parrafo("Nota", "Nota", '<w:spacing w:before="60" w:after="240" w:line="240" w:lineRule="auto" />',
               '<w:sz w:val="20" /><w:szCs w:val="20" />')
    + _parrafo("Referencia", "Referencia", '<w:spacing w:after="0" /><w:ind w:left="709" w:hanging="709" />')
    + _parrafo("Derecha", "Derecha", '<w:jc w:val="right" />')
    + '<w:style w:type="character" w:customStyle="1" w:styleId="Pendiente"><w:name w:val="Pendiente" />'
      '<w:rPr><w:color w:val="404040" /><w:shd w:val="clear" w:color="auto" w:fill="D9D9D9" /></w:rPr></w:style>'
)


def _estilos(xml: str, interlineado: float, bordes: str = "apa") -> str:
    xml = re.sub(r"<w:rFonts(?![^>]*Consolas)[^>]*/>", ARIAL, xml, flags=re.S)
    xml = re.sub(r'<w:color w:val="[0-9A-F]{6}"[^>]*/>', '<w:color w:val="000000" />', xml, flags=re.S)
    xml = re.sub(r'<w:lang [^>]*/>', '<w:lang w:val="es-PE" w:eastAsia="es-PE" w:bidi="ar-SA" />', xml)
    linea = round(240 * interlineado)
    despues = 0 if interlineado >= 2 else 120
    xml = xml.replace('<w:spacing w:after="200" />',
                      f'<w:spacing w:after="{despues}" w:line="{linea}" w:lineRule="auto" />', 1)

    def tamano(m):  # 11 pt en todo, 12 pt en el título y en los capítulos
        bloque = m.group(0)
        sid = re.search(r'w:styleId="([^"]+)"', bloque).group(1)
        pt = 24 if sid in ("Title", "Heading1") else 22
        bloque = re.sub(r'<w:sz w:val="\d+"\s*/>', f'<w:sz w:val="{pt}" />', bloque)
        bloque = re.sub(r'<w:szCs w:val="\d+"\s*/>', f'<w:szCs w:val="{pt}" />', bloque)
        if sid.startswith("Heading") or sid == "Title":
            bloque = bloque.replace("<w:i />", "")  # títulos sin cursiva, en negrita
            bloque = bloque.replace("<w:rPr>", "<w:rPr><w:b /><w:bCs />", 1)
        if sid == "Heading1":  # capítulos centrados y en página nueva
            # orden del esquema dentro de pPr: keepNext, keepLines, pageBreakBefore, ..., spacing, ..., jc, ..., outlineLvl
            bloque = bloque.replace("<w:keepLines />", "<w:keepLines /><w:pageBreakBefore />", 1)
            bloque = bloque.replace("<w:outlineLvl", '<w:jc w:val="center" /><w:outlineLvl', 1)
        if sid in ("Caption", "TableCaption", "ImageCaption"):  # «Tabla n. Título» sobre la tabla o la figura
            bloque = re.sub(r"<w:i\s*/>|<w:iCs\s*/>", "", bloque)
            bloque = re.sub(r"<w:pPr>.*?</w:pPr>|<w:pPr\s*/>", "", bloque, flags=re.S)
            ppr = ('<w:pPr><w:keepNext /><w:spacing w:before="240" w:after="120" w:line="240" w:lineRule="auto" />'
                   '<w:jc w:val="left" /></w:pPr>')
            # el esquema exige pPr después de name/basedOn/link/qFormat y antes de rPr
            bloque = (bloque.replace("<w:rPr>", ppr + "<w:rPr>", 1) if "<w:rPr>" in bloque
                      else bloque.replace("</w:style>", ppr + "</w:style>", 1))
            if sid == "Caption":
                bloque = bloque.replace("<w:rPr>", "<w:rPr><w:b /><w:bCs />", 1)
        if sid == "BodyText" and interlineado >= 2:  # párrafos justificados, sin espacio extra (interlineado doble)
            bloque = re.sub(r"<w:spacing [^>]*/>", '<w:spacing w:before="0" w:after="0" />', bloque)
            bloque = bloque.replace("</w:pPr>", '<w:jc w:val="both" /></w:pPr>', 1)
        if sid == "Compact":  # texto de las tablas a espacio simple y 10 pt
            bloque = re.sub(r"<w:spacing [^>]*/>", SIMPLE, bloque)
            bloque = bloque.replace("</w:pPr>", '</w:pPr><w:rPr><w:sz w:val="20" /><w:szCs w:val="20" /></w:rPr>', 1)                 if "<w:rPr>" not in bloque else bloque
        if sid == "Table":
            bloque = bloque.replace('<w:tblInd w:w="0" w:type="dxa" />',
                                    '<w:tblInd w:w="0" w:type="dxa" />' + (GRILLA if bordes == "grilla" else APA))
            bloque = bloque.replace('<w:bottom w:val="single"/>',
                                    '<w:bottom w:val="single" w:sz="4" w:space="0" w:color="000000" />')
        return bloque

    xml = re.sub(r"<w:style [^>]*>.*?</w:style>", tamano, xml, flags=re.S)
    xml = xml.replace("</w:styles>", ESTILOS_TESIS + "</w:styles>")
    # en rPr, el esquema pide rFonts antes de b/bCs
    xml = re.sub(r"<w:rPr><w:b /><w:bCs />(\s*)(<w:rFonts[^>]*/>)", r"<w:rPr>\1\2<w:b /><w:bCs />", xml)
    return xml.replace('<w:sz w:val="24" />\n        <w:szCs w:val="24" />',
                       '<w:sz w:val="22" />\n        <w:szCs w:val="22" />', 1)


def referencia(destino: Path, interlineado: float = 2.0, bordes: str = "apa") -> Path:
    destino = Path(destino)
    with tempfile.TemporaryDirectory() as tmp:
        base = Path(tmp) / "base.docx"
        with open(base, "wb") as f:
            subprocess.run([PANDOC, "--print-default-data-file", "reference.docx"], stdout=f, check=True)
        with zipfile.ZipFile(base) as zin, zipfile.ZipFile(destino, "w", zipfile.ZIP_DEFLATED) as zout:
            for item in zin.infolist():
                datos = zin.read(item.filename)
                if item.filename == "word/styles.xml":
                    datos = _estilos(datos.decode("utf-8"), interlineado, bordes).encode("utf-8")
                elif item.filename == "word/document.xml":
                    d = datos.decode("utf-8")
                    pagina = (f'<w:pgSz w:w="11906" w:h="16838" />'
                              f'<w:pgMar w:top="{round(2.5 * CM)}" w:right="{round(2.5 * CM)}" '
                              f'w:bottom="{round(2.5 * CM)}" w:left="{round(3.0 * CM)}" w:header="709" '
                              f'w:footer="709" w:gutter="0" />')
                    d = d.replace("</w:sectPr>", pagina + "</w:sectPr>", 1)  # después de footnotePr, como pide el esquema
                    datos = d.encode("utf-8")
                elif item.filename == "word/theme/theme1.xml":
                    d = datos.decode("utf-8")
                    d = re.sub(r'(<a:(?:major|minor)Font>\s*<a:latin typeface=")[^"]*"', r'\1Arial"', d)
                    datos = d.encode("utf-8")
                zout.writestr(item, datos)
    return destino


def a_docx(entrada: Path, destino: Path, interlineado: float = 2.0, bordes: str = "apa", extra=()) -> Path:
    entrada, destino = Path(entrada), Path(destino)
    with tempfile.TemporaryDirectory() as tmp:
        ref = referencia(Path(tmp) / "ref.docx", interlineado, bordes)
        subprocess.run([PANDOC, str(entrada), "-o", str(destino), f"--reference-doc={ref}",
                        f"--resource-path={entrada.parent}", *extra], check=True)
    return destino


def actualizar_y_pdf(docx: Path, pdf: Path | None = None) -> None:
    """Abre el .docx en Word, actualiza los índices (contenido, tablas, figuras), guarda y exporta a PDF."""
    import pythoncom
    import win32com.client
    pythoncom.CoInitialize()
    word = win32com.client.DispatchEx("Word.Application")
    word.Visible = False
    word.DisplayAlerts = 0
    try:
        doc = word.Documents.Open(str(Path(docx).resolve()), AddToRecentFiles=False)
        for i in range(1, doc.TablesOfContents.Count + 1):
            doc.TablesOfContents(i).Update()
        doc.Fields.Update()
        for i in range(1, doc.TablesOfContents.Count + 1):  # los números de página cambian tras actualizar
            doc.TablesOfContents(i).UpdatePageNumbers()
        doc.Save()
        if pdf:
            doc.ExportAsFixedFormat(str(Path(pdf).resolve()), 17)
        doc.Close(False)
    finally:
        word.Quit()


def a_pdf(docx: Path, pdf: Path) -> Path:
    import pythoncom
    import win32com.client
    pythoncom.CoInitialize()
    word = win32com.client.DispatchEx("Word.Application")
    word.Visible = False
    word.DisplayAlerts = 0
    try:
        doc = word.Documents.Open(str(Path(docx).resolve()), ReadOnly=True, AddToRecentFiles=False)
        doc.ExportAsFixedFormat(str(Path(pdf).resolve()), 17)  # 17 = PDF
        doc.Close(False)
    finally:
        word.Quit()
    return Path(pdf)


if __name__ == "__main__":
    ent, sal = Path(sys.argv[1]), Path(sys.argv[2])
    inter = float(sys.argv[3]) if len(sys.argv) > 3 and not sys.argv[3].startswith("--") else 2.0
    a_docx(ent, sal, inter, "grilla" if "--grilla" in sys.argv else "apa")
    if "--pdf" in sys.argv:
        a_pdf(sal, sal.with_suffix(".pdf"))
    print("ok", sal)

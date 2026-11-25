"""Arma la versión final de la tesis en Word (y PDF) a partir de los capítulos en Markdown.

    python docs/tesis_final/construir.py [--sin-pdf]

Pasos: une los capítulos (orden de CAPITULOS), numera tablas y figuras, agrega las referencias citadas (las de
latex/tesis.tex más referencias_nuevas.md), convierte con pandoc usando la plantilla del índice oficial
(latex/word/word_uni.py), agrega la numeración de páginas (romanos en las páginas preliminares, arábigos desde la
Introducción) y, con Microsoft Word, actualiza los índices y exporta el PDF.

Convenciones en los .md:
  {{T:clave}} / {{F:clave}}   en el título de una tabla o figura: se reemplaza por su número
  {{ref T:clave}}             en el texto: «Tabla n» (o «Figura n» con F:)
  [texto]{custom-style="Pendiente"}   lo que falta completar (resaltado en gris)
"""
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parents[1]
sys.path.insert(0, str(RAIZ / "latex" / "word"))
import word_uni  # noqa: E402

CAPITULOS = ["00_preliminares.md", "01_capitulo_I.md", "02_capitulo_II.md", "03_capitulo_III.md",
             "04_capitulo_IV.md", "05_capitulo_V.md", "06_conclusiones.md", "07_referencias.md",
             "08_anexos.md"]
SALIDA = RAIZ / "entregas" / "version_final"
NOMBRE = "Fretel_Calderon_Milagros_versionFinal"

ALIAS = {  # autor corporativo en la lista -> cómo se cita en el texto
    "Instituto Nacional de Estadística e Informática": "INEI",
    "Ministerio de Salud": "MINSA",
    "Instituto Nacional de Salud": "INS",
    "World Health Organization": "WHO",
    "Food and Agriculture Organization of the United Nations": "FAO",
    "Programa Mundial de Alimentos": "PMA",
    "World Wide Web Consortium": "W3C",
    "International Organization for Standardization": "ISO",
    "Ministerio de Desarrollo Agrario y Riego": "MIDAGRI",
    "Congreso de la República del Perú": "Congreso de la República",
    "Institute of Medicine": "Institute of Medicine",
}


# --------------------------------------------------------------------------------------------- numeración
def numerar(texto: str) -> str:
    numeros = {}
    for tipo in ("T", "F"):
        for i, clave in enumerate(dict.fromkeys(re.findall(r"\{\{" + tipo + r":([\w-]+)\}\}", texto)), 1):
            numeros[f"{tipo}:{clave}"] = i
    faltan = sorted(set(re.findall(r"\{\{ref ([TF]:[\w-]+)\}\}", texto)) - set(numeros))
    if faltan:
        raise SystemExit(f"Referencias a tablas o figuras inexistentes: {faltan}")
    texto = re.sub(r"\{\{([TF]:[\w-]+)\}\}", lambda m: str(numeros[m.group(1)]), texto)
    # en el texto se escribe «la Tabla {{ref T:clave}}»: la marca se reemplaza solo por el número
    return re.sub(r"\{\{ref ([TF]):([\w-]+)\}\}", lambda m: str(numeros[m.group(1) + ':' + m.group(2)]),
                  texto)


# --------------------------------------------------------------------------------------------- referencias
def referencias_de_la_tesis() -> list[str]:
    s = (RAIZ / "latex" / "tesis.tex").read_text(encoding="utf-8")
    bloque = s[s.index("\\begin{referenciasapa}") + len("\\begin{referenciasapa}"):s.index("\\end{referenciasapa}")]
    with tempfile.TemporaryDirectory() as tmp:
        src = Path(tmp) / "r.tex"
        src.write_text(bloque, encoding="utf-8")
        md = subprocess.run([word_uni.PANDOC, "-f", "latex", "-t", "markdown", "--wrap=none", str(src)],
                            capture_output=True, text=True, encoding="utf-8", check=True).stdout
    return [p.strip() for p in md.split("\n\n") if p.strip()]


def clave(ref: str) -> tuple[list[str], str]:
    """(formas de citar el primer autor, año) de una entrada APA."""
    m = re.search(r"\((\d{4}[a-z]?|s\. f\.)[^)]*\)", ref)
    anio = m.group(1) if m else ""
    autor = ref[:m.start()].strip() if m else ref
    formas = [a for nombre, a in ALIAS.items() if autor.startswith(nombre)]
    formas += [nombre for nombre in ALIAS if autor.startswith(nombre)]
    if not formas:
        formas = [autor.split(",")[0].strip().rstrip(".")]
    return formas, anio


def citada(ref: str, cuerpo: str) -> bool:
    """La entrada se cita si aparece como «Autor, año», «Autor (año)», «Autor et al., año», «Autor y Otro (año)»
    o «Nombre [SIGLA], año»; el apellido debe empezar en un límite de palabra (evita que «Li» coincida con «Lima»)."""
    formas, anio = clave(ref)
    for f in formas:
        patron = (r"(?<![\wÁÉÍÓÚáéíóúñ])" + re.escape(f) + r"(?: et al\.)?(?: y [^,()\[\]]{1,60}?)?"
                  r"(?: \[[^\]]+\])?(?:, | \()" + re.escape(anio))
        if re.search(patron, cuerpo):
            return True
    return False


def bloque_referencias(cuerpo: str) -> str:
    nuevas = (AQUI / "referencias_nuevas.md").read_text(encoding="utf-8")
    entradas = referencias_de_la_tesis() + [p.strip() for p in nuevas.split("\n\n") if p.strip() and
                                             not p.startswith("<!--")]
    usadas = sorted({r for r in entradas if citada(r, cuerpo)},
                    key=lambda r: re.sub(r"[^a-z0-9 ]", "", r.lower().replace("á", "a").replace("é", "e")
                                         .replace("í", "i").replace("ó", "o").replace("ú", "u")))
    sin_usar = [clave(r)[0][0] + " " + clave(r)[1] for r in entradas if r not in usadas]
    print(f"referencias: {len(usadas)} citadas; no citadas (omitidas): {len(sin_usar)}")
    # citas del texto sin entrada en la lista
    citas = set(re.findall(r"([A-ZÁÉÍÓÚ][\w'-]+(?: [A-Z][\w'-]+)?)(?: et al\.)?(?:,| y [A-ZÁÉÍÓÚ][\w'-]+,?) "
                           r"\(?(\d{4}[a-z]?)\)?", cuerpo))
    faltan = sorted(f"{a} {y}" for a, y in citas
                    if not any(a.split()[0] in r[:120] and y in r[:250] for r in usadas)
                    and a not in ("Tabla", "Figura", "Anexo", "Ley", "Lima", "Perú"))
    if faltan:
        print("posibles citas sin referencia:", faltan)
    return "\n\n".join(f'::: {{custom-style="Referencia"}}\n{r}\n:::' for r in usadas)


# --------------------------------------------------------------------------------------------- docx
PIE = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
       '<w:ftr xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" '
       'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">'
       '<w:p><w:pPr><w:jc w:val="right" /></w:pPr>'
       '<w:r><w:fldChar w:fldCharType="begin" /></w:r><w:r><w:instrText xml:space="preserve"> PAGE </w:instrText></w:r>'
       '<w:r><w:fldChar w:fldCharType="separate" /></w:r><w:r><w:t>1</w:t></w:r>'
       '<w:r><w:fldChar w:fldCharType="end" /></w:r></w:p></w:ftr>')


def campos_seq(d: str) -> str:
    """«Tabla 3. Título» -> «Tabla {SEQ Tabla}. Título»: Word numera las tablas y figuras y arma sus listas
    (TOC \\c "Tabla" / \\c "Figura") aunque la autora agregue o quite tablas."""
    patron = re.compile(r'(<w:pStyle w:val="(?:TableCaption|ImageCaption)"\s*/>\s*</w:pPr>\s*)'
                        r'<w:r>\s*<w:t(?: xml:space="preserve")?>(Tabla|Figura) (\d+)\.(.*?)</w:t>\s*</w:r>', re.S)

    def campo(m):
        etiqueta, numero, resto = m.group(2), m.group(3), m.group(4)
        return (m.group(1)
                + f'<w:r><w:t xml:space="preserve">{etiqueta} </w:t></w:r>'
                + '<w:r><w:fldChar w:fldCharType="begin" /></w:r>'
                + f'<w:r><w:instrText xml:space="preserve"> SEQ {etiqueta} \\* ARABIC </w:instrText></w:r>'
                + '<w:r><w:fldChar w:fldCharType="separate" /></w:r>'
                + f'<w:r><w:t>{numero}</w:t></w:r>'
                + '<w:r><w:fldChar w:fldCharType="end" /></w:r>'
                + f'<w:r><w:t xml:space="preserve">.{resto}</w:t></w:r>')

    d, n = patron.subn(campo, d)
    print("títulos de tablas y figuras con numeración automática:", n)
    return d


def paginar(docx: Path) -> None:
    """Pie de página con el número; romanos hasta el salto de sección y arábigos desde la Introducción."""
    tmp = docx.with_suffix(".tmp.docx")
    with zipfile.ZipFile(docx) as zin, zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as zout:
        for item in zin.infolist():
            datos = zin.read(item.filename)
            if item.filename == "word/document.xml":
                d = datos.decode("utf-8")
                ref = '<w:footerReference w:type="default" r:id="rIdPie1" />'
                d = d.replace("<w:sectPr>", "<w:sectPr>" + ref)
                d = re.sub(r"<w:sectPr ([^>]*)>", r"<w:sectPr \1>" + ref, d)
                # la sección que sigue a las páginas preliminares (desde la Introducción) empieza en 1 con números
                # arábigos; las secciones siguientes (p. ej., las páginas horizontales de los anexos) continúan
                inicios = [m.start() for m in re.finditer(r"<w:sectPr", d)]
                romano = next(i for i, k in enumerate(inicios) if 'w:fmt="lowerRoman"' in
                              d[k:d.index("</w:sectPr>", k)])
                k = inicios[romano + 1]
                fin = d.index("</w:sectPr>", k)
                cuerpo = re.sub(r"(<w:pgMar [^>]*/>)", r'\1<w:pgNumType w:fmt="decimal" w:start="1" />', d[k:fin],
                                count=1)
                d = d[:k] + cuerpo + d[fin:]
                d = campos_seq(d)
                datos = d.encode("utf-8")
            elif item.filename == "word/_rels/document.xml.rels":
                d = datos.decode("utf-8")
                d = d.replace("</Relationships>", '<Relationship Id="rIdPie1" Type="http://schemas.openxmlformats.org/'
                              'officeDocument/2006/relationships/footer" Target="footer1.xml" /></Relationships>')
                datos = d.encode("utf-8")
            elif item.filename == "[Content_Types].xml":
                d = datos.decode("utf-8")
                d = d.replace("</Types>", '<Override PartName="/word/footer1.xml" ContentType="application/'
                              'vnd.openxmlformats-officedocument.wordprocessingml.footer+xml" /></Types>')
                datos = d.encode("utf-8")
            zout.writestr(item, datos)
        zout.writestr("word/footer1.xml", PIE)
    tmp.replace(docx)


def main() -> None:
    texto = "\n\n".join((AQUI / c).read_text(encoding="utf-8") for c in CAPITULOS)
    texto = numerar(texto)
    cuerpo = texto.replace("<!-- REFERENCIAS -->", "")  # también cuenta las citas de los anexos
    texto = texto.replace("<!-- REFERENCIAS -->", bloque_referencias(cuerpo))
    pendientes = len(re.findall(r'custom-style="Pendiente"', texto))
    print("marcas de pendiente:", pendientes)
    # Lo generado va a version_final/generado/. El .docx de version_final/ es el que la autora edita en Word:
    # se crea solo la primera vez y nunca se sobrescribe.
    generado = SALIDA / "generado"
    generado.mkdir(parents=True, exist_ok=True)
    md = AQUI / "_tesis_completa.md"
    md.write_text(texto, encoding="utf-8")
    docx = generado / f"{NOMBRE}.docx"
    word_uni.a_docx(md, docx, 2.0, "apa", extra=[f"--resource-path={AQUI}"])
    paginar(docx)
    if "--sin-pdf" not in sys.argv:
        word_uni.actualizar_y_pdf(docx, docx.with_suffix(".pdf"))
    print("ok", docx)
    editable = SALIDA / docx.name
    if not editable.exists():
        shutil.copy(docx, editable)
        if docx.with_suffix(".pdf").exists():
            shutil.copy(docx.with_suffix(".pdf"), editable.with_suffix(".pdf"))
        print("copia editable creada:", editable)
    else:
        print("la copia editable ya existe y no se tocó:", editable)


if __name__ == "__main__":
    main()

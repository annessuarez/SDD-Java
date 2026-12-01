"""Extrae el texto de un fichero .docx y lo imprime en Markdown sencillo.

Solo usa la librería estándar de Python (no hace falta instalar nada).

Uso:
    python scripts/extraer_docx.py enunciado/fichero.docx
    python scripts/extraer_docx.py enunciado/fichero.docx --imagenes specs/.cache/imagenes

Conserva:
- Títulos (estilos Heading/Título) como encabezados Markdown (#, ##, ...).
- Listas con viñetas o numeradas como "- ".
- Tablas como tablas Markdown.
- Avisa de las imágenes incrustadas (no se pueden leer como texto).
"""

import re
import sys
import zipfile
import xml.etree.ElementTree as ET

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"


def texto_parrafo(p):
    partes = []
    for nodo in p.iter():
        if nodo.tag == W + "t" and nodo.text:
            partes.append(nodo.text)
        elif nodo.tag == W + "tab":
            partes.append("\t")
        elif nodo.tag in (W + "br", W + "cr"):
            partes.append("\n")
    return "".join(partes).strip()


def nivel_titulo(p):
    estilo = p.find(f"{W}pPr/{W}pStyle")
    if estilo is None:
        return 0
    valor = estilo.get(W + "val", "")
    m = re.match(r"(?i)(heading|t[ií]tulo|ttulo)\s*(\d)", valor)
    if m:
        return int(m.group(2))
    if valor.lower() in ("title", "titulo", "título"):
        return 1
    return 0


def es_lista(p):
    return p.find(f"{W}pPr/{W}numPr") is not None


def tiene_imagen(p):
    return any(n.tag.endswith("}drawing") or n.tag.endswith("}pict") for n in p.iter())


def tabla_a_markdown(tbl):
    filas = []
    for tr in tbl.findall(f"{W}tr"):
        celdas = []
        for tc in tr.findall(f"{W}tc"):
            texto = " ".join(texto_parrafo(p) for p in tc.findall(f"{W}p")).strip()
            celdas.append(texto.replace("|", "\\|").replace("\n", " "))
        filas.append(celdas)
    if not filas:
        return ""
    ancho = max(len(f) for f in filas)
    filas = [f + [""] * (ancho - len(f)) for f in filas]
    lineas = ["| " + " | ".join(filas[0]) + " |", "|" + "---|" * ancho]
    lineas += ["| " + " | ".join(f) + " |" for f in filas[1:]]
    return "\n".join(lineas)


def extraer(ruta, avisar_imagenes=True):
    with zipfile.ZipFile(ruta) as z:
        raiz = ET.fromstring(z.read("word/document.xml"))
        n_imagenes = sum(1 for n in z.namelist() if n.startswith("word/media/"))

    cuerpo = raiz.find(f"{W}body")
    salida = []
    for elem in cuerpo:
        if elem.tag == W + "p":
            texto = texto_parrafo(elem)
            if tiene_imagen(elem):
                salida.append("[IMAGEN incrustada]")
            if not texto:
                continue
            nivel = nivel_titulo(elem)
            if nivel:
                salida.append("#" * min(nivel, 6) + " " + texto)
            elif es_lista(elem):
                salida.append("- " + texto)
            else:
                salida.append(texto)
        elif elem.tag == W + "tbl":
            salida.append(tabla_a_markdown(elem))

    texto = "\n\n".join(s for s in salida if s)
    if n_imagenes and avisar_imagenes:
        texto += (
            f"\n\n> Nota: el documento contiene {n_imagenes} imagen(es) incrustada(s). "
            "Usa --imagenes <carpeta> para extraerlas."
        )
    return texto


def extraer_imagenes(ruta, carpeta):
    """Copia las imágenes incrustadas a `carpeta` y devuelve sus rutas."""
    import os

    os.makedirs(carpeta, exist_ok=True)
    rutas = []
    with zipfile.ZipFile(ruta) as z:
        for nombre in z.namelist():
            if nombre.startswith("word/media/"):
                destino = os.path.join(carpeta, os.path.basename(nombre))
                with open(destino, "wb") as f:
                    f.write(z.read(nombre))
                rutas.append(destino)
    return rutas


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    args = sys.argv[1:]
    carpeta_img = None
    if "--imagenes" in args:
        i = args.index("--imagenes")
        if i + 1 >= len(args):
            print("ERROR: falta la carpeta después de --imagenes", file=sys.stderr)
            sys.exit(1)
        carpeta_img = args[i + 1]
        del args[i : i + 2]
    if len(args) != 1:
        print(
            "Uso: python scripts/extraer_docx.py <fichero.docx> [--imagenes <carpeta>]",
            file=sys.stderr,
        )
        sys.exit(1)
    ruta = args[0]
    try:
        texto = extraer(ruta, avisar_imagenes=carpeta_img is None)
        if carpeta_img:
            rutas = extraer_imagenes(ruta, carpeta_img)
            if rutas:
                texto += "\n\nImágenes extraídas:\n" + "\n".join(f"- {r}" for r in rutas)
    except (zipfile.BadZipFile, KeyError):
        print(f"ERROR: '{ruta}' no es un .docx válido.", file=sys.stderr)
        sys.exit(2)
    print(texto)


if __name__ == "__main__":
    main()

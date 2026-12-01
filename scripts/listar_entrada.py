"""Lista los ficheros de entrada/ e identifica su rol.

Uso:
    python scripts/listar_entrada.py [carpeta]   (por defecto: entrada)

Roles (sin distinguir mayúsculas ni tildes):
- ENUNCIADO      fichero cuyo nombre empieza por "enunciado" (debe haber uno)
- APUNTES        ficheros cuyo nombre empieza por "apuntes" o que están dentro de entrada/apuntes/
- DOCUMENTACIÓN  fichero cuyo nombre empieza por "documentacion"
- APOYO          el resto
"""

import os
import sys
import unicodedata

SOPORTADOS = {".docx", ".pdf", ".png", ".jpg", ".jpeg", ".gif", ".webp",
              ".txt", ".md", ".java", ".xml", ".csv", ".json"}


def normalizar(texto):
    sin_tildes = unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode()
    return sin_tildes.lower()


def rol_de(ruta_relativa):
    partes = [normalizar(p) for p in ruta_relativa.replace("\\", "/").split("/")]
    nombre = partes[-1]
    if "apuntes" in partes[:-1] or nombre.startswith("apuntes"):
        return "APUNTES"
    if nombre.startswith("enunciado"):
        return "ENUNCIADO"
    if nombre.startswith("documentacion"):
        return "DOCUMENTACIÓN"
    return "APOYO"


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    carpeta = sys.argv[1] if len(sys.argv) > 1 else "entrada"
    if not os.path.isdir(carpeta):
        print(f"ERROR: no existe la carpeta '{carpeta}'")
        sys.exit(2)

    filas = []
    for raiz, dirs, ficheros in os.walk(carpeta):
        dirs.sort()
        for f in sorted(ficheros):
            if f == ".gitkeep":
                continue
            completa = os.path.join(raiz, f)
            relativa = os.path.relpath(completa, carpeta)
            ext = os.path.splitext(f)[1].lower()
            nota = "" if ext in SOPORTADOS else "NO SOPORTADO"
            filas.append((rol_de(relativa), completa.replace("\\", "/"), os.path.getsize(completa), nota))

    if not filas:
        print("entrada/ está vacía")
        return

    print("ROL            TAMAÑO     RUTA")
    for rol, ruta, tam, nota in filas:
        print(f"{rol:<14} {tam:>9}  {ruta}  {nota}".rstrip())

    print()
    por_rol = {}
    for rol, ruta, _, nota in filas:
        if not nota:
            por_rol.setdefault(rol, []).append(ruta)
    for rol in ("ENUNCIADO", "APUNTES", "DOCUMENTACIÓN"):
        rutas = por_rol.get(rol, [])
        print(f"{rol}: {len(rutas)} -> {', '.join(rutas) if rutas else 'NO ENCONTRADO'}")
    if len(por_rol.get("ENUNCIADO", [])) > 1:
        print("AVISO: hay más de un enunciado; pregunta al usuario cuál usar.")


if __name__ == "__main__":
    main()

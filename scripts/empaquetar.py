"""Comprime un proyecto en un .zip con la carpeta del proyecto en la raíz.

Uso:
    python scripts/empaquetar.py resultado/MiProyecto resultado/Apellidos_Nombre_Practica.zip

Conserva los ficheros ocultos que necesita el IDE (.project, .classpath, .settings/)
y excluye compilados y basura: *.class, bin/, target/, out/, __pycache__, .git, .DS_Store, Thumbs.db.
"""

import os
import sys
import zipfile

CARPETAS_EXCLUIDAS = {"bin", "target", "out", "__pycache__", ".git", ".idea"}
FICHEROS_EXCLUIDOS = {".DS_Store", "Thumbs.db"}
EXTENSIONES_EXCLUIDAS = (".class", ".pyc")


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    if len(sys.argv) != 3 or not os.path.isdir(sys.argv[1]):
        print("Uso: python scripts/empaquetar.py <carpeta_del_proyecto> <destino.zip>", file=sys.stderr)
        sys.exit(2)
    origen = os.path.normpath(sys.argv[1])
    destino = sys.argv[2] if sys.argv[2].endswith(".zip") else sys.argv[2] + ".zip"
    base = os.path.dirname(origen)
    n = 0
    with zipfile.ZipFile(destino, "w", zipfile.ZIP_DEFLATED) as z:
        for raiz, dirs, ficheros in os.walk(origen):
            dirs[:] = [d for d in dirs if d not in CARPETAS_EXCLUIDAS]
            for f in ficheros:
                if f in FICHEROS_EXCLUIDOS or f.endswith(EXTENSIONES_EXCLUIDAS):
                    continue
                ruta = os.path.join(raiz, f)
                z.write(ruta, os.path.relpath(ruta, base))
                n += 1
    print(f"Creado {destino} con {n} fichero(s).")


if __name__ == "__main__":
    main()

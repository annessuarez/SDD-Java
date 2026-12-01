"""Valida un proyecto Java generado: estructura, compilación, ejecución y mecanismos de concurrencia.

Uso:
    python scripts/validar_java.py resultado/MiProyecto [opciones]

Opciones:
    --main paquete.Clase      Clase con main que se ejecuta (si no, se detecta sola si solo hay una)
    --ejecuciones N           Veces que se ejecuta el programa (por defecto 3)
    --timeout S               Segundos máximos por ejecución (por defecto 30)
    --args "a b c"            Argumentos para el main
    --entrada fichero.txt     Fichero que se pasa por la entrada estándar (programas con Scanner)
    --esperado "texto"        Texto que tiene que aparecer en la salida de CADA ejecución (repetible)
    --permitidos fichero.txt  Lista de mecanismos de concurrencia permitidos (uno por línea, # para comentarios).
                              Si se indica, cualquier otro mecanismo usado es un ERROR (sin origen).
    --sin-ejecutar            Solo estructura, compilación y mecanismos
    --listar-mecanismos       Muestra los nombres de mecanismos que se pueden poner en --permitidos

Formatos que reconoce: Maven (pom.xml), Eclipse (.project/.classpath) y javac (carpeta src/).
Los compilados se guardan en specs/.cache/build/<proyecto>, nunca dentro del proyecto.
Sale con código 1 si hay ERRORES. Los AVISOS no hacen fallar.
"""

import argparse
import os
import re
import shlex
import shutil
import subprocess
import sys
import xml.etree.ElementTree as ET

# Mecanismo -> expresión regular (se busca en el código sin comentarios ni cadenas)
MECANISMOS = {
    "Thread": r"\bnew\s+Thread\s*\(|\bextends\s+Thread\b|\bThread\.(currentThread|sleep|onSpinWait|ofVirtual|ofPlatform|startVirtualThread)\b",
    "Runnable": r"\bRunnable\b",
    "Callable": r"\bCallable\b",
    "synchronized": r"\bsynchronized\b",
    "volatile": r"\bvolatile\b",
    "wait": r"\.\s*wait\s*\(|(?<![\w.])wait\s*\(",
    "notify": r"\bnotify\s*\(",
    "notifyAll": r"\bnotifyAll\s*\(",
    "join": r"\.\s*join\s*\(",
    "sleep": r"\bsleep\s*\(",
    "interrupt": r"\binterrupt\s*\(|\bisInterrupted\s*\(|\binterrupted\s*\(|\bInterruptedException\b",
    "setPriority": r"\bsetPriority\s*\(",
    "setDaemon": r"\bsetDaemon\s*\(",
    "yield": r"\bThread\.yield\s*\(",
    "Semaphore": r"\bSemaphore\b",
    "ReentrantLock": r"\bReentrantLock\b",
    "ReentrantReadWriteLock": r"\bReentrantReadWriteLock\b",
    "Condition": r"\bCondition\b|\bnewCondition\s*\(",
    "CountDownLatch": r"\bCountDownLatch\b",
    "CyclicBarrier": r"\bCyclicBarrier\b",
    "Exchanger": r"\bExchanger\b",
    "Phaser": r"\bPhaser\b",
    "ExecutorService": r"\bExecutorService\b|\bExecutors\.\w+|\bThreadPoolExecutor\b|\bScheduledExecutorService\b",
    "Future": r"\bFuture\b|\bCompletableFuture\b",
    "ForkJoin": r"\bForkJoinPool\b|\bRecursiveTask\b|\bRecursiveAction\b",
    "Atomic": r"\bAtomic(Integer|Long|Boolean|Reference|IntegerArray|LongArray)\b",
    "ColeccionesConcurrentes": r"\b(ConcurrentHashMap|ConcurrentLinkedQueue|ConcurrentLinkedDeque|CopyOnWriteArrayList|CopyOnWriteArraySet|ConcurrentSkipListMap)\b",
    "BlockingQueue": r"\b(BlockingQueue|ArrayBlockingQueue|LinkedBlockingQueue|PriorityBlockingQueue|SynchronousQueue|DelayQueue)\b",
    "ColeccionesSincronizadas": r"\bCollections\.synchronized\w+\s*\(",
    "ThreadLocal": r"\bThreadLocal\b",
    "Timer": r"\bjava\.util\.Timer\b|\bnew\s+Timer\s*\(|\bTimerTask\b",
    "parallelStream": r"\bparallelStream\s*\(|\.parallel\s*\(",
    "ProcessBuilder": r"\bProcessBuilder\b",
    "Runtime.exec": r"\bRuntime\.getRuntime\s*\(\s*\)\s*\.\s*exec\s*\(|\.exec\s*\(",
    "Process": r"\bProcess\b|\bwaitFor\s*\(|\bdestroy(Forcibly)?\s*\(|\bexitValue\s*\(",
    "ProcessHandle": r"\bProcessHandle\b",
    "Pipes": r"\bPiped(Input|Output)Stream\b|\bPiped(Reader|Writer)\b",
    "Sockets": r"\b(Server)?Socket\b|\bDatagramSocket\b|\bDatagramPacket\b",
}


class Informe:
    def __init__(self):
        self.errores, self.avisos, self.ok, self.info = [], [], [], []

    def error(self, m):
        self.errores.append(m)

    def aviso(self, m):
        self.avisos.append(m)

    def bien(self, m):
        self.ok.append(m)


def quitar_comentarios_y_cadenas(codigo):
    """Sustituye comentarios, cadenas y caracteres por espacios conservando los saltos de línea."""
    salida, i, n = [], 0, len(codigo)
    while i < n:
        c = codigo[i]
        dos = codigo[i:i + 2]
        tres = codigo[i:i + 3]
        if dos == "//":
            j = codigo.find("\n", i)
            j = n if j == -1 else j
            salida.append(" " * (j - i))
            i = j
        elif dos == "/*":
            j = codigo.find("*/", i + 2)
            j = n if j == -1 else j + 2
            salida.append(re.sub(r"[^\n]", " ", codigo[i:j]))
            i = j
        elif tres == '"""':
            j = codigo.find('"""', i + 3)
            j = n if j == -1 else j + 3
            salida.append(re.sub(r"[^\n]", " ", codigo[i:j]))
            i = j
        elif c in "\"'":
            j = i + 1
            while j < n and codigo[j] != c and codigo[j] != "\n":
                j += 2 if codigo[j] == "\\" else 1
            j = min(j + 1, n)
            salida.append(" " * (j - i))
            i = j
        else:
            salida.append(c)
            i += 1
    return "".join(salida)


def detectar_formato(proyecto):
    if os.path.isfile(os.path.join(proyecto, "pom.xml")):
        return "Maven"
    if os.path.isfile(os.path.join(proyecto, ".project")) or os.path.isfile(os.path.join(proyecto, ".classpath")):
        return "Eclipse"
    return "javac"


def carpetas_fuente(proyecto, formato, inf):
    if formato == "Maven":
        carpetas = [os.path.join(proyecto, "src", "main", "java")]
        pom = open(os.path.join(proyecto, "pom.xml"), encoding="utf-8").read()
        if re.search(r"<dependency>", pom):
            inf.aviso("pom.xml tiene dependencias: se compila con javac sin ellas; si fallan, compila con Maven")
        if not re.search(r"<maven\.compiler\.(release|source)>", pom) and "<release>" not in pom:
            inf.aviso("pom.xml no indica la versión de Java (maven.compiler.release)")
    elif formato == "Eclipse":
        carpetas = []
        cp = os.path.join(proyecto, ".classpath")
        if not os.path.isfile(cp):
            inf.error("Proyecto de Eclipse sin .classpath")
        else:
            try:
                raiz = ET.parse(cp).getroot()
                for e in raiz.iter("classpathentry"):
                    if e.get("kind") == "src" and not e.get("path", "").startswith("/"):
                        carpetas.append(os.path.join(proyecto, e.get("path")))
                    if e.get("kind") == "con" and "JRE_CONTAINER" in e.get("path", ""):
                        m = re.search(r"JavaSE-([\d.]+)", e.get("path"))
                        inf.bien(f".classpath: JRE {m.group(1) if m else '(por defecto del workspace)'}")
            except ET.ParseError as ex:
                inf.error(f".classpath mal formado: {ex}")
        if not os.path.isfile(os.path.join(proyecto, ".project")):
            inf.error("Proyecto de Eclipse sin .project")
        if not carpetas:
            carpetas = [os.path.join(proyecto, "src")]
    else:
        src = os.path.join(proyecto, "src")
        carpetas = [src if os.path.isdir(src) else proyecto]
    existentes = [c for c in carpetas if os.path.isdir(c)]
    for c in set(carpetas) - set(existentes):
        inf.error(f"No existe la carpeta de código fuente '{os.path.relpath(c, proyecto)}'")
    return existentes


def revisar_fuentes(fuentes, carpetas, proyecto, inf):
    """Comprueba paquete/carpeta y clase pública/fichero. Devuelve {ruta: codigo_limpio} y las clases main."""
    limpios, mains = {}, []
    for ruta in fuentes:
        rel = os.path.relpath(ruta, proyecto).replace("\\", "/")
        try:
            codigo = open(ruta, encoding="utf-8").read()
        except UnicodeDecodeError:
            inf.error(f"{rel}: no está en UTF-8")
            continue
        limpio = quitar_comentarios_y_cadenas(codigo)
        limpios[ruta] = limpio
        base = next((c for c in carpetas if os.path.abspath(ruta).startswith(os.path.abspath(c))), None)
        carpeta_paquete = os.path.relpath(os.path.dirname(ruta), base).replace("\\", "/") if base else ""
        m = re.search(r"^\s*package\s+([\w.]+)\s*;", limpio, re.M)
        paquete = m.group(1) if m else ""
        esperado = "" if carpeta_paquete == "." else carpeta_paquete.replace("/", ".")
        if paquete != esperado:
            inf.error(f"{rel}: declara el paquete '{paquete or '(ninguno)'}' pero está en la carpeta '{esperado or '(raíz)'}'")
        nombre = os.path.splitext(os.path.basename(ruta))[0]
        publica = re.search(r"\bpublic\s+(?:final\s+|abstract\s+|sealed\s+)*(?:class|interface|enum|record)\s+(\w+)", limpio)
        if publica and publica.group(1) != nombre:
            inf.error(f"{rel}: la clase pública '{publica.group(1)}' tiene que estar en '{publica.group(1)}.java'")
        if re.search(r"\bstatic\s+void\s+main\s*\(", limpio) or re.search(r"\bvoid\s+main\s*\(\s*\)", limpio):
            mains.append(f"{paquete + '.' if paquete else ''}{nombre}")
    return limpios, mains


def inventario_mecanismos(limpios, proyecto):
    usados = {}
    for ruta, codigo in limpios.items():
        rel = os.path.relpath(ruta, proyecto).replace("\\", "/")
        lineas = codigo.split("\n")
        for nombre, patron in MECANISMOS.items():
            for num, linea in enumerate(lineas, start=1):
                if re.search(patron, linea):
                    usados.setdefault(nombre, []).append(f"{rel}:{num}")
    # "Process" también coincide con ProcessBuilder: no lo dupliques si solo aparece ahí
    if "Process" in usados and "ProcessBuilder" in usados:
        solo_pb = all(u in usados["ProcessBuilder"] for u in usados["Process"])
        if solo_pb:
            del usados["Process"]
    return usados


def leer_permitidos(ruta, inf):
    permitidos = set()
    for linea in open(ruta, encoding="utf-8"):
        linea = linea.split("#", 1)[0].strip()
        if not linea:
            continue
        if linea not in MECANISMOS:
            inf.aviso(f"{ruta}: '{linea}' no es un mecanismo conocido. Válidos: {', '.join(MECANISMOS)}")
        permitidos.add(linea)
    return permitidos


def compilar(fuentes, salida, inf):
    if not shutil.which("javac"):
        inf.error("No se encuentra 'javac' (instala un JDK y añádelo al PATH)")
        return False
    shutil.rmtree(salida, ignore_errors=True)
    os.makedirs(salida, exist_ok=True)
    argfile = os.path.join(salida, "fuentes.txt")
    with open(argfile, "w", encoding="utf-8") as f:
        f.write("\n".join('"' + os.path.abspath(p).replace("\\", "/") + '"' for p in fuentes))
    r = subprocess.run(["javac", "-encoding", "UTF-8", "-Xlint:unchecked", "-d", salida, "@" + argfile],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    texto = (r.stdout + r.stderr).strip()
    if r.returncode != 0:
        errores = [l for l in texto.splitlines() if ": error:" in l]
        inf.error(f"No compila: {len(errores)} error(es)")
        for l in texto.splitlines()[:40]:
            inf.info.append("    " + l)
        return False
    avisos = [l for l in texto.splitlines() if ": warning:" in l]
    inf.bien(f"Compila sin errores ({len(fuentes)} fichero(s)){f', {len(avisos)} aviso(s) de javac' if avisos else ''}")
    return True


def ejecutar(build, clase, opciones, inf):
    if not shutil.which("java"):
        inf.error("No se encuentra 'java'")
        return
    entrada = open(opciones.entrada, encoding="utf-8").read() if opciones.entrada else None
    args = shlex.split(opciones.args) if opciones.args else []
    salidas = []
    for n in range(1, opciones.ejecuciones + 1):
        cmd = ["java", "-Dstdout.encoding=UTF-8", "-Dstderr.encoding=UTF-8", "-Dfile.encoding=UTF-8",
               "-cp", build, clase] + args
        try:
            r = subprocess.run(cmd, input=entrada, stdin=None if entrada is not None else subprocess.DEVNULL,
                               capture_output=True, text=True, encoding="utf-8", errors="replace",
                               timeout=opciones.timeout)
        except subprocess.TimeoutExpired as ex:
            parcial = ex.stdout.decode("utf-8", "replace") if isinstance(ex.stdout, bytes) else (ex.stdout or "")
            inf.error(f"Ejecución {n}: no termina en {opciones.timeout} s → posible BLOQUEO (interbloqueo, "
                      "espera sin aviso o hilo que no acaba)")
            inf.info.append(f"    Últimas líneas antes de cortar:\n" +
                            "\n".join("      " + l for l in parcial.strip().splitlines()[-8:]))
            continue
        salidas.append(r.stdout)
        if "NoSuchElementException" in r.stderr and entrada is None:
            inf.error(f"Ejecución {n}: el programa pide datos por teclado; vuelve a validar con --entrada fichero.txt")
        elif "Exception in thread" in r.stderr or "Exception in thread" in r.stdout:
            primera = next(l for l in (r.stderr + r.stdout).splitlines() if "Exception in thread" in l)
            inf.error(f"Ejecución {n}: excepción no capturada → {primera.strip()}")
        elif r.returncode != 0:
            inf.error(f"Ejecución {n}: termina con código {r.returncode}")
        for texto in opciones.esperado or []:
            if texto not in r.stdout:
                ultima = (r.stdout.strip().splitlines() or ["(sin salida)"])[-1].strip()
                inf.error(f"Ejecución {n}: no aparece el texto esperado «{texto}» (última línea: «{ultima}»)")
        if n == 1:
            inf.info.append("    Salida de la ejecución 1 (primeras 15 líneas):\n" +
                            "\n".join("      " + l for l in r.stdout.strip().splitlines()[:15]))
    if salidas:
        distintas = len(set(salidas))
        inf.bien(f"Ejecutado {len(salidas)} de {opciones.ejecuciones} vez/veces "
                 f"({distintas} salida(s) distinta(s){' — normal si los hilos se intercalan' if distintas > 1 else ''})")


def main():
    if "--listar-mecanismos" in sys.argv:
        sys.stdout.reconfigure(encoding="utf-8")
        print("\n".join(MECANISMOS))
        return

    p = argparse.ArgumentParser(description="Valida un proyecto Java generado.")
    p.add_argument("proyecto")
    p.add_argument("--main")
    p.add_argument("--ejecuciones", type=int, default=3)
    p.add_argument("--timeout", type=int, default=30)
    p.add_argument("--args")
    p.add_argument("--entrada")
    p.add_argument("--esperado", action="append")
    p.add_argument("--permitidos")
    p.add_argument("--sin-ejecutar", action="store_true")
    opciones = p.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")

    proyecto = os.path.normpath(opciones.proyecto)
    if not os.path.isdir(proyecto):
        print(f"ERROR: no existe la carpeta '{proyecto}'")
        sys.exit(2)
    nombre = os.path.basename(proyecto)
    inf = Informe()

    formato = detectar_formato(proyecto)
    inf.bien(f"Formato detectado: {formato}")
    carpetas = carpetas_fuente(proyecto, formato, inf)
    fuentes = sorted(os.path.join(r, f) for c in carpetas for r, _, fs in os.walk(c) for f in fs if f.endswith(".java"))
    if not fuentes:
        inf.error("No hay ficheros .java en las carpetas de código fuente")
    basura = [os.path.relpath(os.path.join(r, f), proyecto) for r, _, fs in os.walk(proyecto)
              for f in fs if f.endswith(".class")]
    if basura:
        inf.aviso(f"Hay {len(basura)} fichero(s) .class dentro del proyecto (no deberían entregarse)")

    limpios, mains = revisar_fuentes(fuentes, carpetas, proyecto, inf)

    usados = inventario_mecanismos(limpios, proyecto)
    if opciones.permitidos:
        permitidos = leer_permitidos(opciones.permitidos, inf)
        for mec, sitios in sorted(usados.items()):
            if mec not in permitidos:
                inf.error(f"SIN ORIGEN: usa '{mec}', que no está en {opciones.permitidos} "
                          f"({', '.join(sitios[:3])}{'...' if len(sitios) > 3 else ''})")

    build = os.path.join("specs", ".cache", "build", nombre)
    compila = bool(fuentes) and compilar(fuentes, build, inf)

    if compila and not opciones.sin_ejecutar:
        clase = opciones.main
        if not clase:
            if len(mains) == 1:
                clase = mains[0]
            elif not mains:
                inf.aviso("No hay ninguna clase con main: no se ejecuta")
            else:
                inf.aviso(f"Hay varias clases con main ({', '.join(mains)}): indica cuál con --main")
        if clase:
            inf.bien(f"Clase principal: {clase}")
            ejecutar(build, clase, opciones, inf)

    print(f"== Validación de '{nombre}' ==")
    for m in inf.ok:
        print(f"  OK     {m}")
    print("  MECANISMOS DE CONCURRENCIA / PROCESOS USADOS:")
    if usados:
        for mec, sitios in sorted(usados.items()):
            print(f"         - {mec}: {', '.join(sitios[:4])}{' ...' if len(sitios) > 4 else ''}")
    else:
        print("         (ninguno)")
    for m in inf.avisos:
        print(f"  AVISO  {m}")
    for m in inf.errores:
        print(f"  ERROR  {m}")
    for m in inf.info:
        print(m)
    print(f"\nResultado: {len(inf.errores)} error(es), {len(inf.avisos)} aviso(s)")
    sys.exit(1 if inf.errores else 0)


if __name__ == "__main__":
    main()

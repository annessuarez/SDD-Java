# SDD-Java — Orquestador de prácticas de Java (procesos, hilos y sincronización)

Herramienta de **Spec-Driven Development** para [Antigravity CLI](https://antigravity.google/docs/getting-started?tab=cli)
(`agy`). Lee el enunciado y los apuntes de una práctica de **Programación de Servicios y Procesos**, te pregunta todo lo
necesario y genera un **proyecto Java** con los documentos de entrega.

> **Solo usa lo que hay en `entrada/`.** Si el enunciado pide algo que los apuntes no explican (por ejemplo un
> `Semaphore` cuando en clase solo se ha visto `synchronized`), te enseña el código que propone y no lo usa hasta que lo apruebes.

## Estado

✅ Listo para usar. Probado de principio a fin con el ejercicio «Hilos con contadores» y apuntes reales de PSP.

- [x] Paso 1: estructura base, reglas (`AGENTS.md`) y scripts comunes
- [x] Paso 2: orquestador `/start` y subagentes (`lector-entrada`, `generador-java`, `revisor-java`)
- [x] Paso 3: validador `scripts/validar_java.py` (estructura, compilación, ejecuciones con límite de tiempo, invariantes y mecanismos sin origen)
- [x] Paso 4: guía para usuarios nuevos y prueba completa
- [ ] Más adelante: extensión de VS Code

## Guía rápida para empezar (usuario nuevo)

Los comandos son para **Windows (PowerShell)**. Solo hay que hacer los pasos 1 a 3 la primera vez.

### 1. Instala lo necesario

Comprueba lo que ya tienes:

```powershell
java -version
```
```powershell
javac -version
```
```powershell
python --version
```
```powershell
git --version
```

| Si no se reconoce… | Instálalo |
|---|---|
| `java` / `javac` | Un **JDK** (no basta con el JRE), por ejemplo el de [Oracle](https://www.oracle.com/java/technologies/downloads/) o [Adoptium](https://adoptium.net/), en la versión que uséis en clase |
| `python` | [python.org](https://www.python.org/downloads/). Durante la instalación, marca **«Add python.exe to PATH»** |
| `git` | [git-scm.com](https://git-scm.com/download/win) |

Instala **Antigravity CLI (`agy`)**:

```powershell
irm https://antigravity.google/cli/install.ps1 | iex
```

> ⚠️ **Cierra la ventana de PowerShell y abre una nueva** después de instalar. Si no, aparecerá
> *«agy : El término 'agy' no se reconoce…»* (y lo mismo con `java` o `python` si acabas de instalarlos).

Maven y Eclipse **no son obligatorios**. El validador compila con `javac`, así que solo te hará falta
uno de ellos para abrir el proyecto si eliges ese formato.

### 2. Descarga el repositorio

```powershell
git clone https://github.com/annessuarez/SDD-Java.git
```
```powershell
cd SDD-Java
```

(También puedes descargarlo como ZIP desde GitHub, botón **Code → Download ZIP**, y descomprimirlo.)

### 3. Inicia sesión en Antigravity

```powershell
agy
```

La primera vez te pedirá **iniciar sesión con tu cuenta de Google** en el navegador. Cuando termines, verás
el logotipo de Antigravity con tu cuenta y la carpeta del proyecto. Si aparece un aviso amarillo, ciérralo con **`Esc`**.

### 4. Prepara la práctica

Copia tus ficheros en **`entrada/`**:

```
entrada/
├── enunciado.pdf                     ← o enunciado.docx (obligatorio, uno)
├── apuntes/                          ← todos los apuntes que quieras (obligatorio, al menos uno)
│   ├── UD02.1_Procesos.pdf
│   ├── UD02.2_Hilos (Threads).pdf
│   └── UT2_Sincronizacion.pdf
├── documentacion.txt                 ← opcional
└── EjemploClase.java                 ← material de apoyo opcional (capturas, código de clase...)
```

- Los apuntes pueden ir en `entrada/apuntes/` con su nombre original, o en `entrada/` empezando por `apuntes`.
- Los nombres pueden ir en mayúsculas o con tilde.
- Para comprobar que los reconoce: `python scripts/listar_entrada.py`.
- Estos ficheros **no se suben a GitHub**.

> 💡 **Los apuntes mandan.** Solo se usarán los mecanismos de concurrencia que aparezcan en ellos. Si te falta
> algún tema (por ejemplo, semáforos), añade esos apuntes: así no tendrás que aprobar código de fuera.

### 5. Lanza el orquestador

Con `agy` abierto en la carpeta del repositorio, escribe **`/start`** y pulsa Enter.

Abajo a la derecha se ve el modo de trabajo; con **`Shift+Tab`** se cambia. Usa **`auto`**: aprueba solo las ediciones
y los comandos seguros. Si te pide permiso para ejecutar `python scripts/...` o para escribir en `specs/` o
`resultado/`, **acéptalo**: el orquestador lo necesita.

### 6. Responde a las preguntas

El orquestador te hará preguntas **por rondas**, y en cada una se para a esperar tu respuesta. Contesta con el
número de la pregunta y la letra de la opción:

```
1a, 2b, 3: quiero 5 hilos en vez de 3
```

- La opción **(Recomendado)** es la que sale de tus apuntes (dice de qué fichero y página).
- Lo marcado como **[EXTERNO]** es código que **no está en tus apuntes**. Léelo bien antes de aprobarlo:
  si no lo apruebas, no se usa. Casi siempre tendrás también una opción hecha solo con lo de clase.
- En la ronda de **diseño** verás qué recursos se comparten, con qué mecanismo se protegen y quién espera a
  quién. Es lo que te preguntarán en la defensa: revísalo con calma.
- Al final te enseñará la especificación (`specs/spec.md`) y la lista de mecanismos permitidos.
  **No se genera código hasta que la confirmes.**

### 7. Recoge el resultado

Todo queda en **`resultado/`**: el proyecto, los documentos que hayas pedido y el zip.

| Formato | Cómo abrirlo |
|---|---|
| Eclipse | *File → Import → General → Existing Projects into Workspace* → selecciona `resultado/<Proyecto>` |
| Maven | En Eclipse: *File → Import → Maven → Existing Maven Projects*; en IntelliJ o VS Code, abre el `pom.xml` |
| javac | Sigue los comandos del `README.md` generado |

Después:
1. **Ejecútalo varias veces.** En concurrencia, que salga bien una vez no demuestra que no haya errores.
2. Valídalo tú también (el comando exacto está en la sección 7 de `specs/spec.md`):
   ```powershell
   python scripts/validar_java.py resultado/<Proyecto> --permitidos specs/mecanismos_permitidos.txt
   ```
3. Rellena la columna «Resultado obtenido» de `PRUEBAS.md` y repasa `EXPLICACION.md` para la defensa.

### ¿Algo no funciona?

| Problema | Solución |
|---|---|
| `agy`, `java` o `python` no se reconocen | Cierra PowerShell y abre una ventana nueva. Si sigue igual, reinstala marcando la opción de añadir al PATH |
| `javac` no se reconoce pero `java` sí | Tienes solo el JRE: instala un **JDK** |
| `/start` no aparece al escribir `/` | Comprueba que estás dentro de la carpeta `SDD-Java` y escribe `/skills reload` |
| Dice que falta el enunciado o los apuntes | Ejecuta `python scripts/listar_entrada.py` y revisa los nombres y las carpetas |
| El validador dice «posible BLOQUEO» | Algún hilo no termina: interbloqueo, un `wait` sin `notify` o un bucle sin fin. Lo revisa el `revisor-java`; si persiste, te lo preguntará |
| El validador dice «pide datos por teclado» | Pon los datos de prueba en un fichero y añade `--entrada fichero.txt` |
| Quiero empezar de cero | Vacía `specs/` y `resultado/` (deja los `.gitkeep`) y vuelve a lanzar `/start` |
| Quiero cambiar alguna respuesta | Lanza `/start` otra vez y elige «cambiar algunas respuestas» |

## Qué hace `/start`

| Fase | Qué pasa |
|---|---|
| 1. Leer | `lector-entrada` lee el enunciado y **todos** los apuntes, los organiza por tema (procesos, creación de hilos, `synchronized`, `wait/notify`...) y crea la **matriz de cobertura** con los **huecos** |
| 2. Preguntas | Rondas: identidad, formato del proyecto (Eclipse / Maven / javac), dudas, conflictos, **huecos** (con el código exacto marcado [EXTERNO]), diseño de clases y **modelo de concurrencia**, ejecución y salida, entregables |
| 3. Especificación | `specs/spec.md` con clases, recursos compartidos, condiciones de espera, traza de salida y pruebas. Tienes que confirmarla |
| 4. Generación | `generador-java` escribe el proyecto usando solo lo aprobado y **lo compila** |
| 5. Revisión | `revisor-java` compila, **ejecuta varias veces con límite de tiempo** (detecta bloqueos), revisa condiciones de carrera e interbloqueos y la **procedencia** de cada mecanismo |
| 6. Entrega | Zip e instrucciones para abrirlo en Eclipse, Maven o javac |

## Ficheros de entrada

| Fichero | ¿Obligatorio? | Para qué |
|---|---|---|
| `enunciado.docx` o `enunciado.pdf` | Sí | Qué hay que hacer |
| `apuntes*.pdf` / `apuntes*.docx`, o cualquier fichero en `entrada/apuntes/` | Sí, uno o varios | Cómo se ha explicado en clase |
| `documentacion.txt` | No | Referencia técnica |
| Cualquier otro (PDF, PNG, JPG, DOCX, TXT, `.java`…) | No | Material de apoyo |

## Estructura

```
SDD-Java/
├── AGENTS.md                    # reglas que lee Antigravity en cada sesión
├── .agents/
│   ├── skills/start/SKILL.md    # /start (orquestador)
│   └── agents/                  # lector-entrada, generador-java, revisor-java
├── entrada/                     # tus ficheros (no se suben al repositorio)
│   └── apuntes/                 # aquí puedes dejar varios apuntes
├── specs/                       # contexto.md y spec.md
├── resultado/                   # proyecto Java y documentos generados
└── scripts/                     # listar_entrada, extraer_docx, validar_java, empaquetar
```

## Scripts

| Script | Uso |
|---|---|
| `scripts/listar_entrada.py` | `python scripts/listar_entrada.py`: lista `entrada/` y dice qué es enunciado, apuntes, documentación o apoyo |
| `scripts/extraer_docx.py` | `python scripts/extraer_docx.py fichero.docx [--imagenes carpeta]` |
| `scripts/validar_java.py` | `python scripts/validar_java.py resultado/Proyecto [--main paquete.Main] [--esperado "texto"] [--permitidos specs/mecanismos_permitidos.txt] [--entrada datos.txt] [--ejecuciones 3] [--timeout 30]` |
| `scripts/empaquetar.py` | `python scripts/empaquetar.py resultado/Proyecto resultado/Nombre.zip` (conserva `.project` y `.classpath`, excluye `.class`) |

## Qué comprueba `validar_java.py`

No hace falta abrir ningún IDE:

| Comprobación | Ejemplo de lo que detecta |
|---|---|
| Formato | Reconoce Maven (`pom.xml`), Eclipse (`.project`/`.classpath`, carpetas `src` y versión de JRE) o `javac` |
| Estructura | `package` que no coincide con la carpeta, clase pública en un fichero con otro nombre, ficheros que no están en UTF-8, `.class` dentro del proyecto |
| Compilación | Errores de `javac`. Compila en `specs/.cache/build`, nunca dentro del proyecto |
| Ejecución repetida | Ejecuta el programa N veces con límite de tiempo. Si no termina, avisa de un posible **interbloqueo**. Detecta excepciones no capturadas y programas que piden datos por teclado (se los pasas con `--entrada`) |
| Invariantes | `--esperado "Contador final: 400000"` tiene que salir en **todas** las ejecuciones. Si hay una **condición de carrera**, enseña el valor que ha salido |
| Procedencia | Lista los mecanismos de concurrencia y procesos usados (`synchronized`, `wait`, `Semaphore`, `ProcessBuilder`…) y marca como error los que no están en `--permitidos` |

Para ver los nombres que se pueden poner en la lista de permitidos: `python scripts/validar_java.py --listar-mecanismos`.

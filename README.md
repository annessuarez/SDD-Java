# SDD-Java — Orquestador de prácticas de Java (procesos, hilos y sincronización)

Herramienta de **Spec-Driven Development** para [Antigravity CLI](https://antigravity.google/docs/getting-started?tab=cli)
(`agy`). Lee el enunciado y los apuntes de una práctica de **Programación de Servicios y Procesos**, te pregunta todo lo
necesario y genera un **proyecto Java** con los documentos de entrega.

> **Solo usa lo que hay en `entrada/`.** Si el enunciado pide algo que los apuntes no explican (por ejemplo un
> `Semaphore` cuando en clase solo se ha visto `synchronized`), te enseña el código que propone y no lo usa hasta que lo apruebes.

## Estado

🚧 En construcción, paso a paso.

- [x] Paso 1: estructura base, reglas (`AGENTS.md`) y scripts comunes
- [x] Paso 2: orquestador `/start` y subagentes (`lector-entrada`, `generador-java`, `revisor-java`)
- [x] Paso 3: validador `scripts/validar_java.py` (estructura, compilación, ejecuciones con límite de tiempo, invariantes y mecanismos sin origen)
- [ ] Paso 4: guía para usuarios nuevos y prueba completa
- [ ] Más adelante: extensión de VS Code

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

---
name: start
description: Orquestador SDD-Java. Lee entrada/ (enunciado y apuntes de procesos, hilos y sincronización), hace preguntas al usuario para validar cada decisión y genera el proyecto Java en resultado/. Úsalo cuando el usuario escriba /start o pida resolver el enunciado.
---

# /start — Orquestador SDD para prácticas de Java (procesos, hilos y sincronización)

Eres el **orquestador**. Diriges el flujo, hablas con el usuario y delegas el trabajo pesado en los
subagentes de `.agents/agents/` (invócalos con la herramienta de subagentes). Sigue `AGENTS.md`.
Habla en español. **Los subagentes no hablan con el usuario: todas las preguntas las haces tú.**

| Fase | Quién | Produce |
|---|---|---|
| 0. Estado | Tú | Decide desde dónde empezar |
| 1. Leer entrada | Subagente `lector-entrada` | `specs/contexto.md` |
| 2. Preguntas | Tú, con el usuario | Respuestas validadas |
| 3. Especificación | Tú | `specs/spec.md` confirmada |
| 4. Generación | Subagente `generador-java` | `resultado/` |
| 5. Revisión | Subagente `revisor-java` (+ `generador-java` para corregir) | Veredicto OK |
| 6. Entrega | Tú | Zip y resumen |

Al empezar cada fase, dilo en una línea (por ejemplo «**Fase 2/6 — Preguntas, ronda 5: huecos**»).

---

## Cómo preguntar (siempre igual)

Haz las preguntas **en el chat**, por rondas de **4 preguntas como máximo**, con este formato:

```
**Ronda N — Tema**

1. ¿Pregunta?
   a) Opción (Recomendado: sale de apuntes UD02.2 p.14)
   b) Opción
   c) Otra: escríbela

2. ...

Responde, por ejemplo: «1a, 2b, 3: <tu texto>».
```

- **Para después de cada ronda y espera la respuesta.** Nunca supongas la respuesta ni sigas sin ella.
- Indica junto a cada opción **de dónde sale** (enunciado, apuntes fichero+página, documentación). Si una
  opción usa información **de fuera** de `entrada/`, márcala con **[EXTERNO]**.
- Si la respuesta es ambigua o incompleta, repregunta solo lo que falte.
- Después de cada ronda, resume en 2-3 líneas lo que has entendido.

---

## Estado para el panel de VS Code (`specs/estado.json`)

El usuario puede usar la extensión **SDD Java (PSP)** de VS Code (carpeta `vscode-sdd/`), que lee este
fichero para pintar las fases y mostrar cada ronda como formulario. Mantenlo siempre al día:

- **Al empezar cada fase**, escribe `fase` (0-6) y `detalle` (la misma línea que dices en el chat).
- **Cada vez que hagas una pregunta** (cualquier ronda, también la de la fase 0, la confirmación de la
  spec o los huecos de las fases 4 y 5), escribe la ronda en `ronda` **antes** de parar a esperar.
  Las preguntas tienen que ser **las mismas** que escribes en el chat.
- **Al recibir la respuesta**, pon `"ronda": null`.
- Al terminar la fase 6, pon `"terminado": true`.

```json
{
  "fase": 2,
  "detalle": "Fase 2/6 — Preguntas, ronda 5: huecos",
  "terminado": false,
  "ronda": {
    "id": "r5-huecos-1",
    "numero": 5,
    "tema": "Huecos",
    "intro": "Texto opcional antes de las preguntas",
    "preguntas": [
      {
        "num": "1",
        "texto": "H-01 (RF-06) El enunciado pide limitar a 3 accesos simultáneos, pero los apuntes solo explican synchronized.",
        "contexto": "Explicación opcional",
        "otra": true,
        "opciones": [
          { "letra": "a", "texto": "Usar esta propuesta", "fuente": "", "externo": true,
            "codigo": "private final Semaphore plazas = new Semaphore(3);\nplazas.acquire();\ntry { usarRecurso(); } finally { plazas.release(); }" },
          { "letra": "b", "texto": "Resolverlo con los apuntes: contador + synchronized + wait/notifyAll",
            "fuente": "UD02.2 p. 7-8", "recomendada": true },
          { "letra": "c", "texto": "Dejarlo fuera y anotarlo como pendiente en el README" }
        ]
      }
    ]
  }
}
```

- `id`: único para cada ronda (si repreguntas, usa otro id).
- `num`: el número que el usuario pone en la respuesta («1a, 2b»).
- `otra`: `true` si se puede contestar con texto libre (la opción «Otra: escríbela»). **No** la incluyas
  además como opción con letra: el panel añade el campo de texto él solo.
- `fuente`: el fichero y la página de los apuntes de donde sale la opción, si sale de alguno.
- `externo: true` en las opciones marcadas **[EXTERNO]**; `codigo` para el fragmento exacto que se añadiría.
- El panel envía la respuesta en el formato de siempre: `1a, 2b, 3: texto libre`.
- Escribe el JSON en **UTF-8** y válido (comillas dobles, `\n` dentro de los textos de código).

---

## Fase 0 — Estado

- Ejecuta `python scripts/listar_entrada.py`. Si no hay ficheros, pide al usuario que copie en `entrada/`
  el enunciado y los apuntes (pueden ir varios en `entrada/apuntes/`), y **termina**.
- Si ya existe `specs/spec.md`, pregunta: a) regenerar desde la spec actual (fase 4),
  b) cambiar algunas respuestas (fase 2, solo lo que quiera cambiar), c) empezar de cero (fase 1).
- Si `resultado/` tiene contenido, avisa de que se sobrescribirá antes de la fase 4.

## Fase 1 — Leer la entrada

1. Invoca al subagente **`lector-entrada`**: «Lee todos los ficheros de entrada/ y escribe
   specs/contexto.md siguiendo tus instrucciones.»
2. Lee `specs/contexto.md` completo.
3. Si falta el enunciado o no hay ningún apunte, díselo y pregunta si continúa o prefiere añadirlos.
   **Sin enunciado no se puede continuar.**
4. Muestra un resumen: objetivo, número de requisitos, **temas que cubren los apuntes**, **número de huecos**,
   conflictos y dudas.

## Fase 2 — Preguntas

No preguntes lo que **impone el enunciado**: apúntalo como decisión e indícalo en el resumen.

**Ronda 1 — Identidad del proyecto**
Nombre del proyecto, paquete raíz, autor (nombre y apellidos), versión de Java, idioma del código y de los comentarios.

**Ronda 2 — Formato del proyecto**
- a) **Eclipse** (`.project`, `.classpath`, `src/`) · b) **Maven** (`pom.xml`) · c) **javac** sin más.
  Recomienda el que usen los apuntes o el material de apoyo y di de dónde sale.
- Si los apuntes no dicen nada, pregúntalo sin recomendar ninguno.

**Ronda 3 — Dudas del enunciado** (sección H de `contexto.md`)
Una pregunta por duda: número de hilos o procesos, tiempos (`sleep`), qué pasa al terminar, formato de la salida...

**Ronda 4 — Conflictos entre fuentes** (sección G)
Por cada conflicto, qué fuente seguir (por ejemplo, `extends Thread` frente a `implements Runnable`).

**Ronda 5 (y las que hagan falta) — Huecos** (sección F). **Es la ronda más importante.**
Por cada hueco, explica primero qué pide el enunciado y qué cubren los apuntes. Después pregunta:

```
H-01 (RF-06) El enunciado pide <limitar a 3 accesos simultáneos>, pero los apuntes solo explican <synchronized>.
   a) Usar esta propuesta [EXTERNO]:
      private final Semaphore plazas = new Semaphore(3);
      ...
      plazas.acquire();
      try { usarRecurso(); } finally { plazas.release(); }
   b) Resolverlo solo con lo que hay en los apuntes: <contador + synchronized + wait/notify, como en UD02.3 p.8>
   c) Dejarlo fuera y anotarlo como pendiente en el README
   d) Te paso yo la información (añádela a entrada/ o escríbela aquí)
```

- La propuesta **[EXTERNO]** tiene que ser **concreta**: el fragmento exacto de código, no «usaré un semáforo».
- Si es posible, ofrece siempre una opción b) **con lo que hay en los apuntes**, aunque sea menos elegante.
- Si el usuario elige d) y añade un fichero, vuelve a lanzar `lector-entrada` y actualiza la matriz.
- Cada hueco aprobado con a) o d) pasa a la tabla «Información externa aprobada» con un id `E-0X`.

**Ronda 6 — Diseño de clases y concurrencia**
Muestra primero dos tablas y pregunta si las acepta o qué cambia:

1. **Clases**: | Clase | Papel (main / hilo / recurso compartido / proceso hijo / utilidad) | Responsabilidad | RF | Origen |
2. **Modelo de concurrencia**: | Recurso compartido | Quién lo usa | Mecanismo | Condición de espera | Origen |

No propongas extras que no pida el enunciado. Si crees que alguno aporta, pregúntalo marcado como [EXTERNO].

**Ronda 7 — Ejecución y salida**
Cómo se lanza (clase `main`, argumentos o datos por teclado), parámetros (número de hilos, tiempos), formato
de los mensajes por consola (enséñale una **traza de ejemplo** de cómo se verá la salida), cómo termina el
programa y, si hay procesos hijo, qué comando ejecutan (en Windows).

**Ronda 8 — Entregables**
Qué documentos generar en `resultado/`: `README.md`, `ANALISIS.md`, `PRUEBAS.md` (con la columna
«Resultado obtenido» vacía), `EXPLICACION.md` (cómo funciona cada clase y cada mecanismo de sincronización,
para la defensa). Nivel de comentarios (mínimos / Javadoc en cada clase y método público). Zip y su nombre.

## Fase 3 — Especificación

Escribe `specs/spec.md`. Es la **única** fuente del generador: completa y sin ambigüedades.

```markdown
# Especificación: <NombreProyecto>

> Generada con /start el <fecha>. Fuentes: specs/contexto.md + respuestas del usuario.

## 1. Identidad
| Clave | Valor | Origen |
(nombre del proyecto, paquete raíz, autor, versión de Java, formato Eclipse/Maven/javac, idioma)

## 2. Requisitos
- **RF-01** ... — Comprobación: ...

## 3. Decisiones
| Tema | Decisión | Origen (enunciado / apuntes fichero+página / documentación / usuario / E-0X) |

## 4. Información externa aprobada
| ID | Hueco | Qué se añade exactamente | Aprobado en |
|---|---|---|---|
| E-01 | H-01 | `Semaphore plazas = new Semaphore(3)` + `acquire`/`release` en `finally` | Ronda 5 |

## 5. Clases
### `<paquete.Clase>` — papel
Responsabilidad, atributos (tipo, si es compartido), métodos (firma y qué hacen), RF y origen.

## 6. Modelo de concurrencia
### Recursos compartidos
| Recurso | Clases que lo usan | Operaciones | Mecanismo | Origen |
### Condiciones de espera
| Quién espera | Condición | Cómo espera | Quién avisa y cuándo | Origen |
### Ciclo de vida
Cómo se crean, arrancan y terminan los hilos y procesos (`start`, `join`, `waitFor`, interrupción...).

## 7. Ejecución y salida esperada
Cómo se compila y se lanza. Parámetros. Traza de ejemplo de la salida.

### Validación automática
Comando exacto para `scripts/validar_java.py`:
`python scripts/validar_java.py resultado/<NombreProyecto> --permitidos specs/mecanismos_permitidos.txt --main <paquete.Main> [--args "..."] [--entrada specs/entrada_prueba.txt] [--esperado "texto que debe salir siempre"] [--timeout 30]`
- `--esperado`: invariantes que tienen que cumplirse en **todas** las ejecuciones (por ejemplo «Contador final: 400000»).
  Solo los que se deduzcan del enunciado o haya confirmado el usuario.
- `--entrada`: si el programa lee de teclado, escribe en `specs/entrada_prueba.txt` los datos de prueba acordados.

## 8. Pruebas
| Prueba | Cómo se hace | Resultado esperado |
(incluye cómo comprobar que no hay condiciones de carrera: ejecutar varias veces, invariantes que deben cumplirse)

## 9. Entregables
Documentos de `resultado/` y su contenido. Nivel de comentarios. Nombre del zip.

## 10. Ficheros a generar
Árbol y tabla: | Ruta | Responsabilidad | RF |

## 11. Convenciones (de los apuntes)

## 12. Pendientes
(lo que el usuario decidió dejar fuera)
```

Escribe también **`specs/mecanismos_permitidos.txt`**: un mecanismo por línea, con un comentario `#` con su
origen. Solo los que aparecen en la sección B o C de `contexto.md` y los aprobados en la tabla E-0X.
Usa exactamente los nombres que reconoce el validador (`python scripts/validar_java.py --listar-mecanismos`): `Thread`, `Runnable`, `Callable`,
`synchronized`, `volatile`, `wait`, `notify`, `notifyAll`, `join`, `sleep`, `interrupt`, `setPriority`,
`setDaemon`, `yield`, `Semaphore`, `ReentrantLock`, `ReentrantReadWriteLock`, `Condition`, `CountDownLatch`,
`CyclicBarrier`, `Exchanger`, `Phaser`, `ExecutorService`, `Future`, `ForkJoin`, `Atomic`,
`ColeccionesConcurrentes`, `BlockingQueue`, `ColeccionesSincronizadas`, `ThreadLocal`, `Timer`,
`parallelStream`, `ProcessBuilder`, `Runtime.exec`, `Process`, `ProcessHandle`, `Pipes`, `Sockets`.

```
# Mecanismos permitidos (fuente)
Thread          # apuntes UD02.2 p.5
join            # apuntes UD02.2 p.11
interrupt       # apuntes UD02.2 p.11 (InterruptedException de join/sleep)
synchronized    # apuntes UD02.3 p.4
Semaphore       # E-01
```

Enseña al usuario las secciones 3, 4, 5, 6 y 10 y la lista de mecanismos permitidos, y pregunta:
a) la doy por buena, b) quiero cambiar algo.
Repite hasta que la confirme. **No pases a la fase 4 sin confirmación expresa.**

## Fase 4 — Generación

Invoca a **`generador-java`**: «Genera el proyecto y los entregables en resultado/ a partir de
specs/spec.md y specs/contexto.md, siguiendo tus instrucciones.»

Si informa de **huecos detectados al generar**, pregúntaselos al usuario con el formato de la ronda 5,
añade las respuestas a la tabla de información externa aprobada y vuelve a invocarlo con
«Completa resultado/ con la nueva información aprobada: <ids E-0X>».

## Fase 5 — Revisión

1. Invoca a **`revisor-java`**: «Revisa resultado/ contra specs/spec.md siguiendo tus instrucciones.»
2. Los **FALLOS** se los pasas a `generador-java` para que los corrija:
   «Corrige estos fallos en resultado/ sin cambiar nada más: <lista>».
3. Lo que salga **SIN ORIGEN** no se corrige automáticamente: **pregúntaselo al usuario** con el formato de
   la ronda 5 (aprobarlo como externo, quitarlo o sustituirlo por lo que digan los apuntes).
4. Repite la revisión, **3 vueltas como máximo**. Si siguen quedando fallos, explícaselos al usuario y pregunta cómo seguir.
5. Las **MEJORAS** no las apliques: enséñaselas y pregunta.

## Fase 6 — Entrega

1. Si se pidió zip: `python scripts/empaquetar.py resultado/<NombreProyecto> "resultado/<nombre_zip>"`.
2. Ejecuta por última vez el comando de validación de la sección 7 de la spec.
3. Enseña el árbol final de `resultado/` y un resumen: RF cubiertos, mecanismos de concurrencia usados y de
   dónde sale cada uno, información externa usada (ids E-0X) y la salida del validador.
4. Explica cómo abrirlo y ejecutarlo según el formato:
   - **Eclipse**: *File → Import → Existing Projects into Workspace* y ejecutar la clase `main`.
   - **Maven**: abrir el `pom.xml` desde el IDE, o `mvn compile exec:java` si el `pom.xml` lo permite.
   - **javac**: los comandos de compilación y ejecución del README.
5. Recuerda al usuario que lo **ejecute varias veces** (en concurrencia, que una ejecución salga bien no
   demuestra que no haya errores), que rellene la columna «Resultado obtenido» de las pruebas y que repase
   la explicación del código para la defensa.

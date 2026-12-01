# SDD-Java — Orquestador para prácticas de Java (procesos, hilos y sincronización)

Herramienta de **desarrollo guiado por especificaciones (SDD)** para Antigravity CLI (`agy`).
Convierte el material de una práctica de **Programación de Servicios y Procesos** (procesos, hilos,
sincronización, comunicación entre procesos...) que el usuario deja en `entrada/`, en un **proyecto Java**
con los documentos de entrega que pida el enunciado. Antes de generar nada, valida cada decisión con el usuario.

## Punto de entrada

**`/start`** ([.agents/skills/start/SKILL.md](.agents/skills/start/SKILL.md)) es el orquestador.
Delega en los subagentes de `.agents/agents/`.

## Ficheros de entrada (`entrada/`)

| Fichero | Rol | Obligatorio |
|---|---|---|
| `enunciado.*` (`.docx` o `.pdf`) | **Qué** hay que construir | Sí, uno |
| `apuntes*.*` o cualquier fichero dentro de `entrada/apuntes/` (`.docx`, `.pdf`) | **Cómo** se hace en clase | Sí, uno o varios |
| `documentacion.txt` | Referencia técnica (API de Java, normas de estilo...) | No |
| Cualquier otro (pdf, png, jpg, docx, txt, `.java`...) | Material de apoyo | No |

Los nombres se reconocen sin distinguir mayúsculas ni tildes. Puede haber **varios apuntes**
(por ejemplo un PDF por unidad: procesos, hilos, sincronización).

## REGLA PRINCIPAL: solo información de `entrada/`

1. Todo lo que se genera tiene que salir de **`entrada/`** o de una **respuesta del usuario**.
2. Si el enunciado pide algo que **no aparece en los apuntes** (ni en la documentación ni en el material de
   apoyo), eso es un **hueco**. **Antes** de usar información de fuera (tu conocimiento de Java, de la API de
   concurrencia, ejemplos de internet...), pregunta al usuario cómo quiere cubrirlo y enséñale exactamente
   el código que propones añadir.
3. Esto incluye especialmente los **mecanismos de concurrencia**: `Thread`/`Runnable`, `synchronized`,
   `wait`/`notify`, `join`, `sleep`, `volatile`, `Semaphore`, `ReentrantLock`, `Condition`, `ExecutorService`,
   `CountDownLatch`, colecciones concurrentes, `ProcessBuilder`/`Runtime.exec`, tuberías, sockets...
   **Solo se usan los que enseñan los apuntes**, salvo que el usuario apruebe otro.
4. La información de fuera que el usuario aprueba se apunta en la tabla **«Información externa aprobada»**
   de `specs/spec.md`. **No se puede usar nada de fuera que no esté en esa tabla.**
5. No busques en internet salvo que el usuario lo pida expresamente para un hueco concreto.

## Otras reglas

- Habla siempre en **español**.
- **El usuario valida todo**: ninguna decisión que afecte al código se toma sin preguntarle.
- Las preguntas se hacen **en el chat, por rondas**: preguntas numeradas, opciones con letras y la
  recomendada marcada. Después **para y espera** la respuesta. Nunca contestes por el usuario.
- `entrada/` es de **solo lectura**.
- Los subagentes no hablan con el usuario: todas las preguntas las hace el orquestador.
- Antes de dar el proyecto por terminado, el comando de validación de la spec
  (`python scripts/validar_java.py resultado/<Proyecto> --permitidos specs/mecanismos_permitidos.txt ...`)
  tiene que salir **sin errores**: compila, no se bloquea, cumple los invariantes y no usa mecanismos sin origen.

## Carpetas

| Carpeta | Contenido |
|---|---|
| `entrada/` | Ficheros del usuario (no se suben al repositorio). `entrada/apuntes/` para varios apuntes |
| `specs/` | `contexto.md` (lo leído), `spec.md` (lo acordado) y `mecanismos_permitidos.txt` |
| `resultado/` | Proyecto Java generado, documentos de entrega y zip |
| `.agents/skills/start/` | Orquestador `/start` |
| `.agents/agents/` | Subagentes |
| `scripts/` | `listar_entrada.py`, `extraer_docx.py`, `validar_java.py`, `empaquetar.py` |
| `vscode-sdd/` | Extensión de VS Code (barra lateral). Lee `specs/estado.json`, que escribe `/start` |

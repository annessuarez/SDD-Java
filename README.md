# SDD-Java — Orquestador de prácticas de Java (procesos, hilos y sincronización)

Herramienta de **Spec-Driven Development** para [Antigravity CLI](https://antigravity.google/docs/getting-started?tab=cli)
(`agy`). Lee el enunciado y los apuntes de una práctica de **Programación de Servicios y Procesos**, te pregunta todo lo
necesario y genera un **proyecto Java** con los documentos de entrega.

> **Solo usa lo que hay en `entrada/`.** Si el enunciado pide algo que los apuntes no explican (por ejemplo un
> `Semaphore` cuando en clase solo se ha visto `synchronized`), te enseña el código que propone y no lo usa hasta que lo apruebes.

## Estado

🚧 En construcción, paso a paso.

- [x] Paso 1: estructura base, reglas (`AGENTS.md`) y scripts comunes
- [ ] Paso 2: orquestador `/start` y subagentes
- [ ] Paso 3: validación del código Java generado (compilación y ejecución con límite de tiempo)
- [ ] Paso 4: guía para usuarios nuevos y prueba completa
- [ ] Más adelante: extensión de VS Code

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
│   ├── skills/start/            # /start (orquestador) — paso 2
│   └── agents/                  # subagentes — paso 2
├── entrada/                     # tus ficheros (no se suben al repositorio)
│   └── apuntes/                 # aquí puedes dejar varios apuntes
├── specs/                       # contexto.md y spec.md
├── resultado/                   # proyecto Java y documentos generados
└── scripts/                     # listar_entrada, extraer_docx, empaquetar
```

## Scripts

| Script | Uso |
|---|---|
| `scripts/listar_entrada.py` | `python scripts/listar_entrada.py`: lista `entrada/` y dice qué es enunciado, apuntes, documentación o apoyo |
| `scripts/extraer_docx.py` | `python scripts/extraer_docx.py fichero.docx [--imagenes carpeta]` |
| `scripts/empaquetar.py` | `python scripts/empaquetar.py resultado/Proyecto resultado/Nombre.zip` (conserva `.project` y `.classpath`, excluye `.class`) |

# SDD Java (PSP): extensión de VS Code

Barra lateral para usar el orquestador `/start` de SDD-Java con Antigravity CLI (`agy`).

- **Fases** del flujo en pasos horizontales: Leer → Preguntas → Spec → Generar → Revisar → Entrega.
- **Resumen de `entrada/`**: cuántos enunciados y apuntes hay, y qué ficheros no se pueden leer.
- **▶ Iniciar /start**: abre `agy` en la terminal «SDD Java · agy» y escribe `/start`.
- **✓ Validar proyecto**: ejecuta el comando de validación de la sección 7 de `specs/spec.md`
  (`python scripts/validar_java.py ...` con sus `--esperado`, `--permitidos`, `--main`...).
  Si todavía no hay spec, usa uno básico.
- **📂 Comprobar entrada**: ejecuta `python scripts/listar_entrada.py`.
- **Rondas de preguntas** como tarjetas: eliges las opciones y «Enviar ronda» escribe
  `1a, 2b, 3: texto` en la terminal de `agy`. El código que no sale de tus apuntes va marcado como **EXTERNO**.

El orquestador escribe `specs/estado.json` (ver `.agents/skills/start/SKILL.md`) y el panel lo lee.
Si ese fichero no existe, el panel deduce la fase por los ficheros de `specs/` y `resultado/`.

## Instalar

Desde la carpeta `vscode-sdd`:

```powershell
npm install
```
```powershell
npm run package
```
```powershell
code --install-extension sdd-java-0.1.0.vsix
```

Después abre la carpeta de SDD-Java en VS Code y aparecerá un icono nuevo (una taza) en la barra de actividad.

## Ajustes

| Ajuste | Por defecto | Para qué |
|---|---|---|
| `sddJava.comandoAgy` | `agy` | Comando que abre Antigravity CLI |
| `sddJava.esperaStartMs` | `4000` | Espera antes de escribir `/start` (súbelo si agy tarda en arrancar) |
| `sddJava.comandoPython` | *(vacío)* | Python para los scripts. Vacío = automático: `python` si está en el PATH y, si no, `py` |

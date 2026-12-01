// Extensión "SDD Java (PSP)": barra lateral para el orquestador /start de SDD-Java.
//
// El orquestador (agy) escribe specs/estado.json con la fase actual y la ronda de
// preguntas pendiente. Este panel lo lee, pinta las preguntas como tarjetas y, al
// pulsar «Enviar», escribe la respuesta («1a, 2b, 3: texto») en la terminal de agy.

const vscode = require('vscode');
const fs = require('fs');
const path = require('path');

const NOMBRE_TERMINAL_AGY = 'SDD Java · agy';
const NOMBRE_TERMINAL_SCRIPTS = 'SDD Java · Scripts';
const CLAVE_ENVIADAS = 'sddJava.rondasEnviadas';
const EXT_SOPORTADAS = ['.docx', '.pdf', '.png', '.jpg', '.jpeg', '.gif', '.webp', '.txt', '.md', '.java', '.xml', '.csv', '.json'];

function activate(context) {
  const proveedor = new PanelSdd(context);
  context.subscriptions.push(
    vscode.window.registerWebviewViewProvider('sddJava.panel', proveedor, {
      webviewOptions: { retainContextWhenHidden: true },
    }),
    vscode.commands.registerCommand('sddJava.iniciar', () => iniciarStart()),
    vscode.commands.registerCommand('sddJava.validar', () => validarProyecto()),
    vscode.commands.registerCommand('sddJava.entrada', () => comprobarEntrada()),
  );

  const raiz = carpetaRaiz();
  if (raiz) {
    const vigilante = vscode.workspace.createFileSystemWatcher(
      new vscode.RelativePattern(raiz, '{specs,resultado,entrada}/**'),
    );
    const refrescar = () => proveedor.refrescarPronto();
    vigilante.onDidCreate(refrescar);
    vigilante.onDidChange(refrescar);
    vigilante.onDidDelete(refrescar);
    context.subscriptions.push(vigilante);
  }
}

function deactivate() {}

// ---------------------------------------------------------------------------
// Utilidades de ficheros
// ---------------------------------------------------------------------------

function carpetaRaiz() {
  const carpetas = vscode.workspace.workspaceFolders || [];
  for (const c of carpetas) {
    if (fs.existsSync(path.join(c.uri.fsPath, '.agents', 'skills', 'start', 'SKILL.md'))) {
      return c.uri.fsPath;
    }
  }
  return carpetas.length ? carpetas[0].uri.fsPath : null;
}

function normalizar(nombre) {
  return nombre.toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, '');
}

function listar(dir) {
  try {
    return fs.readdirSync(dir, { withFileTypes: true });
  } catch {
    return [];
  }
}

// Recorre entrada/ igual que scripts/listar_entrada.py: enunciado* , apuntes* o entrada/apuntes/**.
function ficherosEntrada(raiz) {
  const base = path.join(raiz, 'entrada');
  const res = { enunciado: [], apuntes: [], documentacion: [], apoyo: [], noSoportados: [] };
  const recorrer = (dir, carpetas) => {
    for (const e of listar(dir)) {
      if (e.isDirectory()) {
        recorrer(path.join(dir, e.name), carpetas.concat(normalizar(e.name)));
        continue;
      }
      if (!e.isFile() || e.name === '.gitkeep') continue;
      const nombre = normalizar(e.name);
      const relativa = path.relative(base, path.join(dir, e.name)).replace(/\\/g, '/');
      if (!EXT_SOPORTADAS.includes(path.extname(nombre))) {
        res.noSoportados.push(relativa);
        continue;
      }
      if (carpetas.includes('apuntes') || nombre.startsWith('apuntes')) res.apuntes.push(relativa);
      else if (nombre.startsWith('enunciado')) res.enunciado.push(relativa);
      else if (nombre.startsWith('documentacion')) res.documentacion.push(relativa);
      else res.apoyo.push(relativa);
    }
  };
  recorrer(base, []);
  return res;
}

// Proyectos Java generados: carpetas de resultado/ con pom.xml, .project o src/.
function proyectosGenerados(raiz) {
  const res = path.join(raiz, 'resultado');
  return listar(res)
    .filter((e) => e.isDirectory())
    .filter((e) => ['pom.xml', '.project', 'src'].some((f) => fs.existsSync(path.join(res, e.name, f))))
    .map((e) => e.name);
}

function leerEstado(raiz) {
  const ruta = path.join(raiz, 'specs', 'estado.json');
  let estado = null;
  let errorJson = null;
  if (fs.existsSync(ruta)) {
    try {
      estado = JSON.parse(fs.readFileSync(ruta, 'utf8'));
    } catch (e) {
      errorJson = `specs/estado.json no es JSON válido: ${e.message}`;
    }
  }

  const f = ficherosEntrada(raiz);
  const entrada = {
    enunciado: f.enunciado.length,
    apuntes: f.apuntes.length,
    varios: f.enunciado.length > 1,
    noSoportados: f.noSoportados,
  };
  const proyectos = proyectosGenerados(raiz);

  if (estado && typeof estado === 'object') {
    return {
      fase: Number(estado.fase) || 0,
      detalle: estado.detalle || '',
      terminado: !!estado.terminado,
      ronda: estado.ronda || null,
      inferido: false,
      entrada,
      proyectos,
      errorJson,
    };
  }

  // Sin estado.json: se deduce la fase por los ficheros que existen.
  let fase = 0;
  let detalle = 'Aún no se ha lanzado /start.';
  if (fs.existsSync(path.join(raiz, 'specs', 'contexto.md'))) {
    fase = 2;
    detalle = 'specs/contexto.md ya existe.';
  }
  if (fs.existsSync(path.join(raiz, 'specs', 'spec.md'))) {
    fase = 3;
    detalle = 'specs/spec.md ya existe.';
  }
  if (proyectos.length) {
    fase = 5;
    detalle = 'Hay un proyecto Java en resultado/.';
  }
  if (listar(path.join(raiz, 'resultado')).some((e) => e.isFile() && e.name.endsWith('.zip'))) {
    fase = 6;
    detalle = 'Hay un zip en resultado/.';
  }
  return { fase, detalle, terminado: false, ronda: null, inferido: true, entrada, proyectos, errorJson };
}

// Comando de validación: el de la sección 7 de specs/spec.md (con --esperado, --permitidos...)
// o, si no hay spec, uno básico.
function comandoValidacion(raiz, proyecto, python) {
  const spec = path.join(raiz, 'specs', 'spec.md');
  if (fs.existsSync(spec)) {
    const texto = fs.readFileSync(spec, 'utf8');
    // Vale tanto `python scripts/validar_java.py ...` en línea como dentro de un bloque ``` ```.
    const candidatos = [...texto.matchAll(/(?:^|`)[ \t]*(py(?:thon\d*)?[ \t]+scripts[\\/]validar_java\.py[^`\n]*)/gm)]
      .map((m) => m[1].trim())
      .filter((c) => !c.includes('<') && !c.includes('[') && c.includes(proyecto));
    if (candidatos.length) return { comando: candidatos[0].replace(/^py(?:thon\d*)?\b/, python), deSpec: true };
  }
  const permitidos = fs.existsSync(path.join(raiz, 'specs', 'mecanismos_permitidos.txt'))
    ? ' --permitidos specs/mecanismos_permitidos.txt'
    : '';
  return { comando: `${python} scripts/validar_java.py "resultado/${proyecto}"${permitidos}`, deSpec: false };
}

// Comando de Python: el del ajuste si el usuario lo ha cambiado; si no, «python» si existe en el PATH
// y, si no, el lanzador «py» (habitual en Windows cuando python.exe no está en el PATH).
function enPath(ejecutable) {
  const exts = process.platform === 'win32' ? (process.env.PATHEXT || '.EXE;.CMD;.BAT').split(';') : [''];
  for (const dir of (process.env.PATH || '').split(path.delimiter)) {
    if (!dir || /WindowsApps/i.test(dir)) continue; // alias de la Microsoft Store: abre la tienda, no Python
    for (const ext of exts) {
      if (fs.existsSync(path.join(dir, ejecutable + ext.toLowerCase())) || fs.existsSync(path.join(dir, ejecutable + ext))) {
        return true;
      }
    }
  }
  return false;
}

function comandoPython() {
  const config = vscode.workspace.getConfiguration('sddJava');
  const info = config.inspect('comandoPython') || {};
  const elegido = info.workspaceFolderValue ?? info.workspaceValue ?? info.globalValue;
  if (elegido) return elegido;
  if (enPath('python')) return 'python';
  if (enPath('py')) return 'py';
  return 'python';
}

// ---------------------------------------------------------------------------
// Terminales
// ---------------------------------------------------------------------------

function buscarTerminal(nombre) {
  return vscode.window.terminals.find((t) => t.name === nombre && t.exitStatus === undefined);
}

function terminalScripts(raiz) {
  let terminal = buscarTerminal(NOMBRE_TERMINAL_SCRIPTS);
  if (!terminal) terminal = vscode.window.createTerminal({ name: NOMBRE_TERMINAL_SCRIPTS, cwd: raiz });
  terminal.show();
  return terminal;
}

function escribirEnTui(terminal, texto) {
  // Los CLI con interfaz de texto esperan Enter como \r, enviado aparte del texto.
  terminal.sendText(texto, false);
  setTimeout(() => terminal.sendText('\r', false), 150);
}

function iniciarStart() {
  const raiz = carpetaRaiz();
  if (!raiz) {
    vscode.window.showErrorMessage('Abre la carpeta de SDD-Java en VS Code.');
    return;
  }
  const config = vscode.workspace.getConfiguration('sddJava');
  let terminal = buscarTerminal(NOMBRE_TERMINAL_AGY);
  if (terminal) {
    terminal.show();
    escribirEnTui(terminal, '/start');
    return;
  }
  terminal = vscode.window.createTerminal({ name: NOMBRE_TERMINAL_AGY, cwd: raiz });
  terminal.show();
  terminal.sendText(config.get('comandoAgy', 'agy'), true);
  setTimeout(() => escribirEnTui(terminal, '/start'), config.get('esperaStartMs', 4000));
}

async function validarProyecto() {
  const raiz = carpetaRaiz();
  if (!raiz) return;
  const proyectos = proyectosGenerados(raiz);
  if (!proyectos.length) {
    vscode.window.showWarningMessage('No hay ningún proyecto Java en resultado/ (carpeta con pom.xml, .project o src/).');
    return;
  }
  let proyecto = proyectos[0];
  if (proyectos.length > 1) {
    proyecto = await vscode.window.showQuickPick(proyectos, { placeHolder: '¿Qué proyecto quieres validar?' });
    if (!proyecto) return;
  }
  const python = comandoPython();
  const { comando, deSpec } = comandoValidacion(raiz, proyecto, python);
  if (!deSpec) {
    vscode.window.showInformationMessage(
      'No encuentro el comando de validación en specs/spec.md: uso uno básico (sin --esperado ni --main).',
    );
  }
  terminalScripts(raiz).sendText(comando, true);
}

function comprobarEntrada() {
  const raiz = carpetaRaiz();
  if (!raiz) return;
  const python = comandoPython();
  terminalScripts(raiz).sendText(`${python} scripts/listar_entrada.py`, true);
}

async function enviarRespuesta(texto) {
  let terminal = buscarTerminal(NOMBRE_TERMINAL_AGY);
  if (!terminal) {
    const activa = vscode.window.activeTerminal;
    if (activa && activa.exitStatus === undefined) {
      const ok = await vscode.window.showInformationMessage(
        `No encuentro la terminal «${NOMBRE_TERMINAL_AGY}». ¿Envío la respuesta a la terminal «${activa.name}»?`,
        'Enviar',
        'Copiar al portapapeles',
      );
      if (ok === 'Enviar') terminal = activa;
      else if (ok === 'Copiar al portapapeles') {
        await vscode.env.clipboard.writeText(texto);
        return 'copiada';
      } else return null;
    } else {
      await vscode.env.clipboard.writeText(texto);
      vscode.window.showWarningMessage(
        'agy no está abierto en una terminal. He copiado la respuesta al portapapeles; pégala donde esté agy.',
      );
      return 'copiada';
    }
  }
  terminal.show(true);
  escribirEnTui(terminal, texto);
  return 'enviada';
}

// ---------------------------------------------------------------------------
// Panel (webview de la barra lateral)
// ---------------------------------------------------------------------------

class PanelSdd {
  constructor(context) {
    this.context = context;
    this.vista = null;
    this.temporizador = null;
  }

  resolveWebviewView(vista) {
    this.vista = vista;
    const media = vscode.Uri.joinPath(this.context.extensionUri, 'media');
    vista.webview.options = { enableScripts: true, localResourceRoots: [media] };
    vista.webview.html = this.html(vista.webview, media);

    vista.webview.onDidReceiveMessage(async (msg) => {
      switch (msg.tipo) {
        case 'listo':
          this.refrescar();
          break;
        case 'iniciar':
          iniciarStart();
          break;
        case 'validar':
          validarProyecto();
          break;
        case 'entrada':
          comprobarEntrada();
          break;
        case 'enviar': {
          const resultado = await enviarRespuesta(msg.texto);
          if (resultado) {
            const enviadas = this.context.workspaceState.get(CLAVE_ENVIADAS, {});
            enviadas[msg.rondaId] = msg.texto;
            await this.context.workspaceState.update(CLAVE_ENVIADAS, enviadas);
            this.refrescar();
          }
          break;
        }
        case 'reabrir': {
          const enviadas = this.context.workspaceState.get(CLAVE_ENVIADAS, {});
          delete enviadas[msg.rondaId];
          await this.context.workspaceState.update(CLAVE_ENVIADAS, enviadas);
          this.refrescar();
          break;
        }
      }
    });
    vista.onDidChangeVisibility(() => vista.visible && this.refrescar());
  }

  refrescarPronto() {
    clearTimeout(this.temporizador);
    this.temporizador = setTimeout(() => this.refrescar(), 250);
  }

  refrescar() {
    if (!this.vista) return;
    const raiz = carpetaRaiz();
    if (!raiz) {
      this.vista.webview.postMessage({ tipo: 'estado', estado: null });
      return;
    }
    const estado = leerEstado(raiz);
    const enviadas = this.context.workspaceState.get(CLAVE_ENVIADAS, {});
    if (estado.ronda) {
      const id = String(estado.ronda.id || `ronda-${estado.ronda.numero || ''}-${estado.ronda.tema || ''}`);
      estado.ronda.id = id;
      estado.respuestaEnviada = enviadas[id] || null;
    }
    this.vista.webview.postMessage({ tipo: 'estado', estado });
  }

  html(webview, media) {
    const nonce = Array.from({ length: 32 }, () => Math.floor(Math.random() * 36).toString(36)).join('');
    const css = webview.asWebviewUri(vscode.Uri.joinPath(media, 'panel.css'));
    const js = webview.asWebviewUri(vscode.Uri.joinPath(media, 'panel.js'));
    return `<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="UTF-8">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src ${webview.cspSource}; script-src 'nonce-${nonce}';">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<link href="${css}" rel="stylesheet">
<title>SDD Java (PSP)</title>
</head>
<body>
<div id="app"></div>
<script nonce="${nonce}" src="${js}"></script>
</body>
</html>`;
  }
}

module.exports = { activate, deactivate, _pruebas: { comandoPython, ficherosEntrada, proyectosGenerados, comandoValidacion, normalizar } };

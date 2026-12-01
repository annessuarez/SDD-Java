// Interfaz de la barra lateral. Recibe el estado desde extension.js y le devuelve
// las acciones del usuario (iniciar, validar, enviar respuesta).
(function () {
  const vscode = acquireVsCodeApi();
  const app = document.getElementById('app');
  const FASES = ['Leer', 'Preguntas', 'Spec', 'Generar', 'Revisar', 'Entrega'];

  // Selecciones del usuario por ronda: { [rondaId]: { [num]: { letra, otra } } }
  let selecciones = (vscode.getState() || {}).selecciones || {};
  let estado = null;

  function guardar() {
    vscode.setState({ selecciones });
  }

  function el(etiqueta, atributos, ...hijos) {
    const nodo = document.createElement(etiqueta);
    for (const [k, v] of Object.entries(atributos || {})) {
      if (v === undefined || v === null || v === false) continue;
      if (k === 'clase') nodo.className = v;
      else if (k.startsWith('on')) nodo.addEventListener(k.slice(2), v);
      else nodo.setAttribute(k, v === true ? '' : v);
    }
    for (const h of hijos.flat()) {
      if (h === null || h === undefined || h === false) continue;
      nodo.appendChild(typeof h === 'string' ? document.createTextNode(h) : h);
    }
    return nodo;
  }

  // -------------------------------------------------------------------------
  // Pasos (fases)
  // -------------------------------------------------------------------------
  function pasos(e) {
    const fila = el('ol', { clase: 'pasos', 'aria-label': 'Fases del orquestador' });
    FASES.forEach((nombre, i) => {
      const n = i + 1;
      let clase = 'pendiente';
      if (e.terminado || n < e.fase) clase = 'hecho';
      else if (n === e.fase) clase = 'actual';
      fila.appendChild(
        el('li', { clase: `paso ${clase}`, title: `Fase ${n}: ${nombre}` },
          el('span', { clase: 'circulo' }, clase === 'hecho' ? '✓' : String(n)),
          el('span', { clase: 'etiqueta' }, nombre)),
      );
    });
    return fila;
  }

  function cabecera(e) {
    // Si el detalle ya es «Fase N/6 — …» (lo escribe el orquestador), se usa como título.
    const detalleEsTitulo = /^\s*\**\s*Fase\s+\d/i.test(e.detalle || '');
    if (detalleEsTitulo) e = Object.assign({}, e, { titulo: e.detalle.replace(/\*/g, '').trim(), detalle: '' });
    const titulo = e.titulo ? e.titulo : e.terminado
      ? 'Terminado'
      : e.fase > 0
        ? `Fase ${e.fase}/6 — ${FASES[e.fase - 1]}`
        : 'Sin empezar';
    return el('section', { clase: 'bloque' },
      pasos(e),
      el('div', { clase: 'estado-texto' },
        el('strong', {}, titulo),
        e.detalle ? el('span', { clase: 'detalle' }, e.detalle) : null,
        e.inferido && e.fase > 0 ? el('span', { clase: 'nota' }, '(deducido por los ficheros)') : null),
      e.errorJson ? el('div', { clase: 'aviso error' }, e.errorJson) : null,
      resumenEntrada(e.entrada),
    );
  }

  function resumenEntrada(ent) {
    const faltan = [];
    if (!ent.enunciado) faltan.push('el enunciado (enunciado.docx o .pdf)');
    if (!ent.apuntes) faltan.push('algún apunte (en entrada/apuntes/ o apuntes*.pdf)');
    const avisos = [];
    if (faltan.length) avisos.push(el('div', { clase: 'aviso' }, 'Falta en entrada/: ', faltan.join(' y ')));
    if (ent.varios) avisos.push(el('div', { clase: 'aviso' }, 'Hay más de un enunciado: /start te preguntará cuál usar.'));
    if (ent.noSoportados && ent.noSoportados.length) {
      avisos.push(el('div', { clase: 'aviso' }, 'No se pueden leer: ', ent.noSoportados.join(', '),
        '. Conviértelos a PDF o DOCX.'));
    }
    if (!faltan.length) {
      avisos.unshift(el('div', { clase: 'nota entrada-ok' },
        `entrada/: ${ent.enunciado} enunciado · ${ent.apuntes} apunte${ent.apuntes === 1 ? '' : 's'}`));
    }
    return avisos;
  }

  function botones(e) {
    const proyectos = (e && e.proyectos) || [];
    return el('section', { clase: 'bloque botones' },
      el('button', { clase: 'primario', onclick: () => vscode.postMessage({ tipo: 'iniciar' }) }, '▶  Iniciar /start'),
      el('button', {
        clase: 'secundario',
        disabled: proyectos.length ? false : true,
        title: proyectos.length ? `Proyecto: ${proyectos.join(', ')}` : 'Todavía no hay ningún proyecto en resultado/',
        onclick: () => vscode.postMessage({ tipo: 'validar' }),
      }, '✓  Validar proyecto'),
      el('button', { clase: 'secundario', onclick: () => vscode.postMessage({ tipo: 'entrada' }) }, '📂  Comprobar entrada'),
    );
  }

  // -------------------------------------------------------------------------
  // Ronda de preguntas
  // -------------------------------------------------------------------------
  function textoRespuesta(ronda) {
    const sel = selecciones[ronda.id] || {};
    const partes = [];
    for (const p of ronda.preguntas || []) {
      const s = sel[p.num];
      if (!s) return null;
      if (s.letra === '__otra') {
        if (!s.otra || !s.otra.trim()) return null;
        partes.push(`${p.num}: ${s.otra.trim().replace(/\s*\n\s*/g, ' ')}`);
      } else {
        partes.push(/\d$/.test(p.num) ? `${p.num}${s.letra}` : `${p.num} ${s.letra}`);
      }
    }
    return partes.join(', ');
  }

  function elegir(ronda, num, letra) {
    selecciones[ronda.id] = selecciones[ronda.id] || {};
    const previa = selecciones[ronda.id][num] || {};
    selecciones[ronda.id][num] = { letra, otra: previa.otra || '' };
    guardar();
    pintar();
  }

  function tarjeta(ronda, p) {
    const sel = (selecciones[ronda.id] || {})[p.num] || {};
    const opciones = (p.opciones || []).map((o) => {
      const marcada = sel.letra === o.letra;
      return el('button', {
        clase: `opcion${marcada ? ' marcada' : ''}${o.externo ? ' externa' : ''}`,
        role: 'radio',
        'aria-checked': marcada ? 'true' : 'false',
        onclick: () => elegir(ronda, p.num, o.letra),
      },
      el('span', { clase: 'radio' }),
      el('span', { clase: 'opcion-cuerpo' },
        el('span', { clase: 'opcion-texto' },
          el('b', {}, `${o.letra}) `), o.texto,
          o.recomendada ? el('span', { clase: 'chip recomendada' }, '★ Recomendada') : null,
          o.externo ? el('span', { clase: 'chip externo' }, 'EXTERNO') : null),
        o.codigo ? el('pre', { clase: 'codigo' }, o.codigo) : null,
        o.fuente ? el('span', { clase: 'fuente' }, `Fuente: ${o.fuente}`) : null));
    });

    if (p.otra !== false) {
      const marcada = sel.letra === '__otra';
      opciones.push(
        el('div', { clase: `opcion otra${marcada ? ' marcada' : ''}` },
          el('button', {
            clase: 'otra-boton',
            role: 'radio',
            'aria-checked': marcada ? 'true' : 'false',
            onclick: () => elegir(ronda, p.num, '__otra'),
          }, el('span', { clase: 'radio' }), el('span', {}, 'Otra')),
          marcada
            ? el('textarea', {
              rows: '2',
              placeholder: 'Escribe tu respuesta…',
              oninput: (ev) => {
                selecciones[ronda.id][p.num].otra = ev.target.value;
                guardar();
                actualizarEnviar(ronda);
              },
            })
            : null),
      );
    }

    const nodo = el('div', { clase: 'tarjeta', role: 'radiogroup', 'aria-label': p.texto },
      el('div', { clase: 'pregunta' }, el('span', { clase: 'num' }, p.num), el('span', {}, p.texto)),
      p.contexto ? el('p', { clase: 'contexto' }, p.contexto) : null,
      ...opciones);

    const area = nodo.querySelector('textarea');
    if (area) area.value = sel.otra || '';
    return nodo;
  }

  function actualizarEnviar(ronda) {
    const texto = textoRespuesta(ronda);
    const boton = document.getElementById('enviar');
    const vista = document.getElementById('vista-previa');
    if (boton) boton.disabled = !texto;
    if (vista) vista.textContent = texto || 'Contesta todas las preguntas para enviar.';
  }

  function marcarRecomendadas(ronda) {
    selecciones[ronda.id] = selecciones[ronda.id] || {};
    for (const p of ronda.preguntas || []) {
      const rec = (p.opciones || []).find((o) => o.recomendada);
      if (rec && !selecciones[ronda.id][p.num]) selecciones[ronda.id][p.num] = { letra: rec.letra, otra: '' };
    }
    guardar();
    pintar();
  }

  function seccionRonda(e) {
    const ronda = e.ronda;
    if (!ronda || !Array.isArray(ronda.preguntas) || !ronda.preguntas.length) {
      return el('section', { clase: 'bloque vacio' },
        el('p', {}, 'No hay preguntas pendientes.'),
        el('p', { clase: 'nota' }, 'Cuando agy haga una ronda de preguntas, aparecerá aquí como formulario.'));
    }

    const titulo = `Ronda ${ronda.numero != null ? ronda.numero : ''}${ronda.tema ? ' — ' + ronda.tema : ''}`.trim();

    if (e.respuestaEnviada) {
      return el('section', { clase: 'bloque' },
        el('h2', {}, titulo),
        el('div', { clase: 'enviada' },
          el('span', {}, 'Respuesta enviada:'),
          el('code', {}, e.respuestaEnviada),
          el('span', { clase: 'nota' }, 'Esperando a que agy siga…')),
        el('button', {
          clase: 'enlace',
          onclick: () => vscode.postMessage({ tipo: 'reabrir', rondaId: ronda.id }),
        }, 'Volver a responder esta ronda'));
    }

    const hayRecomendadas = ronda.preguntas.some((p) => (p.opciones || []).some((o) => o.recomendada));
    return el('section', { clase: 'bloque' },
      el('div', { clase: 'ronda-cabecera' },
        el('h2', {}, titulo),
        hayRecomendadas
          ? el('button', { clase: 'enlace', onclick: () => marcarRecomendadas(ronda) }, 'Marcar recomendadas')
          : null),
      ronda.intro ? el('p', { clase: 'contexto' }, ronda.intro) : null,
      ...ronda.preguntas.map((p) => tarjeta(ronda, p)),
      el('div', { clase: 'pie' },
        el('code', { id: 'vista-previa', clase: 'vista-previa' }),
        el('button', {
          id: 'enviar',
          clase: 'primario',
          onclick: () => {
            const texto = textoRespuesta(ronda);
            if (texto) vscode.postMessage({ tipo: 'enviar', rondaId: ronda.id, texto });
          },
        }, 'Enviar ronda →')));
  }

  // -------------------------------------------------------------------------
  function pintar() {
    const foco = document.activeElement && document.activeElement.tagName === 'TEXTAREA';
    const scroll = window.scrollY;
    app.replaceChildren();
    if (!estado) {
      app.appendChild(el('p', { clase: 'nota' }, 'Abre la carpeta de SDD-Java para usar el panel.'));
      return;
    }
    app.append(cabecera(estado), botones(estado), seccionRonda(estado));
    if (estado.ronda && !estado.respuestaEnviada) actualizarEnviar(estado.ronda);
    window.scrollTo(0, scroll);
    if (foco) {
      const area = app.querySelector('textarea');
      if (area) {
        area.focus();
        area.setSelectionRange(area.value.length, area.value.length);
      }
    }
  }

  window.addEventListener('message', (ev) => {
    if (ev.data && ev.data.tipo === 'estado') {
      estado = ev.data.estado;
      pintar();
    }
  });

  vscode.postMessage({ tipo: 'listo' });
})();

/* SINAPSIS · TU LANDING — la persona arma su landing con SU Claude (llave propia o copiar y pegar). Costo para SINAPSIS: 0.
   La llave de Claude queda SOLO en el navegador de la persona (localStorage) y la app habla con Claude directo desde ahí.
   Usa el puente window.__S de app.js y el motor window.LANDING_FORMATOS (landing-formatos.js). */
(() => {
const S = () => window.__S, F = () => window.LANDING_FORMATOS;
const $ = s => document.querySelector(s), $$ = s => [...document.querySelectorAll(s)];
const esc = s => S().esc(s);
const LLAVE = 'sinapsis_claude_llave', MODELO = 'sinapsis_claude_modelo';
const MODELOS = [['claude-sonnet-5-5', 'Sonnet 5.5 · rápido y barato (recomendado)'], ['claude-opus-5-5', 'Opus 5.5 · el más potente']];
const L = { lista: null, actual: null, paso: 'lista', tab: 'ia', vista: 'compu', ocupado: false, chat: [] };

if (!document.getElementById('landing-css')) {
  const st = document.createElement('style'); st.id = 'landing-css';
  st.textContent = `
  .ld-gal{display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:16px}
  .ld-fmt{border:1px solid var(--linea);border-radius:16px;overflow:hidden;background:rgba(6,10,8,.5);cursor:pointer;text-align:left;transition:.2s;padding:0;color:inherit}
  .ld-fmt:hover,.ld-fmt.on{border-color:var(--oro);transform:translateY(-3px)}
  .ld-mini{height:190px;overflow:hidden;position:relative;background:#000;pointer-events:none}.ld-mini img{width:100%;height:100%;object-fit:cover;object-position:left top;display:block}
  .ld-fmt .tx{padding:12px 14px}.ld-fmt b{display:block;font-size:15px}.ld-fmt small{color:var(--tenue);font-size:12.5px}
  .ld-ed{display:grid;grid-template-columns:380px 1fr;gap:16px;align-items:start}
  @media(max-width:1100px){.ld-ed{grid-template-columns:1fr}}
  .ld-panel{position:sticky;top:12px;max-height:calc(100vh - 110px);overflow:auto;padding:16px}
  .ld-tabs{display:flex;gap:4px;margin-bottom:14px;flex-wrap:wrap}.ld-tabs button{padding:7px 12px;border-radius:10px;border:1px solid var(--linea);font-size:12.5px}.ld-tabs button.on{border-color:var(--oro);color:var(--oro2);background:rgba(177,140,255,.08)}
  .ld-c{margin-bottom:12px}.ld-c label{display:block;font-size:10px;letter-spacing:.22em;text-transform:uppercase;color:var(--oro);font-weight:800;margin-bottom:5px}.ld-c .ay{font-size:12px;color:var(--tenue);margin:-2px 0 6px}
  .ld-c textarea{min-height:70px;resize:vertical}.ld-g2{display:grid;grid-template-columns:1fr 1fr;gap:8px}
  .ld-grupo{border:1px solid var(--linea);border-radius:12px;padding:12px;margin-bottom:12px}.ld-grupo>b{display:block;font-size:12px;letter-spacing:.14em;text-transform:uppercase;color:var(--hueso2);margin-bottom:10px}
  .ld-prev{border:1px solid var(--linea);border-radius:16px;overflow:hidden;background:#000}
  .ld-prev .bar{display:flex;justify-content:space-between;align-items:center;gap:8px;padding:8px 12px;border-bottom:1px solid var(--linea);background:rgba(10,10,14,.9);flex-wrap:wrap}
  .ld-prev .bar .seg button{padding:5px 10px;border-radius:8px;font-size:12px;border:1px solid transparent}.ld-prev .bar .seg button.on{border-color:var(--linea);background:rgba(255,255,255,.06)}
  .ld-marco{display:flex;justify-content:center;background:#08080b;height:calc(100vh - 170px);min-height:560px}
  .ld-marco iframe{border:0;width:100%;height:100%;background:#000}.ld-marco.movil iframe{width:390px;border-left:1px solid var(--linea);border-right:1px solid var(--linea)}
  .ld-chat{display:flex;flex-direction:column;gap:8px;max-height:220px;overflow:auto;margin-bottom:10px}
  .ld-msg{padding:9px 12px;border-radius:12px;font-size:13px;line-height:1.5;white-space:pre-wrap}.ld-msg.yo{background:rgba(177,140,255,.12);align-self:flex-end;max-width:90%}.ld-msg.ia{background:rgba(255,255,255,.04);border:1px solid var(--linea);max-width:95%}
  .ld-aviso{font-size:12.5px;color:var(--tenue);line-height:1.55;background:rgba(255,255,255,.03);border:1px solid var(--linea);border-radius:12px;padding:10px 12px;margin:10px 0}
  .ld-card{display:flex;gap:14px;align-items:center;padding:14px;border:1px solid var(--linea);border-radius:14px;cursor:pointer;text-align:left;width:100%;color:inherit;background:rgba(6,10,8,.4)}.ld-card:hover{border-color:var(--oro)}
  .ld-card .ic{width:54px;height:54px;border-radius:12px;display:grid;place-items:center;font-size:22px;background:radial-gradient(circle at 30% 30%,#3a2a6b,#0b0b0d)}
  .ld-girando{display:inline-block;width:14px;height:14px;border:2px solid var(--oro);border-right-color:transparent;border-radius:50%;animation:ldg .8s linear infinite;vertical-align:-2px;margin-right:6px}@keyframes ldg{to{transform:rotate(360deg)}}`;
  document.head.appendChild(st);
}

/* ---------- datos ---------- */
const col = () => S().pb.collection('landings');
const uid = () => S().yo().id;
async function cargarLista() { L.lista = await col().getFullList({ filter: `user = "${uid()}"`, sort: '-updated' }); return L.lista; }
let tGuardar;
function guardarLuego() { clearTimeout(tGuardar); tGuardar = setTimeout(guardar, 900); }
async function guardar() {
  const a = L.actual; if (!a) return;
  const cuerpo = { nombre: a.nombre || a.datos?.marca || 'Mi landing', formato: a.formato, datos: a.datos, brief: a.brief || {} };
  try { if (a.id) await col().update(a.id, cuerpo); else { const r = await col().create({ ...cuerpo, user: uid() }); a.id = r.id; } const g = $('#ld-guardado'); if (g) g.textContent = 'Guardado ✓'; }
  catch (e) { S().toast('No pude guardar: ' + e.message); }
}

/* ---------- IA: el pedido ---------- */
const MOLDE = `{
  "marca": "nombre de la marca o la persona",
  "hero": { "kicker": "3-5 palabras: para quién es", "titulo": "frase corta de 2-5 palabras", "destacado": "continuación de 2-5 palabras que se pinta distinta", "bajada": "1-2 oraciones: qué resultado concreto logra y en cuánto tiempo, sin exagerar", "cta": "2-4 palabras" },
  "problema": { "titulo": "2-4 palabras", "destacado": "2-4 palabras", "texto": "1-2 oraciones con el dolor real", "puntos": ["3 frases cortas que el cliente diría"] },
  "pilares": { "titulo": "2-3 palabras", "destacado": "1-3 palabras", "items": [{ "titulo": "2-3 palabras", "texto": "1 oración" }] },
  "oferta": { "titulo": "2-4 palabras", "destacado": "1-3 palabras", "nombre": "nombre del producto o servicio", "precio": "como lo escribió la persona, o vacío", "precioAntes": "solo si la persona dio un precio anterior real, si no vacío", "incluye": ["4-6 cosas concretas que recibe"], "cta": "2-4 palabras", "nota": "garantía, cupos o condición real, o vacío" },
  "testimonios": [{ "texto": "", "nombre": "", "rol": "" }],
  "faq": [{ "p": "pregunta real que frena la compra", "r": "respuesta corta" }],
  "cierre": { "titulo": "2-4 palabras", "destacado": "2-4 palabras", "cta": "2-4 palabras" }
}`;
const SISTEMA = `Sos un redactor de páginas de venta de primer nivel. Escribís landings cortas, claras y que venden sin exagerar.
Devolvé SOLO un objeto JSON válido (sin texto antes ni después, sin bloques de código) con esta forma exacta:
${MOLDE}
Reglas:
- Escribí en el idioma y con el trato que indique la persona; si no dice nada, español neutro con "tú".
- Frases cortas, concretas, en el idioma del cliente. Nada de jerga de marketing ni palabras vacías ("transformá tu vida", "desbloqueá tu potencial").
- Nunca inventes números, resultados, premios, testimonios ni precios. Si la persona no dio testimonios reales, devolvé "testimonios": []. Si no dio precio, "precio": "".
- Nada de promesas médicas, de dinero garantizado ni afirmaciones que no se puedan sostener.
- 3 a 4 pilares, 2 a 4 preguntas frecuentes.
- "titulo" + "destacado" se leen como una sola frase partida en dos.`;
function pedidoCrear(b) {
  return `Armá la landing con esta información de la persona:
- Marca o nombre: ${b.marca || '(no dijo)'}
- Qué vende: ${b.que || '(no dijo)'}
- Para quién: ${b.quien || '(no dijo)'}
- Qué resultado logra el cliente: ${b.resultado || '(no dijo)'}
- Precio: ${b.precio || '(no dijo)'}
- Qué incluye: ${b.incluye || '(no dijo)'}
- Testimonios reales: ${b.testimonios || '(ninguno)'}
- Idioma y trato: ${b.idioma || 'español neutro con tú'}
- Más contexto: ${b.extra || '(nada)'}`;
}
function pedidoCambio(datos, orden) {
  const limpio = { ...datos }; delete limpio.contacto; delete limpio.colores; delete limpio.figura; delete limpio.pixel; delete limpio.imagen;
  return `Esta es la landing actual en JSON:\n${JSON.stringify(limpio)}\n\nLa persona pide este cambio: "${orden}"\n\nAplicá SOLO lo que pide y devolvé el JSON completo actualizado, con la misma forma.`;
}
function leerJSON(txt) {
  const t = String(txt || '').replace(/```(json)?/g, '');
  const i = t.indexOf('{'), j = t.lastIndexOf('}');
  if (i < 0 || j < i) throw new Error('La respuesta no trae la landing (falta el JSON). Probá de nuevo.');
  const o = JSON.parse(t.slice(i, j + 1));
  if (!o.hero) throw new Error('La respuesta no tiene la forma esperada. Probá de nuevo.');
  return o;
}
let SDK = null;
async function claude(texto) {
  const llave = localStorage.getItem(LLAVE); if (!llave) throw new Error('Primero pegá tu llave de Claude.');
  if (!SDK) SDK = (await import('https://esm.sh/@anthropic-ai/sdk')).default;
  const cli = new SDK({ apiKey: llave, dangerouslyAllowBrowser: true });
  const modelo = localStorage.getItem(MODELO) || MODELOS[0][0];
  let msg;
  try {
    msg = await cli.beta.messages.stream({ model: modelo, max_tokens: 16000, output_config: { effort: 'medium' }, betas: ['server-side-fallback-2026-07-01'], fallbacks: 'default',
      system: SISTEMA, messages: [{ role: 'user', content: texto }] }).finalMessage();
  } catch (e) {
    const s = e?.status;
    if (s === 401) throw new Error('Tu llave de Claude no es válida. Revisala en console.anthropic.com.');
    if (s === 402 || /credit|balance/i.test(e?.message || '')) throw new Error('Tu cuenta de Claude no tiene crédito. Cargá saldo en console.anthropic.com.');
    if (s === 429) throw new Error('Claude está saturado para tu cuenta. Esperá un minuto y probá de nuevo.');
    throw new Error('Claude no respondió: ' + (e?.message || e));
  }
  if (msg.stop_reason === 'refusal') throw new Error('Claude no quiso escribir esto. Revisá que el pedido no tenga promesas o temas sensibles.');
  return msg.content.filter(b => b.type === 'text').map(b => b.text).join('');
}

/* ---------- vistas ---------- */
function cab(t, sub, der = '') {
  return `<div class="fila" style="justify-content:space-between;flex-wrap:wrap;gap:12px;margin-bottom:18px"><div><div class="eyebrow">Herramienta</div><h1 style="margin:6px 0 4px">${t}</h1><p class="muted">${sub}</p></div><div class="fila" style="gap:8px">${der}</div></div>`;
}
function vLista() {
  return cab('Tu <em>landing</em>', 'Páginas que rompen con lo de siempre, escritas con tu Claude. Elegís el formato, la IA escribe y vos ajustás.', '<button class="btn oro" id="ld-nueva">+ Crear una landing</button>') +
    `<div id="ld-lista" class="grid g2"><div class="card muted">Cargando…</div></div>
    <h3 style="margin:28px 0 12px">Formatos disponibles</h3><div class="ld-gal">${F().lista.map(f => `<div class="ld-fmt" style="cursor:default"><div class="ld-mini"><img src="minis/${f.id}.jpg" alt="${esc(f.nombre)}" loading="lazy"></div><div class="tx"><b>${esc(f.nombre)}</b><small>${esc(f.desc)}</small></div></div>`).join('')}</div>`;
}
function vBrief() {
  const b = L.actual.brief || {};
  const c = (k, lab, ay, area) => `<div class="ld-c"><label>${lab}</label>${ay ? `<div class="ay">${ay}</div>` : ''}${area ? `<textarea data-b="${k}">${esc(b[k] || '')}</textarea>` : `<input data-b="${k}" value="${esc(b[k] || '')}">`}</div>`;
  return cab('Contanos tu <em>negocio</em>', 'Con esto tu Claude escribe la página. Lo que no sepas, dejalo vacío.', '<button class="btn linea" data-ld="lista">← Volver</button>') +
    `<div class="grid g2"><div class="card">
      ${c('marca', 'Tu marca o tu nombre', '')}${c('que', 'Qué vendés', 'Ej: una mentoría de 6 semanas para fotógrafas', true)}
      ${c('quien', 'Para quién es', 'Ej: fotógrafas que ya saben usar la cámara pero no consiguen clientas', true)}
      ${c('resultado', 'Qué logra tu cliente', 'El cambio concreto, sin exagerar', true)}
    </div><div class="card">
      <div class="ld-g2">${c('precio', 'Precio', 'Ej: USD 297')}${c('idioma', 'Idioma y trato', 'Ej: español con vos')}</div>
      ${c('incluye', 'Qué incluye', 'Una cosa por renglón', true)}${c('testimonios', 'Testimonios reales (opcional)', 'Copialos tal cual, con nombre. No inventamos ninguno.', true)}
      ${c('extra', 'Algo más (opcional)', 'Garantía, cupos, tu historia, tu estilo…', true)}
    </div></div>
    <h3 style="margin:24px 0 12px">Elegí el formato</h3><div class="ld-gal">${F().lista.map(f => `<button class="ld-fmt ${L.actual.formato === f.id ? 'on' : ''}" data-fmt="${f.id}"><div class="ld-mini"><img src="minis/${f.id}.jpg" alt="${esc(f.nombre)}" loading="lazy"></div><div class="tx"><b>${esc(f.nombre)}</b><small>${esc(f.desc)}</small></div></button>`).join('')}</div>
    <div class="fila" style="justify-content:flex-end;margin-top:20px"><button class="btn oro" id="ld-seguir">Seguir → escribir con IA</button></div>`;
}
function panelIA() {
  const llave = localStorage.getItem(LLAVE), modo = localStorage.getItem('sinapsis_claude_modo') || (llave ? 'llave' : 'llave');
  const mod = localStorage.getItem(MODELO) || MODELOS[0][0];
  const vacio = !L.actual.datos?.hero || L.actual.datos.__ejemplo;
  return `<div class="ld-c"><label>Tu Claude</label><div class="ld-tabs" style="margin:0"><button data-modo="llave" class="${modo === 'llave' ? 'on' : ''}">Con mi llave</button><button data-modo="pegar" class="${modo === 'pegar' ? 'on' : ''}">Copiar y pegar</button></div></div>
  ${modo === 'llave' ? `${llave ? `<div class="ld-aviso">Llave conectada ✓ <b>…${esc(llave.slice(-4))}</b> · queda solo en este navegador. <button class="btn linea chico" id="ld-sacar" style="margin-left:6px">Quitar</button></div>
      <div class="ld-c"><label>Modelo</label><select id="ld-modelo">${MODELOS.map(m => `<option value="${m[0]}" ${m[0] === mod ? 'selected' : ''}>${m[1]}</option>`).join('')}</select></div>`
    : `<div class="ld-aviso">Sacá tu llave en <b>console.anthropic.com</b> → API Keys, cargá crédito (con USD 5 armás decenas de landings) y pegala acá. Se guarda <b>solo en este navegador</b>: SINAPSIS nunca la ve.</div>
      <div class="ld-c"><input id="ld-llave" type="password" placeholder="sk-ant-..." autocomplete="off"></div><button class="btn linea" id="ld-guardar-llave">Conectar mi llave</button>`}`
  : `<div class="ld-aviso">Para usar tu suscripción de Claude (Pro o Max): copiá el pedido, pegalo en claude.ai y pegá acá abajo lo que te responda.</div>`}
  <div style="margin-top:14px">${vacio ? `<button class="btn oro" id="ld-escribir" style="width:100%">✦ Escribir mi landing con IA</button>` : `<div class="ld-chat" id="ld-chat">${L.chat.map(m => `<div class="ld-msg ${m.yo ? 'yo' : 'ia'}">${esc(m.t)}</div>`).join('') || '<div class="ld-msg ia">Pedime cambios: "hacé el título más corto", "sumá una pregunta sobre envíos", "más cálido"…</div>'}</div>
    <textarea id="ld-orden" placeholder="¿Qué querés cambiar?" style="min-height:60px"></textarea><div class="fila" style="gap:8px;margin-top:8px"><button class="btn oro" id="ld-cambiar">Aplicar cambio</button><button class="btn linea chico" id="ld-reescribir">Reescribir todo</button></div>`}</div>
  ${modo === 'pegar' ? `<div class="ld-c" style="margin-top:14px"><button class="btn linea chico" id="ld-copiar">1 · Copiar el pedido</button></div><div class="ld-c"><label>2 · Pegá la respuesta de Claude</label><textarea id="ld-pegado" placeholder="{ ... }"></textarea></div><button class="btn oro" id="ld-usar">3 · Usar esta respuesta</button>` : ''}`;
}
function panelTextos() {
  const d = L.actual.datos || {}, H = d.hero || {}, P = d.problema || {}, PI = d.pilares || {}, O = d.oferta || {}, C = d.cierre || {};
  const i = (ruta, lab, v, area) => `<div class="ld-c"><label>${lab}</label>${area ? `<textarea data-t="${ruta}">${esc(v || '')}</textarea>` : `<input data-t="${ruta}" value="${esc(v || '')}">`}</div>`;
  return `<div class="ld-grupo"><b>Portada</b>${i('marca', 'Marca', d.marca)}${i('hero.kicker', 'Arriba del título', H.kicker)}<div class="ld-g2">${i('hero.titulo', 'Título', H.titulo)}${i('hero.destacado', 'Destacado', H.destacado)}</div>${i('hero.bajada', 'Bajada', H.bajada, 1)}${i('hero.cta', 'Botón', H.cta)}</div>
  <div class="ld-grupo"><b>Problema</b><div class="ld-g2">${i('problema.titulo', 'Título', P.titulo)}${i('problema.destacado', 'Destacado', P.destacado)}</div>${i('problema.texto', 'Texto', P.texto, 1)}${i('problema.puntos', 'Puntos (uno por renglón)', (P.puntos || []).join('\n'), 1)}</div>
  <div class="ld-grupo"><b>Método</b><div class="ld-g2">${i('pilares.titulo', 'Título', PI.titulo)}${i('pilares.destacado', 'Destacado', PI.destacado)}</div>${(PI.items || []).map((x, k) => `<div class="ld-g2">${i(`pilares.items.${k}.titulo`, 'Paso ' + (k + 1), x.titulo)}${i(`pilares.items.${k}.texto`, 'Texto', x.texto)}</div>`).join('')}</div>
  <div class="ld-grupo"><b>Oferta</b><div class="ld-g2">${i('oferta.titulo', 'Título', O.titulo)}${i('oferta.destacado', 'Destacado', O.destacado)}</div>${i('oferta.nombre', 'Nombre', O.nombre)}<div class="ld-g2">${i('oferta.precio', 'Precio', O.precio)}${i('oferta.precioAntes', 'Precio anterior', O.precioAntes)}</div>${i('oferta.incluye', 'Incluye (uno por renglón)', (O.incluye || []).join('\n'), 1)}<div class="ld-c"><label>Fecha de inicio (opcional · activa la cuenta regresiva)</label><input type="datetime-local" data-t="oferta.fecha" value="${esc(O.fecha || '')}"></div><div class="ld-g2">${i('oferta.cta', 'Botón', O.cta)}${i('oferta.nota', 'Nota', O.nota)}</div></div>
  <div class="ld-grupo"><b>Cierre</b><div class="ld-g2">${i('cierre.titulo', 'Título', C.titulo)}${i('cierre.destacado', 'Destacado', C.destacado)}</div>${i('cierre.cta', 'Botón', C.cta)}</div>
  <div class="ld-aviso">Testimonios y preguntas frecuentes: pediselos a la IA en la pestaña IA ("sumá este testimonio: …").</div>`;
}
function panelDiseno() {
  const d = L.actual.datos || {}, f = F().lista.find(x => x.id === L.actual.formato) || F().lista[0], c = Object.assign({}, f.colores, d.colores || {}), k = d.contacto || {};
  return `<div class="ld-c"><label>Formato</label><select id="ld-formato">${F().lista.map(x => `<option value="${x.id}" ${x.id === f.id ? 'selected' : ''}>${esc(x.nombre)}</option>`).join('')}</select><div class="ay" style="margin-top:6px">${esc(f.desc)}</div></div>
  ${f.id === 'particulas' ? `<div class="ld-c"><label>Figura de partículas</label><select id="ld-figura">${F().figuras.map(x => `<option value="${x[0]}" ${x[0] === (d.figura || 'esfera') ? 'selected' : ''}>${x[1]}</option>`).join('')}</select></div>` : ''}
  <div class="ld-c"><label>Colores</label><div class="fila" style="gap:10px">${[['fondo', 'Fondo'], ['a1', 'Color 1'], ['a2', 'Color 2'], ['a3', 'Color 3']].map(x => `<div style="text-align:center"><input type="color" data-color="${x[0]}" value="${c[x[0]]}" style="width:46px;height:36px;padding:2px;border-radius:8px"><div class="tenue" style="font-size:11px">${x[1]}</div></div>`).join('')}</div><button class="btn linea chico" id="ld-colores-orig" style="margin-top:8px">Volver a los del formato</button></div>
  <div class="ld-grupo"><b>Botones: a dónde llevan</b>
    <div class="ld-c"><label>Link de pago</label><div class="ay">Mercado Pago, Stripe, Hotmart… Si lo ponés, los botones llevan ahí.</div><input data-k="linkPago" value="${esc(k.linkPago || '')}" placeholder="https://"></div>
    <div class="ld-c"><label>WhatsApp</label><div class="ay">Con código de país. Si no hay link de pago, los botones abren tu WhatsApp.</div><input data-k="whatsapp" value="${esc(k.whatsapp || '')}" placeholder="5491100000000"></div>
    <div class="ld-c"><label>Email (pie de página)</label><input data-k="email" value="${esc(k.email || '')}"></div></div>
  <div class="ld-c"><label>Foto o logo (link)</label><div class="ay">Se usa en los formatos que llevan foto.</div><input id="ld-imagen" value="${esc(d.imagen || '')}" placeholder="https://…jpg"></div>
  <div class="ld-c"><label>Píxel de Meta (opcional)</label><input id="ld-pixel" value="${esc(d.pixel || '')}" placeholder="Número del píxel"></div>`;
}
function panelPublicar() {
  return `<div class="ld-aviso"><b>1 · Descargá tu página.</b> Es un solo archivo, liviano, que funciona en cualquier lado.</div>
  <button class="btn oro" id="ld-bajar" style="width:100%">Descargar mi landing (.html)</button>
  <div class="ld-aviso" style="margin-top:16px"><b>2 · Ponela en tu dominio.</b> Comprá tu dominio (unos USD 10-15 por año en Namecheap, GoDaddy, Hostinger…) y subí el archivo a un hosting gratis como Cloudflare Pages o Netlify. Tu Claude te guía paso a paso: copiá este pedido y pegalo en Claude.</div>
  <button class="btn linea" id="ld-guia" style="width:100%">Copiar el pedido para que Claude me guíe</button>
  <div class="ld-aviso" style="margin-top:16px">Muy pronto: publicar en tu dominio con un clic, sin descargar nada.</div>`;
}
function vEditor() {
  const a = L.actual;
  return cab(esc(a.nombre || a.datos?.marca || 'Mi landing'), '<span id="ld-guardado" class="tenue">' + (a.id ? 'Guardado ✓' : 'Sin guardar') + '</span>', '<button class="btn linea" data-ld="lista">← Mis landings</button><button class="btn linea" data-ld="brief">Editar la info</button>') +
  `<div class="ld-ed"><div class="card ld-panel"><div class="ld-tabs">${[['ia', '✦ IA'], ['textos', 'Textos'], ['diseno', 'Diseño'], ['publicar', 'Publicar']].map(t => `<button data-tab="${t[0]}" class="${L.tab === t[0] ? 'on' : ''}">${t[1]}</button>`).join('')}</div><div id="ld-tab">${{ ia: panelIA, textos: panelTextos, diseno: panelDiseno, publicar: panelPublicar }[L.tab]()}</div></div>
  <div class="ld-prev"><div class="bar"><span class="tenue" style="font-size:12.5px">Vista previa · ${esc((F().lista.find(x => x.id === a.formato) || {}).nombre || '')}</span><div class="seg"><button data-vista="compu" class="${L.vista === 'compu' ? 'on' : ''}">Compu</button><button data-vista="movil" class="${L.vista === 'movil' ? 'on' : ''}">Celular</button><button id="ld-abrir">Abrir grande ↗</button></div></div>
  <div class="ld-marco ${L.vista === 'movil' ? 'movil' : ''}"><iframe id="ld-frame" title="Vista previa"></iframe></div></div></div>`;
}

/* ---------- comportamiento ---------- */
const html = () => F().render(L.actual.formato, L.actual.datos);
let tPrev;
function refrescar(ya) { clearTimeout(tPrev); tPrev = setTimeout(() => { const fr = $('#ld-frame'); if (fr) { const y = fr.contentWindow?.scrollY || 0; fr.srcdoc = html(); fr.onload = () => { try { fr.contentWindow.scrollTo(0, y); } catch (e) {} }; } }, ya ? 0 : 450); }
function setRuta(obj, ruta, v) {
  const p = ruta.split('.'); let o = obj;
  for (let i = 0; i < p.length - 1; i++) { const k = /^\d+$/.test(p[i]) ? +p[i] : p[i]; if (o[k] == null) o[k] = /^\d+$/.test(p[i + 1]) ? [] : {}; o = o[k]; }
  const u = p[p.length - 1]; o[u] = /puntos|incluye$/.test(ruta) ? v.split('\n').map(x => x.trim()).filter(Boolean) : v;
}
function nuevaLanding() {
  const ej = JSON.parse(JSON.stringify(F().ejemplo)); ej.__ejemplo = true;
  L.actual = { formato: 'holograma', datos: ej, brief: {} }; L.chat = []; L.tab = 'ia'; L.paso = 'brief'; S().render();
}
async function correrIA(texto, esCambio) {
  if (L.ocupado) return; L.ocupado = true;
  const b = $('#ld-escribir') || $('#ld-cambiar'); const orig = b ? b.innerHTML : '';
  if (b) { b.disabled = true; b.innerHTML = '<span class="ld-girando"></span>Tu Claude está escribiendo…'; }
  try {
    const nuevo = leerJSON(await claude(texto));
    aplicar(nuevo); if (esCambio) L.chat.push({ t: 'Listo, ya está en la vista previa.' });
  } catch (e) { S().toast(e.message); if (esCambio) L.chat.push({ t: '⚠ ' + e.message }); }
  finally { L.ocupado = false; pintarTab(); }
}
function aplicar(nuevo) {
  const a = L.actual, viejo = a.datos || {};
  a.datos = Object.assign({}, nuevo, { contacto: viejo.contacto || {}, colores: viejo.colores || {}, figura: viejo.figura, pixel: viejo.pixel, imagen: viejo.imagen });
  delete a.datos.__ejemplo; if (!a.nombre) a.nombre = a.datos.marca;
  refrescar(true); guardar();
}
function pintarTab() { const t = $('#ld-tab'); if (!t) return; t.innerHTML = { ia: panelIA, textos: panelTextos, diseno: panelDiseno, publicar: panelPublicar }[L.tab](); enlazarTab(); const ch = $('#ld-chat'); if (ch) ch.scrollTop = ch.scrollHeight; }
function enlazarTab() {
  const a = L.actual;
  $$('[data-modo]').forEach(b => b.onclick = () => { localStorage.setItem('sinapsis_claude_modo', b.dataset.modo); pintarTab(); });
  const gl = $('#ld-guardar-llave'); if (gl) gl.onclick = () => { const v = $('#ld-llave').value.trim(); if (!/^sk-ant-/.test(v)) return S().toast('Eso no parece una llave de Claude (empieza con sk-ant-).'); localStorage.setItem(LLAVE, v); S().toast('Llave conectada. Queda solo en este navegador.'); pintarTab(); };
  const sc = $('#ld-sacar'); if (sc) sc.onclick = () => { localStorage.removeItem(LLAVE); pintarTab(); };
  const mo = $('#ld-modelo'); if (mo) mo.onchange = () => localStorage.setItem(MODELO, mo.value);
  const modo = localStorage.getItem('sinapsis_claude_modo') || 'llave';
  const pedidoActual = () => { const o = $('#ld-orden')?.value.trim(); return o && a.datos?.hero && !a.datos.__ejemplo ? pedidoCambio(a.datos, o) : pedidoCrear(a.brief || {}); };
  const es = $('#ld-escribir'); if (es) es.onclick = () => { if (modo === 'pegar') return S().toast('Usá los pasos 1, 2 y 3 de abajo.'); correrIA(pedidoCrear(a.brief || {})); };
  const rw = $('#ld-reescribir'); if (rw) rw.onclick = () => { if (!confirm('¿Reescribir todos los textos desde cero con tu información?')) return; if (modo === 'pegar') { $('#ld-orden').value = ''; return S().toast('Copiá el pedido (paso 1): ahora reescribe todo.'); } correrIA(pedidoCrear(a.brief || {})); };
  const cm = $('#ld-cambiar'); if (cm) cm.onclick = () => { const o = $('#ld-orden').value.trim(); if (!o) return S().toast('Escribí qué querés cambiar.'); if (modo === 'pegar') return S().toast('Copiá el pedido (paso 1): ya incluye tu cambio.'); L.chat.push({ yo: 1, t: o }); correrIA(pedidoCambio(a.datos, o), true); };
  const cp = $('#ld-copiar'); if (cp) cp.onclick = async () => { await navigator.clipboard.writeText(SISTEMA + '\n\n' + pedidoActual()); S().toast('Pedido copiado. Pegalo en claude.ai.'); };
  const us = $('#ld-usar'); if (us) us.onclick = () => { try { const o = $('#ld-orden')?.value.trim(); if (o) L.chat.push({ yo: 1, t: o }); aplicar(leerJSON($('#ld-pegado').value)); if (o) L.chat.push({ t: 'Listo, ya está en la vista previa.' }); pintarTab(); } catch (e) { S().toast(e.message); } };
  $$('[data-t]').forEach(el => el.oninput = () => { a.datos.__ejemplo && delete a.datos.__ejemplo; setRuta(a.datos, el.dataset.t, el.value); refrescar(); guardarLuego(); });
  const fo = $('#ld-formato'); if (fo) fo.onchange = () => { a.formato = fo.value; a.datos.colores = {}; S().render(); guardarLuego(); };
  const fg = $('#ld-figura'); if (fg) fg.onchange = () => { a.datos.figura = fg.value; refrescar(true); guardarLuego(); };
  $$('[data-color]').forEach(el => el.oninput = () => { a.datos.colores = Object.assign({}, a.datos.colores, { [el.dataset.color]: el.value }); refrescar(); guardarLuego(); });
  const co = $('#ld-colores-orig'); if (co) co.onclick = () => { a.datos.colores = {}; pintarTab(); refrescar(true); guardarLuego(); };
  $$('[data-k]').forEach(el => el.oninput = () => { a.datos.contacto = Object.assign({}, a.datos.contacto, { [el.dataset.k]: el.value.trim() }); refrescar(); guardarLuego(); });
  const im = $('#ld-imagen'); if (im) im.oninput = () => { a.datos.imagen = im.value.trim(); refrescar(); guardarLuego(); };
  const px = $('#ld-pixel'); if (px) px.oninput = () => { a.datos.pixel = px.value.replace(/\D/g, ''); guardarLuego(); };
  const bj = $('#ld-bajar'); if (bj) bj.onclick = () => { const u = URL.createObjectURL(new Blob([html()], { type: 'text/html' })); const l = document.createElement('a'); l.href = u; l.download = 'index.html'; l.click(); setTimeout(() => URL.revokeObjectURL(u), 4000); };
  const gu = $('#ld-guia'); if (gu) gu.onclick = async () => { await navigator.clipboard.writeText(`Tengo una landing en un solo archivo index.html y quiero publicarla gratis en mi propio dominio. No sé de tecnología: guiame paso a paso, de a un paso por vez, esperando que te confirme antes de seguir. 1) Ayudame a elegir y comprar un dominio barato. 2) Subí mi index.html a Cloudflare Pages (plan gratis). 3) Conectá mi dominio a esa página con HTTPS. Preguntame primero dónde compré o voy a comprar el dominio.`); S().toast('Copiado. Pegalo en tu Claude.'); };
}
function enlazarEditor() {
  $$('[data-tab]').forEach(b => b.onclick = () => { L.tab = b.dataset.tab; $$('[data-tab]').forEach(x => x.classList.toggle('on', x === b)); pintarTab(); });
  $$('[data-vista]').forEach(b => b.onclick = () => { L.vista = b.dataset.vista; $$('[data-vista]').forEach(x => x.classList.toggle('on', x === b)); $('.ld-marco').classList.toggle('movil', L.vista === 'movil'); });
  $('#ld-abrir').onclick = () => { const w = window.open(); if (w) { w.document.open(); w.document.write(html()); w.document.close(); } };
  enlazarTab(); refrescar(true);
}
function minis() { return; /* miniaturas = imagenes fijas en minis/*.jpg (las paginas en vivo tapaban el cerebro 3D) */ const ej = F().ejemplo; $$('[data-mini]').forEach(fr => { fr.srcdoc = F().render(fr.dataset.mini, Object.assign({}, ej, L.actual && L.actual.brief?.marca ? { marca: L.actual.brief.marca } : {})); }); }

window.__LANDING = {
  titulos: { landing: 'Tu landing' },
  vista() { if (!window.LANDING_FORMATOS) return '<div class="card">Cargando formatos…</div>'; return { lista: vLista, brief: vBrief, editor: vEditor }[L.paso](); },
  enlazar() {
    $$('[data-ld]').forEach(b => b.onclick = () => { L.paso = b.dataset.ld; if (L.paso === 'lista') { L.actual = null; } S().render(); });
    if (L.paso === 'lista') {
      $('#ld-nueva').onclick = nuevaLanding; minis();
      cargarLista().then(ls => { const el = $('#ld-lista'); if (!el) return;
        el.innerHTML = ls.length ? ls.map(r => `<button class="ld-card" data-abrir="${r.id}"><div class="ic">✦</div><div><b>${esc(r.nombre || 'Mi landing')}</b><div class="tenue" style="font-size:12.5px">${esc((F().lista.find(f => f.id === r.formato) || {}).nombre || '')} · ${new Date(r.updated).toLocaleDateString('es')}</div></div></button>`).join('')
          : '<div class="card muted">Todavía no armaste ninguna. Tocá “Crear una landing”.</div>';
        $$('[data-abrir]').forEach(b => b.onclick = () => { const r = L.lista.find(x => x.id === b.dataset.abrir); L.actual = { id: r.id, nombre: r.nombre, formato: r.formato, datos: r.datos || {}, brief: r.brief || {} }; L.chat = []; L.paso = 'editor'; L.tab = 'ia'; S().render(); });
      }).catch(e => { const el = $('#ld-lista'); if (el) el.innerHTML = `<div class="card">No pude leer tus landings: ${esc(e.message)}</div>`; });
    }
    if (L.paso === 'brief') {
      minis();
      $$('[data-b]').forEach(el => el.oninput = () => { L.actual.brief = Object.assign({}, L.actual.brief, { [el.dataset.b]: el.value }); });
      $$('[data-fmt]').forEach(b => b.onclick = () => { L.actual.formato = b.dataset.fmt; $$('[data-fmt]').forEach(x => x.classList.toggle('on', x === b)); });
      $('#ld-seguir').onclick = () => { const b = L.actual.brief || {}; if (!b.que) return S().toast('Contanos al menos qué vendés.'); L.actual.nombre = L.actual.nombre || b.marca; if (L.actual.datos?.__ejemplo) L.actual.datos.marca = b.marca || L.actual.datos.marca; L.paso = 'editor'; L.tab = 'ia'; guardar(); S().render(); };
    }
    if (L.paso === 'editor') enlazarEditor();
  },
  limpiar() { Object.assign(L, { lista: null, actual: null, paso: 'lista', chat: [] }); }
};
})();

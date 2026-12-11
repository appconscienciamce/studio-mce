/* SINAPSIS · TU MARCA — ADN de Marca, Mesa de trabajo, Espía, Resultados y Asistente.
   Usa el puente window.__S que expone app.js (pb, esc, ico, toast, modal, yo, P, guardarPerfil...). */
(() => {
const S = () => window.__S;
const $ = s => document.querySelector(s);
const $$ = s => [...document.querySelectorAll(s)];
const esc = s => S().esc(s);
const hoyISO = () => new Date().toISOString().slice(0, 10);
const mesISO = (d = new Date()) => d.toISOString().slice(0, 7);
const num = v => { const n = parseFloat(String(v ?? '').replace(/\./g, '').replace(',', '.')); return isFinite(n) ? n : 0; };
const plata = n => '$' + Math.round(n || 0).toLocaleString('es-AR');
const fmt = n => n >= 1e6 ? (n / 1e6).toFixed(1).replace('.', ',') + ' M' : n >= 1e4 ? Math.round(n / 1e3) + ' mil' : (n || 0).toLocaleString('es-AR');

/* ---------- estilos propios del módulo ---------- */
if (!document.getElementById('marca-css')) {
  const st = document.createElement('style'); st.id = 'marca-css';
  st.textContent = `
  .mk-cab{display:flex;justify-content:space-between;align-items:flex-end;flex-wrap:wrap;gap:12px;margin-bottom:6px}
  .mk-kan{display:grid;grid-template-columns:repeat(6,minmax(210px,1fr));gap:12px;overflow-x:auto;padding-bottom:10px}
  .mk-col{background:rgba(6,10,8,.45);border:1px solid var(--linea);border-radius:16px;padding:10px;min-height:320px;display:flex;flex-direction:column;gap:8px;transition:.15s}
  .mk-col.sobre{border-color:var(--oro);background:rgba(177,140,255,.06)}
  .mk-col h4{font-family:var(--ancha);font-size:10px;letter-spacing:.28em;text-transform:uppercase;color:var(--hueso2);display:flex;justify-content:space-between;padding:4px 4px 8px;border-bottom:1px solid var(--linea)}
  .mk-tar{background:linear-gradient(160deg,rgba(24,18,46,.9),rgba(8,14,11,.95));border:1px solid rgba(177,140,255,.18);border-radius:12px;padding:10px 12px;cursor:grab;text-align:left;width:100%}
  .mk-tar:hover{border-color:var(--oro)}
  .mk-tar b{display:block;font-weight:500;font-size:13.5px;line-height:1.35;margin:4px 0}
  .mk-tar small{color:var(--tenue);font-size:11px}
  .mk-chip{display:inline-block;font-size:10px;letter-spacing:.12em;text-transform:uppercase;padding:2px 8px;border-radius:20px;border:1px solid var(--linea);color:var(--hueso2);margin-right:4px}
  .mk-chip.oro{border-color:var(--oroOsc);color:var(--oro2)}
  .mk-campo{margin-bottom:16px}
  .mk-campo label{display:block;font-family:var(--ancha);font-size:10px;letter-spacing:.25em;text-transform:uppercase;color:var(--oro);font-weight:800;margin-bottom:6px}
  .mk-campo .ayuda{font-size:12px;color:var(--tenue);margin:-2px 0 6px}
  .mk-campo textarea{min-height:84px;resize:vertical}
  .mk-ed{display:grid;grid-template-columns:1.6fr 1fr;gap:18px}
  .mk-guion{min-height:420px;font-size:15px;line-height:1.7;resize:vertical}
  .mk-ia button{display:block;width:100%;text-align:left;padding:10px 12px;border:1px solid var(--linea);border-radius:12px;margin-bottom:8px;font-size:13px}
  .mk-ia button:hover{border-color:var(--oro);color:var(--oro2)}
  .mk-res{white-space:pre-wrap;font-size:14px;line-height:1.65;background:rgba(6,10,8,.5);border:1px solid var(--linea);border-radius:12px;padding:14px;max-height:420px;overflow:auto}
  .mk-chat{display:grid;grid-template-columns:240px 1fr;gap:16px;min-height:70vh}
  .mk-msgs{display:flex;flex-direction:column;gap:12px;overflow:auto;max-height:58vh;padding-right:6px}
  .mk-msg{max-width:85%;padding:12px 16px;border-radius:16px;line-height:1.6;white-space:pre-wrap}
  .mk-msg.yo{align-self:flex-end;background:rgba(177,140,255,.14);border:1px solid var(--oroOsc)}
  .mk-msg.ia{align-self:flex-start;background:rgba(6,10,8,.55);border:1px solid var(--linea)}
  .mk-sug{display:flex;gap:8px;flex-wrap:wrap}
  .mk-sug button{padding:8px 14px;border:1px solid var(--linea);border-radius:30px;font-size:12.5px;color:var(--hueso2)}
  .mk-sug button:hover{border-color:var(--oro);color:var(--oro2)}
  .mk-esp{display:grid;grid-template-columns:260px 1fr;gap:16px}
  .mk-comp{display:flex;gap:10px;align-items:center;padding:10px 12px;border:1px solid var(--linea);border-radius:12px;margin-bottom:8px;width:100%;text-align:left}
  .mk-comp.on,.mk-comp:hover{border-color:var(--oro)}
  .mk-ava{width:34px;height:34px;border-radius:50%;display:grid;place-items:center;background:linear-gradient(180deg,var(--oro2),var(--oro));color:#120b22;font-weight:700;flex:none}
  .mk-fichas{display:grid;grid-template-columns:repeat(auto-fill,minmax(230px,1fr));gap:12px}
  .mk-ficha{text-align:left;padding:14px}
  .mk-sec{margin-top:16px}
  .mk-sec h4{font-family:var(--ancha);font-size:10px;letter-spacing:.28em;text-transform:uppercase;color:var(--oro);margin-bottom:8px}
  .mk-lista li{margin:4px 0 4px 18px}
  .mk-cal{display:grid;grid-template-columns:repeat(7,1fr);gap:6px}
  .mk-cal .d{min-height:92px;border:1px solid var(--linea);border-radius:10px;padding:6px;font-size:11px;background:rgba(6,10,8,.35)}
  .mk-cal .d.hoy{border-color:var(--oro)}
  .mk-cal .d i{display:block;font-style:normal;margin-top:3px;padding:2px 6px;border-radius:6px;background:rgba(177,140,255,.12);white-space:nowrap;overflow:hidden;text-overflow:ellipsis;cursor:pointer}
  .mk-tabla{width:100%;border-collapse:collapse;font-size:13px}
  .mk-tabla th{font-family:var(--ancha);font-size:9.5px;letter-spacing:.22em;text-transform:uppercase;color:var(--tenue);text-align:left;padding:8px;border-bottom:1px solid var(--linea)}
  .mk-tabla td{padding:9px 8px;border-bottom:1px solid rgba(58,46,28,.5)}
  .mk-prog{display:flex;align-items:center;gap:10px;margin:8px 0}
  .mk-prog .barra{flex:1}
  .mk-g4{display:grid;grid-template-columns:repeat(4,1fr);gap:12px}
  .mk-spin{display:inline-block;width:14px;height:14px;border:2px solid var(--oroOsc);border-top-color:var(--oro2);border-radius:50%;animation:mkg .8s linear infinite;vertical-align:-2px}
  @keyframes mkg{to{transform:rotate(360deg)}}
  @media(max-width:900px){.mk-ed,.mk-chat,.mk-esp{grid-template-columns:1fr}.mk-g4{grid-template-columns:1fr 1fr}.mk-kan{grid-template-columns:repeat(6,82vw)}}
  `;
  document.head.appendChild(st);
}

/* ---------- datos ---------- */
const M = { piezas: null, comps: null, fichas: null, ventas: null, chats: null, compSel: '', filtroTipo: 'Todos', tabMesa: 'tablero', periodo: 'mes', chatSel: null, iaRes: '', ocupado: false, calMes: mesISO() };
const uid = () => S().yo().id;
const col = n => S().pb.collection(n);
async function traer(n, sort = '-updated') { return col(n).getFullList({ filter: `user = "${uid()}"`, sort }); }
async function cargarTodo(forzar) {
  const tareas = [];
  if (forzar || !M.piezas) tareas.push(traer('marca_piezas', 'orden,-updated').then(r => M.piezas = r));
  if (forzar || !M.comps) tareas.push(traer('marca_competidores', 'nombre').then(r => M.comps = r));
  if (forzar || !M.fichas) tareas.push(traer('marca_fichas').then(r => M.fichas = r));
  if (forzar || !M.ventas) tareas.push(traer('marca_ventas', '-fecha').then(r => M.ventas = r));
  await Promise.all(tareas);
}
/* ---------- IA: cada alumno con SU llave de Claude (desde 2026-12-08). Costo para SINAPSIS: 0 ----------
   El servidor solo ARMA el pedido (/api/marca/preparar, con el ADN y las piezas del alumno) y el navegador lo manda a Claude.
   La llave vive solo en este navegador (la misma que usa Tu landing). El admin sin llave sigue usando la IA del servidor. */
const LLAVE = 'sinapsis_claude_llave', MODELO = 'sinapsis_claude_modelo';
const tieneLlave = () => !!localStorage.getItem(LLAVE);
async function postJSON(url, cuerpo) {
  const r = await fetch(url, { method: 'POST', headers: { 'Content-Type': 'application/json', Authorization: S().pb.authStore.token }, body: JSON.stringify(cuerpo || {}) });
  const j = await r.json().catch(() => ({ ok: false, motivo: 'El servidor no respondió.' }));
  if (!j.ok) throw new Error(j.motivo || 'El servidor no respondió.');
  return j;
}
function pedirLlave() {
  return new Promise(res => {
    const m = S().modal(`<div class="eyebrow">Tu Claude</div><h2 style="margin:8px 0">Conectá tu <em>llave</em> de Claude</h2>
      <p class="muted" style="font-size:13.5px">La IA de Tu marca trabaja con <b>tu propia cuenta de Claude</b>. Sacá tu llave en <b>console.anthropic.com</b> → API Keys y cargá crédito: con USD 5 tenés para cientos de guiones e ideas.</p>
      <p class="muted" style="font-size:13px;margin-top:6px">Se guarda <b>solo en este navegador</b>. SINAPSIS nunca la ve ni la guarda. Es la misma llave que usa Tu landing.</p>
      <div class="mk-campo" style="margin-top:12px"><input id="ll-v" type="password" placeholder="sk-ant-..." autocomplete="off"></div>
      <div class="fila" style="justify-content:flex-end;gap:8px"><button class="btn linea" data-cerrar>Ahora no</button><button class="btn oro" id="ll-ok">Conectar</button></div>`, 520);
    let listo = false;
    m.querySelector('#ll-ok').onclick = () => {
      const v = m.querySelector('#ll-v').value.trim();
      if (!/^sk-ant-/.test(v)) return S().toast('Eso no parece una llave de Claude (empieza con sk-ant-).');
      localStorage.setItem(LLAVE, v); listo = true; m.remove(); S().toast('Llave conectada. Queda solo en este navegador.'); res(true);
    };
    new MutationObserver((_, o) => { if (!document.body.contains(m)) { o.disconnect(); if (!listo) res(false); } }).observe(document.body, { childList: true, subtree: true });
  });
}
let SDK = null;
async function claudeLlave(spec) {
  const llave = localStorage.getItem(LLAVE); if (!llave) throw new Error('Conectá tu llave de Claude.');
  if (!SDK) SDK = (await import('https://esm.sh/@anthropic-ai/sdk')).default;
  const cli = new SDK({ apiKey: llave, dangerouslyAllowBrowser: true });
  let msg;
  try {
    msg = await cli.beta.messages.stream({ model: localStorage.getItem(MODELO) || 'claude-sonnet-5-5', max_tokens: Math.max(spec.max_tokens || 0, 12000),
      output_config: { effort: 'medium' }, betas: ['server-side-fallback-2026-07-01'], fallbacks: 'default',
      system: spec.sistema, messages: spec.mensajes }).finalMessage();
  } catch (e) {
    const st = e?.status;
    if (st === 401) { localStorage.removeItem(LLAVE); throw new Error('Tu llave de Claude no es válida: la saqué. Volvé a intentar y conectá una nueva.'); }
    if (st === 402 || /credit|balance/i.test(e?.message || '')) throw new Error('Tu cuenta de Claude no tiene crédito. Cargá saldo en console.anthropic.com.');
    if (st === 429) throw new Error('Claude está saturado para tu cuenta. Esperá un minuto y probá de nuevo.');
    throw new Error('Claude no respondió: ' + (e?.message || e));
  }
  if (msg.stop_reason === 'refusal') throw new Error('Claude no quiso responder esto. Probá con otras palabras.');
  return msg.content.filter(b => b.type === 'text').map(b => b.text).join('').trim();
}
function jsonDe(txt) {
  const t = String(txt || '').replace(/```(json)?/g, ''), i = t.indexOf('{'), j = t.lastIndexOf('}');
  if (i < 0 || j < i) throw new Error('La respuesta de Claude vino incompleta. Probá de nuevo.');
  try { return JSON.parse(t.slice(i, j + 1)); } catch (e) { throw new Error('La respuesta de Claude vino rota. Probá de nuevo.'); }
}
async function conClaude(cuerpo) {   // pide el pedido armado al servidor y lo corre con la llave del alumno
  const spec = await postJSON('/api/marca/preparar', cuerpo);
  const txt = await claudeLlave(spec);
  return spec.json ? jsonDe(txt) : txt;
}
async function ia(cuerpo) {
  if (!tieneLlave()) {
    if (S().esAdmin()) return postJSON('/api/marca/ia', cuerpo);   // el admin sin llave: IA del servidor
    if (!(await pedirLlave())) throw new Error('Conectá tu llave de Claude para usar la IA.');
  }
  const r = await conClaude(cuerpo);
  if (cuerpo.tipo === 'ideas') return { ok: true, ideas: (r.ideas || []).slice(0, 8) };
  if (cuerpo.tipo === 'adn') return { ok: true, adn: Object.fromEntries(CAMPOS.map(k => [k, String(r[k] || '')])) };
  return { ok: true, texto: r };
}
/* Espía: el servidor baja y transcribe (estado 'transcripta'); el análisis lo hace el Claude del alumno. */
const analizando = new Set();
async function terminarFicha(f) {
  if (analizando.has(f.id) || !tieneLlave()) return;
  analizando.add(f.id);
  try {
    const r = await conClaude({ tipo: 'ficha', ficha: f.id });
    try { r.adaptacion = await conClaude({ tipo: 'adaptacion', analisis: r }); }
    catch (e) { r.adaptacion = { titulo: '', palabra: '', guion: '(No se pudo armar tu versión: ' + e.message + ' Tocá «Volver a analizar».)' }; }
    const nf = await col('marca_fichas').update(f.id, { estado: 'lista', analisis: r, error: '' });
    M.fichas = (M.fichas || []).map(x => x.id === f.id ? nf : x);
  } catch (e) { S().toast(e.message); f._fallo = e.message; }
  finally { analizando.delete(f.id); }
  const sub = location.hash.slice(1).split('/');
  if (sub[0] === 'espia') sub[1] ? pintarFicha() : pintarEspia();
}
function terminarPendientes() { (M.fichas || []).filter(f => f.estado === 'transcripta').forEach(terminarFicha); }
async function arrancarDesarme(id) {
  if (!tieneLlave() && !S().esAdmin() && !(await pedirLlave())) return { ok: false, motivo: 'Conectá tu llave de Claude para analizar reels.' };
  const modo = (!tieneLlave() && S().esAdmin()) ? '?modo=servidor' : '';
  return (await fetch('/api/marca/desarmar/' + id + modo, { method: 'POST', headers: { Authorization: S().pb.authStore.token } })).json().catch(() => ({ ok: false, motivo: 'No pude arrancar el análisis.' }));
}
const md = t => esc(t).replace(/\*\*(.+?)\*\*/g, '<b>$1</b>').replace(/^#{1,4}\s*(.+)$/gm, '<b>$1</b>');

/* ---------- constantes ---------- */
const ESTADOS = [['idea', 'Idea'], ['guion', 'Guion listo'], ['grabado', 'Grabado'], ['editando', 'Editando'], ['listo', 'Listo para publicar'], ['publicado', 'Publicado']];
const TIPOS = ['Reel', 'Carrusel', 'Historia', 'YouTube', 'Anuncio'];
const GANCHOS = ['Negativo', 'Curiosidad', 'Promesa', 'Transformación', 'Historia', 'Polémica', 'Pregunta', 'Lista'];
const BLOQUES_ADN = [
  { t: 'Perfil de marca', d: 'Quién sos, a quién le hablás y qué vendés.', campos: [
    ['negocio', 'Descripción del negocio', 'Qué hacés, para quién, y qué dolores, miedos y objeciones tiene tu cliente.'],
    ['persona', 'Persona de marca', 'Tu historia, personalidad, forma de hablar, estilo, hobbies, lugares, logros reales.'],
    ['avatar', 'Avatar del cliente ideal', 'Edad, países, ocupación, ingresos, situación.'],
    ['oferta', 'Oferta principal', 'Qué vendés, cómo se entrega, precio aproximado.'],
    ['audiencia', 'Audiencia objetivo', 'Qué desea la gente que te sigue.'],
    ['plataformas', 'Estrategia de plataformas', 'Dónde publicás, cuántas veces por semana y en qué formatos.']] },
  { t: 'Mercado y competencia', d: 'Lo que ya se dice en tu nicho y cómo te diferenciás.', campos: [
    ['mercado', 'Estado del mercado', '¿Tu nicho está naciendo, creciendo o saturado?'],
    ['diferenciador', 'Diferenciador', 'Lo que tenés vos y nadie más.'],
    ['creencias', 'Creencias del mercado', 'Lo que tu cliente cree (y vos podés romper).'],
    ['quemados', 'Temas quemados', 'Lo que ya todos dicen y aburre.'],
    ['tendencias', 'Tendencias actuales', 'De qué se está hablando ahora.'],
    ['mecanismos', 'Tu mecanismo único', 'Tu método con nombre propio, o la forma nueva de resolver el problema.']] },
  { t: 'Marca y lenguaje', d: 'Cómo suena tu marca para atraer a los correctos.', campos: [
    ['porque', 'Por qué te eligen', 'Lo que dicen tus clientes de vos.'],
    ['lenguaje', 'Lenguaje del nicho', 'Palabras que usa tu cliente ideal.'],
    ['herramientas', 'Herramientas del nicho', 'Apps y plataformas que usa tu cliente.'],
    ['filtro', 'Palabras filtro', 'A quién NO le hablás.'],
    ['cta', 'Palabras clave y regalos', 'Qué regalás con "Comentá PALABRA" (guías, plantillas, clases).'],
    ['referentes', 'Referentes', 'De quién aprendés y qué tomás de cada uno.']] }
];
const CAMPOS = BLOQUES_ADN.flatMap(b => b.campos.map(c => c[0]));
const adn = () => (S().P().adn || {});
const pctADN = () => Math.round(CAMPOS.filter(k => (adn()[k] || '').trim().length > 10).length / CAMPOS.length * 100);

function cabecera(eyebrow, titulo, sub, acciones = '') {
  return `<div class="mk-cab"><div><div class="eyebrow">${eyebrow}</div><h1 style="margin:6px 0 4px">${titulo}</h1><p class="muted">${sub}</p></div><div class="fila" style="gap:8px;flex-wrap:wrap">${acciones}</div></div>`;
}
const cargando = t => `<div class="card muted"><span class="mk-spin"></span> ${t || 'Cargando…'}</div>`;

/* ============ ADN DE MARCA ============ */
function vADN() {
  const a = adn(), p = pctADN();
  return cabecera('Tu marca', 'ADN de <em>Marca</em>', 'Todo lo que la IA necesita saber de vos. Se carga una vez y alimenta guiones, ideas, desarmes y el asistente.',
    `<span class="tag ${p >= 80 ? 'ok' : 'oro'}">${p}% completo</span><button class="btn oro chico" id="adn-ia">✦ Completar con IA</button>`) +
  `<div class="barra" style="margin:10px 0 22px"><i style="width:${p}%"></i></div>` +
  BLOQUES_ADN.map((b, i) => `<div class="card" style="margin-bottom:16px"><div class="cab"><div><div class="eyebrow">${i + 1} · ${b.t}</div><p class="muted" style="margin-top:4px">${b.d}</p></div></div>
    <div class="grid g2" style="gap:4px 18px">${b.campos.map(([k, t, ay]) => `<div class="mk-campo"><label>${t}</label><div class="ayuda">${ay}</div><textarea data-adn="${k}" placeholder="Escribí acá…">${esc(a[k] || '')}</textarea></div>`).join('')}</div></div>`).join('') +
  `<div class="card"><div class="cab"><div><div class="eyebrow">Competidores</div><p class="muted" style="margin-top:4px">Las cuentas que mirás. Desarmá sus reels en Espía.</p></div><button class="btn linea chico" data-go="espia">Ir a Espía</button></div><div id="adn-comps">${cargando()}</div></div>`;
}
function enlazarADN() {
  let t;
  $$('[data-adn]').forEach(el => el.oninput = () => { clearTimeout(t); t = setTimeout(() => { S().guardarPerfil({ adn: Object.assign({}, adn(), { [el.dataset.adn]: el.value }) }); }, 600); });
  $('#adn-ia').onclick = adnConIA;
  cargarTodo().then(() => { const c = $('#adn-comps'); if (c) c.innerHTML = listaComps(true); enlazarComps(); });
}
function adnConIA() {
  const f = S().modal(`<div class="eyebrow">Completar con IA</div><h2 style="margin:8px 0">Contame tu <em>negocio</em></h2>
    <p class="muted">Escribí (o dictá) como si se lo contaras a un amigo: qué hacés, para quién, qué vendés y a qué precio, tu historia, qué te diferencia, qué te dicen tus clientes. Cuanto más contás, mejor queda. Solo llena los campos vacíos: lo que ya escribiste no se toca.</p>
    <textarea id="adn-txt" style="min-height:220px;margin-top:12px" placeholder="Soy ... y ayudo a ... a ..."></textarea>
    <div class="fila" style="margin-top:14px;justify-content:flex-end;gap:8px"><button class="btn linea" data-cerrar>Cancelar</button><button class="btn oro" id="adn-ir">Armar mi ADN</button></div>`, 640);
  f.querySelector('#adn-ir').onclick = async e => {
    const b = e.target, txt = f.querySelector('#adn-txt').value;
    b.disabled = true; b.innerHTML = '<span class="mk-spin"></span> Pensando… (~30 s)';
    try {
      const r = await ia({ tipo: 'adn', texto: txt });
      const nuevo = Object.assign({}, adn());
      let n = 0; for (const k of CAMPOS) if (!(nuevo[k] || '').trim() && (r.adn[k] || '').trim()) { nuevo[k] = r.adn[k]; n++; }
      S().guardarPerfil({ adn: nuevo }); f.remove(); S().toast(n ? `Listo: completé ${n} campos. Revisalos y ajustá lo que quieras.` : 'No había campos vacíos para completar.');
      setTimeout(() => S().render(), 300);
    } catch (err) { S().toast(err.message); b.disabled = false; b.textContent = 'Armar mi ADN'; }
  };
}

/* ---------- competidores (compartido ADN / Espía) ---------- */
function listaComps(conNotas) {
  const cs = M.comps || [];
  return (cs.length ? cs.map(c => `<button class="mk-comp ${M.compSel === c.id ? 'on' : ''}" data-comp="${c.id}"><div class="mk-ava">${esc((c.nombre || '?')[0].toUpperCase())}</div><div style="flex:1;min-width:0"><div>${esc(c.nombre)}</div><small class="tenue">${esc(c.usuario || '')}${c.seguidores ? ' · ' + fmt(c.seguidores) : ''} · ${(M.fichas || []).filter(f => f.competidor === c.id).length} fichas</small>${conNotas && (c.nota_marca || c.nota_contenido) ? `<div class="muted" style="font-size:12px;margin-top:4px">${esc((c.nota_marca + ' ' + c.nota_contenido).trim().slice(0, 180))}</div>` : ''}</div><span class="tenue" data-editcomp="${c.id}" title="Editar" style="padding:4px 8px">✎</span></button>`).join('')
    : '<p class="muted" style="margin-bottom:10px">Todavía no cargaste competidores.</p>') + '<button class="btn linea chico" id="comp-nuevo" style="width:100%">+ Agregar competidor</button>';
}
function enlazarComps(alElegir) {
  const n = $('#comp-nuevo'); if (n) n.onclick = () => formComp();
  $$('[data-editcomp]').forEach(b => b.onclick = e => { e.stopPropagation(); formComp(M.comps.find(c => c.id === b.dataset.editcomp)); });
  $$('[data-comp]').forEach(b => b.onclick = () => { if (alElegir) alElegir(b.dataset.comp); });
}
function formComp(c) {
  c = c || {};
  const f = S().modal(`<div class="eyebrow">${c.id ? 'Editar' : 'Nuevo'} competidor</div>
    <div class="grid g2" style="gap:10px;margin-top:12px"><div class="mk-campo"><label>Nombre</label><input id="cp-n" value="${esc(c.nombre || '')}"></div><div class="mk-campo"><label>Usuario o link</label><input id="cp-u" value="${esc(c.usuario || '')}" placeholder="@cuenta"></div>
    <div class="mk-campo"><label>Red</label><select id="cp-r">${['Instagram', 'TikTok', 'YouTube', 'Otra'].map(x => `<option ${c.red === x ? 'selected' : ''}>${x}</option>`).join('')}</select></div><div class="mk-campo"><label>Seguidores</label><input id="cp-s" type="number" value="${c.seguidores || ''}"></div></div>
    <div class="mk-campo"><label>Qué te llama la atención de su marca</label><textarea id="cp-m">${esc(c.nota_marca || '')}</textarea></div>
    <div class="mk-campo"><label>Qué te gusta de su contenido</label><textarea id="cp-c">${esc(c.nota_contenido || '')}</textarea></div>
    <div class="fila" style="justify-content:space-between">${c.id ? '<button class="btn linea chico" id="cp-del">Borrar</button>' : '<span></span>'}<div class="fila" style="gap:8px"><button class="btn linea" data-cerrar>Cancelar</button><button class="btn oro" id="cp-ok">Guardar</button></div></div>`, 620);
  f.querySelector('#cp-ok').onclick = async () => {
    const d = { user: uid(), nombre: f.querySelector('#cp-n').value.trim(), usuario: f.querySelector('#cp-u').value.trim(), red: f.querySelector('#cp-r').value, seguidores: num(f.querySelector('#cp-s').value), nota_marca: f.querySelector('#cp-m').value, nota_contenido: f.querySelector('#cp-c').value };
    if (!d.nombre) return S().toast('Poné un nombre');
    try { c.id ? await col('marca_competidores').update(c.id, d) : await col('marca_competidores').create(d); M.comps = null; await cargarTodo(); f.remove(); S().render(); } catch (e) { S().toast(e.message); }
  };
  const del = f.querySelector('#cp-del'); if (del) del.onclick = async () => { if (!confirm('¿Borrar este competidor? Sus fichas quedan sin competidor.')) return; await col('marca_competidores').delete(c.id); M.comps = null; if (M.compSel === c.id) M.compSel = ''; await cargarTodo(); f.remove(); S().render(); };
}

/* ============ MESA DE TRABAJO ============ */
function vMesa(id) {
  if (id) return vPieza(id);
  const tabs = `<div class="tabs">${[['tablero', 'Tablero'], ['calendario', 'Calendario'], ['ideas', 'Ideas con IA']].map(x => `<button class="${M.tabMesa === x[0] ? 'on' : ''}" data-tmesa="${x[0]}">${x[1]}</button>`).join('')}</div>`;
  return cabecera('Tu marca', 'Mesa de <em>trabajo</em>', 'De la idea al video publicado, en un solo lugar. Arrastrá cada pieza a su etapa.', '<button class="btn oro chico" id="pz-nueva">+ Nuevo contenido</button>') + tabs +
    `<div class="filtros" style="margin-top:0">${['Todos', ...TIPOS].map(t => `<button class="${M.filtroTipo === t ? 'on' : ''}" data-ftipo="${t}">${t}</button>`).join('')}</div><div id="mesa-root">${cargando()}</div>`;
}
function tarjeta(p) {
  const mt = p.metricas || {};
  return `<div class="mk-tar" draggable="true" data-pz="${p.id}"><span class="mk-chip">${esc(p.tipo || 'Reel')}</span>${p.gancho ? `<span class="mk-chip oro">${esc(p.gancho)}</span>` : ''}<b>${esc(p.titulo)}</b>
    <small>${p.fecha ? new Date(p.fecha + 'T12:00').toLocaleDateString('es-AR', { day: 'numeric', month: 'short' }) : 'sin fecha'}${p.palabra ? ' · «' + esc(p.palabra) + '»' : ''}${mt.vistas ? ' · ' + fmt(num(mt.vistas)) + ' vistas' : ''}</small></div>`;
}
function pintarMesa() {
  const r = $('#mesa-root'); if (!r) return;
  const ps = (M.piezas || []).filter(p => M.filtroTipo === 'Todos' || p.tipo === M.filtroTipo);
  if (M.tabMesa === 'tablero') {
    r.innerHTML = `<div class="mk-kan">${ESTADOS.map(([k, n]) => { const l = ps.filter(p => (p.estado || 'idea') === k); return `<div class="mk-col" data-col="${k}"><h4><span>${n}</span><span>${l.length}</span></h4>${l.map(tarjeta).join('') || '<small class="tenue" style="padding:6px">Sin contenido</small>'}${k === 'editando' ? '<button class="btn linea chico" data-go-x="estudio" style="margin-top:auto">Abrir el Estudio</button>' : k === 'listo' ? '<button class="btn linea chico" data-go-x="orbita" style="margin-top:auto">Programar en Órbita</button>' : ''}</div>`; }).join('')}</div>
    <p class="tenue" style="font-size:12px;margin-top:8px">${TIPOS.map(t => `${t}: ${(M.piezas || []).filter(p => p.tipo === t).length}`).join(' · ')} · Total: ${(M.piezas || []).length}</p>`;
    $$('[data-pz]').forEach(el => {
      el.onclick = () => S().ir('mesa/' + el.dataset.pz);
      el.ondragstart = e => e.dataTransfer.setData('text/plain', el.dataset.pz);
    });
    $$('[data-col]').forEach(c => {
      c.ondragover = e => { e.preventDefault(); c.classList.add('sobre'); };
      c.ondragleave = () => c.classList.remove('sobre');
      c.ondrop = async e => { e.preventDefault(); c.classList.remove('sobre'); const id = e.dataTransfer.getData('text/plain'); const p = M.piezas.find(x => x.id === id); if (!p || p.estado === c.dataset.col) return;
        const cambios = { estado: c.dataset.col }; if (c.dataset.col === 'publicado' && !p.fecha) cambios.fecha = hoyISO();
        Object.assign(p, cambios); pintarMesa(); try { await col('marca_piezas').update(id, cambios); } catch (er) { S().toast(er.message); } };
    });
    $$('[data-go-x]').forEach(b => b.onclick = () => S().ir(b.dataset.goX));
  } else if (M.tabMesa === 'calendario') {
    const [y, m] = M.calMes.split('-').map(Number), primero = new Date(y, m - 1, 1), dias = new Date(y, m, 0).getDate(), off = (primero.getDay() + 6) % 7;
    const celdas = []; for (let i = 0; i < off; i++) celdas.push('<div></div>');
    for (let d = 1; d <= dias; d++) { const f = `${M.calMes}-${String(d).padStart(2, '0')}`; const l = ps.filter(p => p.fecha === f);
      celdas.push(`<div class="d ${f === hoyISO() ? 'hoy' : ''}"><span class="tenue">${d}</span>${l.map(p => `<i data-pzc="${p.id}" title="${esc(p.titulo)}">${p.estado === 'publicado' ? '✓ ' : ''}${esc(p.titulo)}</i>`).join('')}</div>`); }
    r.innerHTML = `<div class="fila" style="justify-content:space-between;margin-bottom:12px"><button class="btn linea chico" data-cal="-1">←</button><h3 style="text-transform:capitalize">${primero.toLocaleDateString('es-AR', { month: 'long', year: 'numeric' })}</h3><button class="btn linea chico" data-cal="1">→</button></div>
      <div class="mk-cal">${['LU', 'MA', 'MI', 'JU', 'VI', 'SA', 'DO'].map(x => `<div class="eyebrow" style="font-size:9px;text-align:center">${x}</div>`).join('')}${celdas.join('')}</div>
      <p class="tenue" style="font-size:12px;margin-top:10px">${ps.filter(p => (p.fecha || '').startsWith(M.calMes)).length} piezas este mes. La fecha se pone dentro de cada pieza.</p>`;
    $$('[data-cal]').forEach(b => b.onclick = () => { const d = new Date(y, m - 1 + +b.dataset.cal, 15); M.calMes = mesISO(d); pintarMesa(); });
    $$('[data-pzc]').forEach(b => b.onclick = () => S().ir('mesa/' + b.dataset.pzc));
  } else {
    r.innerHTML = `<div class="card"><div class="cab"><div><div class="eyebrow">Ideas con IA</div><h3 style="margin-top:6px">Ideas nuevas basadas en tu <em>ADN</em>, en lo que mejor te funciona y en lo que desarmaste de la competencia</h3></div><button class="btn oro" id="ideas-ir">✦ Generame 6 ideas</button></div>
      ${pctADN() < 40 ? '<p class="tag oro">Tip: completá tu ADN de Marca para que las ideas sean mucho más tuyas.</p>' : ''}<div id="ideas-lista" style="margin-top:14px"></div></div>`;
    $('#ideas-ir').onclick = async e => {
      const b = e.target; b.disabled = true; b.innerHTML = '<span class="mk-spin"></span> Pensando… (~40 s)';
      try { const j = await ia({ tipo: 'ideas' }); M.ideas = j.ideas; pintarIdeas(); } catch (er) { S().toast(er.message); }
      b.disabled = false; b.textContent = '✦ Generame 6 ideas más';
    };
    if (M.ideas) pintarIdeas();
  }
}
function pintarIdeas() {
  const l = $('#ideas-lista'); if (!l) return;
  l.innerHTML = `<div class="grid g2">${M.ideas.map((x, i) => `<div class="card"><span class="mk-chip oro">${esc(x.gancho || '')}</span><h3 style="margin:8px 0">${esc(x.titulo)}</h3><p class="muted" style="font-size:13px">${esc(x.por_que || '')}</p>
    <details style="margin-top:8px"><summary class="tenue" style="cursor:pointer;font-size:12px">Ver guion</summary><div class="mk-res" style="margin-top:8px">${md(x.guion || '')}</div></details>
    <button class="btn linea chico" style="margin-top:10px" data-idea="${i}">Pasar a la mesa</button></div>`).join('')}</div>`;
  $$('[data-idea]').forEach(b => b.onclick = async () => { const x = M.ideas[+b.dataset.idea];
    await crearPieza({ titulo: x.titulo, gancho: GANCHOS.includes(x.gancho) ? x.gancho : '', guion: x.guion || '', palabra: x.palabra || '', estado: 'guion' }); b.textContent = '✓ En la mesa'; b.disabled = true; });
}
async function crearPieza(d) {
  const r = await col('marca_piezas').create(Object.assign({ user: uid(), tipo: 'Reel', estado: 'idea', orden: Date.now() / 1e10 }, d));
  if (M.piezas) M.piezas.push(r); S().toast('Pieza creada en la mesa'); return r;
}
function nuevaPieza() {
  const f = S().modal(`<div class="eyebrow">Nuevo contenido</div><div class="mk-campo" style="margin-top:12px"><label>Título o idea</label><input id="np-t" placeholder="Ej: Cómo edito 30 reels en una tarde"></div>
    <div class="grid g2" style="gap:10px"><div class="mk-campo"><label>Tipo</label><select id="np-ti">${TIPOS.map(t => `<option>${t}</option>`).join('')}</select></div><div class="mk-campo"><label>Fecha objetivo</label><input id="np-f" type="date"></div></div>
    <div class="mk-campo"><label>Link de referencia (opcional)</label><input id="np-r" placeholder="Video que te inspiró"></div>
    <div class="fila" style="justify-content:flex-end;gap:8px"><button class="btn linea" data-cerrar>Cancelar</button><button class="btn oro" id="np-ok">Crear</button></div>`, 520);
  f.querySelector('#np-ok').onclick = async () => { const t = f.querySelector('#np-t').value.trim(); if (!t) return S().toast('Escribí un título');
    const r = await crearPieza({ titulo: t, tipo: f.querySelector('#np-ti').value, fecha: f.querySelector('#np-f').value, referencia: f.querySelector('#np-r').value.trim() }); f.remove(); S().ir('mesa/' + r.id); };
}

/* ---------- editor de una pieza ---------- */
function vPieza(id) {
  return `<button class="btn linea chico" data-go="mesa">← Mesa de trabajo</button><div id="pz-root" data-id="${esc(id)}" style="margin-top:14px">${cargando()}</div>`;
}
function pintarPieza() {
  const r = $('#pz-root'); if (!r) return;
  const p = (M.piezas || []).find(x => x.id === r.dataset.id);
  if (!p) { r.innerHTML = '<div class="card">No encontré esa pieza.</div>'; return; }
  const mt = p.metricas || {};
  const pal = (p.guion || '').trim().split(/\s+/).filter(Boolean).length;
  const accs = [['hook', 'Mejorá el gancho (5 opciones)'], ['retencion', 'Reescribí para retener hasta el final'], ['conversacional', 'Más conversacional'], ['cta', 'Sumá o mejorá el CTA'], ['corto', 'Acortá a 60 segundos'], ['desde_cero', 'Escribí el guion desde cero']];
  r.innerHTML = `<div class="mk-ed"><div>
    <input id="pz-tit" value="${esc(p.titulo)}" style="font-family:var(--serif);font-size:26px;background:transparent;border:0;border-bottom:1px solid var(--linea);border-radius:0;padding:6px 0">
    <div class="fila" style="gap:8px;margin:12px 0;flex-wrap:wrap">${TIPOS.map(t => `<button class="mk-chip ${p.tipo === t ? 'oro' : ''}" data-pzt="${t}" style="cursor:pointer;padding:5px 12px">${t}</button>`).join('')}</div>
    <div class="fila" style="justify-content:space-between;margin-bottom:6px"><label class="eyebrow" style="font-size:10px">Guion / caption</label><span class="tenue" style="font-size:12px" id="pz-cont">${pal} palabras · ~${Math.max(1, Math.round(pal / 2.6))} s de lectura</span></div>
    <textarea id="pz-guion" class="mk-guion" placeholder="GANCHO: ...&#10;&#10;VALOR:&#10;1) ...&#10;2) ...&#10;3) ...&#10;&#10;CTA: Comentá PALABRA y te mando ...">${esc(p.guion || '')}</textarea>
    <div class="grid g2" style="gap:10px;margin-top:14px"><div class="mk-campo"><label>Caption para publicar</label><textarea id="pz-cap">${esc(p.caption || '')}</textarea></div><div class="mk-campo"><label>Notas</label><textarea id="pz-not">${esc(p.notas || '')}</textarea></div></div>
  </div><div>
    <div class="card" style="padding:16px"><div class="grid g2" style="gap:10px">
      <div class="mk-campo"><label>Etapa</label><select id="pz-est">${ESTADOS.map(([k, n]) => `<option value="${k}" ${p.estado === k ? 'selected' : ''}>${n}</option>`).join('')}</select></div>
      <div class="mk-campo"><label>Fecha</label><input id="pz-fec" type="date" value="${esc(p.fecha || '')}"></div>
      <div class="mk-campo"><label>Tipo de gancho</label><select id="pz-gan"><option value="">—</option>${GANCHOS.map(g => `<option ${p.gancho === g ? 'selected' : ''}>${g}</option>`).join('')}</select></div>
      <div class="mk-campo"><label>Palabra del CTA</label><input id="pz-pal" value="${esc(p.palabra || '')}" placeholder="GUIA"></div></div>
      <div class="mk-campo"><label>Referencia</label><input id="pz-ref" value="${esc(p.referencia || '')}" placeholder="Link del video que te inspiró"></div>
      <div class="fila" style="gap:8px;flex-wrap:wrap"><button class="btn linea chico" data-go="estudio">Editar en el Estudio</button><button class="btn linea chico" data-go="orbita">Programar en Órbita</button><button class="btn linea chico" id="pz-del">Borrar</button></div></div>
    <div class="card mk-ia" style="padding:16px;margin-top:12px"><div class="eyebrow" style="margin-bottom:10px">✦ Asistente de guion</div>
      ${accs.map(a => `<button data-acc="${a[0]}">${a[1]}</button>`).join('')}
      <div class="fila" style="gap:6px"><input id="pz-libre" placeholder="O pedile otra cosa…"><button class="btn oro chico" id="pz-libre-ok">Ir</button></div>
      <div id="pz-ia" style="margin-top:12px"></div></div>
    <div class="card" style="padding:16px;margin-top:12px"><div class="eyebrow" style="margin-bottom:10px">Resultados de esta pieza</div>
      <div class="mk-campo"><label>Link publicado</label><input id="pz-link" value="${esc(p.link || '')}"></div>
      <div class="grid g2" style="gap:8px">${[['vistas', 'Vistas'], ['comentarios', 'Comentarios'], ['guardados', 'Guardados'], ['compartidos', 'Compartidos'], ['conversaciones', 'Conversaciones / DMs'], ['seguidores', 'Seguidores nuevos']].map(([k, n]) => `<div class="mk-campo" style="margin-bottom:6px"><label style="font-size:9px">${n}</label><input type="number" data-met="${k}" value="${mt[k] ?? ''}"></div>`).join('')}</div></div>
  </div></div>`;
  let t; const guardar = (cambios, ya) => { Object.assign(p, cambios); clearTimeout(t); const go = () => col('marca_piezas').update(p.id, cambios).catch(e => S().toast(e.message)); ya ? go() : (t = setTimeout(go, 600)); };
  $('#pz-tit').oninput = e => guardar({ titulo: e.target.value || 'Sin título' });
  $('#pz-guion').oninput = e => { const n = e.target.value.trim().split(/\s+/).filter(Boolean).length; $('#pz-cont').textContent = `${n} palabras · ~${Math.max(1, Math.round(n / 2.6))} s de lectura`; guardar({ guion: e.target.value }); };
  $('#pz-cap').oninput = e => guardar({ caption: e.target.value });
  $('#pz-not').oninput = e => guardar({ notas: e.target.value });
  $('#pz-ref').oninput = e => guardar({ referencia: e.target.value });
  $('#pz-pal').oninput = e => guardar({ palabra: e.target.value.toUpperCase() });
  $('#pz-link').oninput = e => guardar({ link: e.target.value });
  $('#pz-est').onchange = e => { const c = { estado: e.target.value }; if (c.estado === 'publicado' && !p.fecha) { c.fecha = hoyISO(); $('#pz-fec').value = c.fecha; } guardar(c, true); S().toast('Etapa: ' + ESTADOS.find(x => x[0] === c.estado)[1]); };
  $('#pz-fec').onchange = e => guardar({ fecha: e.target.value }, true);
  $('#pz-gan').onchange = e => guardar({ gancho: e.target.value }, true);
  $$('[data-pzt]').forEach(b => b.onclick = () => { guardar({ tipo: b.dataset.pzt }, true); pintarPieza(); });
  $$('[data-met]').forEach(el => el.oninput = () => { const m = Object.assign({}, p.metricas || {}); m[el.dataset.met] = el.value === '' ? null : num(el.value); guardar({ metricas: m }); });
  $('#pz-del').onclick = async () => { if (!confirm('¿Borrar esta pieza?')) return; await col('marca_piezas').delete(p.id); M.piezas = M.piezas.filter(x => x.id !== p.id); S().ir('mesa'); };
  const pedir = async (cuerpo, btn) => {
    if (M.ocupado) return; M.ocupado = true; const caja = $('#pz-ia'); caja.innerHTML = '<p class="muted"><span class="mk-spin"></span> Escribiendo… (~15 s)</p>';
    try { const j = await ia(Object.assign({ tipo: 'guion', titulo: p.titulo, tipo_pieza: p.tipo, guion: $('#pz-guion').value }, cuerpo));
      caja.innerHTML = `<div class="mk-res">${md(j.texto)}</div><div class="fila" style="gap:8px;margin-top:8px"><button class="btn oro chico" id="ia-usar">Reemplazar mi guion</button><button class="btn linea chico" id="ia-cop">Copiar</button></div>`;
      $('#ia-usar').onclick = () => { if (($('#pz-guion').value || '').trim() && !confirm('¿Reemplazar el guion actual?')) return; const limpio = j.texto.replace(/\*\*/g, ''); $('#pz-guion').value = limpio; guardar({ guion: limpio }, true); S().toast('Guion reemplazado'); };
      $('#ia-cop').onclick = () => window.__copiar(j.texto.replace(/\*\*/g, ''));
    } catch (e) { caja.innerHTML = `<p class="tag oro">${esc(e.message)}</p>`; }
    M.ocupado = false;
  };
  $$('[data-acc]').forEach(b => b.onclick = () => pedir({ accion: b.dataset.acc }, b));
  $('#pz-libre-ok').onclick = () => { const v = $('#pz-libre').value.trim(); if (v) pedir({ pedido: v }); };
}

/* ============ ESPÍA ============ */
function vEspia(id) {
  if (id) return `<button class="btn linea chico" data-go="espia">← Espía</button><div id="fi-root" data-id="${esc(id)}" style="margin-top:14px">${cargando()}</div>`;
  return cabecera('Tu marca', '<em>Espía</em>', 'Desarmá los reels que funcionan en tu nicho: gancho, estructura, CTA y una versión adaptada a tu marca, lista para grabar.', '<button class="btn oro chico" id="fi-nueva">+ Desarmar un reel</button>') +
    `<div class="mk-esp" style="margin-top:16px"><div><div class="eyebrow" style="margin-bottom:10px">Competidores</div><div id="esp-comps">${cargando()}</div></div><div id="esp-fichas">${cargando()}</div></div>`;
}
function pintarEspia() {
  const c = $('#esp-comps'); if (!c) return;
  c.innerHTML = `<button class="mk-comp ${!M.compSel ? 'on' : ''}" data-comp="">Todas las fichas (${(M.fichas || []).length})</button>` + listaComps(false);
  enlazarComps(id => { M.compSel = id; pintarEspia(); });
  const t = $$('[data-comp=""]')[0]; if (t) t.onclick = () => { M.compSel = ''; pintarEspia(); };
  const fs = (M.fichas || []).filter(f => !M.compSel || f.competidor === M.compSel);
  const comp = M.comps.find(x => x.id === M.compSel);
  $('#esp-fichas').innerHTML = (comp ? `<div class="card" style="margin-bottom:12px"><div class="fila" style="gap:12px"><div class="mk-ava" style="width:46px;height:46px;font-size:18px">${esc(comp.nombre[0].toUpperCase())}</div><div style="flex:1"><h3>${esc(comp.nombre)}</h3><small class="tenue">${esc(comp.usuario || '')}${comp.seguidores ? ' · ' + fmt(comp.seguidores) + ' seguidores' : ''}</small></div></div>${comp.nota_marca || comp.nota_contenido ? `<p class="muted" style="margin-top:10px;font-size:13px">${esc(comp.nota_marca)} ${esc(comp.nota_contenido)}</p>` : ''}</div>` : '') +
    (fs.length ? `<div class="mk-fichas">${fs.map(f => { const a = f.analisis || {}; const cp = M.comps.find(x => x.id === f.competidor);
      return `<button class="card mk-ficha" data-fi="${f.id}"><div class="fila" style="justify-content:space-between"><span class="mk-chip ${f.estado === 'lista' ? 'oro' : ''}">${f.estado === 'lista' ? (a.gancho?.tipo || 'Lista') : (f.estado === 'procesando' || analizando.has(f.id)) ? '<span class="mk-spin"></span> Analizando' : f.estado === 'transcripta' ? 'Falta tu Claude' : f.estado === 'error' ? 'Revisar' : 'Pendiente'}</span><small class="tenue">${cp ? esc(cp.nombre) : ''}</small></div>
        <p style="margin:10px 0 6px;font-size:13.5px;line-height:1.45">${esc((a.gancho?.texto || f.texto || f.link || 'Reel').slice(0, 140))}</p>
        <small class="tenue">${f.vistas ? fmt(f.vistas) + ' vistas · ' : ''}${f.comentarios ? fmt(f.comentarios) + ' coment. · ' : ''}${a.cta?.tipo ? 'CTA ' + esc(a.cta.tipo) : ''}</small></button>`; }).join('')}</div>`
      : `<div class="card"><h3>Todavía no desarmaste ningún reel${comp ? ' de ' + esc(comp.nombre) : ''}</h3><p class="muted" style="margin-top:6px">Pegá el link de un reel que esté funcionando (o subí el video) y en un par de minutos tenés la ficha completa con tu versión adaptada.</p><button class="btn oro" style="margin-top:12px" id="fi-nueva2">+ Desarmar un reel</button></div>`);
  $$('[data-fi]').forEach(b => b.onclick = () => S().ir('espia/' + b.dataset.fi));
  const n2 = $('#fi-nueva2'); if (n2) n2.onclick = nuevaFicha;
  if (fs.some(f => f.estado === 'procesando' || f.estado === 'pendiente')) esperarFichas();
  terminarPendientes();
}
let tEspera;
function esperarFichas() {
  clearTimeout(tEspera);
  tEspera = setTimeout(async () => {
    const base = location.hash.slice(1).split('/')[0]; if (base !== 'espia') return;
    M.fichas = await traer('marca_fichas'); const r = location.hash.slice(1).split('/')[1];
    r ? pintarFicha() : pintarEspia();
  }, 6000);
}
function nuevaFicha() {
  const f = S().modal(`<div class="eyebrow">Desarmar un reel</div><h2 style="margin:8px 0">Pegá el <em>link</em> o subí el video</h2>
    <p class="muted" style="font-size:13px">YouTube y TikTok suelen bajar solos. Instagram muchas veces bloquea la descarga: si falla, subí el archivo (lo bajás con cualquier descargador) o pegá el texto del reel.</p>
    <div class="mk-campo" style="margin-top:12px"><label>Link del reel</label><input id="nf-l" placeholder="https://..."></div>
    <div class="mk-campo"><label>O subí el video (mp4, hasta 300 MB)</label><input id="nf-v" type="file" accept="video/*"></div>
    <div class="mk-campo"><label>Caption o texto del reel (opcional)</label><textarea id="nf-t" placeholder="Pegá el texto de la publicación o lo que dice el video"></textarea></div>
    <div class="grid g3" style="gap:8px"><div class="mk-campo"><label>Vistas</label><input id="nf-vi" type="number"></div><div class="mk-campo"><label>Likes</label><input id="nf-li" type="number"></div><div class="mk-campo"><label>Comentarios</label><input id="nf-co" type="number"></div></div>
    <div class="mk-campo"><label>Competidor</label><select id="nf-c"><option value="">— sin asignar —</option>${(M.comps || []).map(c => `<option value="${c.id}" ${M.compSel === c.id ? 'selected' : ''}>${esc(c.nombre)}</option>`).join('')}</select></div>
    <div class="fila" style="justify-content:flex-end;gap:8px"><button class="btn linea" data-cerrar>Cancelar</button><button class="btn oro" id="nf-ok">Desarmar</button></div>`, 620);
  f.querySelector('#nf-ok').onclick = async e => {
    const b = e.target, link = f.querySelector('#nf-l').value.trim(), vid = f.querySelector('#nf-v').files[0], txt = f.querySelector('#nf-t').value.trim();
    if (!link && !vid && !txt) return S().toast('Pegá un link, subí un video o pegá el texto');
    b.disabled = true; b.innerHTML = vid ? '<span class="mk-spin"></span> Subiendo video…' : '<span class="mk-spin"></span> Arrancando…';
    try {
      const fd = new FormData(); fd.append('user', uid()); fd.append('link', link); fd.append('texto', txt); fd.append('estado', 'pendiente');
      [['vistas', '#nf-vi'], ['likes', '#nf-li'], ['comentarios', '#nf-co']].forEach(([k, s]) => { const v = f.querySelector(s).value; if (v) fd.append(k, v); });
      const c = f.querySelector('#nf-c').value; if (c) fd.append('competidor', c); if (vid) fd.append('video', vid);
      const r = await col('marca_fichas').create(fd);
      const j = await arrancarDesarme(r.id);
      if (!j.ok) S().toast(j.motivo);
      M.fichas = await traer('marca_fichas'); f.remove(); S().ir('espia/' + r.id);
    } catch (er) { S().toast(er.message); b.disabled = false; b.textContent = 'Desarmar'; }
  };
}
function pintarFicha() {
  const r = $('#fi-root'); if (!r) return;
  const f = (M.fichas || []).find(x => x.id === r.dataset.id);
  if (!f) { r.innerHTML = '<div class="card">No encontré esa ficha.</div>'; return; }
  const cp = (M.comps || []).find(x => x.id === f.competidor);
  const cab = `<div class="card" style="margin-bottom:14px"><div class="fila" style="justify-content:space-between;flex-wrap:wrap;gap:10px"><div><div class="eyebrow">${cp ? esc(cp.nombre) : 'Reel de referencia'}</div>
    <p style="margin-top:6px">${f.link ? `<a href="${esc(f.link)}" target="_blank" rel="noopener">Abrir el reel ↗</a>` : ''}${f.vistas ? ' · ' + fmt(f.vistas) + ' vistas' : ''}${f.likes ? ' · ' + fmt(f.likes) + ' likes' : ''}${f.comentarios ? ' · ' + fmt(f.comentarios) + ' comentarios' : ''}${f.vistas && f.comentarios ? ` · <b>${(f.comentarios / f.vistas * 100).toFixed(2)}%</b> comentan` : ''}</p></div>
    <div class="fila" style="gap:8px"><button class="btn linea chico" id="fi-re">Volver a analizar</button><button class="btn linea chico" id="fi-del">Borrar</button></div></div></div>`;
  if (f.estado !== 'lista') {
    if (f.estado === 'transcripta' && !analizando.has(f.id)) {
      r.innerHTML = cab + `<div class="card"><h3>Reel transcripto ✓</h3><p class="muted" style="margin-top:6px">${f._fallo ? esc(f._fallo) : tieneLlave() ? 'Falta que tu Claude arme la ficha.' : 'Para terminar la ficha conectá tu llave de Claude (queda solo en este navegador).'}</p><button class="btn oro" style="margin-top:12px" id="fi-term">${tieneLlave() ? 'Terminar el análisis' : 'Conectar mi Claude'}</button></div>`;
      enlazarFicha(f);
      $('#fi-term').onclick = async () => { if (!tieneLlave() && !(await pedirLlave())) return; delete f._fallo; terminarFicha(f); pintarFicha(); };
      if (tieneLlave() && !f._fallo) { terminarFicha(f); pintarFicha(); }
      return;
    }
    r.innerHTML = cab + (f.estado === 'error' ? `<div class="card"><h3>No se pudo analizar</h3><p class="muted" style="margin-top:6px">${esc(f.error)}</p><p class="muted" style="margin-top:6px">Podés borrar esta ficha y crear otra subiendo el video o pegando el texto.</p></div>`
      : `<div class="card"><h3><span class="mk-spin"></span> Analizando el reel…</h3><p class="muted" style="margin-top:6px">${f.estado === 'transcripta' ? 'Tu Claude está armando la ficha y tu versión. Tarda menos de un minuto.' : 'Bajando el video, transcribiendo y armando la ficha. Tarda 1 a 3 minutos; podés seguir usando SINAPSIS.'}</p></div>`);
    enlazarFicha(f); if (f.estado === 'procesando' || f.estado === 'pendiente') esperarFichas(); return;
  }
  const a = f.analisis || {}, q = a.preguntas || {}, ad = a.adaptacion || {};
  const lst = (t, arr) => arr && arr.length ? `<div class="mk-sec"><h4>${t}</h4><ul class="mk-lista">${arr.map(x => `<li>${esc(x)}</li>`).join('')}</ul></div>` : '';
  r.innerHTML = cab + `<div class="mk-ed"><div>
    <div class="card"><div class="mk-g4" style="grid-template-columns:repeat(3,1fr)">
      <div class="dato"><small>Tipo de contenido</small><b>${esc(a.tipo_contenido || '-')}</b></div><div class="dato"><small>Gancho</small><b>${esc(a.gancho?.tipo || '-')}</b></div><div class="dato"><small>Potencial viral</small><div style="font-size:12.5px;line-height:1.45;margin-top:4px">${esc(a.potencial_viral || '-')}</div></div></div>
      <div class="mk-sec"><h4>Gancho</h4><p class="serif" style="font-size:19px;line-height:1.4">“${esc(a.gancho?.texto || '')}”</p>${a.molde ? `<p class="muted" style="margin-top:6px;font-size:13px">Molde: ${esc(a.molde)}</p>` : ''}</div>
      <div class="mk-sec"><h4>Tema</h4><p>${esc(a.tema || '')}</p></div>
      <div class="mk-sec"><h4>Estructura</h4><ol class="mk-lista">${(a.estructura || []).map(x => `<li>${esc(x)}</li>`).join('')}</ol></div>
      <div class="mk-sec"><h4>CTA · ${esc(a.cta?.tipo || '')}</h4><p>${esc(a.cta?.texto || '')}</p></div>
      <div class="mk-sec"><h4>Promesa central</h4><p>${esc(a.promesa || '')}</p></div></div>
    <div class="card" style="margin-top:12px"><div class="eyebrow">Por qué funciona</div><p style="margin-top:8px">${esc(a.por_que_funciona || '')}</p>
      <div class="mk-sec"><h4>Concepto ganador</h4><p>${esc(a.concepto_ganador || '')}</p></div>
      <div class="grid g2" style="gap:10px;margin-top:12px">${[['novedoso', '¿Es nuevo para el nicho?'], ['retiene', '¿Retiene?'], ['guardable', '¿Se guarda o comparte?'], ['capas', '¿Tiene varias capas?']].map(([k, n]) => `<div class="dato"><small>${n}</small><div style="font-size:13px;margin-top:4px">${esc(q[k] || '-')}</div></div>`).join('')}</div>
      ${lst('Elementos replicables', a.replicables)}${lst('Fortalezas', a.fortalezas)}${lst('Oportunidades', a.oportunidades)}
      <div class="mk-sec"><h4>Estilo visual</h4><p class="muted">${esc(a.estilo_visual || '')}</p></div></div>
    ${f.transcripcion ? `<details class="card" style="margin-top:12px"><summary class="eyebrow" style="cursor:pointer">Transcripción</summary><p class="muted" style="margin-top:10px;white-space:pre-wrap">${esc(f.transcripcion)}</p></details>` : ''}
  </div><div>
    <div class="card oro" style="position:sticky;top:80px"><div class="eyebrow">✦ Tu versión</div><h3 style="margin:8px 0">${esc(ad.titulo || 'Versión adaptada a tu marca')}</h3>
      <p class="muted" style="font-size:12.5px">Mismo esqueleto, con tu tema, tu avatar y tu lenguaje.</p>
      <div class="mk-res" style="margin-top:10px">${md(ad.guion || '')}</div>
      <div class="fila" style="gap:8px;margin-top:12px;flex-wrap:wrap"><button class="btn oro chico" id="fi-mesa">Pasar a mi mesa</button><button class="btn linea chico" id="fi-cop">Copiar</button></div></div>
  </div></div>`;
  enlazarFicha(f);
  $('#fi-mesa').onclick = async e => { const p = await crearPieza({ titulo: ad.titulo || 'Idea desde Espía', guion: (ad.guion || '').replace(/\*\*/g, ''), palabra: ad.palabra || '', gancho: GANCHOS.includes(a.gancho?.tipo) ? a.gancho.tipo : '', referencia: f.link || '', estado: 'guion' }); e.target.textContent = '✓ En tu mesa'; e.target.onclick = () => S().ir('mesa/' + p.id); };
  $('#fi-cop').onclick = () => window.__copiar((ad.guion || '').replace(/\*\*/g, ''));
}
function enlazarFicha(f) {
  $('#fi-del').onclick = async () => { if (!confirm('¿Borrar esta ficha?')) return; await col('marca_fichas').delete(f.id); M.fichas = M.fichas.filter(x => x.id !== f.id); S().ir('espia'); };
  $('#fi-re').onclick = async () => {
    const j = await arrancarDesarme(f.id);
    if (!j.ok) return S().toast(j.motivo); f.estado = 'procesando'; pintarFicha();
  };
}

/* ============ RESULTADOS ============ */
function vResultados() {
  return cabecera('Tu marca', '<em>Resultados</em>', 'Lo que importa: conversaciones y ventas que trae tu contenido, no los likes.',
    `<select id="res-per" style="width:auto">${[['mes', 'Este mes'], ['30', 'Últimos 30 días'], ['90', 'Últimos 90 días'], ['todo', 'Todo']].map(x => `<option value="${x[0]}" ${M.periodo === x[0] ? 'selected' : ''}>${x[1]}</option>`).join('')}</select><button class="btn oro chico" id="vt-nueva">+ Nueva venta</button>`) +
    `<div id="res-root" style="margin-top:16px">${cargando()}</div>`;
}
function enPeriodo(fecha) {
  if (!fecha) return M.periodo === 'todo';
  if (M.periodo === 'todo') return true;
  if (M.periodo === 'mes') return fecha.startsWith(mesISO());
  const d = new Date(); d.setDate(d.getDate() - +M.periodo); return fecha >= d.toISOString().slice(0, 10);
}
function pintarResultados() {
  const r = $('#res-root'); if (!r) return;
  const pub = (M.piezas || []).filter(p => p.estado === 'publicado' && enPeriodo(p.fecha));
  const suma = k => pub.reduce((s, p) => s + num((p.metricas || {})[k]), 0);
  const vs = (M.ventas || []).filter(v => enPeriodo(v.fecha));
  const fact = vs.reduce((s, v) => s + num(v.monto), 0), cob = vs.reduce((s, v) => s + num(v.cobrado), 0);
  const vistas = suma('vistas'), conv = suma('conversaciones'), com = suma('comentarios');
  const kpi = (n, v, d) => `<div class="card kpi"><div class="eyebrow" style="font-size:9.5px">${n}</div><div class="v">${v}</div><div class="tenue" style="font-size:12px">${d || ''}</div></div>`;
  const porGancho = GANCHOS.map(g => { const l = pub.filter(p => p.gancho === g); return { g, n: l.length, v: l.length ? l.reduce((s, p) => s + num((p.metricas || {}).vistas), 0) / l.length : 0, c: l.reduce((s, p) => s + num((p.metricas || {}).conversaciones), 0) }; }).filter(x => x.n).sort((a, b) => b.v - a.v);
  const maxG = Math.max(1, ...porGancho.map(x => x.v));
  const factPieza = {}; vs.forEach(v => { if (v.pieza) factPieza[v.pieza] = (factPieza[v.pieza] || 0) + num(v.monto); });
  const top = [...pub].sort((a, b) => (factPieza[b.id] || 0) - (factPieza[a.id] || 0) || num((b.metricas || {}).conversaciones) - num((a.metricas || {}).conversaciones) || num((b.metricas || {}).vistas) - num((a.metricas || {}).vistas)).slice(0, 6);
  const porFuente = {}; vs.forEach(v => { porFuente[v.fuente || 'Otro'] = (porFuente[v.fuente || 'Otro'] || 0) + num(v.monto); });
  const metas = (S().P().metas || {})[mesISO()] || {};
  const pubMes = (M.piezas || []).filter(p => p.estado === 'publicado' && (p.fecha || '').startsWith(mesISO())).length;
  const convMes = (M.piezas || []).filter(p => p.estado === 'publicado' && (p.fecha || '').startsWith(mesISO())).reduce((s, p) => s + num((p.metricas || {}).conversaciones), 0);
  const factMes = (M.ventas || []).filter(v => (v.fecha || '').startsWith(mesISO())).reduce((s, v) => s + num(v.monto), 0);
  const barraMeta = (n, act, meta, f = x => x) => meta ? `<div class="mk-prog"><span style="width:130px;font-size:13px">${n}</span><div class="barra"><i style="width:${Math.min(100, act / meta * 100)}%"></i></div><span class="tenue" style="font-size:12px;width:120px;text-align:right">${f(act)} / ${f(meta)}</span></div>` : '';
  r.innerHTML = `<div class="mk-g4">${kpi('Facturación', plata(fact), vs.length + ' ventas')}${kpi('Cobrado', plata(cob), 'Por cobrar: ' + plata(fact - cob))}${kpi('Conversaciones', fmt(conv), 'DMs y respuestas que trajo el contenido')}${kpi('Vistas', fmt(vistas), pub.length + ' publicaciones · ' + fmt(com) + ' comentarios')}</div>
  <div class="grid g2" style="margin-top:16px">
    <div class="card"><div class="cab"><div class="eyebrow">Piezas que más rindieron</div></div>
      ${top.length ? top.map(p => { const mt = p.metricas || {}; return `<button class="lista-item" style="margin-bottom:8px" data-pzr="${p.id}"><div style="flex:1;text-align:left"><div>${esc(p.titulo)}</div><small class="tenue">${fmt(num(mt.vistas))} vistas · ${fmt(num(mt.conversaciones))} conversaciones${factPieza[p.id] ? ' · <b style="color:var(--oro2)">' + plata(factPieza[p.id]) + '</b>' : ''}</small></div></button>`; }).join('')
        : '<p class="muted">Cuando marques piezas como publicadas y cargues sus números, aparecen acá.</p>'}</div>
    <div class="card"><div class="cab"><div class="eyebrow">Qué gancho te funciona</div></div>
      ${porGancho.length ? porGancho.map(x => `<div class="mk-prog"><span style="width:120px;font-size:13px">${x.g}</span><div class="barra"><i style="width:${x.v / maxG * 100}%"></i></div><span class="tenue" style="font-size:12px;width:150px;text-align:right">${fmt(Math.round(x.v))} vistas prom. · ${x.n}</span></div>`).join('')
        : '<p class="muted">Etiquetá el tipo de gancho de cada pieza y vas a ver cuál te trae más.</p>'}
      ${Object.keys(porFuente).length ? `<div class="sep"></div><div class="eyebrow" style="margin-bottom:8px">Ventas por fuente</div>${Object.entries(porFuente).sort((a, b) => b[1] - a[1]).map(([k, v]) => `<div class="mk-prog"><span style="width:120px;font-size:13px">${k}</span><div class="barra"><i style="width:${v / Math.max(1, fact) * 100}%"></i></div><span class="tenue" style="font-size:12px;width:100px;text-align:right">${plata(v)}</span></div>`).join('')}` : ''}</div></div>
  <div class="card" style="margin-top:16px"><div class="cab"><div class="eyebrow">Metas de ${new Date().toLocaleDateString('es-AR', { month: 'long' })}</div><button class="btn linea chico" id="metas-ed">${Object.keys(metas).length ? 'Editar metas' : '+ Configurar metas'}</button></div>
    ${Object.keys(metas).length ? barraMeta('Publicaciones', pubMes, metas.publicaciones) + barraMeta('Conversaciones', convMes, metas.conversaciones) + barraMeta('Facturación', factMes, metas.facturacion, plata) : '<p class="muted">Poné metas simples para el mes: cuántas publicaciones, cuántas conversaciones y cuánto querés facturar.</p>'}</div>
  <div class="card" style="margin-top:16px"><div class="cab"><div class="eyebrow">Historial de ventas</div></div>
    ${vs.length ? `<div style="overflow-x:auto"><table class="mk-tabla"><tr><th>Fecha</th><th>Cliente</th><th>Producto</th><th>Fuente</th><th>Pieza</th><th>Monto</th><th>Cobrado</th><th></th></tr>${vs.map(v => { const p = (M.piezas || []).find(x => x.id === v.pieza); return `<tr><td>${esc(v.fecha || '')}</td><td>${esc(v.cliente || '')}</td><td>${esc(v.producto || '')}</td><td>${esc(v.fuente || '')}</td><td>${p ? esc(p.titulo.slice(0, 40)) : '—'}</td><td>${plata(v.monto)}</td><td>${plata(v.cobrado)}</td><td><button class="tenue" data-vt="${v.id}">✎</button></td></tr>`; }).join('')}</table></div>`
      : '<p class="muted">No hay ventas registradas en este período.</p>'}</div>`;
  $$('[data-pzr]').forEach(b => b.onclick = () => S().ir('mesa/' + b.dataset.pzr));
  $$('[data-vt]').forEach(b => b.onclick = () => formVenta(M.ventas.find(v => v.id === b.dataset.vt)));
  $('#metas-ed').onclick = () => formMetas(metas);
}
function formVenta(v) {
  v = v || { fecha: hoyISO() };
  const pub = (M.piezas || []).filter(p => p.estado === 'publicado' || p.id === v.pieza);
  const f = S().modal(`<div class="eyebrow">${v.id ? 'Editar' : 'Nueva'} venta</div>
    <div class="grid g2" style="gap:10px;margin-top:12px"><div class="mk-campo"><label>Fecha</label><input id="vt-f" type="date" value="${esc(v.fecha || '')}"></div><div class="mk-campo"><label>Cliente</label><input id="vt-c" value="${esc(v.cliente || '')}"></div>
    <div class="mk-campo"><label>Producto</label><input id="vt-p" value="${esc(v.producto || '')}"></div><div class="mk-campo"><label>Fuente</label><select id="vt-fu">${['Reel', 'Historia', 'Carrusel', 'YouTube', 'Anuncio', 'Referido', 'Otro'].map(x => `<option ${v.fuente === x ? 'selected' : ''}>${x}</option>`).join('')}</select></div>
    <div class="mk-campo"><label>Monto total</label><input id="vt-m" type="number" value="${v.monto ?? ''}"></div><div class="mk-campo"><label>Ya cobrado</label><input id="vt-co" type="number" value="${v.cobrado ?? ''}"></div></div>
    <div class="mk-campo"><label>¿Qué pieza la trajo? (opcional)</label><select id="vt-pz"><option value="">— no sé / ninguna —</option>${pub.map(p => `<option value="${p.id}" ${v.pieza === p.id ? 'selected' : ''}>${esc(p.titulo.slice(0, 70))}</option>`).join('')}</select></div>
    <div class="mk-campo"><label>Notas</label><input id="vt-n" value="${esc(v.notas || '')}"></div>
    <div class="fila" style="justify-content:space-between">${v.id ? '<button class="btn linea chico" id="vt-del">Borrar</button>' : '<span></span>'}<div class="fila" style="gap:8px"><button class="btn linea" data-cerrar>Cancelar</button><button class="btn oro" id="vt-ok">Guardar</button></div></div>`, 600);
  f.querySelector('#vt-ok').onclick = async () => {
    const d = { user: uid(), fecha: f.querySelector('#vt-f').value, cliente: f.querySelector('#vt-c').value, producto: f.querySelector('#vt-p').value, fuente: f.querySelector('#vt-fu').value, monto: num(f.querySelector('#vt-m').value), cobrado: num(f.querySelector('#vt-co').value), pieza: f.querySelector('#vt-pz').value, notas: f.querySelector('#vt-n').value };
    if (!d.monto) return S().toast('Poné el monto');
    try { v.id ? await col('marca_ventas').update(v.id, d) : await col('marca_ventas').create(d); M.ventas = await traer('marca_ventas', '-fecha'); f.remove(); pintarResultados(); S().toast('Venta guardada'); } catch (e) { S().toast(e.message); }
  };
  const del = f.querySelector('#vt-del'); if (del) del.onclick = async () => { if (!confirm('¿Borrar esta venta?')) return; await col('marca_ventas').delete(v.id); M.ventas = M.ventas.filter(x => x.id !== v.id); f.remove(); pintarResultados(); };
}
function formMetas(m) {
  const f = S().modal(`<div class="eyebrow">Metas del mes</div>
    <div class="mk-campo" style="margin-top:12px"><label>Publicaciones</label><input id="mt-p" type="number" value="${m.publicaciones || ''}"></div>
    <div class="mk-campo"><label>Conversaciones / DMs</label><input id="mt-c" type="number" value="${m.conversaciones || ''}"></div>
    <div class="mk-campo"><label>Facturación</label><input id="mt-f" type="number" value="${m.facturacion || ''}"></div>
    <div class="fila" style="justify-content:flex-end;gap:8px"><button class="btn linea" data-cerrar>Cancelar</button><button class="btn oro" id="mt-ok">Guardar</button></div>`, 420);
  f.querySelector('#mt-ok').onclick = () => { const metas = Object.assign({}, S().P().metas || {}); metas[mesISO()] = { publicaciones: num(f.querySelector('#mt-p').value), conversaciones: num(f.querySelector('#mt-c').value), facturacion: num(f.querySelector('#mt-f').value) };
    S().guardarPerfil({ metas }); f.remove(); setTimeout(pintarResultados, 100); S().toast('Metas guardadas'); };
}

/* ============ ASISTENTE ============ */
const SUGERENCIAS = ['Analizá mis últimas piezas y decime qué patrón ves', '¿Cómo vengo este mes?', 'Dame 10 ganchos basados en lo que mejor me funciona', '¿Cuál es mi diferenciador frente a la competencia?', 'Armame un plan de contenido para los próximos 7 días', '¿Qué recurso puedo regalar con "Comentá PALABRA"?'];
function vAsistente() {
  return cabecera('Tu marca', 'Tu <em>asistente</em>', 'Un estratega que conoce tu ADN, tus piezas, tus números y la competencia que desarmaste.', '<button class="btn linea chico" id="ch-nuevo">+ Nueva conversación</button>') +
    `<div class="mk-chat" style="margin-top:16px"><div class="card" style="padding:12px"><div class="eyebrow" style="margin-bottom:10px;font-size:9.5px">Conversaciones</div><div id="ch-lista">${cargando()}</div></div>
    <div class="card" style="display:flex;flex-direction:column;gap:12px"><div id="ch-msgs" class="mk-msgs" style="flex:1"></div>
      <div class="fila" style="gap:8px;align-items:flex-end"><textarea id="ch-in" rows="2" placeholder="Preguntale lo que quieras sobre tu contenido…" style="resize:none"></textarea><button class="btn oro" id="ch-env">Enviar</button></div>
      <small class="tenue">Enter para enviar · Shift+Enter nueva línea</small></div></div>`;
}
async function enlazarAsistente() {
  M.chats = await traer('marca_chats');
  const chat = () => M.chats.find(c => c.id === M.chatSel);
  const pintarLista = () => { const l = $('#ch-lista'); if (!l) return; l.innerHTML = M.chats.length ? M.chats.map(c => `<button class="mk-comp ${c.id === M.chatSel ? 'on' : ''}" data-ch="${c.id}" style="font-size:13px"><div style="flex:1;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap">${esc(c.titulo || 'Conversación')}</div></button>`).join('') : '<p class="muted" style="font-size:13px">Sin conversaciones todavía.</p>';
    $$('[data-ch]').forEach(b => b.onclick = () => { M.chatSel = b.dataset.ch; pintarLista(); pintarMsgs(); }); };
  const pintarMsgs = (pensando) => { const box = $('#ch-msgs'); if (!box) return; const ms = chat() ? chat().mensajes || [] : [];
    box.innerHTML = ms.length ? ms.map(m => `<div class="mk-msg ${m.rol === 'yo' ? 'yo' : 'ia'}">${m.rol === 'yo' ? esc(m.texto) : md(m.texto)}</div>`).join('') + (pensando ? '<div class="mk-msg ia"><span class="mk-spin"></span> Pensando…</div>' : '')
      : `<div style="margin:auto;text-align:center;max-width:520px"><div class="eyebrow">✦</div><h2 style="margin:10px 0">¿Qué <em>creamos</em> hoy?</h2>${pctADN() < 40 ? '<p class="muted" style="margin-bottom:12px">Tip: completá tu ADN de Marca y las respuestas van a ser mucho más tuyas.</p>' : ''}<div class="mk-sug" style="justify-content:center">${SUGERENCIAS.map(s => `<button data-sug="${esc(s)}">${esc(s)}</button>`).join('')}</div></div>` + (pensando ? '<div class="mk-msg ia"><span class="mk-spin"></span> Pensando…</div>' : '');
    $$('[data-sug]').forEach(b => b.onclick = () => enviar(b.dataset.sug)); box.scrollTop = box.scrollHeight; };
  const enviar = async (txt) => {
    txt = (txt || '').trim(); if (!txt || M.ocupado) return; M.ocupado = true; $('#ch-in').value = '';
    let c = chat();
    if (!c) { c = await col('marca_chats').create({ user: uid(), titulo: txt.slice(0, 60), mensajes: [] }); M.chats.unshift(c); M.chatSel = c.id; pintarLista(); }
    c.mensajes = [...(c.mensajes || []), { rol: 'yo', texto: txt }]; pintarMsgs(true);
    try { const j = await ia({ tipo: 'asistente', mensajes: c.mensajes }); c.mensajes.push({ rol: 'ia', texto: j.texto }); }
    catch (e) { c.mensajes.push({ rol: 'ia', texto: '⚠ ' + e.message }); }
    pintarMsgs(); M.ocupado = false;
    col('marca_chats').update(c.id, { mensajes: c.mensajes }).catch(() => {});
  };
  $('#ch-env').onclick = () => enviar($('#ch-in').value);
  $('#ch-in').onkeydown = e => { if (e.key === 'Enter' && !e.shiftKey) { e.preventDefault(); enviar(e.target.value); } };
  $('#ch-nuevo').onclick = () => { M.chatSel = null; pintarLista(); pintarMsgs(); $('#ch-in').focus(); };
  pintarLista(); pintarMsgs();
}

/* ============ registro ============ */
const BLOQUEO = {
  adn: 'Tu marca, entendida por la IA.',
  items: ['ADN de Marca: cargás una vez quién sos, a quién le hablás y qué vendés, y todo lo demás habla con tu voz.', 'Mesa de trabajo: de la idea al video publicado, con un asistente que mejora tus guiones.', 'Espía: desarmá los reels que funcionan en tu nicho y recibí tu versión adaptada.', 'Resultados: conversaciones y ventas por pieza, no likes.', 'Un asistente que conoce tu marca, tus números y tu competencia.']
};
window.__MARCA = {
  vistas: {
    adn: () => vADN(),
    mesa: a1 => vMesa(a1),
    espia: a1 => vEspia(a1),
    resultados: () => vResultados(),
    asistente: () => vAsistente()
  },
  titulos: { adn: 'ADN de Marca', mesa: 'Mesa de trabajo', espia: 'Espía', resultados: 'Resultados', asistente: 'Asistente' },
  bloqueo: BLOQUEO,
  enlazar(base, a1) {
    if (base === 'adn') return enlazarADN();
    if (base === 'asistente') return enlazarAsistente().catch(e => S().toast(e.message));
    const err = e => S().toast('No pude leer tus datos: ' + e.message);
    if (base === 'mesa') {
      if (!a1) {
        $('#pz-nueva').onclick = nuevaPieza;
        $$('[data-tmesa]').forEach(b => b.onclick = () => { M.tabMesa = b.dataset.tmesa; $$('[data-tmesa]').forEach(x => x.classList.toggle('on', x === b)); pintarMesa(); });
        $$('[data-ftipo]').forEach(b => b.onclick = () => { M.filtroTipo = b.dataset.ftipo; $$('[data-ftipo]').forEach(x => x.classList.toggle('on', x === b)); pintarMesa(); });
        cargarTodo().then(pintarMesa).catch(err);
      } else cargarTodo().then(pintarPieza).catch(err);
    }
    if (base === 'espia') {
      if (!a1) { $('#fi-nueva').onclick = nuevaFicha; cargarTodo(true).then(pintarEspia).catch(err); }
      else cargarTodo(true).then(pintarFicha).catch(err);
    }
    if (base === 'resultados') {
      $('#res-per').onchange = e => { M.periodo = e.target.value; pintarResultados(); };
      $('#vt-nueva').onclick = () => formVenta();
      cargarTodo(true).then(pintarResultados).catch(err);
    }
  },
  // resumen para el Inicio
  resumen() {
    const ps = M.piezas || [], sem = Date.now() - 7 * 864e5;
    const n = e => ps.filter(p => p.estado === e).length;
    return { adn: pctADN(), cargado: !!M.piezas, ideas: n('idea'), guion: n('guion'), grabado: n('grabado'), editando: n('editando'), listo: n('listo'),
      publicadasSemana: ps.filter(p => p.estado === 'publicado' && Date.parse(p.updated) > sem).length,
      conGuion: ps.filter(p => p.estado !== 'idea' && (p.guion || '').trim()).length,
      proxima: ps.find(p => p.estado === 'guion' && (p.guion || '').trim()) || ps.find(p => p.estado === 'grabado') || null };
  },
  precargar() { return M.piezas ? Promise.resolve(false) : cargarTodo(false).then(() => true).catch(() => false); },
  limpiar() { Object.assign(M, { piezas: null, comps: null, fichas: null, ventas: null, chats: null, chatSel: null, ideas: null }); }
};
})();

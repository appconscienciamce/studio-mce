/* SINAPSIS — centro del alumno, conectado a PocketBase (mismo dominio). */
(() => {
const $ = s => document.querySelector(s);
const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const SERVIDOR = location.protocol.startsWith('http') ? location.origin : 'https://app.TU-DOMINIO.com';
const pb = new PocketBase(SERVIDOR);
pb.autoCancellation(false);
const WHATSAPP_SOPORTE = '';
const MAIL_ACTIVO = true; // true cuando el servidor tiene configurado el correo que envía // número de soporte con código de país, sin + (ej. 5491100000000). Vacío = abre WhatsApp sin destinatario.

/* ---------------- datos fijos ---------------- */
const RANGOS = [
  { id: 'destello', n: 'Compra suelta', d: 'Compraste una herramienta o curso suelto. Es tuyo para siempre.', precio: 'Compra única' },
  { id: 'chispa', n: 'Primer mes', d: 'Tu primer mes adentro: formación, directos y comunidad.', precio: 'Primer mes' },
  { id: 'llama', n: 'Mensual', d: 'Miembro activo. Toda la formación, Estudio de Edición y los directos mensuales.', precio: 'Mensual' },
  { id: 'fuego', n: 'Anual', d: 'Compromiso anual. Suma Órbita: tus cuentas en piloto automático.', precio: 'Anual' },
  { id: 'sol', n: 'Mentoría 1 a 1', d: 'Mentoría 1 a 1: sesiones en vivo, plan propio y revisión de todo lo tuyo.', precio: 'Mentoría' },
  { id: 'constelacion', n: 'Socios', d: 'Círculo interno: socios y alumnos que ya escalaron.', precio: 'Por invitación' }
];
const HERRAMIENTAS = {
  estudio: { tit: 'Estudio de Edición', sub: 'Tu editor de video con IA', min: 2, fondo: 'radial-gradient(circle at 70% 40%,#22164a,#07060d 70%)' },
  orbita: { tit: 'Órbita', sub: 'Tus cuentas publican solas', min: 3, fondo: 'radial-gradient(circle at 30% 30%,#2b2a26,#0b0b0d 65%)' },
  marca: { tit: 'Tu marca', sub: 'ADN, guiones, espía y resultados', min: 2, fondo: 'radial-gradient(circle at 60% 30%,#26184f,#0b0b0d 65%)' },
  landing: { tit: 'Tu landing', sub: 'Páginas de impacto escritas con tu Claude', min: 2, fondo: 'radial-gradient(circle at 65% 35%,#2a1a55,#0b0b0d 65%)' },
  anuncios: { tit: 'Anuncios', sub: 'Tus campañas en piloto automático', min: 4, fondo: 'radial-gradient(circle at 75% 35%,#24174d,#0b0b0d 65%)' }
};
const PANEL_ANUNCIOS = 'https://anuncios.TU-DOMINIO.com/';
const FONDOS = ['radial-gradient(circle at 70% 40%,#22164a,#07060d 70%)', 'radial-gradient(circle at 50% 120%,#3a237a,#0b0b0d 60%)', 'linear-gradient(135deg,#141d18,#0b0b0d 60%,#1c1338)', 'radial-gradient(circle at 80% 20%,#3b2f19,#0b0b0d 60%)', 'radial-gradient(circle at 20% 80%,#22164a,#0b0b0d 60%)'];

/* ---------------- estado ---------------- */
let ruta = 'inicio', D = { cursos: [], clases: [], progreso: [], cargado: false };
let VER = JSON.parse(localStorage.getItem('sinapsis_vercomo') || 'null'); // solo admins: ver la app como otro rango
const yo = () => pb.authStore.record;
const esAdmin = () => !!yo()?.es_admin;
let PERF = null; // copia local del perfil (el authStore guarda en localStorage y no deja mutar el registro)
const P = () => PERF || ((yo()?.perfil && typeof yo().perfil === 'object') ? yo().perfil : {});
const rango = () => (esAdmin() && VER) ? VER.rango : (yo()?.rango ?? 0);
const misCursos = () => (esAdmin() && VER) ? VER.cursos : (yo()?.cursos || []);
const tieneCurso = c => (esAdmin() && !VER) || c.gratis || rango() >= (c.rango_min || 0) || misCursos().includes(c.id);
const tieneHerr = id => (esAdmin() && !VER) || rango() >= HERRAMIENTAS[id].min || D.cursos.some(c => c.tipo === 'Herramienta' && c.titulo.toLowerCase().includes({ estudio: 'estudio', orbita: 'órbita', anuncios: 'anuncios', marca: 'marca' }[id]) && misCursos().includes(c.id));
let tPerfil;
function guardarPerfil(cambios) {
  const p = Object.assign({}, P(), cambios);
  PERF = p;
  clearTimeout(tPerfil);
  tPerfil = setTimeout(() => pb.collection('users').update(yo().id, { perfil: p }).then(r => { pb.authStore.save(pb.authStore.token, r); PERF = null; }).catch(e => toast('No se pudo guardar: ' + e.message)), 400);
}

/* ---------------- íconos ---------------- */
const IC = {
  web: '<rect x="3" y="4" width="18" height="16" rx="2"/><path d="M3 9h18M7 6.5h.01M10 6.5h.01M7 13h6M7 16h4"/><circle cx="16.5" cy="14.5" r="2.5"/>',
  casa: '<path d="M3 11l9-7 9 7v9a1 1 0 0 1-1 1h-5v-6H9v6H4a1 1 0 0 1-1-1z"/>',
  estrella: '<circle cx="12" cy="12" r="3.5"/><path d="M12 2v3M12 19v3M2 12h3M19 12h3M4.9 4.9l2.1 2.1M17 17l2.1 2.1M4.9 19.1L7 17M17 7l2.1-2.1"/>',
  libro: '<path d="M4 5a2 2 0 0 1 2-2h13v16H6a2 2 0 0 0-2 2z"/><path d="M4 19V5"/>',
  film: '<rect x="3" y="5" width="18" height="14" rx="2"/><path d="M10 9l5 3-5 3z"/>',
  megafono: '<path d="M3 10v4h3l7 4V6L6 10z"/><path d="M16.5 8.5a5 5 0 0 1 0 7M19 6a8.5 8.5 0 0 1 0 12"/>',
  orbita: '<circle cx="12" cy="12" r="2.5"/><ellipse cx="12" cy="12" rx="10" ry="4.5" transform="rotate(-25 12 12)"/>',
  corona: '<path d="M3 8l4 4 5-7 5 7 4-4-2 11H5z"/>',
  escalera: '<path d="M4 20h4v-4h4v-4h4V8h4V4"/>',
  medalla: '<circle cx="12" cy="14" r="6"/><path d="M8.5 3h7l-2 6h-3z"/>',
  usuario: '<circle cx="12" cy="8" r="4"/><path d="M4 21c1.5-4 4.5-6 8-6s6.5 2 8 6"/>',
  candado: '<rect x="5" y="11" width="14" height="10" rx="2"/><path d="M8 11V8a4 4 0 0 1 8 0v3"/>',
  play: '<circle cx="12" cy="12" r="9"/><path d="M10 8.5l5 3.5-5 3.5z"/>',
  chispa: '<path d="M12 3l2 7 7 2-7 2-2 7-2-7-7-2 7-2z"/>',
  wa: '<path d="M4 20l1.3-4A8 8 0 1 1 8 19z"/><path d="M9 9c0 3 3 6 6 6l1-1.5-2-1-1 1c-1-.5-2-1.5-2.5-2.5l1-1-1-2z"/>',
  salir: '<path d="M15 4h4v16h-4M10 8l-4 4 4 4M6 12h10"/>',
  engranaje: '<circle cx="12" cy="12" r="3"/><path d="M12 2v3M12 19v3M2 12h3M19 12h3M5 5l2 2M17 17l2 2M5 19l2-2M17 7l2-2"/>',
  mas: '<path d="M12 5v14M5 12h14"/>',
  grafico: '<path d="M3 20h18"/><path d="M5 16l5-5 4 3 6-7"/><path d="M15 7h5v5"/>',
  adn: '<path d="M7 3c0 6 10 6 10 12s-10 6-10 6M17 3c0 6-10 6-10 12s10 6 10 6"/><path d="M8 7h8M8 17h8M9.5 12h5"/>',
  tablero: '<rect x="3" y="4" width="5" height="16" rx="1.5"/><rect x="10" y="4" width="5" height="11" rx="1.5"/><rect x="17" y="4" width="4" height="7" rx="1.5"/>',
  ojo: '<path d="M2 12s3.6-7 10-7 10 7 10 7-3.6 7-10 7S2 12 2 12z"/><circle cx="12" cy="12" r="3"/>',
  chat: '<path d="M4 5h16v11H9l-5 4z"/><path d="M8 10h8M8 13h5"/>',
  arriba: '<path d="M6 15l6-6 6 6"/>', abajo: '<path d="M6 9l6 6 6-6"/>',
  campana: '<path d="M6 16V11a6 6 0 0 1 12 0v5l1.5 2h-15z"/><path d="M10 20a2 2 0 0 0 4 0"/>',
  sonido: '<path d="M4 10v4h3l5 4V6L7 10z"/><path d="M15.5 9a4 4 0 0 1 0 6M18 6.5a7.5 7.5 0 0 1 0 11"/>',
  ajustes: '<path d="M4 7h10M18 7h2M4 17h4M12 17h8"/><circle cx="16" cy="7" r="2"/><circle cx="10" cy="17" r="2"/>',
  panel: '<rect x="3" y="4" width="18" height="16" rx="3"/><path d="M9 4v16"/>',
  asistente: '<rect x="4" y="7" width="16" height="12" rx="5"/><path d="M12 7V4M9 13h.01M15 13h.01"/><path d="M10 16.5c1.2.8 2.8.8 4 0"/>'
};
const ico = (n, extra = '') => `<svg viewBox="0 0 24 24" ${extra}>${IC[n] || ''}</svg>`;

/* ---------------- utilidades ---------------- */
function toast(t) { const d = document.createElement('div'); d.className = 'toast'; d.textContent = t; document.body.appendChild(d); setTimeout(() => d.remove(), 3000); }
function modal(html, ancho) {
  const f = document.createElement('div'); f.className = 'modal-fondo';
  f.innerHTML = `<div class="card oro modal" style="${ancho ? 'max-width:' + ancho + 'px;' : ''}max-height:90vh;overflow:auto">${html}</div>`;
  f.addEventListener('click', e => { if (e.target === f || e.target.closest('[data-cerrar]')) f.remove(); });
  document.body.appendChild(f); return f;
}
const fmt = n => n >= 1e6 ? (n / 1e6).toFixed(1).replace('.', ',') + ' M' : n >= 1e3 ? (n / 1e3).toFixed(1).replace('.', ',').replace(',0', '') + ' mil' : String(n);
function saludo() { const h = new Date().getHours(); return h < 6 ? 'Buenas noches' : h < 13 ? 'Buen día' : h < 20 ? 'Buenas tardes' : 'Buenas noches'; }
function proximoDirecto() { const d = new Date(); const dias = (4 - d.getDay() + 7) % 7 || 7; const x = new Date(d); x.setDate(d.getDate() + dias); x.setHours(19, 0, 0, 0); return x; }
function cuentaAtras(f) { let s = Math.max(0, (f - new Date()) / 1000); const d = Math.floor(s / 86400); s -= d * 86400; const h = Math.floor(s / 3600); const m = Math.floor((s - h * 3600) / 60); return `${d}d ${h}h ${m}m`; }
function copiar(t) { (navigator.clipboard ? navigator.clipboard.writeText(t) : Promise.reject()).then(() => toast('Copiado'), () => { const a = document.createElement('textarea'); a.value = t; document.body.appendChild(a); a.select(); document.execCommand('copy'); a.remove(); toast('Copiado'); }); }
window.__copiar = copiar; window.__toast = toast;
const wa = (num, txt) => `https://wa.me/${(num || '').replace(/\D/g, '')}?text=${encodeURIComponent(txt || '')}`;
function claveNueva() { const a = 'abcdefghjkmnpqrstuvwxyzABCDEFGHJKLMNPQRSTUVWXYZ23456789'; let s = ''; crypto.getRandomValues(new Uint32Array(10)).forEach(x => s += a[x % a.length]); return s; }
const portadaURL = c => c.portada ? pb.files.getURL(c, c.portada, { thumb: '800x0' }) : null;
const fondoCurso = (c, i = 0) => portadaURL(c) ? `url('${portadaURL(c)}') center/cover` : FONDOS[(i + (c.titulo || '').length) % FONDOS.length];
function embed(url) {
  if (!url) return null; let m;
  if ((m = url.match(/(?:youtube\.com\/watch\?v=|youtu\.be\/|youtube\.com\/shorts\/)([\w-]{6,})/))) return `https://www.youtube.com/embed/${m[1]}?rel=0`;
  if ((m = url.match(/vimeo\.com\/(?:video\/)?(\d+)/))) return `https://player.vimeo.com/video/${m[1]}`;
  if ((m = url.match(/drive\.google\.com\/file\/d\/([\w-]+)/))) return `https://drive.google.com/file/d/${m[1]}/preview`;
  if ((m = url.match(/loom\.com\/share\/(\w+)/))) return `https://www.loom.com/embed/${m[1]}`;
  return null;
}

/* ---------------- datos del servidor ---------------- */
async function cargar() {
  const [cursos, clases, progreso] = await Promise.all([
    pb.collection('cursos').getFullList({ sort: 'orden,created' }),
    pb.collection('clases').getFullList({ sort: 'orden,created' }),
    pb.collection('progreso').getFullList({ filter: `user = "${yo().id}"`, fields: 'id,clase' })
  ]);
  Object.assign(D, { cursos, clases, progreso, cargado: true });
  if (esAdmin()) { try { PENDIENTES = (await pb.collection('users').getList(1, 1, { filter: 'pendiente = true' })).totalItems; } catch (e) {} }
}
const clasesDe = id => D.clases.filter(c => c.curso === id && (c.publicado || (esAdmin() && !VER)));
const vista = claseId => D.progreso.some(p => p.clase === claseId);
function avanceCurso(id) { const cl = clasesDe(id); if (!cl.length) return 0; return Math.round(cl.filter(c => vista(c.id)).length / cl.length * 100); }

/* ---------------- estrellas ---------------- */
function estrellas() {
  const c = $('#estrellas'), x = c.getContext('2d');
  const dib = () => { c.width = innerWidth; c.height = innerHeight; x.clearRect(0, 0, c.width, c.height);
    let seed = 7; const r = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
    for (let i = 0; i < 140; i++) { x.fillStyle = `rgba(237,230,216,${0.15 + r() * 0.5})`; x.beginPath(); x.arc(r() * c.width, r() * c.height, r() * 1.1, 0, 7); x.fill(); } };
  dib(); addEventListener('resize', dib);
}

/* ---------------- sala de sonido ---------------- */
const SONIDO = { ctx: null, nodos: [], pista: null, vol: 0.5 };
const PISTAS = [
  { id: 'foco', n: 'Foco', d: 'Una sola tarea. Pulso binaural suave (usá auriculares).' },
  { id: 'calma', n: 'Calma', d: 'Planear, decidir, escribir. Cuenco grave a 432 Hz.' },
  { id: 'flujo', n: 'Flujo', d: 'Sesiones largas de edición. Capa cálida con aire.' },
  { id: 'lluvia', n: 'Lluvia', d: 'Fondo neutro para leer o grabar ideas.' }
];
function ruido(ctx, tipo) {
  const b = ctx.createBuffer(1, ctx.sampleRate * 4, ctx.sampleRate), d = b.getChannelData(0); let last = 0;
  for (let i = 0; i < d.length; i++) { const w = Math.random() * 2 - 1; if (tipo === 'brown') { last = (last + 0.02 * w) / 1.02; d[i] = last * 3.5; } else d[i] = w * 0.4; }
  const s = ctx.createBufferSource(); s.buffer = b; s.loop = true; return s;
}
function sonar(id) {
  if (SONIDO.pista === id) { pararSonido(); return; }
  pararSonido();
  const ctx = SONIDO.ctx || (SONIDO.ctx = new (window.AudioContext || window.webkitAudioContext)());
  ctx.resume();
  const master = ctx.createGain(); master.gain.value = 0; master.connect(ctx.destination);
  master.gain.linearRampToValueAtTime(SONIDO.vol * 0.35, ctx.currentTime + 2);
  const osc = (f, g, pan = 0) => { const o = ctx.createOscillator(); o.frequency.value = f; const gg = ctx.createGain(); gg.gain.value = g; const p = ctx.createStereoPanner(); p.pan.value = pan; o.connect(gg).connect(p).connect(master); o.start(); SONIDO.nodos.push(o); return gg; };
  if (id === 'foco') { osc(200, .5, -1); osc(214, .5, 1); const n = ruido(ctx, 'brown'); const g = ctx.createGain(); g.gain.value = .25; n.connect(g).connect(master); n.start(); SONIDO.nodos.push(n); }
  if (id === 'calma') { osc(108, .5); const b = osc(216, .35); osc(324, .12); const l = ctx.createOscillator(); l.frequency.value = .08; const lg = ctx.createGain(); lg.gain.value = .25; l.connect(lg).connect(b.gain); l.start(); SONIDO.nodos.push(l); }
  if (id === 'flujo') { osc(132, .45); osc(264, .18); osc(528, .05); const n = ruido(ctx, 'white'); const f = ctx.createBiquadFilter(); f.type = 'bandpass'; f.frequency.value = 900; f.Q.value = .6; const g = ctx.createGain(); g.gain.value = .12; n.connect(f).connect(g).connect(master); n.start(); SONIDO.nodos.push(n); }
  if (id === 'lluvia') { const n = ruido(ctx, 'white'); const f = ctx.createBiquadFilter(); f.type = 'lowpass'; f.frequency.value = 1400; const g = ctx.createGain(); g.gain.value = .9; n.connect(f).connect(g).connect(master); n.start(); SONIDO.nodos.push(n); const n2 = ruido(ctx, 'brown'); n2.connect(master); n2.start(); SONIDO.nodos.push(n2); }
  SONIDO.master = master; SONIDO.pista = id; pintarPlayer();
}
function pararSonido() { SONIDO.nodos.forEach(n => { try { n.stop(); } catch (e) {} }); SONIDO.nodos = []; if (SONIDO.master) SONIDO.master.disconnect(); SONIDO.pista = null; pintarPlayer(); }
function pintarPlayer() {
  // la sala de sonido ahora vive en el ícono de la barra de arriba (ya no hay reproductor flotante)
  $('#player')?.remove();
  const b = $('#tb-sonido'); if (b) b.classList.toggle('sonando', !!SONIDO.pista);
  document.querySelectorAll('.pista').forEach(x => x.classList.toggle('on', x.dataset.id === SONIDO.pista));
}
window.__sonar = sonar;

/* ---------------- carta ---------------- */
let CARTA = null, CARTA_KEY = '';
function carta() {
  const n = P().nacimiento; if (!n) return null;
  const k = JSON.stringify(n); if (CARTA && k === CARTA_KEY) return CARTA;
  const utc = Carta.localAUTC(n.fecha, n.horaConocida ? n.hora : '12:00', n.zona || 'America/Argentina/Buenos_Aires');
  CARTA = { dh: Carta.disenoHumano(utc), astro: Carta.cartaAstral(utc, n.lat, n.lon, n.horaConocida), utc }; CARTA_KEY = k; return CARTA;
}
function horaTexto(h) {
  if (!h) return '';
  const [hh, mm] = h.split(':').map(Number);
  const franja = hh < 6 ? 'de la madrugada' : hh < 12 ? 'de la mañana' : hh < 20 ? 'de la tarde' : 'de la noche';
  const h12 = hh % 12 || 12;
  return `${h12}:${String(mm).padStart(2, '0')} ${franja}`;
}
function corregirMapa() {
  const n = P().nacimiento || {}; const d = { ...n };
  const m = modal(`<div class="cab"><h3>Corregí tus <em>datos</em></h3><button class="btn linea chico" data-cerrar>Cerrar</button></div>
    <p class="muted" style="margin-bottom:14px">Tu mapa se recalcula al instante. La hora exacta cambia el ascendente y algunos detalles.</p>
    <div class="grid g2" style="gap:12px"><div class="campo"><label>Fecha</label><input id="cm-f" type="date" value="${esc(n.fecha || '')}"></div>
    <div class="campo"><label>Hora</label><input id="cm-h" type="time" value="${esc(n.hora || '')}" ${n.horaConocida === false ? 'disabled' : ''}></div></div>
    <p id="cm-ht" style="margin:-6px 0 10px;color:var(--oro2);font-size:13.5px">${n.horaConocida === false ? '' : horaTexto(n.hora)}</p>
    <label class="fila" style="font-size:13px;margin-bottom:14px;cursor:pointer"><input type="checkbox" id="cm-sin" style="width:auto" ${n.horaConocida === false ? 'checked' : ''}> No sé mi hora exacta</label>
    <div class="campo"><label>Ciudad de nacimiento</label><input id="cm-l" autocomplete="off" value="${esc(n.lugar || '')}"><div id="cm-sug"></div></div>
    <button class="btn oro" style="width:100%" id="cm-ok">Guardar y recalcular</button>`, 520);
  const q = s => m.querySelector(s);
  const pintarHora = () => { q('#cm-ht').textContent = q('#cm-sin').checked ? '' : (q('#cm-h').value ? 'Es decir: ' + horaTexto(q('#cm-h').value) : ''); };
  q('#cm-h').oninput = pintarHora; pintarHora();
  q('#cm-sin').onchange = e => { q('#cm-h').disabled = e.target.checked; pintarHora(); };
  let tmo;
  q('#cm-l').oninput = e => {
    clearTimeout(tmo); d.lugar = null; const txt = e.target.value.trim(); if (txt.length < 3) { q('#cm-sug').innerHTML = ''; return; }
    tmo = setTimeout(() => {
      const locales = CIUDADES.filter(c => c[0].toLowerCase().includes(txt.toLowerCase())).map(c => ({ n: c[0], lat: c[1], lon: c[2], tz: c[3] }));
      const pintar = lista => { q('#cm-sug').innerHTML = lista.length ? `<div class="sugerencias">${lista.slice(0, 6).map((c, i) => `<button type="button" data-i="${i}">${esc(c.n)}</button>`).join('')}</div>` : '';
        q('#cm-sug').querySelectorAll('button').forEach(b => b.onclick = () => { const c = lista[+b.dataset.i]; Object.assign(d, { lugar: c.n, lat: c.lat, lon: c.lon, zona: c.tz }); q('#cm-l').value = c.n; q('#cm-sug').innerHTML = ''; }); };
      pintar(locales);
      fetch(`https://geocoding-api.open-meteo.com/v1/search?name=${encodeURIComponent(txt)}&count=6&language=es`).then(r => r.json()).then(j => { if (j.results) pintar(j.results.map(r => ({ n: [r.name, r.admin1, r.country].filter(Boolean).join(', '), lat: r.latitude, lon: r.longitude, tz: r.timezone }))); }).catch(() => {});
    }, 300);
  };
  q('#cm-ok').onclick = () => {
    const sin = q('#cm-sin').checked, fecha = q('#cm-f').value, hora = q('#cm-h').value;
    if (!fecha) return toast('Falta la fecha');
    if (!sin && !hora) return toast('Poné tu hora o marcá "No sé mi hora"');
    if (!d.lugar) return toast('Elegí tu ciudad de la lista');
    guardarPerfil({ nacimiento: { fecha, hora, horaConocida: !sin, lugar: d.lugar, lat: d.lat, lon: d.lon, zona: d.zona } });
    m.remove(); toast('Listo: tu mapa se recalculó'); render();
  };
}
function bodygraph(dh, ancho = 320, resaltar) {
  const Pp = { cabeza: [160, 42], ajna: [160, 118], garganta: [160, 198], g: [160, 285], corazon: [224, 312], sacro: [160, 388], bazo: [60, 352], plexo: [260, 352], raiz: [160, 452] };
  const pS = new Set(dh.puertasP), dS = new Set(dh.puertasD), def = new Set(dh.definidos);
  const grupos = {};
  Carta.CANALES.forEach(c => { const k = [Carta.CENTRO_DE[c[0]], Carta.CENTRO_DE[c[1]]].sort().join('-'); (grupos[k] = grupos[k] || []).push(c); });
  let lineas = '';
  for (const k in grupos) {
    const lista = grupos[k];
    lista.forEach((c, i) => {
      const a = Pp[Carta.CENTRO_DE[c[0]]], b = Pp[Carta.CENTRO_DE[c[1]]];
      const dx = b[0] - a[0], dy = b[1] - a[1], L = Math.hypot(dx, dy) || 1, nx = -dy / L, ny = dx / L;
      const off = (i - (lista.length - 1) / 2) * 7;
      const A = [a[0] + nx * off, a[1] + ny * off], B = [b[0] + nx * off, b[1] + ny * off], M = [(A[0] + B[0]) / 2, (A[1] + B[1]) / 2];
      const mitad = (g, x1, y1, x2, y2) => {
        const p = pS.has(g), d = dS.has(g);
        if (p && d) return `<line x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}" stroke="#f4f1ff" stroke-width="4.5" stroke-linecap="round"/><line x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}" stroke="#B5523B" stroke-width="4.5" stroke-dasharray="5 5"/>`;
        return `<line x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}" stroke="${p ? '#f4f1ff' : d ? '#B5523B' : '#2a2824'}" stroke-width="${p || d ? 4.5 : 3}" stroke-linecap="round"/>`;
      };
      lineas += mitad(c[0], A[0], A[1], M[0], M[1]) + mitad(c[1], M[0], M[1], B[0], B[1]);
    });
  }
  const tri = (x, y, s, dir) => { const h = s * .9; if (dir === 'up') return `${x},${y - h * .65} ${x - s * .6},${y + h * .45} ${x + s * .6},${y + h * .45}`; if (dir === 'down') return `${x},${y + h * .65} ${x - s * .6},${y - h * .45} ${x + s * .6},${y - h * .45}`; if (dir === 'right') return `${x + h * .65},${y} ${x - h * .45},${y - s * .6} ${x - h * .45},${y + s * .6}`; return `${x - h * .65},${y} ${x + h * .45},${y - s * .6} ${x + h * .45},${y + s * .6}`; };
  const COL = { cabeza: ['#FBE38A', '#E8C23A', '#9C7D17'], g: ['#FBE38A', '#E8C23A', '#9C7D17'], ajna: ['#C9B4FF', '#4FAE4B', '#2C6B2A'],
    corazon: ['#F59A8C', '#D9453C', '#8A2219'], sacro: ['#F59A8C', '#D9453C', '#8A2219'],
    garganta: ['#E2BE8F', '#B07D45', '#6B4722'], bazo: ['#E2BE8F', '#B07D45', '#6B4722'], plexo: ['#E2BE8F', '#B07D45', '#6B4722'], raiz: ['#E2BE8F', '#B07D45', '#6B4722'] };
  const uid = 'bg' + Math.random().toString(36).slice(2, 7);
  const grads = Object.keys(COL).map(c => `<radialGradient id="${uid}${c}" cx="40%" cy="35%"><stop offset="0" stop-color="${COL[c][0]}"/><stop offset=".6" stop-color="${COL[c][1]}"/><stop offset="1" stop-color="${COL[c][2]}"/></radialGradient>`).join('');
  const fill = c => def.has(c) ? `url(#${uid}${c})` : '#121214', st = c => (resaltar && resaltar.includes(c)) ? '#FFF1CC' : def.has(c) ? COL[c][0] : '#4a443a';
  const sw = c => (resaltar && resaltar.includes(c)) ? 'stroke-width="3.5"' : '';
  const op = c => (resaltar && !resaltar.includes(c)) ? 'opacity=".35"' : '';
  const forma = c => {
    const [x, y] = Pp[c];
    if (c === 'cabeza') return `<polygon points="${tri(x, y, 58, 'up')}" fill="${fill(c)}" stroke="${st(c)}" ${sw(c)} ${op(c)}/>`;
    if (c === 'ajna') return `<polygon points="${tri(x, y, 58, 'down')}" fill="${fill(c)}" stroke="${st(c)}" ${sw(c)} ${op(c)}/>`;
    if (c === 'g') return `<rect x="${x - 25}" y="${y - 25}" width="50" height="50" transform="rotate(45 ${x} ${y})" fill="${fill(c)}" stroke="${st(c)}" ${sw(c)} ${op(c)}/>`;
    if (c === 'corazon') return `<polygon points="${tri(x, y, 36, 'up')}" fill="${fill(c)}" stroke="${st(c)}" ${sw(c)} ${op(c)}/>`;
    if (c === 'bazo') return `<polygon points="${tri(x, y, 64, 'right')}" fill="${fill(c)}" stroke="${st(c)}" ${sw(c)} ${op(c)}/>`;
    if (c === 'plexo') return `<polygon points="${tri(x, y, 64, 'left')}" fill="${fill(c)}" stroke="${st(c)}" ${sw(c)} ${op(c)}/>`;
    return `<rect x="${x - 29}" y="${y - 29}" width="58" height="58" rx="6" fill="${fill(c)}" stroke="${st(c)}" ${sw(c)} ${op(c)}/>`;
  };
  return `<svg viewBox="0 0 320 500" width="${ancho}" style="max-width:100%;display:block;margin:auto">
    <defs>${grads}</defs>
    <ellipse cx="160" cy="260" rx="150" ry="240" fill="rgba(177,140,255,.04)"/>${lineas}${Object.keys(Pp).map(forma).join('')}</svg>`;
}
function rueda(astro, tam = 380) {
  const c = tam / 2, R = c - 8, r1 = R - 34, rp = r1 - 26;
  const base = astro.asc ? astro.asc.lon : 0;
  const ang = lon => (180 + (lon - base)) * Math.PI / 180;
  const pt = (lon, rad) => [c + rad * Math.cos(ang(lon)), c - rad * Math.sin(ang(lon))];
  let s = `<svg viewBox="0 0 ${tam} ${tam}" width="${tam}" style="max-width:100%;display:block;margin:auto"><circle cx="${c}" cy="${c}" r="${R}" fill="rgba(177,140,255,.03)" stroke="#5a4a2a"/><circle cx="${c}" cy="${c}" r="${r1}" fill="none" stroke="#2c2350"/><circle cx="${c}" cy="${c}" r="${rp - 22}" fill="none" stroke="#24221d"/>`;
  for (let i = 0; i < 12; i++) {
    const [x1, y1] = pt(i * 30, r1), [x2, y2] = pt(i * 30, R); s += `<line x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}" stroke="#2c2350"/>`;
    const [gx, gy] = pt(i * 30 + 15, (R + r1) / 2); s += `<text x="${gx}" y="${gy}" fill="#B18CFF" font-size="15" text-anchor="middle" dominant-baseline="central">${TX.glifoSigno[i]}&#xFE0E;</text>`;
  }
  if (astro.asc) [[astro.asc.lon, 'ASC'], [astro.mc.lon, 'MC']].forEach(([l, t]) => {
    const [x2, y2] = pt(l, R + 4), [x3, y3] = pt(l + 180, rp - 22);
    s += `<line x1="${x3}" y1="${y3}" x2="${x2}" y2="${y2}" stroke="#D9C8FF" stroke-width="1" stroke-dasharray="${t === 'MC' ? '3 4' : ''}" opacity=".7"/>`;
    const [tx, ty] = pt(l, rp - 34); s += `<text x="${tx}" y="${ty}" fill="#D9C8FF" font-size="9" letter-spacing="2" text-anchor="middle" dominant-baseline="central">${t}</text>`;
  });
  const pl = Object.entries(astro.planetas).map(([k, v]) => ({ k, lon: v.lon, pos: v.lon })).sort((a, b) => a.lon - b.lon);
  for (let it = 0; it < 4; it++) for (let i = 1; i < pl.length; i++) if (pl[i].pos - pl[i - 1].pos < 8) pl[i].pos = pl[i - 1].pos + 8;
  pl.forEach(p => { const [x, y] = pt(p.pos, rp), [mx, my] = pt(p.lon, r1 - 2), [mx2, my2] = pt(p.lon, r1 - 8);
    s += `<line x1="${mx}" y1="${my}" x2="${mx2}" y2="${my2}" stroke="#f4f1ff"/><circle cx="${x}" cy="${y}" r="11" fill="#0B0B0D" stroke="#2c2350"/><text x="${x}" y="${y}" fill="#f4f1ff" font-size="13" text-anchor="middle" dominant-baseline="central">${TX.glifos[p.k]}&#xFE0E;</text>`; });
  return s + `<circle cx="${c}" cy="${c}" r="3" fill="#B18CFF"/></svg>`;
}

/* ---------------- LOGIN ---------------- */
function vistaReset(token) {
  $('#app').innerHTML = `<div style="min-height:100vh;display:grid;place-items:center;padding:20px" class="vista"><div class="card oro" style="max-width:440px;width:100%;padding:34px">
    <div style="text-align:center;margin-bottom:10px">${logoSinapsis(90, true)}</div>
    <div class="eyebrow">SINAPSIS</div><h2 style="margin:8px 0 18px">Creá tu contraseña <em>nueva</em></h2>
    <form id="rs-f"><div class="campo"><label>Contraseña nueva</label><input id="rs-1" type="password" autocomplete="new-password" placeholder="Mínimo 8 caracteres" required></div>
    <div class="campo"><label>Repetila</label><input id="rs-2" type="password" autocomplete="new-password" required></div>
    <button class="btn oro" style="width:100%" id="rs-ok">Guardar y entrar</button></form></div></div>`;
  $('#rs-f').onsubmit = async e => {
    e.preventDefault(); const a = $('#rs-1').value, b = $('#rs-2').value;
    if (a.length < 8) return toast('Mínimo 8 caracteres');
    if (a !== b) return toast('Las dos contraseñas no coinciden');
    $('#rs-ok').disabled = true;
    try { await pb.collection('users').confirmPasswordReset(token, a, b); toast('Contraseña cambiada. Ya podés entrar.'); location.hash = ''; render(); }
    catch (err) { toast('El enlace venció o ya se usó. Pedí uno nuevo.'); $('#rs-ok').disabled = false; }
  };
}
async function vistaUnirme(codigo) {
  $('#app').innerHTML = `<div style="min-height:100vh;display:grid;place-items:center"><div style="animation:latido 1.4s ease-in-out infinite">${logoSinapsis(110, true)}</div></div>`;
  let inv;
  try { inv = await pb.send('/api/sinapsis/invitacion/' + encodeURIComponent(codigo), { method: 'GET' }); }
  catch (err) { inv = { ok: false, motivo: err?.response?.motivo || 'Este link no existe o ya no está activo.' }; }
  if (!inv.ok) {
    $('#app').innerHTML = `<div style="min-height:100vh;display:grid;place-items:center;padding:20px" class="vista"><div class="card oro" style="max-width:440px;text-align:center;padding:34px">${logoSinapsis(80, true)}<h2 style="margin:14px 0 8px">Link no <em>disponible</em></h2><p class="muted">${esc(inv.motivo)}</p><a class="btn linea" style="margin-top:16px" href="#">Ir a entrar</a></div></div>`;
    return;
  }
  $('#app').innerHTML = `<div class="auth vista"><div class="arte">
      <div style="position:absolute;inset:0;background:radial-gradient(600px 420px at 60% 35%,rgba(177,140,255,.22),transparent 70%)"></div>
      <div class="logo-quieto" style="position:absolute;top:7%;left:50%;transform:translateX(-50%);text-align:center"><div style="animation:latido 4s ease-in-out infinite">${logoSinapsis(260, true)}</div>
        <div style="font-family:'Cormorant Garamond',serif;font-weight:600;font-size:50px;letter-spacing:.3em;padding-left:.3em;margin-top:6px;line-height:1;background:linear-gradient(180deg,#EDE4FF,#B18CFF);-webkit-background-clip:text;background-clip:text;-webkit-text-fill-color:transparent">SINAPSIS</div></div>
      <div style="position:relative"><div class="eyebrow">Tu invitación</div><h1 style="margin:10px 0 12px">Bienvenido a tu <em>cerebro</em>.</h1>
        <p class="muted" style="max-width:440px">Te invitaron a SINAPSIS. Creá tu cuenta en un minuto.</p></div></div>
    <div class="form"><div class="caja"><div class="eyebrow">Tu invitación</div><h2 style="margin:8px 0 18px">Creá tu <em>cuenta</em></h2>
      <form id="un-f"><div class="campo"><label>Nombre y apellido</label><input id="un-n" required autocomplete="name"></div>
      <div class="campo"><label>Correo</label><input id="un-e" type="email" required autocomplete="email"></div>
      <div class="campo"><label>WhatsApp</label><input id="un-w" placeholder="+54 9 11 ..." autocomplete="tel"></div>
      <div class="campo"><label>Contraseña</label><input id="un-p" type="password" required autocomplete="new-password" placeholder="Mínimo 8 caracteres"></div>
      <button class="btn oro" style="width:100%" id="un-ok">Crear mi cuenta</button></form>
      <p class="tenue" style="font-size:12px;margin-top:12px">${inv.aprobacion ? 'Tu acceso se activa cuando lo apruebe el equipo. Te avisamos por mail.' : 'Entrás apenas creás tu cuenta.'}</p>
      <div style="margin-top:12px"><a href="#" style="font-size:12.5px">¿Ya tenés cuenta? Entrá acá</a></div></div></div></div>`;
  $('#un-f').onsubmit = async e => {
    e.preventDefault(); const b = $('#un-ok'); b.disabled = true; b.textContent = 'Creando…';
    const email = $('#un-e').value.trim().toLowerCase(), password = $('#un-p').value;
    if (password.length < 8) { toast('La contraseña necesita 8 caracteres o más'); b.disabled = false; b.textContent = 'Crear mi cuenta'; return; }
    try {
      await pb.send('/api/sinapsis/unirme', { method: 'POST', body: { codigo, name: $('#un-n').value.trim(), email, password, whatsapp: $('#un-w').value.trim() } });
      await pb.collection('users').authWithPassword(email, password);
      location.hash = ''; await arrancar();
    } catch (err) { toast(err?.response?.motivo || 'No se pudo crear la cuenta. Probá de nuevo.'); b.disabled = false; b.textContent = 'Crear mi cuenta'; }
  };
}
function vistaPendiente() {
  $('#app').innerHTML = `<div style="min-height:100vh;display:grid;place-items:center;padding:20px" class="vista"><div class="card oro" style="max-width:480px;text-align:center;padding:38px">
    <div style="animation:latido 4s ease-in-out infinite">${logoSinapsis(110, true)}</div>
    <div class="eyebrow" style="margin-top:12px">Casi adentro</div><h2 style="margin:8px 0 10px">Tu acceso está en <em>revisión</em></h2>
    <p class="muted">${esc((yo().name || '').split(' ')[0])}, ya recibimos tu registro. Apenas lo aprobemos te llega un mail y entrás con tu correo y tu contraseña.</p>
    <div class="fila" style="justify-content:center;margin-top:20px;flex-wrap:wrap"><button class="btn oro chico" id="pe-ref">Ya me aprobaron</button><button class="btn linea chico" id="pe-sal">Salir</button></div></div></div>`;
  $('#pe-ref').onclick = () => arrancar();
  $('#pe-sal').onclick = () => { pb.authStore.clear(); location.hash = ''; render(); };
}
function sonidoBienvenida() {
  try {
    const ctx = SONIDO.ctx || (SONIDO.ctx = new (window.AudioContext || window.webkitAudioContext)()); ctx.resume();
    const t0 = ctx.currentTime, master = ctx.createGain(); master.gain.value = .5; master.connect(ctx.destination);
    const eco = ctx.createDelay(); eco.delayTime.value = .28; const fb = ctx.createGain(); fb.gain.value = .35; const ecoVol = ctx.createGain(); ecoVol.gain.value = .45;
    eco.connect(fb).connect(eco); eco.connect(ecoVol).connect(master);
    const nota = (f, cuando, dur, vol, tipo = 'sine') => { const o = ctx.createOscillator(); o.type = tipo; o.frequency.value = f; const g = ctx.createGain(); g.gain.setValueAtTime(0, t0 + cuando); g.gain.linearRampToValueAtTime(vol, t0 + cuando + .03); g.gain.exponentialRampToValueAtTime(.0001, t0 + cuando + dur); o.connect(g); g.connect(master); g.connect(eco); o.start(t0 + cuando); o.stop(t0 + cuando + dur + .1); };
    // colchon grave que crece
    const pad = ctx.createOscillator(); pad.frequency.value = 108; const pg = ctx.createGain(); pg.gain.setValueAtTime(0, t0); pg.gain.linearRampToValueAtTime(.18, t0 + 1.2); pg.gain.exponentialRampToValueAtTime(.0001, t0 + 3.6); pad.connect(pg).connect(master); pad.start(t0); pad.stop(t0 + 3.7);
    // sinapsis que se encienden (arpegio ascendente) + acorde de bienvenida
    [[432, .55], [513.7, .8], [648, 1.05], [769.7, 1.3], [864, 1.5], [1027.4, 1.7]].forEach(([f, c]) => nota(f, c, .9, .09));
    [[216, 1.55], [324, 1.55], [432, 1.6], [648, 1.65]].forEach(([f, c]) => nota(f, c, 2.2, .07, 'triangle'));
  } catch (e) {}
}
function bienvenida() {
  return new Promise(res => {
    const p = P(), nombre = (yo()?.name || '').split(' ')[0];
    const saludoTxt = p.trato === 'Femenino' ? 'Bienvenida' : p.trato === 'Neutro' ? 'Te damos la bienvenida' : 'Bienvenido';
    const d = document.createElement('div'); d.id = 'intro';
    d.innerHTML = `<div class="halo"></div><div class="cerebro">${logoSinapsis(220, true)}</div>
      <div class="bienvenida"><div class="eyebrow">SINAPSIS</div><h1 style="margin-top:10px">${saludoTxt}${nombre ? ', <em>' + esc(nombre) + '</em>' : ''}.</h1></div>`;
    document.body.appendChild(d); if (ajustes().sonidoIntro) sonidoBienvenida();
    let listo = false; const fin = () => { if (listo) return; listo = true; setTimeout(() => d.remove(), 900); res(); };
    d.onclick = () => { d.style.animation = 'introFin .4s ease forwards'; fin(); };
    setTimeout(fin, 3000);
  });
}
function vistaLogin() {
  $('#app').innerHTML = `<div class="auth vista"><div class="arte">
      <div style="position:absolute;inset:0;background:radial-gradient(600px 420px at 60% 35%,rgba(177,140,255,.22),transparent 70%)"></div>
      <div class="logo-quieto" style="position:absolute;top:7%;left:50%;transform:translateX(-50%);text-align:center"><div style="animation:latido 4s ease-in-out infinite">${logoSinapsis(300, true)}</div>
        <div style="font-family:'Cormorant Garamond',serif;font-weight:600;font-size:58px;letter-spacing:.3em;padding-left:.3em;margin-top:6px;line-height:1;background:linear-gradient(180deg,#EDE4FF,#B18CFF);-webkit-background-clip:text;background-clip:text;-webkit-text-fill-color:transparent">SINAPSIS</div>
        <div style="font-family:var(--ancha);font-weight:700;font-size:10px;letter-spacing:.45em;color:#8a826f;margin-top:10px;padding-left:.45em">CENTRO DE CREADORES</div></div>
      <div style="position:relative"><h1 style="margin:10px 0 12px">Tu contenido,<br>en piloto <em>automático</em>.</h1>
        <p class="muted" style="max-width:440px">Herramientas para editar y publicar con IA, formación para crear tu marca <b style="color:var(--oro2);font-weight:600">auténtica</b> y un mapa personal para que puedas crear desde tu <b style="color:var(--oro2);font-weight:600">diseño original</b>.</p></div></div>
    <div class="form"><div class="caja">
      <div class="eyebrow">Bienvenido de vuelta</div><h2 style="margin:8px 0 22px">Entrá a tu <em>cerebro</em></h2>
      <form id="li-form"><div class="campo"><label>Correo</label><input id="li-mail" type="email" autocomplete="username" placeholder="tu@correo.com" required></div>
      <div class="campo"><label>Contraseña</label><input id="li-pass" type="password" autocomplete="current-password" placeholder="••••••••" required></div>
      <button class="btn oro" style="width:100%;margin-top:6px" id="li-ok">Entrar</button></form>
      <div style="text-align:right;margin-top:10px"><a href="#" id="li-olvide" style="font-size:12.5px">Olvidé mi contraseña</a></div>
      <div class="sep"></div>
      <div class="card" style="padding:16px"><b class="serif" style="font-size:18px">¿Acabás de comprar?</b>
      <p class="muted" style="font-size:13px;margin:4px 0 12px">Te mandamos tu correo y tu contraseña por WhatsApp. Si no te llegaron, escribinos.</p>
      <a class="btn linea chico" href="${wa(WHATSAPP_SOPORTE, 'Hola, compré y necesito mi acceso a SINAPSIS')}" target="_blank">${ico('wa', 'style="width:14px;height:14px;stroke:currentColor;fill:none"')} Pedir mi acceso</a></div>
    </div></div></div>`;
  $('#li-form').onsubmit = async e => {
    e.preventDefault(); const b = $('#li-ok'); b.disabled = true; b.textContent = 'Entrando…';
    try { await pb.collection('users').authWithPassword($('#li-mail').value.trim().toLowerCase(), $('#li-pass').value); arrancar(); await bienvenida(); }
    catch (err) { toast('Correo o contraseña incorrectos'); b.disabled = false; b.textContent = 'Entrar'; }
  };
  $('#li-olvide').onclick = e => {
    e.preventDefault();
    if (!MAIL_ACTIVO) return window.open(wa(WHATSAPP_SOPORTE, 'Hola, olvidé mi contraseña de SINAPSIS. Mi correo es: '), '_blank');
    const m = modal(`<div class="cab"><h3>Recuperá tu <em>acceso</em></h3><button class="btn linea chico" data-cerrar>Cerrar</button></div>
      <p class="muted" style="margin-bottom:14px">Escribí el correo con el que entrás y te mandamos un enlace para crear una contraseña nueva.</p>
      <form id="ol-f"><div class="campo"><label>Correo</label><input id="ol-mail" type="email" required value="${esc($('#li-mail').value)}"></div>
      <button class="btn oro" style="width:100%" id="ol-ok">Mandarme el enlace</button></form>`, 460);
    m.querySelector('#ol-f').onsubmit = async ev => {
      ev.preventDefault(); m.querySelector('#ol-ok').disabled = true;
      try { await pb.collection('users').requestPasswordReset(m.querySelector('#ol-mail').value.trim().toLowerCase()); } catch (err) {}
      m.querySelector('.modal').innerHTML = `<div class="eyebrow">Listo</div><h3 style="margin:8px 0">Revisá tu <em>correo</em></h3><p class="muted">Si ese correo tiene cuenta, en unos minutos te llega el enlace. Mirá también en spam o promociones.</p><button class="btn linea" style="margin-top:16px" data-cerrar>Entendido</button>`;
    };
  };
}

/* ---------------- ONBOARDING ---------------- */
let OB = { paso: 0, d: {} };
const CIUDADES = [
  ['Buenos Aires, Argentina', -34.61, -58.38, 'America/Argentina/Buenos_Aires'], ['Córdoba, Argentina', -31.42, -64.18, 'America/Argentina/Cordoba'],
  ['Rosario, Argentina', -32.95, -60.64, 'America/Argentina/Buenos_Aires'], ['Mendoza, Argentina', -32.89, -68.83, 'America/Argentina/Mendoza'],
  ['Montevideo, Uruguay', -34.9, -56.19, 'America/Montevideo'], ['Santiago, Chile', -33.45, -70.67, 'America/Santiago'],
  ['Lima, Perú', -12.05, -77.04, 'America/Lima'], ['Bogotá, Colombia', 4.71, -74.07, 'America/Bogota'], ['Medellín, Colombia', 6.24, -75.58, 'America/Bogota'],
  ['Ciudad de México, México', 19.43, -99.13, 'America/Mexico_City'], ['Guadalajara, México', 20.67, -103.35, 'America/Mexico_City'],
  ['San José, Costa Rica', 9.93, -84.08, 'America/Costa_Rica'], ['Caracas, Venezuela', 10.49, -66.88, 'America/Caracas'], ['Quito, Ecuador', -0.18, -78.47, 'America/Guayaquil'],
  ['Asunción, Paraguay', -25.26, -57.58, 'America/Asuncion'], ['La Paz, Bolivia', -16.5, -68.15, 'America/La_Paz'], ['Madrid, España', 40.42, -3.7, 'Europe/Madrid'],
  ['Barcelona, España', 41.39, 2.17, 'Europe/Madrid'], ['Miami, Estados Unidos', 25.76, -80.19, 'America/New_York'], ['São Paulo, Brasil', -23.55, -46.63, 'America/Sao_Paulo']
];
function vistaOnboarding() {
  const p = OB.paso, d = OB.d;
  const opc = (campo, lista, multi) => `<div class="opciones" data-campo="${campo}" data-multi="${multi ? 1 : ''}">${lista.map(o => `<button type="button" class="${(multi ? (d[campo] || []).includes(o) : d[campo] === o) ? 'on' : ''}">${o}</button>`).join('')}</div>`;
  const pasos = [
    `<div class="eyebrow">Paso 1 · Vos</div><h2 style="margin:8px 0 6px">Empecemos por <em>vos</em></h2><p class="muted" style="margin-bottom:22px">Así personalizamos todo tu centro.</p>
     <div class="campo"><label>Nombre y apellido</label><input id="ob-nombre" value="${esc(d.nombre || '')}" placeholder="Cómo te llamás"></div>
     <div class="campo"><label>WhatsApp</label><input id="ob-wa" value="${esc(d.wa || '')}" placeholder="+54 9 11 ..."></div>
     <div class="campo"><label>¿Cómo te gusta que te traten?</label>${opc('trato', ['Femenino', 'Masculino', 'Neutro'])}</div>`,
    `<div class="eyebrow">Paso 2 · Tu nacimiento</div><h2 style="margin:8px 0 6px">Tu mapa <em>personal</em></h2><p class="muted" style="margin-bottom:22px">Con tu fecha, hora y lugar calculamos tu Diseño Humano y tu carta astral. Te dicen cómo crear y vender desde tu diseño original.</p>
     <div class="grid g2" style="gap:12px"><div class="campo"><label>Fecha</label><input id="ob-fecha" type="date" value="${esc(d.fecha || '')}"></div>
     <div class="campo"><label>Hora</label><input id="ob-hora" type="time" value="${esc(d.hora || '')}" ${d.sinHora ? 'disabled' : ''}></div></div>
     <label class="fila" style="font-size:13px;margin:-4px 0 14px;cursor:pointer"><input type="checkbox" id="ob-sinhora" style="width:auto" ${d.sinHora ? 'checked' : ''}> No sé mi hora exacta <span class="tenue">(sale igual, sin ascendente)</span></label>
     <div class="campo"><label>Ciudad de nacimiento</label><input id="ob-lugar" autocomplete="off" value="${esc(d.lugar || '')}" placeholder="Escribí tu ciudad"><div id="ob-sug"></div></div>`,
    `<div class="eyebrow">Paso 3 · Tu proyecto</div><h2 style="margin:8px 0 6px">Tu proyecto <em>hoy</em></h2><p class="muted" style="margin-bottom:18px">Para mostrarte primero lo que más te sirve.</p>
     <div class="campo"><label>¿Qué hacés? (elegí los que quieras)</label>${opc('modelo', ['Marca personal', 'Servicios', 'Infoproductos', 'Tienda online', 'Recién empiezo'], true)}</div>
     <div class="campo"><label>¿Cuánto publicás hoy?</label>${opc('publica', ['Nada', '1-2 por semana', '3-5 por semana', 'Todos los días'])}</div>
     <div class="campo"><label>Facturación mensual</label>${opc('factura', ['Todavía no vendo', 'Hasta USD 1.000', 'USD 1.000 – 5.000', 'USD 5.000 – 20.000', 'Más de USD 20.000'])}</div>
     <div class="campo"><label>¿Qué te frena? (elegí los que quieras)</label>${opc('retos', ['Editar me lleva horas', 'No sé qué publicar', 'No soy constante', 'Me da vergüenza la cámara', 'No vendo con mi contenido', 'La tecnología'], true)}</div>
     <div class="campo"><label>Tu perfil (elegí los que quieras)</label>${opc('clase', ['Creativo', 'Vendedor', 'Operador', 'Técnico'], true)}</div>`
  ];
  $('#app').innerHTML = `<div class="auth vista sin3d"><div class="arte"><div style="position:absolute;inset:0;background:radial-gradient(500px 400px at 50% 40%,rgba(177,140,255,.18),transparent 70%)"></div>
     ${OB.vistaPrev ? `<div style="position:absolute;top:8%;left:50%;transform:translateX(-50%);opacity:.9">${OB.vistaPrev}</div>` : `<div class="logo-quieto" style="position:absolute;top:8%;left:50%;transform:translateX(-50%);opacity:.9">${logoSinapsis(260, true)}</div>`}
     <div style="position:relative"><div class="eyebrow">Tu cerebro se está armando</div><h2 style="margin:10px 0">Tres pasos y <em>entrás</em>.</h2>
     <p class="muted" style="max-width:420px">Lo que completes acá arma tu inicio, tu mapa y tu plan. Podés cambiarlo cuando quieras desde tu perfil.</p></div></div>
     <div class="form"><div class="caja"><div class="progreso-pasos">${[0, 1, 2].map(i => `<i class="${i <= p ? 'on' : ''}"></i>`).join('')}</div>
     ${pasos[p]}<div class="fila" style="margin-top:20px">${p > 0 ? '<button class="btn linea" id="ob-atras">Atrás</button>' : ''}<button class="btn oro" style="flex:1" id="ob-sig">${p < 2 ? 'Siguiente' : 'Calcular mi mapa y entrar'}</button></div></div></div></div>`;
  document.querySelectorAll('.opciones').forEach(g => g.addEventListener('click', e => {
    const b = e.target.closest('button'); if (!b) return; const campo = g.dataset.campo;
    if (g.dataset.multi) { const a = new Set(d[campo] || []); a.has(b.textContent) ? a.delete(b.textContent) : a.add(b.textContent); d[campo] = [...a]; b.classList.toggle('on'); }
    else { d[campo] = b.textContent; g.querySelectorAll('button').forEach(x => x.classList.toggle('on', x === b)); }
  }));
  const leer = () => {
    if (p === 0) { d.nombre = $('#ob-nombre').value.trim(); d.wa = $('#ob-wa').value.trim(); }
    if (p === 1) { d.fecha = $('#ob-fecha').value; d.hora = $('#ob-hora').value; d.sinHora = $('#ob-sinhora').checked; d.lugarTxt = $('#ob-lugar').value; }
  };
  if (p === 1) {
    $('#ob-sinhora').onchange = e => { $('#ob-hora').disabled = e.target.checked; };
    let tmo; $('#ob-lugar').oninput = e => { clearTimeout(tmo); const q = e.target.value.trim(); d.lugar = null; if (q.length < 3) { $('#ob-sug').innerHTML = ''; return; } tmo = setTimeout(() => buscarCiudad(q), 300); };
  }
  function buscarCiudad(q) {
    const locales = CIUDADES.filter(c => c[0].toLowerCase().includes(q.toLowerCase())).map(c => ({ n: c[0], lat: c[1], lon: c[2], tz: c[3] }));
    const pintar = lista => { $('#ob-sug').innerHTML = lista.length ? `<div class="sugerencias">${lista.slice(0, 6).map((c, i) => `<button type="button" data-i="${i}">${esc(c.n)}</button>`).join('')}</div>` : '';
      $('#ob-sug').querySelectorAll('button').forEach(b => b.onclick = () => { const c = lista[+b.dataset.i]; Object.assign(d, { lugar: c.n, lat: c.lat, lon: c.lon, zona: c.tz }); $('#ob-lugar').value = c.n; $('#ob-sug').innerHTML = ''; }); };
    pintar(locales);
    fetch(`https://geocoding-api.open-meteo.com/v1/search?name=${encodeURIComponent(q)}&count=6&language=es`).then(r => r.json()).then(j => {
      if (j.results) pintar(j.results.map(r => ({ n: [r.name, r.admin1, r.country].filter(Boolean).join(', '), lat: r.latitude, lon: r.longitude, tz: r.timezone })));
    }).catch(() => {});
  }
  if (p > 0) $('#ob-atras').onclick = () => { leer(); OB.paso--; vistaOnboarding(); };
  $('#ob-sig').onclick = async () => {
    leer();
    if (p === 0 && !d.nombre) return toast('Escribí tu nombre');
    if (p === 1) {
      if (!d.fecha) return toast('Falta tu fecha de nacimiento');
      if (!d.sinHora && !d.hora) return toast('Poné tu hora o marcá "No sé mi hora"');
      if (!d.lugar) { const c = d.lugarTxt && CIUDADES.find(c => c[0].toLowerCase().startsWith(d.lugarTxt.toLowerCase().split(',')[0])); if (c) Object.assign(d, { lugar: c[0], lat: c[1], lon: c[2], zona: c[3] }); else return toast('Elegí tu ciudad de la lista'); }
      try { PERF = Object.assign({}, P(), { nacimiento: { fecha: d.fecha, hora: d.hora, horaConocida: !d.sinHora, lugar: d.lugar, lat: d.lat, lon: d.lon, zona: d.zona } }); OB.vistaPrev = bodygraph(carta().dh, 230); } catch (e) { console.error(e); }
    }
    if (p < 2) { OB.paso++; vistaOnboarding(); return; }
    const perfil = Object.assign({}, P(), { trato: d.trato, negocio: { modelo: d.modelo, publica: d.publica, factura: d.factura, retos: d.retos || [], clase: d.clase }, onboarding: true });
    $('#ob-sig').disabled = true;
    try { const r = await pb.collection('users').update(yo().id, { name: d.nombre, whatsapp: d.wa, perfil }); pb.authStore.save(pb.authStore.token, r); PERF = null; }
    catch (e) { toast('No se pudo guardar: ' + e.message); $('#ob-sig').disabled = false; return; }
    calculando();
  };
}
function calculando() {
  $('#app').innerHTML = `<div style="min-height:100vh;display:grid;place-items:center;text-align:center" class="vista"><div>
    <div style="margin:0 auto 26px;width:150px;animation:latido 1.4s ease-in-out infinite">${logoSinapsis(150, true)}</div>
    <div class="eyebrow">Calculando</div><h2 style="margin-top:10px" id="calc-t">Ubicando el cielo de tu nacimiento…</h2></div></div>`;
  const frases = ['Ubicando el cielo de tu nacimiento…', 'Conectando tus 26 activaciones…', 'Armando tu carta astral…', 'Preparando tu cerebro…'];
  let i = 0; const t = setInterval(() => { i++; if (i >= frases.length) { clearInterval(t); location.hash = 'carta'; arrancar(); return; } $('#calc-t').textContent = frases[i]; }, 850);
}

/* ---------------- SHELL ---------------- */
function navItems() {
  // orden por importancia: lo de todos los días arriba. El Asistente vive en la burbuja flotante.
  const n = [['inicio', 'Inicio', 'casa'], ['biblioteca', 'Formación', 'libro'], ['carta', 'Tu mapa', 'estrella'],
    ['grupo', 'Tu marca'], ['adn', 'ADN de Marca', 'adn', 'mk'], ['mesa', 'Mesa de trabajo', 'tablero', 'mk'], ['espia', 'Espía', 'ojo', 'mk'], ['resultados', 'Resultados', 'grafico', 'mk'],
    ['grupo', 'Herramientas'], ['landing', 'Tu landing', 'web', 'herr'], ['estudio', 'Estudio de Edición', 'film', 'herr'], ['orbita', 'Órbita', 'orbita', 'herr'], ['anuncios', 'Anuncios', 'megafono', 'herr'],
    ['grupo', 'Crecer'], ['mentoria', 'Mentorías', 'corona'], ['growth', 'Growth Operator', 'grafico']];
  if (esAdmin() && !VER) n.push(['grupo', 'Administrar'], ['admin', 'Administración', 'engranaje', PENDIENTES ? 'pend' : '']);
  return n;
}
/* ---------- notificaciones (se arman con lo que ya hay: clases y cursos nuevos, aprobaciones) ---------- */
function ajustes() { return Object.assign({ notificaciones: true, sonidoIntro: true }, P().ajustes || {}); }
function notificaciones() {
  const visto = Date.parse(P().notiVisto || '') || Date.parse(yo().created || '') || 0, out = [];
  if (esAdmin() && !VER && PENDIENTES) out.push({ t: Date.now(), txt: `${PENDIENTES} ${PENDIENTES === 1 ? 'persona espera' : 'personas esperan'} tu aprobación`, ir: 'admin', ico: 'usuario', fija: true });
  D.cursos.filter(c => c.publicado && tieneCurso(c)).forEach(c => out.push({ t: Date.parse(c.created), txt: `Curso nuevo: ${c.titulo}`, ir: 'curso/' + c.id, ico: 'libro' }));
  D.clases.filter(x => x.publicado).forEach(x => { const c = D.cursos.find(y => y.id === x.curso); if (c && c.publicado && tieneCurso(c)) out.push({ t: Date.parse(x.created), txt: `Clase nueva en ${c.titulo}: ${x.titulo}`, ir: 'curso/' + c.id + '/' + x.id, ico: 'play' }); });
  return out.filter(n => n.fija || n.t > Date.now() - 30 * 864e5).sort((a, b) => b.t - a.t).slice(0, 12).map(n => ({ ...n, nueva: n.fija || n.t > visto }));
}
function cerrarSesion() { if (window.__MARCA) window.__MARCA.limpiar(); if (window.__LANDING) window.__LANDING.limpiar(); pb.authStore.clear(); D.cargado = false; pararSonido(); location.hash = ''; render(); }
function cerrarPops() { document.querySelectorAll('.pop').forEach(p => p.remove()); }
function abrirPop(btn, html, cls = '') {
  const ya = btn.parentNode.querySelector('.pop'); cerrarPops(); if (ya) return null;
  const p = document.createElement('div'); p.className = 'pop ' + cls; p.innerHTML = html; btn.parentNode.appendChild(p);
  p.querySelectorAll('[data-ir]').forEach(b => b.onclick = () => { cerrarPops(); ir(b.dataset.ir); });
  return p;
}
addEventListener('click', e => { if (!e.target.closest('.pop,.tb-btn')) cerrarPops(); });
addEventListener('keydown', e => { if (e.key === 'Escape') cerrarPops(); });
function popNotis(btn) {
  const ns = notificaciones();
  const p = abrirPop(btn, `<div class="pop-cab"><b>Notificaciones</b>${ajustes().notificaciones ? '' : '<span class="tenue" style="font-size:11px">silenciadas</span>'}</div>
    ${ns.length ? ns.map(n => `<button class="pop-item ${n.nueva ? 'nueva' : ''}" data-ir="${n.ir}">${ico(n.ico)}<span>${esc(n.txt)}</span></button>`).join('') : '<p class="tenue" style="padding:14px;font-size:13px">No hay novedades por ahora.</p>'}
    <button class="pop-pie" data-ir="ajustes">Configurar notificaciones</button>`, 'pop-notis');
  if (p) { guardarPerfil({ notiVisto: new Date().toISOString() }); btn.querySelector('.badge')?.remove(); }
}
function popSonido(btn) {
  const p = abrirPop(btn, `<div class="pop-cab"><b>Sala de sonido</b><span class="tenue" style="font-size:11px">${SONIDO.pista ? 'sonando' : 'en pausa'}</span></div>
    ${PISTAS.map(x => `<button class="pop-item ${SONIDO.pista === x.id ? 'nueva' : ''}" data-son="${x.id}">${ico(SONIDO.pista === x.id ? 'sonido' : 'play')}<span><b style="font-weight:600">${x.n}</b><br><small class="tenue">${x.d}</small></span></button>`).join('')}`, 'pop-sonido');
  if (p) p.querySelectorAll('[data-son]').forEach(b => b.onclick = () => { sonar(b.dataset.son); cerrarPops(); });
}
function popYo(btn) {
  const nombre = yo().name || yo().email, r = RANGOS[rango()];
  abrirPop(btn, `<div class="pop-cab" style="flex-direction:column;align-items:flex-start;gap:2px"><b>${esc(nombre)}</b><span class="tenue" style="font-size:12px">${esc(yo().email || '')} · ${esAdmin() && !VER ? 'Admin' : 'Alumno'}</span></div>
    <button class="pop-item" data-ir="perfil">${ico('usuario')}<span>Mi perfil</span></button>
    <button class="pop-item" data-ir="ajustes">${ico('ajustes')}<span>Ajustes</span></button>
    <a class="pop-item" target="_blank" href="${wa(WHATSAPP_SOPORTE, 'Hola, necesito ayuda con SINAPSIS')}">${ico('wa')}<span>Ayuda por WhatsApp</span></a>
    <button class="pop-item" id="pop-salir">${ico('salir')}<span>Cerrar sesión</span></button>`, 'pop-yo');
  const s = $('#pop-salir'); if (s) s.onclick = cerrarSesion;
}
function shell(contenido) {
  const nombre = yo().name || yo().email, ini = (nombre || 'A').trim()[0].toUpperCase();
  const base = ruta.split('/')[0];
  const nav = navItems().map(n => {
    if (n[0] === 'grupo') return `<div class="grupo">${n[1]}</div>`;
    const bloq = (n[3] === 'herr' && !tieneHerr(n[0])) || (n[3] === 'mk' && !tieneHerr('marca'));
    const chip = n[3] === 'pend' ? `<span class="chip nuevo">${PENDIENTES}</span>` : n[0] === 'mentoria' && rango() < 4 ? '<span class="chip nuevo">Aplicar</span>' : bloq ? `<span class="chip">${ico('candado', 'style="width:11px;height:11px"')}</span>` : '';
    return `<button class="${base === n[0] || (n[0] === 'biblioteca' && base === 'curso') ? 'on' : ''}" data-ir="${n[0]}" data-label="${n[1]}">${ico(n[2])}<span>${n[1]}</span>${chip}</button>`;
  }).join('');
  const verComo = esAdmin() ? `<div class="demo" title="Ver la app como la ve un alumno"><span>Ver como:</span><select id="demo-sel"><option value="">Yo (admin)</option>${RANGOS.map((x, i) => `<option value="${i}" ${VER && VER.rango === i ? 'selected' : ''}>Alumno · ${x.n}</option>`).join('')}</select></div>` : '';
  const noti = ajustes().notificaciones ? notificaciones().filter(n => n.nueva).length : 0;
  const logo = logoSinapsis(30, true).replace(/width="30" height="30"/, 'width="100%" height="100%"');
  $('#app').innerHTML = `<div class="shell ${localStorage.getItem('sinapsis_menu_oculto') === '1' ? 'side-mini' : ''}">
    <aside class="side">
      <div class="marca"><div class="logo">${logo}</div><b>SINAPSIS</b><button class="side-tg" id="menu-tg" data-tip="Achicar o agrandar el menú" aria-label="Achicar o agrandar el menú">${ico('panel')}</button></div>
      <nav class="nav">${nav}</nav>
      <div class="pie nav">
        <button class="${base === 'ajustes' ? 'on' : ''}" data-ir="ajustes" data-label="Ajustes">${ico('ajustes')}<span>Ajustes</span></button>
        <button id="side-salir" data-label="Cerrar sesión">${ico('salir')}<span>Cerrar sesión</span></button>
      </div>
    </aside>
    <main class="main"><div class="topbar">
      <div class="tb-marca"><div class="logo">${logo}</div><b>SINAPSIS</b></div>
      <span class="sp"></span>${verComo}
      <div class="tb-acc">
        <div class="tb-wrap"><button class="tb-btn ${SONIDO.pista ? 'sonando' : ''}" id="tb-sonido" data-tip="Sala de sonido" aria-label="Sala de sonido">${ico('sonido')}</button></div>
        <div class="tb-wrap"><button class="tb-btn" id="tb-notis" data-tip="Notificaciones" aria-label="Notificaciones">${ico('campana')}${noti ? `<span class="badge">${noti > 9 ? '9+' : noti}</span>` : ''}</button></div>
        <div class="tb-wrap"><button class="tb-btn tb-yo" id="tb-yo" data-tip="Tu cuenta" aria-label="Tu cuenta"><span class="avatar">${esc(ini)}</span></button></div>
      </div></div>
      <div class="vista">${contenido}</div></main>
    ${base === 'asistente' ? '' : `<button class="burbuja" id="burbuja" data-tip="Asistente" aria-label="Abrir el asistente">${ico('asistente')}</button>`}
    <nav class="bnav">${[['inicio', 'Inicio', 'casa'], ['biblioteca', 'Formación', 'libro'], ['estudio', 'Estudio', 'film'], ['orbita', 'Órbita', 'orbita']].map(n => `<button class="${base === n[0] ? 'on' : ''}" data-ir="${n[0]}">${ico(n[2])}${n[1]}</button>`).join('')}<button id="bnav-mas" class="${['inicio', 'biblioteca', 'estudio', 'orbita', 'curso'].includes(base) ? '' : 'on'}">${ico('panel')}Más</button></nav>
    <div class="hoja-m" id="hoja-m" hidden><div class="hoja-fondo" data-cerrar-hoja></div><div class="hoja-caja"><div class="hoja-tira"></div>
      ${navItems().map(n => n[0] === 'grupo' ? `<div class="hoja-grupo">${n[1]}</div>` : `<button class="hoja-it ${base === n[0] ? 'on' : ''}" data-ir="${n[0]}">${ico(n[2])}<span>${n[1]}</span>${n[3] === 'herr' && !tieneHerr(n[0]) ? ico('candado', 'class="hoja-cand"') : ''}</button>`).join('')}
      <div class="hoja-grupo">Cuenta</div><button class="hoja-it" data-ir="ajustes">${ico('engranaje')}<span>Ajustes</span></button></div></div>
  </div>`;
  document.querySelectorAll('[data-ir]').forEach(b => b.onclick = () => ir(b.dataset.ir));
  { const hm = document.getElementById('hoja-m'), bm = document.getElementById('bnav-mas');   // (12-12) celular: menú completo
    if (hm && bm) { bm.onclick = () => { hm.hidden = false; requestAnimationFrame(() => hm.classList.add('ab')); };
      hm.querySelectorAll('[data-cerrar-hoja]').forEach(x => x.onclick = () => { hm.classList.remove('ab'); setTimeout(() => hm.hidden = true, 250); }); } }
  document.title = (tituloRuta() ? tituloRuta() + ' · ' : '') + 'SINAPSIS';
  const mt = $('#menu-tg'); if (mt) mt.onclick = () => { const sh = document.querySelector('.shell'); const oc = !sh.classList.contains('side-mini'); sh.classList.toggle('side-mini', oc); localStorage.setItem('sinapsis_menu_oculto', oc ? '1' : '0'); };
  const ds = $('#demo-sel'); if (ds) ds.onchange = e => { const v = e.target.value; VER = v === '' ? null : { rango: +v, cursos: [] }; localStorage.setItem('sinapsis_vercomo', JSON.stringify(VER)); render(); toast(VER ? 'Ves la app como un alumno ' + RANGOS[+v].n : 'Volviste a tu vista de admin'); };
  $('#side-salir').onclick = cerrarSesion;
  $('#tb-sonido').onclick = e => popSonido(e.currentTarget);
  $('#tb-notis').onclick = e => popNotis(e.currentTarget);
  $('#tb-yo').onclick = e => popYo(e.currentTarget);
  const bu = $('#burbuja'); if (bu) bu.onclick = () => ir('asistente');
  pintarPlayer();
}
function tituloRuta() { return { ...(window.__MARCA ? window.__MARCA.titulos : {}), inicio: 'Centro de operaciones', carta: 'Tu mapa', biblioteca: 'Formación', curso: 'Formación', estudio: 'Estudio de Edición', landing: 'Tu landing', orbita: 'Órbita', anuncios: 'Anuncios', mentoria: 'Mentorías', growth: 'Growth Operator', camino: 'Tu camino', insignias: 'Insignias', perfil: 'Tu perfil', ajustes: 'Ajustes', admin: 'Administración' }[ruta.split('/')[0]] || ''; }
function ir(r) { location.hash = r; }

/* ---------------- AJUSTES ---------------- */
function vAjustes() {
  const a = ajustes(), menuMini = localStorage.getItem('sinapsis_menu_oculto') === '1';
  const fila = (id, t, d, on) => `<label class="aj-fila"><div><b>${t}</b><p class="tenue">${d}</p></div><span class="interruptor"><input type="checkbox" id="${id}" ${on ? 'checked' : ''}><i></i></span></label>`;
  return `<div style="margin-bottom:22px"><div class="eyebrow">Tu cuenta</div><h1 style="margin-top:6px"><em>Ajustes</em></h1></div>
  <div class="grid g2" style="align-items:start">
    <div class="card"><div class="eyebrow" style="margin-bottom:6px">Preferencias</div>
      ${fila('aj-notis', 'Notificaciones', 'Avisos de cursos y clases nuevas en la campana de arriba.', a.notificaciones)}
      ${fila('aj-intro', 'Sonido de bienvenida', 'El acorde suave que suena al entrar.', a.sonidoIntro)}
      ${fila('aj-menu', 'Menú compacto', 'El menú de la izquierda muestra solo los íconos.', menuMini)}
    </div>
    <div class="card"><div class="eyebrow" style="margin-bottom:10px">Tus datos</div>
      <p class="muted" style="margin-bottom:14px">Nombre, WhatsApp, datos de nacimiento y contraseña están en tu perfil.</p>
      <div class="fila" style="gap:10px;flex-wrap:wrap"><button class="btn oro chico" data-ir="perfil">Ir a mi perfil</button><button class="btn linea chico" id="aj-salir">${ico('salir', 'style="width:14px;height:14px;stroke:currentColor;fill:none"')} Cerrar sesión</button></div>
    </div>
  </div>`;
}
function enlazarAjustes() {
  const g = (id, k) => { const el = $('#' + id); if (el) el.onchange = () => { guardarPerfil({ ajustes: Object.assign(ajustes(), { [k]: el.checked }) }); toast('Guardado'); if (k === 'notificaciones') setTimeout(render, 450); }; };
  g('aj-notis', 'notificaciones'); g('aj-intro', 'sonidoIntro');
  const m = $('#aj-menu'); if (m) m.onchange = () => { localStorage.setItem('sinapsis_menu_oculto', m.checked ? '1' : '0'); document.querySelector('.shell')?.classList.toggle('side-mini', m.checked); };
  const s = $('#aj-salir'); if (s) s.onclick = cerrarSesion;
}

/* ---------------- INICIO ---------------- */
function vInicio() {
  // Inicio estilo "D" (referencia de Alex 2026-12-01): titular grande que entra palabra por palabra, números que suben,
  // escena con ondas y tarjetas apiladas (próximas clases), pasos 1-2-3 que avanzan solos.
  const c = carta(), dh = c?.dh, r = RANGOS[rango()];
  const hoy = Carta.cartaAstral(new Date(), null, null, false), solHoy = Carta.puerta(Carta.lonSol(Astronomy.MakeTime(new Date())));
  const misC = D.cursos.filter(tieneCurso);
  const enCurso = misC.find(x => { const a = avanceCurso(x.id); return a > 0 && a < 100; }) || misC.find(x => avanceCurso(x.id) < 100 && clasesDe(x.id).length);
  const clsCurso = enCurso ? clasesDe(enCurso.id) : [];
  const sigIdx = clsCurso.findIndex(x => !vista(x.id));
  const pila = sigIdx >= 0 ? clsCurso.slice(sigIdx, sigIdx + 3) : [];
  const totalCl = misC.reduce((s, x) => s + clasesDe(x.id).length, 0), vistas = misC.reduce((s, x) => s + clasesDe(x.id).filter(y => vista(y.id)).length, 0);
  const mk = tieneHerr('marca') && window.__MARCA ? window.__MARCA.resumen() : null;
  const nombre = esc((yo().name || '').split(' ')[0] || 'Hola');
  // titular según en qué está
  let tit, sub, cta1, cta2;
  if (mk && mk.adn < 60) { tit = ['hoy', 'ponemos', 'en', 'palabras', '<em>tu esencia</em>']; sub = `Vas ${mk.adn}% de tu ADN de marca. Cuanto más nos contás de vos, más suena a vos lo que la IA te ayuda a crear.`; cta1 = ['Completar mi ADN', 'adn']; cta2 = ['Ver la formación', 'biblioteca']; }
  else if (mk && mk.proxima) { tit = ['hoy', 'creás', 'desde', 'tu', '<em>autenticidad</em>']; sub = `Vos ponés tu verdad, tu voz y tu mirada. La IA se encarga de optimizar el proceso: tu guion ya está listo y el Estudio hace la edición.`; cta1 = ['Ver el guion', 'mesa/' + mk.proxima.id]; cta2 = ['Ver mi mesa', 'mesa']; }
  else if (pila.length) { tit = ['hoy', 'crecés', 'sin', 'dejar', 'de', '<em>ser vos</em>']; sub = `Te espera “${esc(pila[0].titulo)}”. Vos ponés lo auténtico y aprendés a dejar que la IA optimice el proceso.`; cta1 = ['Ver la clase', `curso/${enCurso.id}/${pila[0].id}`]; cta2 = mk ? ['Ver mi mesa', 'mesa'] : ['Ver formación', 'biblioteca']; }
  else { tit = ['hoy', 'creás', 'desde', '<em>lo que sos</em>']; sub = 'Estás al día. Elegí una idea que te salga de adentro y dejá que la IA se encargue del resto.'; cta1 = mk ? ['Ir a mi mesa', 'mesa'] : ['Ver formación', 'biblioteca']; cta2 = ['Tu mapa', 'carta']; }
  const titular = [nombre + ',', ...tit].map((w, i) => `<span class="ini-p" style="animation-delay:${.05 + i * .1}s">${w}</span>`).join(' ');
  // números
  const nums = mk ? [[mk.publicadasSemana, '', 'publicadas esta semana'], [mk.adn, '%', 'de tu ADN de marca'], [mk.ideas, '', 'ideas esperando en la mesa'], [vistas, '', `de ${totalCl} clases vistas`]]
    : [[vistas, '', `de ${totalCl} clases vistas`], [totalCl ? Math.round(vistas / totalCl * 100) : 0, '%', 'de tu formación'], [misC.length, '', misC.length === 1 ? 'curso activo' : 'cursos activos'], [rango(), '', 'tu nivel · ' + r.n]];
  // pasos del día
  const pasos = mk ? [
    [mk.adn >= 60, 'Completá tu ADN', 'La IA lo usa para escribir como vos.', 'adn'],
    [mk.conGuion > 0, 'Armá un guion con IA', mk.ideas ? `Tenés ${mk.ideas} ideas en la mesa.` : 'Pedile 6 ideas a la IA en tu mesa.', 'mesa'],
    [mk.publicadasSemana > 0, 'Grabá y subilo al Estudio', 'El editor saca retomas y silencios.', 'estudio']]
    : [[vistas > 0, 'Mirá tu primera clase', 'Arrancá por el principio.', 'biblioteca'], [!!P().nacimiento, 'Conocé tu mapa', 'Tu diseño dice cómo crear mejor.', 'carta'], [false, 'Sumá Tu marca', 'ADN, mesa de trabajo e ideas con IA.', 'adn']];
  const activo = Math.max(0, pasos.findIndex(x => !x[0]));
  const prox = proximaInsignia(), sigR = RANGOS[rango() + 1];
  return `
  <section class="ini-hero">
    <div class="ini-ola"></div>
    <span class="ini-kick"><i></i>Luna en ${hoy.planetas.Moon.signo} · Sol en puerta ${solHoy.puerta}${dh ? ' · ' + dh.tipo + ' ' + dh.perfil : ''}</span>
    <h1 class="ini-tit">${titular}</h1>
    <p class="ini-sub">${sub}</p>
    <div class="ini-ctas"><button class="ini-b1" data-go="${cta1[1]}">${cta1[0]} <span>→</span></button><button class="ini-b2" data-go="${cta2[1]}">${cta2[0]}</button></div>
  </section>
  <div class="ini-nums">${nums.map(n => `<div><b data-cuenta="${n[0]}" data-suf="${n[1]}">0</b><small>${n[2]}</small></div>`).join('')}</div>
  <div class="ini-bloque">
    <div>
      <div class="ini-escena" ${pila.length ? `data-go="curso/${enCurso.id}/${pila[0].id}"` : ''}>
        <svg class="ini-onda" viewBox="0 0 800 330" preserveAspectRatio="none"><defs><linearGradient id="iniG" x1="0" x2="1"><stop offset="0" stop-color="var(--oro)" stop-opacity="0"/><stop offset=".5" stop-color="var(--oro2)" stop-opacity=".55"/><stop offset="1" stop-color="var(--oroOsc)" stop-opacity=".1"/></linearGradient></defs>
          <path d="M0 230 C160 120 300 300 460 190 S700 90 800 160 L800 330 L0 330Z" fill="url(#iniG)" opacity=".35"/>
          <path d="M0 250 C200 160 330 290 500 210 S720 130 800 190" stroke="var(--oro2)" stroke-opacity=".5" fill="none" stroke-width="1.2"/>
          <path d="M0 270 C180 200 360 300 520 236 S740 170 800 214" stroke="var(--oro)" stroke-opacity=".3" fill="none"/></svg>
        <div class="ini-txt"><small>Seguí donde quedaste</small><h2>${pila.length ? esc(enCurso.titulo) : misC.length ? 'Estás al día con tu formación' : 'Todavía no tenés cursos'}</h2>
          <p>${totalCl ? `${vistas} de ${totalCl} clases vistas` : 'Mirá la formación disponible'}</p></div>
        ${pila.length ? `<div class="ini-pila">${pila.slice().reverse().map((x, i, a) => `<div class="ini-tj" style="--i:${a.length - 1 - i}"><span class="eti">Clase ${clsCurso.indexOf(x) + 1}${x.duracion ? ' · ' + esc(x.duracion) : ''}</span><h3>${esc(x.titulo)}</h3>${i === a.length - 1 ? `<div class="barra" style="margin:14px 0"><i style="width:${avanceCurso(enCurso.id)}%"></i></div><button class="ini-play">${ico('play', 'style="width:15px;height:15px;stroke:currentColor;fill:none"')} Ver clase</button>` : ''}</div>`).join('')}</div>`
        : `<button class="ini-b2 ini-vacio" data-go="biblioteca">Ver formación</button>`}
      </div>
      <div class="ini-pasos" id="ini-pasos">${pasos.map((x, i) => `<div class="${x[0] ? 'hecho' : ''} ${i === activo ? 'on' : ''}" data-go="${x[3]}"><small>[ PASO ${i + 1} ]${x[0] ? ' ✓' : ''}</small><b>${x[1]}</b><p>${x[2]}</p></div>`).join('')}</div>
    </div>
    <div class="ini-der">
      <div class="ini-mini"><small>Próximo directo</small><h3>Revisión de videos en vivo</h3><div class="ini-cuenta" id="cuenta-directo">${cuentaAtras(proximoDirecto())}</div><p>Jueves 19:00 (Argentina) · traé un video</p></div>
      <div class="ini-herr">${['estudio', 'orbita', 'anuncios'].map(id => { const h = HERRAMIENTAS[id], ok = tieneHerr(id); return `<button class="ini-mini ini-h ${ok ? '' : 'bloq'}" data-go="${id}">${ico({ estudio: 'film', orbita: 'orbita', anuncios: 'megafono' }[id])}<span>${h.tit}</span>${ok ? '' : ico('candado', 'class="cand"')}</button>`; }).join('')}</div>
    </div>
  </div>`;
}
function animarInicio() {
  document.querySelectorAll('[data-cuenta]').forEach(el => {
    const fin = +el.dataset.cuenta, suf = el.dataset.suf; let t0;
    const f = t => { t0 ??= t; const k = Math.min(1, (t - t0) / 1300); el.innerHTML = Math.round(fin * (1 - Math.pow(1 - k, 3))) + (suf ? `<sup>${suf}</sup>` : ''); if (k < 1) requestAnimationFrame(f); };
    setTimeout(() => requestAnimationFrame(f), 350);
  });
  const ps = [...document.querySelectorAll('#ini-pasos > div')]; if (!ps.length) return;
  let i = Math.max(0, ps.findIndex(p => p.classList.contains('on')));
  clearInterval(window.__ip);
  window.__ip = setInterval(() => { if (!document.getElementById('ini-pasos')) return clearInterval(window.__ip); ps.forEach(p => p.classList.remove('on')); i = (i + 1) % ps.length; void ps[i].offsetWidth; ps[i].classList.add('on'); }, 4500);
  // si Tu marca todavía no cargó sus datos, los trae y vuelve a pintar una sola vez
  if (tieneHerr('marca') && window.__MARCA?.precargar) window.__MARCA.precargar().then(nuevo => { if (nuevo && ruta.split('/')[0] === 'inicio') render(); });
}
function anillo(pct, lbl, tam = 150) {
  const r = tam / 2 - 9, C = 2 * Math.PI * r;
  return `<div class="anillo" style="width:${tam}px;height:${tam}px"><svg width="${tam}" height="${tam}"><circle cx="${tam / 2}" cy="${tam / 2}" r="${r}" stroke="#26241f" stroke-width="6" fill="none"/><circle cx="${tam / 2}" cy="${tam / 2}" r="${r}" stroke="url(#ag)" stroke-width="6" fill="none" stroke-linecap="round" stroke-dasharray="${C}" stroke-dashoffset="${C * (1 - pct / 100)}"/><defs><linearGradient id="ag"><stop offset="0" stop-color="#5B3FB8"/><stop offset="1" stop-color="#D9C8FF"/></linearGradient></defs></svg><div class="num"><div>${pct}%<small>${lbl}</small></div></div></div>`;
}
function stats() {
  const s = P().stats || {};
  const cursosOk = D.cursos.filter(c => tieneCurso(c) && clasesDe(c.id).length && avanceCurso(c.id) === 100).length;
  return { clases: D.progreso.length, cursos: cursosOk, videos: s.videos || 0, vistas: s.vistas || 0, ventas: s.ventas || 0 };
}
const INSIGNIAS = [
  { fam: 'Aprendizaje', items: [['Primera clase', 'clases', 1], ['10 clases', 'clases', 10], ['Primer curso completo', 'cursos', 1], ['3 cursos completos', 'cursos', 3]] },
  { fam: 'Contenido', items: [['Primer video', 'videos', 1], ['10 videos', 'videos', 10], ['50 videos', 'videos', 50]] },
  { fam: 'Alcance', items: [['10 mil vistas', 'vistas', 1e4], ['100 mil vistas', 'vistas', 1e5], ['1 millón', 'vistas', 1e6]] },
  { fam: 'Ventas', items: [['Primera venta', 'ventas', 1], ['10 ventas', 'ventas', 10], ['100 ventas', 'ventas', 100]] }
];
const UNI = { clases: 'clases', cursos: 'cursos', videos: 'videos', ventas: 'ventas' };
function proximaInsignia() {
  const S = stats();
  for (const f of INSIGNIAS) for (const [n, k, meta] of f.items) { const v = S[k]; if (v < meta) { const fal = meta - v; return { n, pct: Math.round(v / meta * 100), falta: `Te ${fal === 1 ? 'falta' : 'faltan'} ${k === 'vistas' ? fmt(fal) + ' vistas' : fal + ' ' + UNI[k]}.` }; } }
}

/* ---------------- MAPA (carta) ---------------- */
let tabCarta = 'dh';
let slideDH = 0;
const DEFINICIONES = {
  'Simple': 'Todo tu diseño está conectado en un solo bloque. Procesás rápido y por tu cuenta: no necesitás a otros para "cerrar" una idea.',
  'Partida': 'Tenés dos zonas de tu diseño que no se tocan. Por eso tus mejores ideas aparecen conversando: otras personas hacen de puente entre tus dos partes. Rodeate de gente con la que puedas pensar en voz alta.',
  'Triple partida': 'Tenés tres zonas separadas. Necesitás tiempo, movimiento y distintos ambientes para procesar. No te apures: tus decisiones maduran cambiando de lugar y de gente.',
  'Cuádruple partida': 'Tenés cuatro zonas separadas. Sos muy flexible y necesitás variedad de personas a tu alrededor. Tus decisiones se arman despacio: dales su tiempo.',
  'Sin definición': 'No tenés centros fijos: reflejás a tu entorno. Elegir bien dónde y con quién estás es lo más importante para vos.'
};
function slidesDH(dh, t) {
  const [l1, l2] = dh.perfil.split('/');
  const def = dh.definidos, abiertos = Object.keys(TX.centros).filter(c => !def.includes(c));
  const lista = (cs, i) => cs.map(c => `<div class="check" style="margin:6px 0"><i>${i}</i><span><b style="font-weight:600">${TX.centros[c][0]}</b> · <span class="muted">${def.includes(c) ? TX.centros[c][1] : TX.centros[c][2]}</span></span></div>`).join('');
  return [
    { eye: 'Tu tipo', titulo: dh.tipo, cuerpo: `<p>${t.esencia}</p><p class="muted" style="margin-top:12px">Es la forma en que tu energía funciona mejor. Todo lo demás de tu mapa se apoya en esto.</p>` },
    { eye: 'Tu estrategia', titulo: t.estrategia, cuerpo: `<p>Es tu manera natural de moverte para que las cosas fluyan.</p><p class="muted" style="margin-top:12px">${t.contenido}</p>` },
    { eye: 'Tus señales', titulo: 'Cómo saber si vas bien', cuerpo: `<div class="grid g2" style="gap:12px;margin-top:6px"><div class="dato"><small>Cuando vas bien sentís</small><b>${t.firma}</b></div><div class="dato"><small>Si te desviaste aparece</small><b>${t.nosi}</b></div></div><p class="muted" style="margin-top:14px">Usalas como brújula: si aparece ${t.nosi.toLowerCase()}, volvé a tu estrategia.</p>` },
    { eye: 'Tu autoridad', titulo: dh.autoridad, cuerpo: `<p>Es la forma correcta de tomar decisiones para vos.</p><p class="muted" style="margin-top:12px">${TX.autoridades[dh.autoridad]}</p>` },
    { eye: 'Tu perfil', titulo: dh.perfil, sub: 'Tu forma de relacionarte con el mundo', cuerpo: `<div class="check" style="margin:8px 0"><i>${l1}</i><span>${TX.lineas[l1]}</span></div><div class="check" style="margin:8px 0"><i>${l2}</i><span>${TX.lineas[l2]}</span></div>` },
    { eye: 'Tu definición', titulo: dh.definicion, cuerpo: `<p>${DEFINICIONES[dh.definicion] || ''}</p>` },
    { eye: 'Tu energía fija', titulo: 'Tus centros definidos', sub: `${def.length} de 9 · lo que es constante en vos`, resaltar: def, cuerpo: def.length ? lista(def, '●') : '<p class="muted">No tenés centros definidos.</p>' },
    { eye: 'Donde absorbés', titulo: 'Tus centros abiertos', sub: `${abiertos.length} de 9 · donde sentís la energía de los demás`, resaltar: abiertos, cuerpo: abiertos.length ? lista(abiertos, '○') + '<p class="muted" style="margin-top:12px">Acá está tu sabiduría y también tu trampa: no tomes como propio lo que absorbés.</p>' : '<p class="muted">Todos tus centros están definidos.</p>' },
    { eye: 'Tu cruz', titulo: `${dh.cruz[0]}/${dh.cruz[1]} | ${dh.cruz[2]}/${dh.cruz[3]}`, sub: 'Tu propósito', cuerpo: '<p>Es el tema de tu vida: lo que venís a expresar cuando vivís según tu tipo y tu autoridad.</p><p class="muted" style="margin-top:12px">No hace falta buscarlo: aparece solo cuando seguís tu estrategia.</p>' }
  ];
}
function vCarta() {
  const c = carta();
  if (!c) return `<div class="card"><h3>Completá tus datos de nacimiento</h3><button class="btn oro" style="margin-top:12px" data-go="perfil">Ir a mi perfil</button></div>`;
  const { dh, astro } = c, n = P().nacimiento, t = TX.tipos[dh.tipo];
  const tabs = `<div class="tabs">${[['dh', 'Diseño Humano'], ['astro', 'Carta astral'], ['aplicado', 'Aplicado a tu contenido']].map(x => `<button class="${tabCarta === x[0] ? 'on' : ''}" data-tab="${x[0]}">${x[1]}</button>`).join('')}</div>`;
  const cab = `<div class="eyebrow">Tu mapa personal</div><h1 style="margin:6px 0 4px">${esc((yo().name || '').split(' ')[0])}, sos <em>${dh.tipo}</em> ${dh.perfil}</h1>
    <div class="fila" style="flex-wrap:wrap;gap:10px"><p class="muted">Nacimiento: ${new Date(n.fecha + 'T12:00').toLocaleDateString('es-AR', { day: 'numeric', month: 'long', year: 'numeric' })}${n.horaConocida ? ' · ' + horaTexto(n.hora) : ' · hora desconocida'} · ${esc(n.lugar)}</p><button class="btn linea chico" id="corregir-mapa">Corregir mis datos</button></div>
    ${n.horaConocida ? '' : '<p class="tag oro" style="margin-top:10px">Sin hora exacta: el ascendente no se calcula y algunas líneas pueden variar</p>'}`;
  let cuerpo = '';
  if (tabCarta === 'dh') {
    const act = lado => Object.entries(dh.activaciones[lado]).map(([k, v]) => `<tr><td>${TX.glifos[k]}&#xFE0E;</td><td>${TX.nombresPl[k]}</td><td style="text-align:right;color:${lado === 'personalidad' ? '#f4f1ff' : '#d27a62'}">${v.puerta}.${v.linea}</td></tr>`).join('');
    const sl = slidesDH(dh, t), k = Math.min(slideDH, sl.length - 1), s = sl[k];
    cuerpo = `<div class="carta-grid">
      <div class="card oro" style="position:sticky;top:20px">${bodygraph(dh, 340, s.resaltar)}<div class="leyenda"><span><i style="background:#f4f1ff"></i>Consciente</span><span><i style="background:#B5523B"></i>Inconsciente</span></div></div>
      <div class="card oro" style="padding:34px 34px 26px;min-height:440px;display:flex;flex-direction:column">
        <div class="fila" style="justify-content:space-between"><div class="eyebrow">${s.eye}</div><span class="tenue" style="font-size:12px;letter-spacing:.2em">${k + 1} / ${sl.length}</span></div>
        <div class="vista" style="flex:1;margin-top:14px" key="${k}">
          <h1 style="font-size:40px;margin-bottom:6px">${s.titulo}</h1>
          ${s.sub ? `<div class="serif" style="font-size:22px;color:var(--oro2);margin-bottom:14px">${s.sub}</div>` : ''}
          <div style="font-size:16px;line-height:1.7;color:#E8E0D0">${s.cuerpo}</div>
        </div>
        <div class="fila" style="justify-content:space-between;margin-top:22px;flex-wrap:wrap;gap:12px">
          <button class="btn linea chico" data-sl="-1" ${k === 0 ? 'disabled style="opacity:.35"' : ''}>← Anterior</button>
          <div class="fila" style="gap:7px">${sl.map((_, x) => `<button data-sldot="${x}" title="${x + 1}" style="width:${x === k ? 22 : 8}px;height:8px;border-radius:8px;background:${x === k ? 'var(--oro)' : x < k ? 'var(--oroOsc)' : '#2a2342'};transition:.25s"></button>`).join('')}</div>
          ${k < sl.length - 1 ? '<button class="btn oro chico" data-sl="1">Siguiente →</button>' : '<button class="btn oro chico" data-tab="aplicado">Aplicalo a tu contenido →</button>'}
        </div>
      </div></div>
      <details class="card" style="margin-top:18px"><summary style="cursor:pointer" class="eyebrow">Ver datos técnicos de tu carta</summary>
        <div class="datos-carta" style="margin-top:16px">
          <div class="dato"><small>Tipo</small><b>${dh.tipo}</b></div><div class="dato"><small>Estrategia</small><b>${t.estrategia}</b></div>
          <div class="dato"><small>Autoridad</small><b>${dh.autoridad}</b></div><div class="dato"><small>Perfil</small><b>${dh.perfil}</b></div>
          <div class="dato"><small>Definición</small><b>${dh.definicion}</b></div><div class="dato"><small>Cruz</small><b style="font-size:19px">${dh.cruz[0]}/${dh.cruz[1]} | ${dh.cruz[2]}/${dh.cruz[3]}</b></div></div>
        <div class="grid g2" style="gap:14px;margin-top:16px"><div><div class="tenue" style="font-size:11px;letter-spacing:.2em;margin-bottom:6px">PERSONALIDAD</div><table class="tabla-act">${act('personalidad')}</table></div><div><div class="tenue" style="font-size:11px;letter-spacing:.2em;margin-bottom:6px">DISEÑO</div><table class="tabla-act">${act('diseno')}</table></div></div>
        <p class="tenue" style="font-size:11.5px;margin-top:12px">Canales definidos: ${dh.canales.map(c => c.join('-')).join(' · ') || 'ninguno'}</p></details>`;
  } else if (tabCarta === 'astro') {
    const big = [['Sun', astro.planetas.Sun], ['Moon', astro.planetas.Moon]].concat(astro.asc ? [['asc', astro.asc]] : []);
    cuerpo = `<div class="carta-grid"><div class="card oro">${rueda(astro, 400)}</div>
      <div class="grid" style="gap:18px"><div class="grid g3" style="gap:12px">${big.map(([k, v]) => `<div class="dato"><small>${TX.rolAstro[k][0]}</small><b>${TX.glifoSigno[Carta.SIGNOS.indexOf(v.signo)]}&#xFE0E; ${v.signo}</b><div class="tenue" style="font-size:11.5px">${v.grado}°</div></div>`).join('')}</div>
        ${big.map(([k, v]) => `<div class="card" style="padding:18px"><div class="eyebrow">${TX.rolAstro[k][0]} en ${v.signo}</div><p style="margin-top:6px">${TX.rolAstro[k][1]}: <span class="muted">${TX.signos[v.signo]}.</span></p></div>`).join('')}
        <div class="card"><div class="eyebrow">Tus planetas</div><table class="tabla-act" style="margin-top:10px">${Object.entries(astro.planetas).map(([k, v]) => `<tr><td>${TX.glifos[k]}&#xFE0E;</td><td>${TX.nombresPl[k]}</td><td>${TX.glifoSigno[Carta.SIGNOS.indexOf(v.signo)]}&#xFE0E; ${v.signo} ${v.grado}°</td><td class="tenue" style="text-align:right">${v.casa ? 'Casa ' + v.casa : ''}</td></tr>`).join('')}</table></div>
      </div></div>`;
  } else {
    const sol = astro.planetas.Sun.signo, asc = astro.asc?.signo;
    cuerpo = `<div class="grid g2">
      <div class="card oro"><div class="eyebrow">Cómo crear contenido siendo ${dh.tipo}</div><h3 style="margin:10px 0">${t.estrategia}</h3><p class="muted">${t.contenido}</p></div>
      <div class="card"><div class="eyebrow">Cómo decidir qué publicar y qué vender</div><h3 style="margin:10px 0">Autoridad ${dh.autoridad}</h3><p class="muted">${TX.autoridades[dh.autoridad]}</p></div>
      <div class="card"><div class="eyebrow">Tu forma de enseñar</div><h3 style="margin:10px 0">Perfil ${dh.perfil}</h3><p class="muted">${TX.lineas[dh.perfil.split('/')[0]]} ${TX.lineas[dh.perfil.split('/')[1]]}</p></div>
      <div class="card"><div class="eyebrow">Tu tono de marca</div><h3 style="margin:10px 0">Sol en ${sol}${asc ? ' · Ascendente ' + asc : ''}</h3><p class="muted">Tu mensaje de fondo habla de ${TX.signos[sol]}.${asc ? ` En cámara te ven con energía de ${TX.signos[asc]}: usalo en tu estética y tus ganchos.` : ''}</p></div>
    </div>`;
  }
  return cab + tabs + cuerpo;
}

/* ---------------- FORMACIÓN ---------------- */
let filtroBib = 'Todas';
function vBiblioteca() {
  const tipos = ['Todas', ...new Set(D.cursos.map(c => c.tipo).filter(Boolean))];
  const lista = D.cursos.filter(c => filtroBib === 'Todas' || c.tipo === filtroBib);
  return `<div class="eyebrow">Formación</div><h1 style="margin:6px 0">Todo lo que tenés para <em>crear</em></h1>
  <p class="muted">Lo que compraste es tuyo para siempre. Lo demás se abre con tu membresía o se compra suelto.</p>
  ${D.cursos.length ? `<div class="fila" style="margin-top:18px"><input placeholder="Buscar por título o tema…" id="bib-q" style="max-width:420px"></div>
  <div class="filtros">${tipos.map(t => `<button class="${filtroBib === t ? 'on' : ''}" data-filtro="${t}">${t}</button>`).join('')}</div>
  <div class="grid g3" id="bib-grid">${lista.map(tarjetaCurso).join('')}</div>`
  : `<div class="card" style="margin-top:22px;text-align:center;padding:40px"><h3>Muy pronto vas a ver tus cursos acá</h3>${esAdmin() && !VER ? '<button class="btn oro" style="margin-top:14px" data-go="admin">Cargar el primer curso</button>' : ''}</div>`}`;
}
function tarjetaCurso(c, i) {
  const ok = tieneCurso(c), n = clasesDe(c.id).length, a = avanceCurso(c.id);
  return `<div class="card pieza ${ok ? '' : 'bloq'}" data-curso="${c.id}" data-busca="${esc(((c.titulo || '') + ' ' + (c.subtitulo || '') + ' ' + (c.tipo || '')).toLowerCase())}">
    <div class="portada" style="background:${fondoCurso(c, i)}">${ok ? '' : `<div class="candado">${ico('candado')}</div>`}${!c.publicado ? '<span class="tag" style="position:absolute;top:14px;left:14px">Borrador</span>' : ''}
      ${c.portada ? '' : `<div class="tit">${esc(c.titulo)}</div>`}</div>
    <div class="cuerpo"><div class="fila" style="justify-content:space-between"><span class="tenue" style="font-size:10.5px;letter-spacing:.2em;text-transform:uppercase">${esc(c.tipo || 'Formación')}${ok && n ? ' · ' + n + ' clases' : ''}</span>
      ${ok ? (a === 100 ? '<span class="tag ok">✓ Completo</span>' : '<span class="tag ok">Tuyo</span>') : `<span class="tag oro">${c.gratis ? 'Gratis' : RANGOS[c.rango_min || 0].n + '+'}</span>`}</div>
      ${c.portada ? `<h3>${esc(c.titulo)}</h3>` : ''}<span class="muted">${esc(c.subtitulo || '')}</span>
      ${ok ? `<div class="barra" style="margin-top:auto"><i style="width:${a}%"></i></div>` : `<div class="fila" style="margin-top:auto">${c.precio ? `<span class="serif" style="font-size:20px;color:var(--oro2)">USD ${c.precio}</span>` : ''}<span class="btn linea chico" style="margin-left:auto">Qué incluye</span></div>`}
    </div></div>`;
}
function ventaCurso(c) {
  const items = (c.incluye || '').split('\n').map(s => s.trim()).filter(Boolean);
  modal(`<div class="portada" style="background:${fondoCurso(c)};height:150px;margin:-22px -22px 18px;border-bottom:1px solid var(--linea);position:relative"></div>
    <div class="eyebrow">${esc(c.tipo || 'Formación')}</div><h2 style="margin:6px 0">${esc(c.titulo)}</h2><p class="muted">${esc(c.subtitulo || '')}</p>
    ${c.descripcion ? `<p style="margin-top:10px;white-space:pre-line">${esc(c.descripcion)}</p>` : ''}
    <div style="margin:14px 0">${items.map(i => `<div class="check"><i>✓</i><span>${esc(i)}</span></div>`).join('')}</div>
    <div class="dato" style="margin-bottom:14px"><small>Acceso</small><b style="font-size:20px">Todavía no está en tu acceso</b></div>
    <div class="fila"><a class="btn oro" style="flex:1" target="_blank" href="${wa(WHATSAPP_SOPORTE, 'Hola, quiero acceso a ' + c.titulo + ' en SINAPSIS')}">${c.precio ? 'Quiero acceso · USD ' + c.precio : 'Quiero acceso'}</a><button class="btn linea" data-cerrar>Ahora no</button></div>
    ${c.precio ? '<p class="tenue" style="font-size:11.5px;margin-top:10px">Pago único: queda tuyo para siempre, aunque después no sigas en la membresía.</p>' : ''}`, 560);
}

/* ---------------- CURSO + REPRODUCTOR ---------------- */
function vCurso(id, claseId) {
  const c = D.cursos.find(x => x.id === id);
  if (!c) return `<div class="card">Este curso no existe o no tenés acceso. <button class="btn linea chico" data-go="biblioteca">Volver</button></div>`;
  if (!tieneCurso(c)) { setTimeout(() => ventaCurso(c), 50); return vBiblioteca(); }
  const cl = clasesDe(id), act = cl.find(x => x.id === claseId) || cl.find(x => !vista(x.id)) || cl[0], a = avanceCurso(id);
  let player = '<div class="card" style="aspect-ratio:16/9;display:grid;place-items:center"><p class="muted">Este curso todavía no tiene clases.</p></div>';
  if (act) {
    const src = act.video ? pb.files.getURL(act, act.video) : null, emb = embed(act.video_url);
    player = src ? `<video id="reproductor" src="${src}" controls playsinline preload="metadata" controlslist="nodownload" style="width:100%;border-radius:16px;background:#000;aspect-ratio:16/9"></video>`
      : emb ? `<div style="position:relative;aspect-ratio:16/9;border-radius:16px;overflow:hidden;background:#000"><iframe src="${emb}" allow="autoplay; fullscreen; picture-in-picture" allowfullscreen style="position:absolute;inset:0;width:100%;height:100%;border:0"></iframe></div>`
      : act.video_url ? `<div class="card" style="aspect-ratio:16/9;display:grid;place-items:center"><a class="btn oro" target="_blank" href="${esc(act.video_url)}">Abrir la clase</a></div>`
      : `<div class="card" style="aspect-ratio:16/9;display:grid;place-items:center"><p class="muted">Video en preparación.</p></div>`;
  }
  const i = act ? cl.indexOf(act) : -1, sig = cl[i + 1];
  const recursos = act && (act.recursos || []).length ? `<div class="card" style="margin-top:14px"><div class="eyebrow">Materiales de la clase</div>${act.recursos.map(f => `<a class="lista-item" style="margin-top:8px" target="_blank" href="${pb.files.getURL(act, f)}"><div class="ico">${ico('libro')}</div><span>${esc(f.replace(/_[a-z0-9]{10}(\.\w+)$/i, '$1'))}</span><span class="flecha">Descargar</span></a>`).join('')}</div>` : '';
  return `<button class="btn linea chico" data-go="biblioteca" style="margin-bottom:14px">← Formación</button>
  <div class="fila" style="justify-content:space-between;flex-wrap:wrap;gap:10px;margin-bottom:18px"><div><div class="eyebrow">${esc(c.tipo || 'Formación')}</div><h1 style="margin:6px 0 4px">${esc(c.titulo)}</h1><p class="muted">${esc(c.subtitulo || '')}</p></div>
    <div style="min-width:200px"><div class="fila" style="justify-content:space-between;font-size:12px"><span class="tenue">Tu avance</span><span>${a}%</span></div><div class="barra" style="margin-top:6px"><i style="width:${a}%"></i></div></div></div>
  ${/estudio/i.test(c.titulo) ? `<div class="card oro" style="padding:20px 22px;margin-bottom:18px;display:flex;align-items:center;gap:18px;flex-wrap:wrap"><div style="font-size:34px">📁</div><div style="flex:1;min-width:220px"><div class="eyebrow">Tu carpeta del Estudio</div><p style="margin-top:4px">Adentro está tu <b style="color:var(--oro2)">llave personal</b> para conectar tu Claude al Estudio. La vas a usar en la Clase 1. No la compartas: es solo tuya.</p></div><button class="btn oro chico" data-kit="1">Descargar mi carpeta</button></div>` : ''}
  <div class="grid curso-grid" style="grid-template-columns:minmax(0,1.9fr) minmax(260px,1fr);align-items:start">
    <div>${player}
      ${act ? `<div class="fila" style="justify-content:space-between;margin-top:16px;flex-wrap:wrap;gap:10px"><div><div class="tenue" style="font-size:11px;letter-spacing:.2em;text-transform:uppercase">Clase ${i + 1} de ${cl.length}</div><h2 style="margin-top:4px">${esc(act.titulo)}</h2></div>
        <div class="fila">${vista(act.id) ? '<span class="tag ok">✓ Vista</span>' : `<button class="btn oro chico" id="marcar" data-clase="${act.id}">Marcar como vista</button>`}${sig ? `<button class="btn linea chico" data-go="curso/${id}/${sig.id}">Siguiente →</button>` : ''}</div></div>
        ${act.descripcion ? `<p class="muted" style="margin-top:12px;white-space:pre-line">${esc(act.descripcion)}</p>` : ''}${recursos}` : ''}
    </div>
    <div class="card" style="padding:16px;position:sticky;top:20px;max-height:calc(100vh - 40px);overflow:auto"><div class="eyebrow" style="margin:4px 4px 10px">Clases</div>
      ${cl.map((x, k) => `<button class="lista-item" style="margin-bottom:7px;padding:10px 12px;${act && x.id === act.id ? 'border-color:var(--oro);background:rgba(177,140,255,.08)' : ''}" data-go="curso/${id}/${x.id}"><div class="ico" style="width:30px;height:30px;${vista(x.id) ? 'background:linear-gradient(180deg,#D9C8FF,#B18CFF);color:#120b22;font-weight:800' : ''}">${vista(x.id) ? '✓' : k + 1}</div><div style="flex:1;min-width:0"><div style="font-size:13.5px">${esc(x.titulo)}</div>${x.duracion ? `<div class="tenue" style="font-size:11.5px">${esc(x.duracion)}</div>` : ''}${!x.publicado ? '<span class="tenue" style="font-size:10px">BORRADOR</span>' : ''}</div></button>`).join('')}
    </div>
  </div>`;
}
async function marcarVista(claseId) {
  if (vista(claseId)) return;
  try { const r = await pb.collection('progreso').create({ user: yo().id, clase: claseId }); D.progreso.push(r); toast('¡Clase vista!'); render(); }
  catch (e) { toast('No se pudo guardar: ' + e.message); }
}

/* ---------------- ESTUDIO LUMEN ---------------- */
let pasoEstudio = 'descargar';
const FORMATOS = [
  ['Místico · tarjetas neón', 'Imágenes en tarjetas con borde de luz que flotan sobre tu cabeza o donde apuntás. Subtítulo blanco una palabra por vez.', 'Editame este video en formato místico'],
  ['Cinético · ilustración', 'Palabras que se suman y una palabra clave gigante; ilustraciones de puntitos a pantalla completa.', 'Editalo en formato cinético'],
  ['Motion UI · presentador', 'Te achica en un marco y aparecen paneles animados, textos detrás tuyo y capas 3D.', 'Hacelo en formato motion con presentador'],
  ['Lista de etapas', 'Una lista numerada con imagen oscura por etapa y tipografía serif. El que más se guarda.', 'Armalo como lista de etapas'],
  ['Corte limpio', 'Saca silencios, retomas y muletillas sin cortar palabras. Ideal para hablar a cámara.', 'Hacé solo el corte limpio'],
  ['Largo a cortos', 'De un video largo elige los mejores momentos y te arma varios reels.', 'Sacame 5 reels de este video largo']
];
async function descargarKit(btn) {
  const txt = btn.textContent; btn.disabled = true; btn.textContent = 'Preparando…';
  try {
    const r = await fetch(SERVIDOR + '/api/sinapsis/mi-kit', { headers: { Authorization: pb.authStore.token } });
    if (!r.ok) { const j = await r.json().catch(() => ({})); throw new Error(j.motivo || 'No se pudo descargar'); }
    const blob = await r.blob(), url = URL.createObjectURL(blob), el = document.createElement('a');
    el.href = url; el.download = 'EstudioEdicion.zip'; document.body.appendChild(el); el.click(); el.remove(); setTimeout(() => URL.revokeObjectURL(url), 4000);
    toast('Listo: descomprimí el archivo y seguí la Clase 1');
  } catch (e) { toast(e.message); }
  btn.disabled = false; btn.textContent = txt;
}
function vEstudio() {
  if (!tieneHerr('estudio')) return paginaBloqueada('estudio', 'Editá tus videos pidiéndolo con palabras.', ['Subís el video crudo, elegís un formato, recibís el video listo para subir.', 'Corta silencios y retomas sin partir palabras.', 'Formatos con el estilo de los reels que funcionan.']);
  const cursoEst = D.cursos.find(c => /estudio/i.test(c.titulo) && tieneCurso(c));
  const pasos = [['descargar', 'Descargá tu carpeta'], ['instalar', 'Instalalo'], ['usar', 'Cómo se usa'], ['formatos', 'Formatos'], ['pedidos', 'Pedí una mejora']];
  let c = '';
  if (pasoEstudio === 'usar') c = `<div class="eyebrow">Paso 3 · Cómo se usa</div><h2 style="margin:8px 0 8px">Vos ponés la <em>cara</em>. Claude hace el resto.</h2>
    <p class="muted" style="margin:0 0 18px;max-width:680px">Se terminaron las horas editando. Grabás con el celular, le decís qué querés con tus palabras y en minutos tenés tu video listo para subir. Sin programas y sin saber editar.</p>
    <div class="fila" style="flex-wrap:wrap;gap:12px;margin-bottom:26px"><span class="tag oro" style="font-size:12px;padding:9px 18px">📱 Vos grabás</span><span style="color:var(--oro)">→</span><span class="tag oro" style="font-size:12px;padding:9px 18px">🧠 Claude edita</span><span style="color:var(--oro)">→</span><span class="tag oro" style="font-size:12px;padding:9px 18px">🎬 Video listo</span></div>
    <div class="eyebrow" style="margin-bottom:6px">Así le hablás</div>
    <p class="muted" style="font-size:13.5px;margin-bottom:12px">Nada de palabras técnicas: pedíselo como se lo pedirías a un editor de confianza.</p>
    ${[['Para editar', 'Editame el último video en formato lista de etapas'], ['Para corregir', 'Más ritmo y sacá la parte donde me trabo'], ['Para probar', 'Hacé 3 versiones con distinta música'], ['Para la miniatura', 'Sacame la miniatura con mi cara y el título grande']].map(([e, t]) => `<div class="codigo" style="margin-bottom:8px;padding-top:28px"><span class="eyebrow" style="position:absolute;top:10px;left:16px;font-size:9px">${e}</span>${t}<button class="btn linea chico copiar" style="top:14px" onclick="__copiar('${t}')">Copiar</button></div>`).join('')}
    <div class="card oro" style="margin-top:18px;padding:18px 20px"><div class="eyebrow">Tu regla de oro</div><p style="margin-top:6px">Si algo no te gusta, decíselo. Cada corrección queda guardada y la próxima vez ya edita <em style="color:var(--oro2);font-style:italic">a tu manera</em>.</p></div>`;
  if (pasoEstudio === 'descargar') c = `<div class="eyebrow">Paso 1</div><h2 style="margin:8px 0 8px">Descargá tu <em>carpeta</em></h2>
    <p class="muted" style="margin-bottom:20px;max-width:640px">Es tu llave para entrar al Estudio. Con esta carpeta tu Claude se conecta, instala todo solo y queda listo para editar tus videos.</p>
    <div class="card oro" style="padding:28px;display:flex;align-items:center;gap:24px;flex-wrap:wrap">
      <div style="font-size:64px;line-height:1">📁</div>
      <div style="flex:1;min-width:240px"><div class="serif" style="font-size:24px">EstudioEdicion.zip</div>
        <div class="check" style="margin-top:8px"><i>✓</i><span>Tu <b style="color:var(--oro2)">llave personal</b> (es solo tuya, no la compartas)</span></div>
        <div class="check"><i>✓</i><span>Las instrucciones para que Claude instale todo</span></div></div>
      <button class="btn oro" data-kit="1">Descargar mi carpeta</button></div>
    <div class="fila" style="justify-content:flex-end;margin-top:18px"><button class="btn linea chico" data-paso="instalar">Ya la descargué · Siguiente paso →</button></div>`;
  if (pasoEstudio === 'instalar') c = `<div class="eyebrow">Paso 2</div><h2 style="margin:8px 0 8px">Instalalo <em>una vez</em></h2>
    <p class="muted" style="margin-bottom:18px">Son 5 pasos y Claude hace el trabajo pesado. Si preferís verlo, está explicado en la Clase 1.</p>
    ${[['Descomprimí la carpeta', 'Doble clic en EstudioEdicion.zip y guardá la carpeta donde la encuentres fácil (por ejemplo, en Documentos).'], ['Abrí Claude', 'En la aplicación de Claude, entrá a la pestaña <b>Code</b> y elegí la carpeta <b>EstudioEdicion</b>.'], ['Escribí: hola', 'Claude lee tu carpeta y sabe qué hacer.'], ['Decile que sí', 'Cuando te pregunte si confiás en el servidor <b>"estudio"</b>, aceptá.'], ['Esperá unos minutos', 'Instala todo solo. Cuando termine, ya podés editar tu primer video.']].map((s, i) => `<div class="lista-item" style="margin-bottom:10px;align-items:flex-start"><div class="ico" style="background:linear-gradient(180deg,#D9C8FF,#B18CFF);color:#120b22;font-weight:800">${i + 1}</div><div><b style="font-weight:600">${s[0]}</b><div class="muted" style="font-size:13.5px;margin-top:2px">${s[1]}</div></div></div>`).join('')}
    <div class="fila" style="margin-top:16px;flex-wrap:wrap">${cursoEst ? `<button class="btn oro chico" data-go="curso/${cursoEst.id}">Ver la Clase 1</button>` : ''}<button class="btn linea chico" data-kit="1">Descargar mi carpeta de nuevo</button><button class="btn linea chico" data-paso="usar" style="margin-left:auto">Ya lo instalé · Cómo se usa →</button></div>`;
  if (pasoEstudio === 'formatos') c = `<h2>Formatos</h2><p class="muted" style="margin:6px 0 18px">Cada formato tiene su frase. Copiala y pegala en Claude Code.</p>
    <div class="grid g3">${FORMATOS.map(f => `<div class="card" style="padding:18px"><h3 style="font-size:19px">${f[0]}</h3><p class="muted" style="font-size:12.5px;margin:6px 0 12px">${f[1]}</p><button class="btn linea chico" onclick="__copiar('${f[2]}')">Copiar pedido</button></div>`).join('')}</div>`;
  if (pasoEstudio === 'pedidos') c = `<h2>Pedí una <em>mejora</em></h2><p class="muted" style="margin:6px 0 18px">¿Viste un reel que te gustaría replicar? Mandanos el link y lo sumamos como formato nuevo.</p>
    <div class="campo"><label>Link del reel o idea</label><input id="ped" placeholder="https://instagram.com/reel/…"></div><button class="btn oro" id="ped-ok">Enviar por WhatsApp</button>`;
  return `<div><div class="eyebrow">Herramienta</div><h1 style="margin:6px 0 4px">Estudio de <em>Edición</em></h1><p class="muted">Tu editor de video con IA. Grabás, pedís, publicás.</p></div>
  <div class="pasos" style="margin-top:22px"><nav>${pasos.map((x, i) => `<button class="${pasoEstudio === x[0] ? 'on' : ''}" data-paso="${x[0]}"><b>${i + 1}</b>${x[1]}</button>`).join('')}</nav><div class="card">${c}</div></div>`;
}

/* ---------------- ANUNCIOS ---------------- */
// El panel vive aparte (servicio sinapsis-panel en el VPS, contraseña propia). Acá solo se presenta y se abre.
function vLanding() {
  if (!(esAdmin() && !VER) || !window.__LANDING) return paginaBloqueada('landing', 'Una landing que nadie más tiene, escrita con tu Claude.', ['Formatos de impacto: partículas 3D, holograma, escritorio, aurora y más.', 'Tu Claude escribe los textos con tu información, sin inventar nada.', 'Cambiás formato, colores y textos con un clic o pidiéndolo por chat.', 'La publicás en tu propio dominio.'], true);
  return window.__LANDING.vista();
}
function vAnuncios() {
  const items = ['Botón Anunciar: tus videos editados entran a la campaña en pausa, listos para prender.', 'Los números de cada campaña, juzgados con tus propias reglas.', 'Propuestas para aprobar: pausar lo que no rinde, subir lo que vende. Nada mueve plata sin tu sí.', 'Registro de todo lo que hizo el piloto y lo que aprendió de cada pieza.'];
  if (!(esAdmin() && !VER)) return paginaBloqueada('anuncios', 'Tus anuncios se cargan y se cuidan solos.', items, tieneHerr('anuncios'));
  const pest = [['Inicio', 'Números por regla y revisión'], ['Piezas', 'Videos editados con el botón Anunciar'], ['Propuestas', 'Aprobar o rechazar'], ['Actividad', 'Registro, aprendizajes y ventas'], ['Reglas', 'Lo que el piloto respeta'], ['Conectar Meta', 'Token, cuenta, página y píxel']];
  return `<div class="fila" style="justify-content:space-between;flex-wrap:wrap;gap:12px"><div><div class="eyebrow">Herramienta</div><h1 style="margin:6px 0 4px"><em>Anuncios</em></h1><p class="muted">El piloto de tus campañas. Se abre en su propio panel, con contraseña aparte.</p></div>
  <div class="fila" style="gap:8px;flex-wrap:wrap"><a class="btn oro" target="_blank" rel="noopener" href="${PANEL_ANUNCIOS}">Abrir el panel de anuncios ↗</a></div></div>
  <div class="grid g3" style="margin-top:20px">${pest.map(p => `<div class="card"><b>${p[0]}</b><div class="muted" style="font-size:13px;margin-top:6px">${p[1]}</div></div>`).join('')}</div>`;
}

/* ---------------- ÓRBITA ---------------- */
function vOrbita() {
  if (!(esAdmin() && !VER)) return paginaBloqueada('orbita', 'Cuentas que publican solas y te traen ventas.', ['Le das tus videos ya editados y Órbita arma el calendario sola: elige el horario de cada cuenta y publica todos los días.', 'Varias cuentas a la vez, cada una con su nicho, en Instagram, Facebook, YouTube y TikTok.', 'Lee los números de cada video y te muestra cuáles funcionan de verdad: guardados, compartidos y comentarios.', 'Lo que mejor funciona pasa a anuncios, sin volver a editar.', 'Un panel con el recorrido completo: video editado → calendario → redes → números → anuncios.'], tieneHerr('orbita'));
  return `<div class="fila" style="justify-content:space-between;flex-wrap:wrap;gap:12px"><div><div class="eyebrow">Herramienta</div><h1 style="margin:6px 0 4px"><em>Órbita</em></h1><p class="muted">Tus videos editados salen solos en todas tus cuentas y redes. Lo que funciona, pasa a anuncios.</p></div>
  <div class="fila" style="gap:8px;flex-wrap:wrap"><button class="btn oro chico" id="orb-conectar">+ Conectar cuentas</button><button class="btn linea chico" id="orb-comprobar">Comprobar conexión</button>
    ${location.hash.includes('/grande') ? '' : '<a class="btn linea chico" target="_blank" href="/#orbita/grande">Abrir en pestaña aparte ↗</a>'}</div></div>
  <div class="fila" id="orb-cuentas" style="gap:8px;flex-wrap:wrap;margin-top:16px"></div>
  <style>.shell.orb-grande{grid-template-columns:1fr}.shell.orb-grande .side{display:none}.shell.orb-grande .main{max-width:none;padding-left:40px;padding-right:40px}</style>
  <div id="orb-root" style="margin-top:20px"><div class="card muted">Cargando Órbita…</div></div>`;
}
/* ---------------- ÓRBITA (datos reales: orbita_cuentas / orbita_piezas) ---------------- */
let ORB = { cuentas: [], piezas: [], filtro: 'todas' };
const orbFecha = s => new Date(String(s).replace(' ', 'T'));
const orbHora = s => s ? orbFecha(s).toLocaleString('es-AR', { timeZone: 'America/Argentina/Buenos_Aires', weekday: 'short', day: 'numeric', month: 'short', hour: '2-digit', minute: '2-digit' }) : '—';
const orbDia = s => orbFecha(s).toLocaleDateString('es-AR', { timeZone: 'America/Argentina/Buenos_Aires', weekday: 'long', day: 'numeric', month: 'long' });
const orbPortada = p => p.portada ? pb.files.getURL(p, p.portada) : '';
const orbNum = n => n == null ? '—' : n >= 1000 ? (n / 1000).toFixed(n >= 10000 ? 0 : 1).replace('.', ',') + ' mil' : String(n);
async function cargarOrbita() {
  const [c, p] = await Promise.all([pb.collection('orbita_cuentas').getFullList({ sort: 'created' }),
    pb.collection('orbita_piezas').getFullList({ sort: 'publicar_en', fields: 'id,collectionId,collectionName,cuenta,numero,titulo,pie,portada,estado,publicar_en,publicado_en,ig_enlace,ig_media,fb_estado,fb_video,yt_estado,yt_video,error,intentos,numeros,duracion,created' })]);
  ORB.cuentas = c; ORB.piezas = p; pintarOrbita();
}
function pintarOrbita() {
  const root = $('#orb-root'); if (!root) return;
  const ahora = Date.now(), d7 = 7 * 864e5, t = s => s ? orbFecha(s).getTime() : 0;
  const ps = ORB.piezas.filter(p => ORB.filtro === 'todas' || p.cuenta === ORB.filtro);
  const cs = ORB.cuentas.filter(c => ORB.filtro === 'todas' || c.clave === ORB.filtro);
  const prog = ps.filter(p => p.estado === 'programado' || p.estado === 'publicando').sort((a, b) => t(a.publicar_en) - t(b.publicar_en));
  const pub = ps.filter(p => p.estado === 'publicado').sort((a, b) => t(b.publicado_en) - t(a.publicado_en));
  const listos = ps.filter(p => p.estado === 'esperando' || p.estado === 'aprobado');
  const fall = ps.filter(p => p.estado === 'fallido' || (p.error && p.estado !== 'publicado'));
  const pub7 = pub.filter(p => ahora - t(p.publicado_en) < d7);
  const suma = (arr, k) => arr.reduce((s, p) => s + ((p.numeros || {})[k] || 0), 0);
  const vistas7 = suma(pub7, 'views'), guard7 = suma(pub7, 'saved');
  const ultimo = prog.length ? prog[prog.length - 1].publicar_en : null;
  const nomC = k => { const c = ORB.cuentas.find(x => x.clave === k); return c ? '@' + c.usuario : k; };
  const colC = k => ORB_COLORES[Math.max(0, ORB.cuentas.findIndex(x => x.clave === k)) % ORB_COLORES.length];
  const red = ORB_REDES.map(([id, nom, col]) => ({ id, nom, col, on: cs.filter(c => orbRedes(c)[id] === 'on').length }));
  const candidatos = orbCandidatos(pub);

  $('#orb-cuentas').innerHTML = [['todas', 'Todas']].concat(ORB.cuentas.map(c => [c.clave, '@' + c.usuario + (c.activa ? '' : ' · en pausa')]))
    .map(([k, n]) => `<button class="btn ${ORB.filtro === k ? 'oro' : 'linea'} chico" data-orbf="${k}">${k === 'todas' ? '' : `<i class="orb-pt" style="background:${colC(k)}"></i>`}${esc(n)}</button>`).join('');

  // 1) el recorrido: cómo funciona por dentro, con los números reales de cada paso
  const pasos = [
    ['film', 'Contenido listo', 'Los videos llegan editados desde el Estudio de Edición.', listos.length, listos.length === 1 ? 'esperando turno' : 'esperando turno', 'orb-s-cola'],
    ['reloj', 'Automatización', 'Órbita elige el horario de cada cuenta y arma el calendario sola.', prog.length, ultimo ? 'en el calendario hasta el ' + orbFecha(ultimo).toLocaleDateString('es-AR', { timeZone: 'America/Argentina/Buenos_Aires', day: 'numeric', month: 'short' }) : 'nada en el calendario', 'orb-s-cal'],
    ['red', 'Publicación en todas las redes', 'Sale a la vez en cada cuenta y en cada red conectada.', red.filter(r => r.on).length + ' de 4', 'redes funcionando', 'orb-s-redes'],
    ['ojo', 'Números', 'Cada día lee vistas, guardados, comentarios y compartidos.', orbNum(vistas7), 'vistas en 7 días', 'orb-s-pub'],
    ['megafono', 'Anuncios', 'Lo que mejor funciona pasa a anuncios, sin volver a editar.', candidatos.length, candidatos.length === 1 ? 'video listo para anunciar' : 'videos listos para anunciar', 'orb-s-ads']];
  const recorrido = `<div class="card orb-flujo"><div class="cab"><div><div class="eyebrow">Cómo funciona por dentro</div><h3 style="margin-top:4px">Del video editado a todas tus redes, y de ahí a <em>anuncios</em></h3></div>
    <span class="tenue" style="font-size:12px">${cs.length} ${cs.length === 1 ? 'cuenta' : 'cuentas'} · revisa la cola cada 10 min</span></div>
    <div class="orb-pasos">${pasos.map((p, i) => `<button class="orb-paso" data-orbir="${p[5]}"><span class="orb-n">${i + 1}</span><div class="orb-pi">${ORB_ICO[p[0]]}</div>
      <b>${p[1]}</b><span class="muted orb-pd">${p[2]}</span><span class="orb-v">${p[3]}</span><span class="tenue orb-vd">${p[4]}</span></button>`).join('<span class="orb-fl">→</span>')}</div></div>`;

  // 2) redes conectadas por cuenta
  const est = { on: ['●', 'Publicando', '#9fc79a'], off: ['●', 'Conectada, apagada', '#d9b26a'], no: ['○', 'Sin conectar', '#8a8478'], pronto: ['◌', 'En camino', '#8a8478'] };
  const redes = `<div class="card" id="orb-s-redes" style="margin-top:18px"><div class="cab"><div><div class="eyebrow">Redes conectadas</div><h3 style="margin-top:4px">Una cuenta, cuatro redes</h3></div>
    <span class="tenue" style="font-size:12px">cada cuenta le habla a su nicho, con su propio tono</span></div>
    <div class="orb-tabla"><div class="orb-tr orb-th"><span>Cuenta</span>${ORB_REDES.map(r => `<span><i class="orb-pt" style="background:${r[2]}"></i>${r[1]}</span>`).join('')}</div>
    ${cs.map(c => { const e = orbRedes(c); return `<div class="orb-tr"><span><i class="orb-pt" style="background:${colC(c.clave)}"></i><b style="font-weight:500">@${esc(c.usuario)}</b>${c.activa ? '' : ' <span class="tenue">· en pausa</span>'}</span>
      ${ORB_REDES.map(([id]) => { const x = est[e[id]]; const extra = id === 'yt' && e.yt === 'no' ? `<button class="orb-mini" data-orbyt="${esc(c.clave)}">Conectar canal</button>` : id === 'tt' ? '<span class="tenue" style="font-size:11px">espera aprobación de TikTok</span>' : '';
        return `<span><span style="color:${x[2]}">${x[0]}</span> ${x[1]} ${extra}</span>`; }).join('')}</div>`; }).join('')}</div></div>`;

  // 3) calendario de los próximos 7 días
  const diaKey = ms => new Date(ms).toLocaleDateString('en-CA', { timeZone: 'America/Argentina/Buenos_Aires' });
  const dias = Array.from({ length: 7 }, (_, i) => ahora + i * 864e5);
  const hora = s => orbFecha(s).toLocaleTimeString('es-AR', { timeZone: 'America/Argentina/Buenos_Aires', hour: '2-digit', minute: '2-digit' });
  const cal = `<div class="card" id="orb-s-cal" style="margin-top:18px"><div class="cab"><div><div class="eyebrow">Calendario automático</div><h3 style="margin-top:4px">Lo que sale esta semana</h3></div>
    <span class="tenue" style="font-size:12px">${prog.length} programados${ultimo ? ' · hasta ' + orbHora(ultimo) : ''}</span></div>
    <div class="orb-cal">${dias.map((ms, i) => { const k = diaKey(ms), del = prog.filter(p => diaKey(t(p.publicar_en)) === k);
      return `<div class="orb-dia"><div class="orb-dc"><b>${i === 0 ? 'Hoy' : i === 1 ? 'Mañana' : new Date(ms).toLocaleDateString('es-AR', { timeZone: 'America/Argentina/Buenos_Aires', weekday: 'long' })}</b><span class="tenue">${new Date(ms).toLocaleDateString('es-AR', { timeZone: 'America/Argentina/Buenos_Aires', day: 'numeric', month: 'short' })}</span></div>
        ${del.map(p => `<button class="orb-ev" data-orbdet="${p.id}" style="border-left-color:${colC(p.cuenta)}">${orbPortada(p) ? `<img src="${orbPortada(p)}" alt="" loading="lazy">` : ''}<span><span class="tenue">${hora(p.publicar_en)}</span>${esc(orbCorto(p.titulo))}</span></button>`).join('') || '<span class="tenue" style="font-size:12px">—</span>'}</div>`; }).join('')}</div></div>`;

  // 4) listos para anuncio
  const ads = `<div class="card" id="orb-s-ads" style="margin-top:18px"><div class="cab"><div><div class="eyebrow">Listos para anuncio</div><h3 style="margin-top:4px">Los que la gente guarda y comparte</h3></div>
    <a class="btn linea chico" target="_blank" rel="noopener" href="${PANEL_ANUNCIOS}">Abrir Anuncios ↗</a></div>
    <p class="muted" style="font-size:13px;margin:6px 0 12px">Si un video ya funciona gratis, es el mejor candidato para ponerle plata: ya está probado. Se ordena por guardados y compartidos, no solo por vistas.</p>
    ${candidatos.length ? `<div class="orb-ads">${candidatos.map((p, i) => { const n = p.numeros || {}; return `<div class="orb-ad" data-orbdet="${p.id}"><span class="orb-rk">${i + 1}</span>
      ${orbPortada(p) ? `<img src="${orbPortada(p)}" alt="" loading="lazy">` : '<div class="orb-img0">🎬</div>'}
      <div style="min-width:0"><div class="tenue" style="font-size:11px;letter-spacing:.1em;text-transform:uppercase">${esc(nomC(p.cuenta))}</div><div class="orb-at">${esc(orbCorto(p.titulo, 40))}</div>
      <div class="orb-an"><span>▶ ${orbNum(n.views)}</span><span>🔖 ${orbNum(n.saved)}</span><span>↗ ${orbNum(n.shares)}</span></div>
      <div class="tenue" style="font-size:11.5px">${n.views ? 'Lo guardó ' + ((n.saved || 0) / n.views * 100).toFixed(1).replace('.', ',') + ' % de quienes lo vieron' : ''}</div></div></div>`; }).join('')}</div>`
      : '<p class="muted">Cuando haya videos publicados con números, acá aparecen los mejores.</p>'}</div>`;

  // 5) cola + publicados (como antes, con detalle al tocar)
  const fila = (p, modo) => `<div class="lista-item orb-fila" data-orbdet="${p.id}" style="margin-bottom:8px;gap:14px;align-items:center">
    ${orbPortada(p) ? `<img src="${orbPortada(p)}" alt="" loading="lazy" style="width:46px;height:82px;object-fit:cover;border-radius:8px;flex:none">` : '<div class="ico" style="width:46px;height:82px">🎬</div>'}
    <div style="flex:1;min-width:0"><div class="tenue" style="font-size:11px;letter-spacing:.12em;text-transform:uppercase"><i class="orb-pt" style="background:${colC(p.cuenta)}"></i>${esc(nomC(p.cuenta))} · Reel ${p.numero ?? ''}</div>
      <div style="font-size:14.5px;margin:2px 0">${esc(p.titulo || '')}</div>
      <div class="muted" style="font-size:12.5px">${modo === 'pub' ? 'Salió ' + orbHora(p.publicado_en) : modo === 'fall' ? '<span style="color:#e08a7a">' + esc((p.error || 'falló').slice(0, 140)) + '</span>' : modo === 'cola' ? 'Esperando horario' : 'Sale ' + orbHora(p.publicar_en) + (p.estado === 'publicando' ? ' · publicando ahora' : '')}</div>
      <div class="orb-rd">${orbChips(p)}</div>
      ${modo === 'pub' && p.numeros ? `<div class="fila" style="gap:14px;margin-top:6px;font-size:12.5px;flex-wrap:wrap">${[['▶', 'views', 'vistas'], ['♥', 'likes', 'me gusta'], ['💬', 'comments', 'comentarios'], ['↗', 'shares', 'compartidos'], ['🔖', 'saved', 'guardados']].map(([i, k, n]) => `<span title="${n}">${i} ${orbNum(p.numeros[k])}</span>`).join('')}</div>` : ''}</div>
    <div class="fila" style="gap:6px;flex:none">${modo === 'fall' ? `<button class="btn oro chico" data-orbre="${p.id}">Reintentar</button>` : ''}<span class="tenue" style="font-size:18px">›</span></div></div>`;
  let dia = '';
  const proximos = prog.slice(0, 12).map(p => { const d = orbDia(p.publicar_en); const cab = d !== dia ? `<div class="eyebrow" style="margin:16px 0 8px">${d}</div>` : ''; dia = d; return cab + fila(p, 'prog'); }).join('');
  const cta = ORB.filtro !== 'todas' ? ORB.cuentas.find(x => x.clave === ORB.filtro) : null;
  const kpi = [['Cuentas activas', ORB.cuentas.filter(c => c.activa).length, ORB.cuentas.length + ' en total'],
    ['En el calendario', prog.length, ultimo ? 'hasta ' + orbHora(ultimo) : 'nada en la cola'],
    ['Publicados · 7 días', pub7.length, pub.length + ' en total'],
    ['Guardados · 7 días', orbNum(guard7), orbNum(vistas7) + ' vistas']];

  root.innerHTML = `<style>${ORB_CSS}</style>${recorrido}
    <div class="grid" style="grid-template-columns:repeat(4,1fr);margin-top:18px" id="orb-kpi">${kpi.map(k => `<div class="card kpi"><div class="tenue" style="font-size:10.5px;letter-spacing:.2em;text-transform:uppercase">${k[0]}</div><div class="v">${k[1]}</div><div class="d" style="color:var(--hueso2)">${esc(String(k[2]))}</div></div>`).join('')}</div>
    ${fall.length ? `<div class="card" style="margin-top:18px;border-color:#7a3d33"><div class="eyebrow" style="color:#e08a7a">Con error · ${fall.length}</div><div style="margin-top:12px">${fall.map(p => fila(p, 'fall')).join('')}</div></div>` : ''}
    ${cal}${redes}${ads}
    ${listos.length ? `<div class="card" id="orb-s-cola" style="margin-top:18px"><div class="cab"><div class="eyebrow">Contenido listo · esperando turno</div><span class="tenue" style="font-size:12px">${listos.length}</span></div><div style="margin-top:10px">${listos.slice(0, 8).map(p => fila(p, 'cola')).join('')}</div></div>` : '<div id="orb-s-cola"></div>'}
    <div class="grid g2" style="margin-top:18px;align-items:start">
      <div class="card"><div class="cab"><div class="eyebrow">Próximas publicaciones</div><span class="tenue" style="font-size:12px">${prog.length} en la cola</span></div>${proximos || '<p class="muted" style="margin-top:10px">No hay nada programado.</p>'}${prog.length > 12 ? `<p class="tenue" style="font-size:12px;margin-top:8px">… y ${prog.length - 12} más</p>` : ''}</div>
      <div class="card" id="orb-s-pub"><div class="cab"><div class="eyebrow">Ya publicados</div><span class="tenue" style="font-size:12px">los números se actualizan 1 vez por día</span></div><div style="margin-top:10px">${pub.slice(0, 12).map(p => fila(p, 'pub')).join('') || '<p class="muted">Todavía no salió nada.</p>'}</div></div>
    </div>
    ${cta ? `<div class="card" style="margin-top:18px"><div class="cab"><div><div class="eyebrow">Ajustes de la cuenta</div><h3 style="margin-top:4px">@${esc(cta.usuario)}</h3><p class="muted" style="font-size:13px">Página de Facebook: ${esc(cta.nombre_pagina || '—')}</p></div>
      <button class="btn ${cta.activa ? 'linea' : 'oro'} chico" data-orbpausa="${cta.id}">${cta.activa ? 'Pausar la cuenta' : 'Reanudar la cuenta'}</button></div>
      <div class="grid g2" style="margin-top:14px;gap:14px">
        <label style="font-size:12.5px" class="muted">Horarios de publicación (hora de Argentina, separados por coma)<input class="campo" id="orb-horas" style="width:100%;margin-top:6px" value="${esc((cta.horas || []).join(', '))}"></label>
      </div>
      <label class="fila" style="gap:8px;margin-top:12px;font-size:13px"><input type="checkbox" id="orb-pagina" ${cta.en_pagina ? 'checked' : ''}> Publicar también en la página de Facebook</label>
      ${cta.yt_canal ? `<label class="fila" style="gap:8px;margin-top:8px;font-size:13px"><input type="checkbox" id="orb-yt" ${cta.en_youtube ? 'checked' : ''}> Publicar también en YouTube (Shorts)</label>` : ''}
      <div class="fila" style="margin-top:14px;gap:10px"><button class="btn oro chico" id="orb-guardar" data-id="${cta.id}">Guardar ajustes</button><span class="tenue" style="font-size:12px">Los horarios nuevos valen para lo que todavía no se programó.</span></div></div>` : ''}`;

  document.querySelectorAll('[data-orbf]').forEach(b => b.onclick = () => { ORB.filtro = b.dataset.orbf; pintarOrbita(); });
  root.querySelectorAll('[data-orbir]').forEach(b => b.onclick = () => { const s = document.getElementById(b.dataset.orbir); if (s) s.scrollIntoView({ behavior: 'smooth', block: 'start' }); });
  root.querySelectorAll('[data-orbdet]').forEach(b => b.onclick = e => { if (e.target.closest('button[data-orbre]')) return; orbDetalle(b.dataset.orbdet); });
  root.querySelectorAll('[data-orbyt]').forEach(b => b.onclick = () => orbConectarYT(b.dataset.orbyt));
  root.querySelectorAll('[data-orbre]').forEach(b => b.onclick = async () => { b.disabled = true;
    try { await pb.collection('orbita_piezas').update(b.dataset.orbre, { estado: 'programado', error: '', intentos: 0 }); toast('Se reintenta en la próxima pasada (10 min)'); cargarOrbita(); } catch (e) { toast('Error: ' + e.message); b.disabled = false; } });
  root.querySelectorAll('[data-orbpausa]').forEach(b => b.onclick = async () => { const c = ORB.cuentas.find(x => x.id === b.dataset.orbpausa);
    if (c.activa && !confirm('¿Pausar @' + c.usuario + '? No publica nada hasta que la reanudes.')) return;
    await pb.collection('orbita_cuentas').update(c.id, { activa: !c.activa }); toast(c.activa ? 'Cuenta en pausa' : 'Cuenta reanudada'); cargarOrbita(); });
  const g = $('#orb-guardar'); if (g) g.onclick = async () => {
    const horas = $('#orb-horas').value.split(/[,;\s]+/).map(x => x.trim()).filter(Boolean).map(x => /^\d{1,2}$/.test(x) ? x.padStart(2, '0') + ':00' : x);
    if (!horas.length || horas.some(h => !/^([01]\d|2[0-3]):[0-5]\d$/.test(h))) return toast('Revisá los horarios: tienen que ser como 09:00, 13:30');
    g.disabled = true; const datos = { horas: [...new Set(horas)].sort(), en_pagina: $('#orb-pagina').checked }; if ($('#orb-yt')) datos.en_youtube = $('#orb-yt').checked;
    try { await pb.collection('orbita_cuentas').update(g.dataset.id, datos); toast('Ajustes guardados'); cargarOrbita(); }
    catch (e) { toast('Error: ' + e.message); g.disabled = false; } };
}
const ORB_REDES = [['ig', 'Instagram', '#E1306C'], ['fb', 'Facebook', '#4C8BF5'], ['yt', 'YouTube', '#FF4E45'], ['tt', 'TikTok', '#25F4EE']];
const ORB_COLORES = ['#d9b26a', '#b48cff', '#6fc3b2', '#e98a6b', '#7fa7e8', '#d7a1c9', '#a8c66c'];
const orbRedes = c => ({ ig: c.ig_id ? 'on' : 'no', fb: !c.page_id ? 'no' : c.en_pagina ? 'on' : 'off', yt: c.yt_canal ? (c.en_youtube ? 'on' : 'off') : 'no', tt: 'pronto' });
const orbCorto = (s, n = 26) => { s = String(s || '').split(' · ')[0]; return s.length > n ? s.slice(0, n - 1) + '…' : s; };
function orbCandidatos(pub) {
  const d30 = Date.now() - 30 * 864e5;
  return pub.filter(p => p.numeros && p.numeros.views && orbFecha(p.publicado_en).getTime() > d30)
    .map(p => { const n = p.numeros; return { p, s: (n.saved || 0) * 3 + (n.shares || 0) * 4 + (n.comments || 0) + (n.views || 0) / 100 }; })
    .sort((a, b) => b.s - a.s).slice(0, 6).map(x => x.p);
}
function orbChips(p) {
  const c = ORB.cuentas.find(x => x.clave === p.cuenta) || {}, e = orbRedes(c), pub = p.estado === 'publicado';
  const st = { ig: pub ? (p.ig_enlace || p.ig_media ? 'ok' : 'err') : e.ig === 'on' ? 'va' : null,
    fb: e.fb !== 'on' ? null : String(p.fb_estado || '').startsWith('error') ? 'err' : pub && (p.fb_estado || p.fb_video) ? 'ok' : 'va',
    yt: e.yt !== 'on' ? null : String(p.yt_estado || '').startsWith('error') ? 'err' : p.yt_video ? 'ok' : 'va', tt: null };
  return ORB_REDES.filter(([id]) => st[id]).map(([id, nom, col]) => `<span class="orb-chip ${st[id]}" style="--c:${col}">${nom}${st[id] === 'ok' ? ' ✓' : st[id] === 'err' ? ' ✕' : ''}</span>`).join('');
}
function orbDetalle(id) {
  const p = ORB.piezas.find(x => x.id === id); if (!p) return;
  const c = ORB.cuentas.find(x => x.clave === p.cuenta) || {}, e = orbRedes(c), n = p.numeros || {}, pub = p.estado === 'publicado';
  const paso = (ok, tit, cuando) => `<div class="orb-tl ${ok ? 'ok' : ''}"><i>${ok ? '✓' : ''}</i><div><b>${tit}</b><div class="tenue" style="font-size:12px">${cuando || ''}</div></div></div>`;
  const filaRed = (nom, col, estado, link) => `<div class="orb-dr"><span><i class="orb-pt" style="background:${col}"></i>${nom}</span><span class="muted">${estado}</span>${link ? `<a class="btn linea chico" target="_blank" rel="noopener" href="${esc(link)}">Ver ↗</a>` : '<span></span>'}</div>`;
  const fb = e.fb !== 'on' ? 'No publica en esta cuenta' : String(p.fb_estado || '').startsWith('error') ? '<span style="color:#e08a7a">Falló: ' + esc(String(p.fb_estado).slice(7, 90)) + '</span>' : pub ? (p.fb_estado ? 'Publicado' : 'Sin dato') : 'Sale junto con Instagram';
  const yt = e.yt === 'no' ? 'Canal sin conectar' : e.yt === 'off' ? 'Canal conectado, apagado' : String(p.yt_estado || '').startsWith('error') ? '<span style="color:#e08a7a">Falló</span>' : p.yt_video ? 'Publicado como Short' : 'Sale junto con Instagram';
  modal(`<div class="orb-det">${orbPortada(p) ? `<img src="${orbPortada(p)}" alt="">` : ''}<div style="min-width:0;flex:1">
    <div class="eyebrow">${esc('@' + (c.usuario || p.cuenta))} · Reel ${p.numero ?? ''}${p.duracion ? ' · ' + Math.round(p.duracion) + ' s' : ''}</div><h3 style="margin:6px 0 14px">${esc(p.titulo || '')}</h3>
    <div class="eyebrow" style="font-size:10px;margin-bottom:6px">Recorrido</div>
    ${paso(true, 'Video editado y cargado', orbHora(p.created))}
    ${paso(['programado', 'publicando', 'publicado'].includes(p.estado), 'En el calendario', p.publicar_en ? 'Turno: ' + orbHora(p.publicar_en) : 'Esperando horario')}
    ${paso(pub, 'Publicado', pub ? orbHora(p.publicado_en) : p.estado === 'fallido' ? 'Falló: ' + esc((p.error || '').slice(0, 80)) : 'Todavía no')}
    ${paso(pub && !!p.numeros, 'Números leídos', n.leido ? 'Última lectura: ' + orbHora(n.leido) : 'Se leen 1 vez por día')}
    <div class="eyebrow" style="font-size:10px;margin:14px 0 6px">Dónde sale</div>
    ${filaRed('Instagram', '#E1306C', pub ? 'Publicado' : 'Sale ' + orbHora(p.publicar_en), p.ig_enlace)}
    ${filaRed('Facebook', '#4C8BF5', fb, '')}
    ${filaRed('YouTube', '#FF4E45', yt, p.yt_video ? 'https://youtube.com/shorts/' + p.yt_video : '')}
    ${filaRed('TikTok', '#25F4EE', 'En camino: espera la aprobación de TikTok', '')}
    ${pub && p.numeros ? `<div class="eyebrow" style="font-size:10px;margin:14px 0 6px">Cómo le fue</div><div class="orb-nums">${[['vistas', 'views'], ['alcance', 'reach'], ['me gusta', 'likes'], ['comentarios', 'comments'], ['compartidos', 'shares'], ['guardados', 'saved']].map(([t, k]) => `<div><b>${orbNum(n[k])}</b><span class="tenue">${t}</span></div>`).join('')}</div>` : ''}
    <details style="margin-top:14px"><summary class="muted" style="cursor:pointer;font-size:12.5px">Ver el texto de la publicación</summary><div style="white-space:pre-wrap;font-size:13.5px;line-height:1.5;margin-top:8px">${esc(p.pie || '')}</div></details>
    <div class="fila" style="margin-top:16px;gap:8px">${pub && p.numeros ? `<a class="btn oro chico" target="_blank" rel="noopener" href="${PANEL_ANUNCIOS}">Llevar a Anuncios ↗</a>` : ''}<button class="btn linea chico" data-cerrar>Cerrar</button></div></div></div>`, 720);
}
async function orbConectarYT(clave) {
  try { const r = await pb.send('/api/orbita/yt-enlace?cuenta=' + encodeURIComponent(clave), { method: 'GET' }); if (!r.ok) throw new Error(r.motivo); window.open(r.url, '_blank', 'noopener'); toast('Entrá con la cuenta de Google del canal y aceptá'); }
  catch (e) { toast('No pude abrir YouTube: ' + (e?.response?.motivo || e.message)); }
}
const ORB_ICO = {
  film: '<svg viewBox="0 0 24 24"><rect x="3" y="4" width="18" height="16" rx="2"/><path d="M7 4v16M17 4v16M3 9h4M3 15h4M17 9h4M17 15h4"/></svg>',
  reloj: '<svg viewBox="0 0 24 24"><rect x="3" y="5" width="18" height="16" rx="2"/><path d="M3 10h18M8 3v4M16 3v4M8 14h3v3"/></svg>',
  red: '<svg viewBox="0 0 24 24"><circle cx="12" cy="5" r="2.2"/><circle cx="5" cy="18" r="2.2"/><circle cx="19" cy="18" r="2.2"/><circle cx="12" cy="12.5" r="1.6"/><path d="M12 7.2v3.7M10.7 13.6l-4 3M13.3 13.6l4 3"/></svg>',
  ojo: '<svg viewBox="0 0 24 24"><path d="M4 19V11M9 19V5M14 19v-8M19 19V8"/></svg>',
  megafono: '<svg viewBox="0 0 24 24"><path d="M3 10v4h3l6 4V6L6 10H3zM16 9a4 4 0 0 1 0 6M18.5 6.5a7.5 7.5 0 0 1 0 11"/></svg>' };
const ORB_CSS = `
.orb-pt{display:inline-block;width:8px;height:8px;border-radius:50%;margin-right:6px;vertical-align:middle}
.orb-flujo h3 em{color:var(--oro2)}
.orb-pasos{display:flex;align-items:stretch;gap:6px;margin-top:16px}
.orb-paso{flex:1;min-width:0;position:relative;text-align:left;background:rgba(255,255,255,.025);border:1px solid var(--linea);border-radius:14px;padding:16px 14px 14px;color:inherit;font:inherit;cursor:pointer;display:flex;flex-direction:column;gap:4px;transition:border-color .2s,transform .2s}
.orb-paso:hover{border-color:var(--oro2);transform:translateY(-2px)}
.orb-n{position:absolute;top:10px;right:12px;font-size:11px;color:var(--oro2);letter-spacing:.1em}
.orb-pi svg{width:26px;height:26px;fill:none;stroke:var(--oro2);stroke-width:1.6;stroke-linecap:round;stroke-linejoin:round}
.orb-paso b{font-size:14px;font-weight:600;margin-top:4px}.orb-pd{font-size:12px;line-height:1.4;flex:1}
.orb-v{font-size:26px;font-family:'Playfair Display',serif;color:var(--oro2);margin-top:8px;line-height:1}.orb-vd{font-size:11.5px}
.orb-fl{align-self:center;color:var(--oro2);opacity:.6;font-size:18px}
.orb-tabla{margin-top:12px;font-size:13px}
.orb-tr{display:grid;grid-template-columns:1.3fr repeat(4,1fr);gap:10px;padding:10px 4px;border-top:1px solid var(--linea);align-items:center}
.orb-th{border-top:0;font-size:10.5px;letter-spacing:.16em;text-transform:uppercase;color:var(--hueso2)}
.orb-mini{display:block;margin-top:4px;background:none;border:1px solid var(--linea);color:var(--oro2);border-radius:20px;padding:2px 10px;font-size:11px;cursor:pointer}
.orb-cal{display:grid;grid-template-columns:repeat(7,1fr);gap:8px;margin-top:14px}
.orb-dia{background:rgba(255,255,255,.02);border:1px solid var(--linea);border-radius:12px;padding:10px 8px;min-height:120px;display:flex;flex-direction:column;gap:6px}
.orb-dc{display:flex;flex-direction:column;font-size:12px;margin-bottom:2px}.orb-dc b{text-transform:capitalize;font-weight:600}
.orb-ev{display:flex;gap:6px;align-items:center;text-align:left;background:rgba(0,0,0,.25);border:0;border-left:3px solid;border-radius:6px;padding:4px;color:inherit;font:inherit;font-size:11.5px;line-height:1.25;cursor:pointer}
.orb-ev img{width:20px;height:36px;object-fit:cover;border-radius:3px;flex:none}.orb-ev>span{display:flex;flex-direction:column;min-width:0}
.orb-ads{display:grid;grid-template-columns:repeat(3,1fr);gap:10px}
.orb-ad{position:relative;display:flex;gap:10px;align-items:center;border:1px solid var(--linea);border-radius:12px;padding:10px;cursor:pointer}
.orb-ad:hover{border-color:var(--oro2)}.orb-ad img,.orb-img0{width:52px;height:92px;object-fit:cover;border-radius:8px;flex:none;display:flex;align-items:center;justify-content:center}
.orb-rk{position:absolute;top:-8px;left:-8px;width:22px;height:22px;border-radius:50%;background:var(--oro2);color:#111;font-size:12px;font-weight:700;display:flex;align-items:center;justify-content:center}
.orb-at{font-size:13.5px;margin:2px 0 4px}.orb-an{display:flex;gap:10px;font-size:12px;margin-bottom:2px}
.orb-fila{cursor:pointer}.orb-rd{display:flex;gap:5px;flex-wrap:wrap;margin-top:5px}
.orb-chip{font-size:10.5px;padding:1px 8px;border-radius:20px;border:1px solid color-mix(in srgb,var(--c) 55%,transparent);color:color-mix(in srgb,var(--c) 75%,#fff)}
.orb-chip.va{opacity:.65}.orb-chip.err{border-color:#e08a7a;color:#e08a7a}
.orb-det{display:flex;gap:20px;align-items:flex-start}.orb-det>img{width:180px;aspect-ratio:9/16;object-fit:cover;border-radius:12px;flex:none}
.orb-tl{display:flex;gap:10px;align-items:flex-start;padding:5px 0;opacity:.55}.orb-tl.ok{opacity:1}
.orb-tl i{width:18px;height:18px;border-radius:50%;border:1.5px solid var(--oro2);flex:none;font-style:normal;font-size:11px;display:flex;align-items:center;justify-content:center;color:#111;margin-top:2px}
.orb-tl.ok i{background:var(--oro2)}.orb-tl b{font-size:13.5px;font-weight:500}
.orb-dr{display:grid;grid-template-columns:110px 1fr auto;gap:10px;align-items:center;padding:7px 0;border-top:1px solid var(--linea);font-size:13px}
.orb-nums{display:grid;grid-template-columns:repeat(3,1fr);gap:8px}.orb-nums div{display:flex;flex-direction:column;border:1px solid var(--linea);border-radius:10px;padding:8px 10px}
.orb-nums b{font-size:18px;color:var(--oro2);font-family:'Playfair Display',serif}.orb-nums span{font-size:11px}
@media(max-width:900px){.orb-pasos{flex-direction:column}.orb-fl{transform:rotate(90deg)}.orb-cal{grid-template-columns:1fr 1fr}.orb-ads{grid-template-columns:1fr}.orb-tr{grid-template-columns:1fr 1fr;font-size:12px}.orb-th{display:none}.orb-det{flex-direction:column}.orb-det>img{width:140px}#orb-kpi{grid-template-columns:1fr 1fr!important}}
`;
function orbConectar() {
  const m = modal(`<div class="eyebrow">Órbita</div><h3 style="margin:6px 0 10px">Conectar cuentas de Instagram</h3>
    <p class="muted" style="font-size:13.5px;margin:0 0 14px">Entrás con tu Facebook, marcás las páginas y sus Instagram, y aceptás. Nada más.</p>
    <button class="btn oro" id="orb-fb" style="width:100%;font-size:14px">Conectar con Facebook</button>
    <p class="tenue" style="font-size:12px;margin:10px 0 0">La cuenta de Instagram tiene que ser profesional y estar unida a su página de Facebook.</p>
    <details style="margin-top:18px"><summary class="muted" style="cursor:pointer;font-size:12.5px">Otra forma: pegar un token (avanzado)</summary><div style="margin-top:12px">
    <ol class="muted" style="font-size:13.5px;line-height:1.6;padding-left:18px;margin:0 0 14px">
      <li>La cuenta de Instagram tiene que ser <b>profesional</b> y estar <b>unida a su página de Facebook</b>.</li>
      <li>Abrí el <a href="https://developers.facebook.com/tools/explorer/" target="_blank" style="color:var(--oro2)">Explorador de la Graph API</a> y elegí tu app.</li>
      <li>Agregá los permisos <code>pages_show_list</code>, <code>pages_read_engagement</code>, <code>pages_manage_posts</code>, <code>business_management</code>, <code>instagram_basic</code>, <code>instagram_content_publish</code>, <code>instagram_manage_insights</code> e <code>instagram_manage_comments</code>.</li>
      <li>Tocá <b>Generate Access Token</b> y marcá <b>todas las páginas</b> que quieras sumar.</li>
      <li>Copiá el token y pegalo acá. Nosotros sacamos la llave de cada página: vos no ves ni guardás ninguna.</li></ol>
    <textarea class="campo" id="orb-tok" rows="3" style="width:100%;font-family:monospace;font-size:12px" placeholder="EAAB…"></textarea>
    <div id="orb-res" style="margin-top:12px"></div>
    <div class="fila" style="margin-top:14px;gap:10px"><button class="btn linea" id="orb-ir">Conectar con el token</button></div></div></details>
    <div class="fila" style="margin-top:16px"><button class="btn linea chico" data-cerrar>Cerrar</button></div>`, 620);
  m.querySelector('#orb-fb').onclick = async () => { const b = m.querySelector('#orb-fb'); b.disabled = true; b.textContent = 'Abriendo Facebook…';
    try { const r = await pb.send('/api/orbita/fb-inicio', { method: 'POST' }); if (!r.ok) throw new Error(r.motivo); location.href = r.url; }
    catch (e) { toast('No pude abrir Facebook: ' + (e?.response?.motivo || e.message)); b.disabled = false; b.textContent = 'Conectar con Facebook'; } };
  m.querySelector('#orb-ir').onclick = async () => {
    const b = m.querySelector('#orb-ir'), res = m.querySelector('#orb-res'), tok = m.querySelector('#orb-tok').value.trim();
    if (tok.length < 40) return toast('Pegá el token entero');
    b.disabled = true; b.textContent = 'Conectando…'; res.innerHTML = '';
    try {
      const r = await pb.send('/api/orbita/conectar', { method: 'POST', body: { token: tok } });
      m.querySelector('#orb-tok').value = '';
      if (!r.ok) { res.innerHTML = `<div style="color:#e08a7a;font-size:13px">${esc(r.motivo || 'No se pudo')}</div>`; }
      else {
        res.innerHTML = `<div style="font-size:13.5px">${r.cuentas.map(c => `<div>✓ @${esc(c.usuario)} ${c.nueva ? '<span class="tag ok">nueva</span>' : '<span class="tenue">(llave renovada)</span>'}</div>`).join('') || 'No encontré páginas con Instagram unido.'}
          ${(r.sin_instagram || []).length ? `<div class="tenue" style="margin-top:8px">Sin Instagram unido: ${r.sin_instagram.map(esc).join(', ')}</div>` : ''}</div>`;
        cargarOrbita();
      }
    } catch (e) { res.innerHTML = `<div style="color:#e08a7a;font-size:13px">${esc(e?.response?.motivo || e.message)}</div>`; }
    b.disabled = false; b.textContent = 'Conectar';
  };
}
async function orbResultadoFb() {
  try { const r = await pb.send('/api/orbita/fb-resultado', { method: 'GET' }); if (!r.hay) return; const x = r.res || {};
    modal(`<div class="eyebrow">Conexión con Facebook</div><h3 style="margin:6px 0 12px">${x.ok ? 'Listo' : 'No se pudo conectar'}</h3>
      ${x.ok ? `<div style="font-size:14px">${(x.cuentas || []).map(c => `<div style="margin-bottom:6px">✓ @${esc(c.usuario)} ${c.nueva ? '<span class="tag ok">nueva</span>' : '<span class="tenue">(llave renovada)</span>'}</div>`).join('') || 'No encontré páginas con Instagram unido.'}</div>
        ${(x.sin_instagram || []).length ? `<p class="tenue" style="font-size:12.5px;margin-top:10px">Páginas sin Instagram unido: ${x.sin_instagram.map(esc).join(', ')}</p>` : ''}`
      : `<p style="color:#e08a7a;font-size:14px">${esc(x.motivo || 'Error')}</p>`}<button class="btn linea chico" data-cerrar style="margin-top:14px">Cerrar</button>`, 480);
    if (x.ok) cargarOrbita(); } catch (e) {}
}
async function orbComprobar() {
  const b = $('#orb-comprobar'); if (b) { b.disabled = true; b.textContent = 'Comprobando…'; }
  try {
    const r = await pb.send('/api/orbita/comprobar', { method: 'GET' });
    modal(`<div class="eyebrow">Conexión con Meta</div><h3 style="margin:6px 0 12px">Estado de cada cuenta</h3>${(r.cuentas || []).map(c => `<div class="fila" style="gap:10px;margin-bottom:8px"><span style="color:${c.ok ? '#9fc79a' : '#e08a7a'}">${c.ok ? '●' : '●'}</span><b style="font-weight:500">@${esc(c.usuario)}</b><span class="muted" style="font-size:12.5px">${c.ok ? 'conectada' : esc(c.motivo || 'revisar')}</span></div>`).join('')}
      <p class="tenue" style="font-size:12px;margin-top:10px">Si alguna está en rojo, tocá «Conectar cuentas» y pegá un token nuevo.</p><button class="btn linea chico" data-cerrar style="margin-top:10px">Cerrar</button>`, 480);
  } catch (e) { toast('No pude comprobar: ' + (e?.response?.motivo || e.message)); }
  if (b) { b.disabled = false; b.textContent = 'Comprobar conexión'; }
}
function paginaBloqueada(id, promesa, items, proximamente) {
  const h = HERRAMIENTAS[id];
  return `<div class="card oro" style="padding:0;overflow:hidden"><div style="height:220px;background:${h.fondo};position:relative;border-bottom:1px solid var(--linea)">${proximamente ? '' : `<div class="candado" style="width:44px;height:44px;top:20px;right:20px">${ico('candado')}</div>`}
    <div style="position:absolute;left:32px;bottom:26px"><div class="eyebrow">Herramienta</div><h1 style="margin-top:6px">${h.tit}</h1></div></div>
    <div style="padding:28px 32px" class="grid g2"><div><h3>${promesa}</h3><div style="margin-top:14px">${items.map(i => `<div class="check"><i>✓</i><span>${i}</span></div>`).join('')}</div></div>
    <div>${proximamente ? `<div class="dato"><small>Estado</small><b>Muy pronto</b><div class="muted" style="font-size:12.5px">Ya está incluida en tu acceso. Te avisamos cuando abra.</div></div>`
      : `<div class="dato"><small>Acceso</small><b>Todavía no está en tu acceso</b><div class="muted" style="font-size:12.5px">Escribinos y te la habilitamos.</div></div>
    <div class="fila" style="margin-top:14px;flex-wrap:wrap"><a class="btn oro" target="_blank" href="${wa(WHATSAPP_SOPORTE, 'Hola, quiero acceso a ' + h.tit)}">Quiero acceso</a><button class="btn linea" data-go="camino">Ver membresías</button></div>`}</div></div></div>`;
}

/* ---------------- MENTORÍA ---------------- */
// Las 4 formas de trabajar con Alex. Beneficios: los define Alex (vacío = todavía no los pasó).
const OFERTAS = [
  { bloque: 'Mentoría', id: 'grupal', n: 'Mentoría Grupal', eye: 'En grupo', precio: 'USD 2.000', d: 'Crecé acompañado en grupo, con el método y la comunidad.', beneficios: [] },
  { bloque: 'Mentoría', id: 'hibrida', n: 'Mentoría Híbrida', eye: 'Grupo + acompañamiento personal', precio: 'USD 4.000', d: 'Lo mejor de la mentoría grupal, con acompañamiento personal.', beneficios: [], destacada: true },
  { bloque: 'Coaching 1 a 1', id: 'dwy', n: 'Coaching 1 a 1', titulo: 'Coaching <em>1 a 1</em>', eye: 'Done With You · lo hago con vos', precio: null, d: 'Trabajamos uno a uno sobre tu negocio, codo a codo. Mi acompañamiento más personal.', beneficios: [], badge: 'Lo más pro' },
  { bloque: 'Growth Operator', id: 'dfy', n: 'Growth Operator', eye: 'Te lo instalo y lo operamos juntos', precio: null, d: 'Te instalo el sistema y lo hacemos funcionar juntos.', beneficios: [] }
];
function tarjetaOferta(o) {
  const sinBen = !o.beneficios.length;
  return `<div class="card ${o.destacada ? 'oro' : ''}" style="display:flex;flex-direction:column;gap:10px;padding:26px">
    ${o.badge || o.destacada ? `<span class="tag oro" style="align-self:flex-start">${o.badge || 'La más completa'}</span>` : ''}
    <div class="eyebrow">${o.eye}</div><h2>${(o.titulo || o.n.replace(/(\S+)$/, '<em>$1</em>'))}</h2><p class="muted">${o.d}</p>
    ${o.beneficios.map(b => `<div class="check"><i>✓</i><span>${esc(b)}</span></div>`).join('')}
    ${sinBen && esAdmin() && !VER ? '<p class="tenue" style="font-size:12px;border:1px dashed var(--linea);border-radius:10px;padding:8px 12px">Solo lo ves vos: faltan los beneficios de esta opción.</p>' : ''}
    <div style="margin-top:auto;padding-top:10px">${o.precio ? `<div class="serif" style="font-size:34px;color:var(--oro2);line-height:1">${o.precio}</div>` : '<div class="tenue" style="font-size:13px">Valor según tu proyecto</div>'}
    <button class="btn ${o.destacada ? 'oro' : 'linea'}" style="width:100%;margin-top:14px" data-aplicar="${o.n}">${o.precio ? 'Quiero entrar' : 'Agendar una llamada'}</button></div></div>`;
}
let tabMent = 'todas';
const TABS_MENT = [['todas', 'Todas'], ['grupal', 'Grupal'], ['hibrida', 'Híbrida'], ['dwy', 'Coaching 1 a 1']];
function seccionOferta(o) {
  const sinBen = !o.beneficios.length;
  return `<div class="grid g12" style="align-items:start">
    <div class="card ${o.destacada ? 'oro' : ''}" style="padding:34px;position:relative;overflow:hidden">
      <div style="position:absolute;right:-60px;top:-60px;width:240px;height:240px;border-radius:50%;background:radial-gradient(circle,rgba(177,140,255,.18),transparent 70%)"></div>
      ${o.badge || o.destacada ? `<span class="tag oro">${o.badge || 'La más completa'}</span>` : ''}
      <div class="eyebrow" style="margin-top:12px">${o.bloque} · ${o.eye}</div>
      <h1 style="margin:10px 0">${(o.titulo || o.n.replace(/(\S+)$/, '<em>$1</em>'))}</h1>
      <p class="muted" style="font-size:15.5px;max-width:520px">${o.d}</p>
      <div class="sep"></div>
      ${o.precio ? `<div class="tenue" style="font-size:11px;letter-spacing:.2em;text-transform:uppercase">Inversión</div><div class="serif" style="font-size:44px;color:var(--oro2);line-height:1.1">${o.precio}</div>` : '<div class="tenue" style="font-size:11px;letter-spacing:.2em;text-transform:uppercase">Inversión</div><div class="serif" style="font-size:26px;color:var(--oro2)">Según tu proyecto</div>'}
      <button class="btn oro" style="margin-top:18px" data-aplicar="${o.n}">${o.precio ? 'Quiero entrar' : 'Agendar una llamada'}</button>
    </div>
    <div class="card"><div class="eyebrow">Qué incluye</div>
      ${sinBen ? `<p class="muted" style="margin-top:10px">${esAdmin() && !VER ? 'Solo lo ves vos: faltan los beneficios de esta opción.' : 'Te contamos todo el detalle en la llamada.'}</p>`
        : `<div style="margin-top:10px">${o.beneficios.map(b => `<div class="check"><i>✓</i><span>${esc(b)}</span></div>`).join('')}</div>`}
    </div></div>`;
}
function vOfertas() {
  const bloques = [...new Set(OFERTAS.filter(o => o.id !== 'dfy').map(o => o.bloque))];
  const tabs = `<div class="tabs">${TABS_MENT.map(t => `<button class="${tabMent === t[0] ? 'on' : ''}" data-tabm="${t[0]}">${t[1]}</button>`).join('')}</div>`;
  const of = OFERTAS.find(o => o.id === tabMent);
  return `<div class="eyebrow">Mentorías</div><h1 style="margin:6px 0 4px">Elegí cómo querés <em>crecer</em>.</h1>
    <p class="muted" style="max-width:640px">Tres formas de trabajar conmigo: en grupo, con acompañamiento personal o uno a uno. ¿Querés que te instale el sistema y lo hagamos funcionar juntos? Mirá <a href="#growth">Growth Operator</a>.</p>
    ${tabs}
    ${of ? seccionOferta(of) : bloques.map(b => `<div class="eyebrow" style="margin:8px 0 14px">${b}</div><div class="grid g2" style="margin-bottom:26px">${OFERTAS.filter(o => o.bloque === b).map(o => tarjetaOferta(o).replace('<button class="btn', `<button class="btn linea chico" style="width:100%;margin-top:10px" data-tabm="${o.id}">Ver detalle</button><button class="btn`)).join('')}</div>`).join('')}
    <p class="tenue" style="font-size:12.5px;margin-top:16px">Te respondemos en 24 h por WhatsApp. Cupos limitados por mes.</p>`;
}
function vGrowth() {
  const o = OFERTAS.find(x => x.id === 'dfy');
  return `<div class="eyebrow">Growth Operator</div><h1 style="margin:6px 0 4px">Te instalo el sistema y lo hacemos funcionar <em>juntos</em>.</h1>
    <p class="muted" style="max-width:640px;margin-bottom:22px">Pongo todo el sistema en tu negocio y lo hacemos andar codo a codo, como socios de crecimiento.</p>
    ${seccionOferta(o)}
    <p class="tenue" style="font-size:12.5px;margin-top:16px">Cupos muy limitados. Te respondemos en 24 h por WhatsApp.</p>`;
}
function vMentoria() {
  const fases = [['Diagnóstico', 'Tu mapa, tu marca y tus números de hoy.'], ['Marca', 'Mensaje, tono y estética propios.'], ['Sistema de contenido', 'Estudio de Edición + Órbita armados para vos.'], ['Oferta', 'Tu producto y tu embudo de venta.'], ['Escala', 'Anuncios, equipo y automatización.']];
  const fase = P().mentoria?.fase ?? 0;
  if (rango() < 4 || (esAdmin() && !VER)) return vOfertas();
  return `<div><div class="eyebrow">Tu mentoría</div><h1 style="margin:6px 0 4px">Tu <em>plan</em></h1><p class="muted">Fase ${fase + 1} de ${fases.length}: ${fases[fase][0]}</p></div>
  <div class="card" style="margin-top:22px"><div class="grid" style="grid-template-columns:repeat(5,1fr);gap:10px">${fases.map((f, i) => `<div style="text-align:center"><div style="height:6px;border-radius:6px;background:${i < fase ? 'var(--oroOsc)' : i === fase ? 'linear-gradient(90deg,var(--oro),var(--oro2))' : '#26241f'}"></div><div style="margin-top:10px;font-size:13px;${i === fase ? 'color:var(--oro2)' : i < fase ? '' : 'color:var(--tenue)'}">${i < fase ? '✓ ' : ''}${f[0]}</div></div>`).join('')}</div></div>
  <div class="grid g2" style="margin-top:18px">
    <div class="card oro"><div class="eyebrow">Tu próxima sesión</div><h3 style="margin:8px 0">${esc(P().mentoria?.proxima || 'La agendamos por WhatsApp')}</h3><a class="btn oro chico" style="margin-top:12px" target="_blank" href="${wa(WHATSAPP_SOPORTE, 'Hola, quiero agendar mi sesión de mentoría')}">Agendar por WhatsApp</a></div>
    <div class="card"><div class="eyebrow">Tus tareas de esta fase</div>${(P().mentoria?.tareas || ['Tu mentor te carga las tareas después de cada sesión.']).map(t => `<div class="check"><i>·</i><span>${esc(t)}</span></div>`).join('')}</div>
  </div>`;
}
function aplicarMentoria(opcion) {
  opcion = typeof opcion === 'string' ? opcion : 'la mentoría';
  const m = modal(`<div class="cab"><h3>${esc(opcion)}</h3><button class="btn linea chico" data-cerrar>Cerrar</button></div>
    <div class="campo"><label>¿Qué querés lograr en 90 días?</label><textarea rows="3" id="ap-1"></textarea></div>
    <div class="campo"><label>¿Cuánto facturás hoy por mes?</label><select id="ap-2">${['Todavía no vendo', 'Hasta USD 1.000', 'USD 1.000 – 5.000', 'USD 5.000 – 20.000', 'Más de USD 20.000'].map(o => `<option ${P().negocio?.factura === o ? 'selected' : ''}>${o}</option>`).join('')}</select></div>
    <div class="campo"><label>¿Podés invertir en tu crecimiento este mes?</label><select id="ap-3"><option>Sí, estoy listo</option><option>Sí, en cuotas</option><option>Todavía no</option></select></div>
    <button class="btn oro" style="width:100%" id="ap-ok">Enviar aplicación por WhatsApp</button>`);
  m.querySelector('#ap-ok').onclick = () => { const t = `Hola, quiero aplicar a ${opcion}.\n\nNombre: ${yo().name}\nObjetivo a 90 días: ${m.querySelector('#ap-1').value}\nFacturación: ${m.querySelector('#ap-2').value}\nInversión: ${m.querySelector('#ap-3').value}`; window.open(wa(WHATSAPP_SOPORTE, t), '_blank'); m.remove(); };
}

/* ---------------- CAMINO / INSIGNIAS ---------------- */
function vCamino() {
  const r = rango();
  const desbloquea = ['Lo que compraste, para siempre', 'Formación básica + directos', 'Toda la formación + Estudio de Edición', 'Órbita incluida', 'Mentoría 1 a 1 + plan propio', 'Círculo interno y alianzas'];
  return `<div class="eyebrow">Tu camino</div><h1 style="margin:6px 0 4px">De Destello a <em>Constelación</em></h1><p class="muted" style="margin-bottom:22px">Cada rango suma herramientas y acompañamiento. Lo que comprás suelto queda tuyo en cualquier rango.</p>
  <div class="grid g12"><div class="escalera">${RANGOS.map((x, i) => i).reverse().map(i => { const x = RANGOS[i]; return `<div class="peldano ${i === r ? 'aca' : i < r ? 'hecho' : ''}"><div class="fila" style="justify-content:space-between"><h3>${x.n}</h3>${i === r ? '<span class="tag oro">Estás acá</span>' : `<span class="tenue" style="font-size:11px;letter-spacing:.2em;text-transform:uppercase">${x.precio}</span>`}</div><p class="muted" style="font-size:13px">${x.d}</p><p style="font-size:12.5px;margin-top:6px;color:var(--oro)">→ ${desbloquea[i]}</p></div>`; }).join('')}</div>
  <div class="card oro" style="align-self:start;position:sticky;top:20px">${r < 5 ? `<div class="eyebrow">Tu siguiente paso</div><h2 style="margin:8px 0">${RANGOS[r + 1].n}</h2><p class="muted">${RANGOS[r + 1].d}</p><div class="sep"></div><div class="check"><i>✓</i><span>${desbloquea[r + 1]}</span></div>
    ${r + 1 >= 4 ? '<button class="btn oro" style="width:100%;margin-top:16px" id="aplicar">Aplicar</button>' : `<a class="btn oro" style="width:100%;margin-top:16px" target="_blank" href="${wa(WHATSAPP_SOPORTE, 'Hola, quiero subir a ' + RANGOS[r + 1].n + ' en SINAPSIS')}">Subir a ${RANGOS[r + 1].n}</a>`}` : '<h2>Llegaste a la cima</h2>'}</div></div>`;
}
function vInsignias() {
  const S = stats();
  return `<div class="eyebrow">Insignias</div><h1 style="margin:6px 0 4px">Tus logros <em>reales</em></h1><p class="muted" style="margin-bottom:12px">Se ganan con resultados: clases, cursos, videos publicados, vistas y ventas.</p>
  ${INSIGNIAS.map(f => `<div class="eyebrow" style="margin:26px 0 12px">${f.fam}</div><div class="grid" style="grid-template-columns:repeat(auto-fill,minmax(170px,1fr))">${f.items.map(([n, k, meta]) => { const v = S[k], ok = v >= meta, pct = Math.min(100, Math.round(v / meta * 100)); return `<div class="card insignia"><div class="medalla ${ok ? 'si' : 'no'}">${ok ? '✦' : pct + '%'}</div><b style="font-weight:500">${n}</b><div class="tenue" style="font-size:11.5px;margin:4px 0 8px">${ok ? 'Ganada' : (k === 'vistas' ? fmt(v) : v) + ' de ' + (k === 'vistas' ? fmt(meta) : meta)}</div>${ok ? '' : `<div class="barra"><i style="width:${pct}%"></i></div>`}</div>`; }).join('')}</div>`).join('')}`;
}

/* ---------------- PERFIL ---------------- */
let tabPerfil = 'ficha';
function vPerfil() {
  const c = carta(), r = RANGOS[rango()], neg = P().negocio || {};
  const tabs = `<div class="tabs">${[['ficha', 'Ficha'], ['progreso', 'Progreso'], ['acceso', 'Mi acceso'], ['cuenta', 'Cuenta']].map(x => `<button class="${tabPerfil === x[0] ? 'on' : ''}" data-tabp="${x[0]}">${x[1]}</button>`).join('')}</div>`;
  let cu = '';
  if (tabPerfil === 'ficha') cu = `<div class="grid g12"><div class="card oro ficha"><div class="avatar" style="width:96px;height:96px;font-size:44px;margin:0 auto 14px">${esc((yo().name || 'A')[0])}</div><h2>${esc(yo().name || '')}</h2><div class="tags"><span class="tag oro">${r.n}</span>${c ? `<span class="tag">${c.dh.tipo} ${c.dh.perfil}</span>` : ''}</div>
      <p class="tenue" style="font-size:12px">Miembro desde ${new Date(yo().created || Date.now()).toLocaleDateString('es-AR', { month: 'long', year: 'numeric' })}</p>
      <div class="campo" style="margin-top:16px;text-align:left"><label>Tu foco de ahora</label><input id="foco-ahora" value="${esc(P().focoAhora || '')}" placeholder="Ej: publicar 1 reel por día durante noviembre"></div></div>
      <div class="card"><div class="eyebrow">Tu proyecto</div><div class="datos-carta" style="margin-top:12px">
        <div class="dato"><small>Qué hacés</small><b style="font-size:17px">${esc([].concat(neg.modelo || []).join(', ') || '—')}</b></div><div class="dato"><small>Facturación</small><b style="font-size:19px">${esc(neg.factura || '—')}</b></div>
        <div class="dato"><small>Publicás</small><b style="font-size:19px">${esc(neg.publica || '—')}</b></div><div class="dato"><small>Tu perfil</small><b style="font-size:17px">${esc([].concat(neg.clase || []).join(', ') || '—')}</b></div></div>
        <p class="muted" style="margin-top:14px;font-size:13px">Te frena: ${esc((neg.retos || []).join(', ') || '—')}</p></div></div>`;
  if (tabPerfil === 'progreso') {
    const S = stats(), mejoras = [], ret = neg.retos || [];
    if (ret.includes('Editar me lleva horas')) mejoras.push(['Dejá de editar a mano', 'Pasá tus próximos videos por Estudio de Edición en formato corte limpio.', 'estudio']);
    if (ret.includes('No sé qué publicar')) mejoras.push(['Banco de ideas', 'Elegí 7 ganchos para esta semana y grabalos en tanda.', 'biblioteca']);
    if (ret.includes('No soy constante')) mejoras.push(['Constancia sin fuerza de voluntad', 'Grabá en tanda un día por semana y programá todo.', 'biblioteca']);
    if (ret.includes('No vendo con mi contenido')) mejoras.push(['Contenido que vende', 'Sumá un llamado a la acción claro al final de cada video.', 'biblioteca']);
    if (c) mejoras.push([`Crear como ${c.dh.tipo}`, TX.tipos[c.dh.tipo].contenido, 'carta']);
    cu = `<div class="grid" style="grid-template-columns:repeat(4,1fr)">${[['Clases vistas', S.clases], ['Cursos completos', S.cursos], ['Videos publicados', S.videos], ['Ventas', S.ventas]].map(k => `<div class="card kpi"><div class="tenue" style="font-size:10.5px;letter-spacing:.2em;text-transform:uppercase">${k[0]}</div><div class="v">${k[1]}</div></div>`).join('')}</div>
      <div class="grid g2" style="margin-top:18px"><div class="card"><div class="eyebrow">Qué podés mejorar</div>${mejoras.map(m => `<button class="lista-item" style="margin-top:10px" data-go="${m[2]}"><div class="ico">${ico('chispa')}</div><div><b style="font-weight:500">${m[0]}</b><div class="muted" style="font-size:12.5px">${m[1]}</div></div><span class="flecha">›</span></button>`).join('') || '<p class="muted" style="margin-top:10px">Completá tu proyecto para ver recomendaciones.</p>'}</div>
      <div class="card"><div class="eyebrow">Tus números</div><p class="muted" style="font-size:13px;margin:8px 0 12px">Cargalos una vez por semana para ver tu crecimiento.</p>
        <div class="grid g3" style="gap:10px"><div class="campo"><label>Videos</label><input type="number" min="0" id="st-videos" value="${S.videos}"></div><div class="campo"><label>Vistas</label><input type="number" min="0" id="st-vistas" value="${S.vistas}"></div><div class="campo"><label>Ventas</label><input type="number" min="0" id="st-ventas" value="${S.ventas}"></div></div>
        <button class="btn oro chico" id="st-ok">Guardar mis números</button></div></div>`;
  }
  if (tabPerfil === 'acceso') {
    const mios = D.cursos.filter(x => misCursos().includes(x.id));
    cu = `<div class="grid g3"><div class="card oro"><div class="eyebrow">Tu acceso ahora</div><h2 style="margin:8px 0">${r.n}</h2><p class="muted" style="font-size:13px">${r.d}</p></div>
      <div class="card"><div class="eyebrow">Tuyo para siempre</div>${mios.map(p => `<div class="check"><i>✓</i><span>${esc(p.titulo)}</span></div>`).join('') || '<p class="muted" style="margin-top:8px">Nada comprado suelto todavía.</p>'}</div>
      <div class="card"><div class="eyebrow">Depende de tu membresía</div>${['Directos mensuales', 'Formación completa', 'Comunidad', 'Órbita (plan anual)'].map(x => `<div class="check"><i>·</i><span>${x}</span></div>`).join('')}</div></div>
      <div class="card" style="margin-top:18px"><div class="eyebrow">¿Cambios en tu pago?</div><p class="muted" style="margin:8px 0 12px">Cambiar tarjeta, pausar o dar de baja.</p><a class="btn linea chico" target="_blank" href="${wa(WHATSAPP_SOPORTE, 'Hola, necesito un cambio en mi pago de SINAPSIS')}">Escribir por WhatsApp</a></div>`;
  }
  if (tabPerfil === 'cuenta') {
    const n = P().nacimiento || {};
    cu = `<div class="grid g2"><div class="card"><div class="eyebrow">Cambiar contraseña</div>
      <div class="campo" style="margin-top:12px"><label>Contraseña actual</label><input type="password" id="pw-0" autocomplete="current-password"></div>
      <div class="campo"><label>Nueva contraseña</label><input type="password" id="pw-1" autocomplete="new-password" placeholder="Mínimo 8 caracteres"></div>
      <button class="btn oro chico" id="pw-ok">Cambiar contraseña</button></div>
      <div class="card"><div class="eyebrow">Datos de nacimiento</div><p class="muted" style="margin:10px 0">${esc(n.fecha || '—')} · ${n.horaConocida ? esc(n.hora) : 'hora desconocida'} · ${esc(n.lugar || '—')}</p><button class="btn linea chico" id="rehacer">Corregir y recalcular mi mapa</button>
      <div class="sep"></div><p class="tenue" style="font-size:12.5px;margin-bottom:10px">${esc(yo().email)}</p><button class="btn linea chico" id="salir">${ico('salir', 'style="width:14px;height:14px;stroke:currentColor;fill:none"')} Cerrar sesión</button></div></div>`;
  }
  return `<div class="eyebrow">Tu perfil</div><h1 style="margin:6px 0 0">${esc(yo().name || '')}</h1>${tabs}${cu}`;
}

/* ---------------- ADMIN ---------------- */
let tabAdmin = 'cursos';
function vAdmin(sub) {
  if (!esAdmin() || VER) return '<div class="card">Solo para administradores.' + (esAdmin() ? ' Estás viendo la app como alumno: volvé a «Yo (admin, veo todo)» arriba a la derecha.' : '') + '</div>';
  if (sub) return vAdminCurso(sub);
  const tabs = `<div class="tabs">${[['cursos', 'Cursos y clases'], ['alumnos', 'Alumnos' + (PENDIENTES ? ' (' + PENDIENTES + ' por aprobar)' : '')], ['invitaciones', 'Links de invitación']].map(x => `<button class="${tabAdmin === x[0] ? 'on' : ''}" data-taba="${x[0]}">${x[1]}</button>`).join('')}</div>`;
  const mas = ico('mas', 'style="width:15px;height:15px;stroke:currentColor;fill:none;stroke-width:2.5"');
  if (tabAdmin === 'cursos') return `<div class="fila" style="justify-content:space-between;flex-wrap:wrap;gap:10px"><div><div class="eyebrow">Administración</div><h1 style="margin:6px 0 0">Tu <em>formación</em></h1></div><button class="btn oro" id="nuevo-curso">${mas} Nuevo curso</button></div>${tabs}
    ${D.cursos.length ? D.cursos.map((c, i) => `<div class="lista-item" style="margin-bottom:10px;padding:12px;flex-wrap:wrap"><div style="width:110px;height:62px;border-radius:10px;flex:none;background:${fondoCurso(c, i)};border:1px solid var(--linea)"></div>
      <div style="flex:1;min-width:180px"><b style="font-weight:600">${esc(c.titulo)}</b><div class="tenue" style="font-size:12px">${esc(c.tipo || '')} · ${D.clases.filter(x => x.curso === c.id).length} clases · ${c.gratis ? 'Gratis para todos' : 'Desde ' + RANGOS[c.rango_min || 0].n}${c.precio ? ' · USD ' + c.precio : ''}</div></div>
      <span class="tag ${c.publicado ? 'ok' : ''}">${c.publicado ? 'Publicado' : 'Borrador'}</span>
      <div class="fila" style="gap:4px"><button class="icono-btn" title="Subir" data-mover="${c.id}" data-dir="-1">${ico('arriba')}</button><button class="icono-btn" title="Bajar" data-mover="${c.id}" data-dir="1">${ico('abajo')}</button></div>
      <button class="btn oro chico" data-go="admin/${c.id}">Editar y cargar clases</button></div>`).join('') : '<div class="card" style="text-align:center;padding:40px"><h3>Todavía no hay cursos</h3><p class="muted">Creá el primero y cargale las clases.</p></div>'}`;
  if (tabAdmin === 'invitaciones') return `<div class="fila" style="justify-content:space-between;flex-wrap:wrap;gap:10px"><div><div class="eyebrow">Administración</div><h1 style="margin:6px 0 0">Links de <em>invitación</em></h1></div><button class="btn oro" id="nueva-inv">${mas} Crear link</button></div>${tabs}
    <p class="muted" style="margin-bottom:14px">Mandás el link al grupo y cada uno se registra solo, sin pagar. Si el link pide aprobación, nadie entra hasta que vos lo apruebes.</p><div id="inv-lista"><p class="muted">Cargando…</p></div>`;
  return `<div class="fila" style="justify-content:space-between;flex-wrap:wrap;gap:10px"><div><div class="eyebrow">Administración</div><h1 style="margin:6px 0 0">Tus <em>alumnos</em></h1></div><button class="btn oro" id="nuevo-alumno">${mas} Dar acceso a un alumno</button></div>${tabs}
    <input id="al-q" placeholder="Buscar por nombre o correo…" style="max-width:420px;margin-bottom:14px"><div id="al-lista"><p class="muted">Cargando…</p></div>`;
}
function vAdminCurso(id) {
  const c = D.cursos.find(x => x.id === id);
  if (!c) return '<div class="card">Curso no encontrado. <button class="btn linea chico" data-go="admin">Volver</button></div>';
  const cl = D.clases.filter(x => x.curso === id);
  const mas = ico('mas', 'style="width:13px;height:13px;stroke:currentColor;fill:none;stroke-width:2.5"');
  return `<button class="btn linea chico" data-go="admin" style="margin-bottom:14px">← Todos los cursos</button>
  <div class="fila" style="justify-content:space-between;flex-wrap:wrap;gap:10px"><div><div class="eyebrow">Editando curso</div><h1 style="margin:6px 0 0">${esc(c.titulo)}</h1></div>
    <div class="fila" style="flex-wrap:wrap"><button class="btn linea chico" data-go="curso/${c.id}">Ver como alumno</button><button class="btn linea chico" id="editar-curso">Datos del curso</button><button class="btn oro chico" id="pub-curso">${c.publicado ? 'Pasar a borrador' : 'Publicar curso'}</button></div></div>
  <div class="grid g12" style="margin-top:22px;align-items:start">
    <div class="card" style="padding:0;overflow:hidden"><div style="height:180px;background:${fondoCurso(c)};border-bottom:1px solid var(--linea)"></div><div style="padding:18px">
      <p class="muted">${esc(c.subtitulo || 'Sin subtítulo')}</p><div class="sep"></div>
      <div class="datos-carta"><div class="dato"><small>Acceso</small><b style="font-size:17px">${c.gratis ? 'Gratis' : 'Desde ' + RANGOS[c.rango_min || 0].n}</b></div><div class="dato"><small>Precio suelto</small><b style="font-size:17px">${c.precio ? 'USD ' + c.precio : '—'}</b></div></div>
      <button class="btn linea chico" style="margin-top:14px;color:#d27a62;border-color:#5a2e22" id="borrar-curso">Borrar curso</button></div></div>
    <div class="card"><div class="cab"><div class="eyebrow">Clases (${cl.length})</div><button class="btn oro chico" id="nueva-clase">${mas} Agregar clase</button></div>
      ${cl.length ? cl.map((x, k) => `<div class="lista-item" style="margin-bottom:8px;padding:10px 12px;flex-wrap:wrap"><div class="ico" style="width:32px;height:32px">${k + 1}</div>
        <div style="flex:1;min-width:160px"><div style="font-size:14px">${esc(x.titulo)}</div><div class="tenue" style="font-size:11.5px">${x.video ? '🎬 Video subido' : x.video_url ? '🔗 Link' : '⚠️ Sin video'}${x.duracion ? ' · ' + esc(x.duracion) : ''}${(x.recursos || []).length ? ' · 📎 ' + x.recursos.length : ''}</div></div>
        <span class="tag ${x.publicado ? 'ok' : ''}" style="cursor:pointer" title="Tocá para cambiar" data-pubclase="${x.id}">${x.publicado ? 'Publicada' : 'Borrador'}</span>
        <div class="fila" style="gap:4px"><button class="icono-btn" data-moverc="${x.id}" data-dir="-1">${ico('arriba')}</button><button class="icono-btn" data-moverc="${x.id}" data-dir="1">${ico('abajo')}</button></div>
        <button class="btn linea chico" data-editclase="${x.id}">Editar</button></div>`).join('') : '<p class="muted">Agregá la primera clase: subí el video o pegá un link de YouTube, Vimeo, Drive o Loom.</p>'}
    </div></div>`;
}
function formCurso(c) {
  c = c || { tipo: 'Formación', rango_min: 0, publicado: false };
  const m = modal(`<div class="cab"><h3>${c.id ? 'Datos del curso' : 'Nuevo <em>curso</em>'}</h3><button class="btn linea chico" data-cerrar>Cerrar</button></div>
    <form id="fc"><div class="campo"><label>Título</label><input name="titulo" required value="${esc(c.titulo || '')}" placeholder="Ej: Estudio de Edición"></div>
    <div class="campo"><label>Subtítulo</label><input name="subtitulo" value="${esc(c.subtitulo || '')}" placeholder="Una línea que diga qué logra"></div>
    <div class="campo"><label>Descripción</label><textarea name="descripcion" rows="3">${esc(c.descripcion || '')}</textarea></div>
    <div class="campo"><label>Qué incluye (uno por renglón · lo ve quien no tiene acceso)</label><textarea name="incluye" rows="3">${esc(c.incluye || '')}</textarea></div>
    <div class="grid g2" style="gap:12px"><div class="campo"><label>Tipo</label><select name="tipo">${['Formación', 'Herramienta', 'Ruta', 'Plantilla', 'Clase en vivo'].map(t => `<option ${c.tipo === t ? 'selected' : ''}>${t}</option>`).join('')}</select></div>
      <div class="campo"><label>Incluido desde el rango</label><select name="rango_min">${RANGOS.map((r, i) => `<option value="${i}" ${(c.rango_min || 0) === i ? 'selected' : ''}>${r.n}</option>`).join('')}</select></div></div>
    <div class="grid g2" style="gap:12px"><div class="campo"><label>Precio suelto (USD, opcional)</label><input name="precio" type="number" min="0" step="0.01" value="${c.precio || ''}"></div>
      <div class="campo"><label>Portada (imagen 16:9)</label><input name="portada" type="file" accept="image/*"></div></div>
    <label class="fila" style="margin:4px 0 8px;cursor:pointer"><input type="checkbox" name="gratis" style="width:auto" ${c.gratis ? 'checked' : ''}> Gratis para todos los alumnos</label>
    <label class="fila" style="margin:0 0 14px;cursor:pointer"><input type="checkbox" name="publicado" style="width:auto" ${c.publicado ? 'checked' : ''}> Publicado (si no, solo lo ves vos)</label>
    <button class="btn oro" style="width:100%" id="fc-ok">${c.id ? 'Guardar cambios' : 'Crear curso'}</button></form>`, 620);
  m.querySelector('#fc').onsubmit = async e => {
    e.preventDefault(); const f = e.target, fd = new FormData();
    ['titulo', 'subtitulo', 'descripcion', 'incluye', 'tipo', 'rango_min'].forEach(k => fd.append(k, f[k].value));
    fd.append('precio', f.precio.value || 0); fd.append('gratis', f.gratis.checked); fd.append('publicado', f.publicado.checked);
    if (f.portada.files[0]) fd.append('portada', f.portada.files[0]);
    if (!c.id) fd.append('orden', D.cursos.length + 1);
    m.querySelector('#fc-ok').disabled = true;
    try { const r = c.id ? await pb.collection('cursos').update(c.id, fd) : await pb.collection('cursos').create(fd); await cargar(); m.remove(); toast(c.id ? 'Guardado' : 'Curso creado'); if (location.hash === '#admin/' + r.id) render(); else ir('admin/' + r.id); }
    catch (err) { toast('Error: ' + err.message); m.querySelector('#fc-ok').disabled = false; }
  };
}
function formClase(cursoId, x) {
  x = x || { publicado: true };
  const m = modal(`<div class="cab"><h3>${x.id ? 'Editar clase' : 'Nueva <em>clase</em>'}</h3><button class="btn linea chico" data-cerrar>Cerrar</button></div>
    <form id="fk"><div class="campo"><label>Título</label><input name="titulo" required value="${esc(x.titulo || '')}" placeholder="Ej: Conectá tu Claude al Estudio"></div>
    <div class="campo"><label>Descripción (opcional)</label><textarea name="descripcion" rows="3">${esc(x.descripcion || '')}</textarea></div>
    <div class="campo"><label>Video ${x.video ? '(ya hay uno: subí otro solo para reemplazarlo)' : ''}</label><input name="video" type="file" accept="video/*"></div>
    <div class="campo"><label>…o link (YouTube, Vimeo, Drive, Loom)</label><input name="video_url" value="${esc(x.video_url || '')}" placeholder="https://"></div>
    <div class="grid g2" style="gap:12px"><div class="campo"><label>Duración</label><input name="duracion" value="${esc(x.duracion || '')}" placeholder="Se completa sola al elegir el video"></div>
      <div class="campo"><label>Materiales (PDF, plantillas…)</label><input name="recursos" type="file" multiple></div></div>
    <label class="fila" style="margin:4px 0 14px;cursor:pointer"><input type="checkbox" name="publicado" style="width:auto" ${x.publicado ? 'checked' : ''}> Publicada</label>
    <div id="fk-prog" style="display:none;margin-bottom:12px"><div class="fila" style="justify-content:space-between;font-size:12.5px"><span>Subiendo… no cierres esta ventana</span><span id="fk-pct">0%</span></div><div class="barra" style="margin-top:6px"><i id="fk-bar" style="width:0%"></i></div></div>
    <div class="fila"><button class="btn oro" style="flex:1" id="fk-ok">${x.id ? 'Guardar' : 'Agregar clase'}</button>${x.id ? '<button type="button" class="btn linea" id="fk-del" style="color:#d27a62;border-color:#5a2e22">Borrar</button>' : ''}</div></form>`, 620);
  const f = m.querySelector('#fk');
  f.video.onchange = () => { const file = f.video.files[0]; if (!file || f.duracion.value) return; const v = document.createElement('video'); v.preload = 'metadata'; v.onloadedmetadata = () => { const s = Math.round(v.duration); f.duracion.value = s >= 60 ? Math.round(s / 60) + ' min' : s + ' s'; URL.revokeObjectURL(v.src); }; v.src = URL.createObjectURL(file); };
  if (x.id) m.querySelector('#fk-del').onclick = async () => { if (!confirm('¿Borrar esta clase?')) return; await pb.collection('clases').delete(x.id); await cargar(); m.remove(); render(); toast('Clase borrada'); };
  f.onsubmit = e => {
    e.preventDefault(); const fd = new FormData();
    fd.append('curso', cursoId); ['titulo', 'descripcion', 'video_url', 'duracion'].forEach(k => fd.append(k, f[k].value)); fd.append('publicado', f.publicado.checked);
    if (f.video.files[0]) fd.append('video', f.video.files[0]);
    [...f.recursos.files].forEach(r => fd.append(x.id ? 'recursos+' : 'recursos', r));
    if (!x.id) fd.append('orden', D.clases.filter(y => y.curso === cursoId).length + 1);
    const xhr = new XMLHttpRequest();
    xhr.open(x.id ? 'PATCH' : 'POST', `${SERVIDOR}/api/collections/clases/records${x.id ? '/' + x.id : ''}`);
    xhr.setRequestHeader('Authorization', pb.authStore.token);
    m.querySelector('#fk-prog').style.display = 'block'; m.querySelector('#fk-ok').disabled = true;
    xhr.upload.onprogress = ev => { if (ev.lengthComputable) { const p = Math.round(ev.loaded / ev.total * 100); m.querySelector('#fk-pct').textContent = p + '%'; m.querySelector('#fk-bar').style.width = p + '%'; } };
    xhr.onload = async () => { if (xhr.status < 300) { await cargar(); m.remove(); render(); toast('Clase guardada'); } else { toast('Error al subir: ' + xhr.responseText.slice(0, 160)); m.querySelector('#fk-ok').disabled = false; } };
    xhr.onerror = () => { toast('Se cortó la subida. Probá de nuevo.'); m.querySelector('#fk-ok').disabled = false; };
    xhr.send(fd);
  };
}
async function moverOrden(col, lista, id, dir) {
  const i = lista.findIndex(x => x.id === id), j = i + dir; if (i < 0 || j < 0 || j >= lista.length) return;
  const nueva = lista.slice(); [nueva[i], nueva[j]] = [nueva[j], nueva[i]];
  await Promise.all(nueva.map((x, k) => x.orden !== k + 1 ? pb.collection(col).update(x.id, { orden: k + 1 }) : null));
  await cargar(); render();
}
let ALUMNOS = [], PENDIENTES = 0, INVS = [];
async function cargarInvitaciones() { INVS = await pb.collection('invitaciones').getFullList({ sort: '-created' }); pintarInvitaciones(); }
const linkInv = i => `${SERVIDOR}/#unirme/${i.codigo}`;
function pintarInvitaciones() {
  const el = $('#inv-lista'); if (!el) return;
  el.innerHTML = INVS.length ? INVS.map(i => `<div class="card" style="margin-bottom:12px;padding:18px"><div class="fila" style="justify-content:space-between;flex-wrap:wrap;gap:10px">
    <div style="min-width:200px;flex:1"><b class="serif" style="font-size:20px">${esc(i.nombre)}</b><div class="tenue" style="font-size:12px;margin-top:2px">Rango ${RANGOS[i.rango || 0].n}${(i.cursos || []).length ? ' + ' + i.cursos.length + ' curso(s)' : ''} · ${i.usos || 0}${i.usos_max ? ' de ' + i.usos_max : ''} registros · ${i.aprobacion ? 'con tu aprobación' : 'entran directo'}</div></div>
    <span class="tag ${i.activa ? 'ok' : ''}" style="cursor:pointer" data-invact="${i.id}" title="Tocá para activar o desactivar">${i.activa ? 'Activo' : 'Desactivado'}</span></div>
    <div class="codigo" style="margin-top:12px">${esc(linkInv(i))}<button class="btn linea chico copiar" data-invcp="${i.id}">Copiar link</button></div>
    <button class="btn linea chico" style="margin-top:10px" data-invwa="${i.id}">Copiar mensaje para WhatsApp</button></div>`).join('') : '<p class="muted">Todavía no creaste ningún link.</p>';
  el.querySelectorAll('[data-invcp]').forEach(b => b.onclick = () => copiar(linkInv(INVS.find(x => x.id === b.dataset.invcp))));
  el.querySelectorAll('[data-invwa]').forEach(b => b.onclick = () => { const i = INVS.find(x => x.id === b.dataset.invwa); copiar(`🧠 Ya pueden entrar a SINAPSIS, el centro de la mentoría.\n\nRegistrate acá con tu correo y una contraseña:\n${linkInv(i)}\n\n${i.aprobacion ? 'Cuando apruebe tu registro te llega un mail y ya entrás.' : 'Entrás apenas creás tu cuenta.'}`); });
  el.querySelectorAll('[data-invact]').forEach(b => b.onclick = async () => { const i = INVS.find(x => x.id === b.dataset.invact); await pb.collection('invitaciones').update(i.id, { activa: !i.activa }); cargarInvitaciones(); });
}
function formInvitacion() {
  const m = modal(`<div class="cab"><h3>Nuevo link de <em>invitación</em></h3><button class="btn linea chico" data-cerrar>Cerrar</button></div>
    <form id="fi"><div class="campo"><label>Nombre (lo ve el alumno)</label><input name="nombre" required placeholder="Ej: Mentoría Grupal · noviembre"></div>
    <div class="campo"><label>Rango que reciben al aprobarse</label><select name="rango">${RANGOS.map((r, i) => `<option value="${i}" ${i === 4 ? 'selected' : ''}>${r.n} · ${r.precio}</option>`).join('')}</select></div>
    <div class="campo"><label>Cursos sueltos que reciben (opcional)</label><div class="opciones" id="fi-cursos">${D.cursos.map(c => `<button type="button" data-c="${c.id}">${esc(c.titulo)}</button>`).join('')}</div></div>
    <div class="campo"><label>Cupo máximo de registros (0 = sin límite)</label><input name="usos_max" type="number" min="0" value="0"></div>
    <label class="fila" style="margin:4px 0 14px;cursor:pointer"><input type="checkbox" name="aprobacion" style="width:auto" checked> Cada registro necesita mi aprobación</label>
    <button class="btn oro" style="width:100%" id="fi-ok">Crear link</button></form>`, 600);
  m.querySelectorAll('#fi-cursos button').forEach(b => b.onclick = () => b.classList.toggle('on'));
  m.querySelector('#fi').onsubmit = async e => {
    e.preventDefault(); const f = e.target; m.querySelector('#fi-ok').disabled = true;
    try {
      await pb.collection('invitaciones').create({ codigo: claveNueva() + claveNueva().slice(0, 4), nombre: f.nombre.value.trim(), rango: +f.rango.value, cursos: [...m.querySelectorAll('#fi-cursos button.on')].map(b => b.dataset.c), usos_max: +f.usos_max.value || 0, usos: 0, activa: true, aprobacion: f.aprobacion.checked });
      m.remove(); toast('Link creado'); cargarInvitaciones();
    } catch (err) { toast('Error: ' + err.message); m.querySelector('#fi-ok').disabled = false; }
  };
}
async function cargarAlumnos() { ALUMNOS = await pb.collection('users').getFullList({ sort: '-created' }); PENDIENTES = ALUMNOS.filter(u => u.pendiente).length; pintarAlumnos(); }
function pintarAlumnos() {
  const el = $('#al-lista'); if (!el) return; const q = ($('#al-q')?.value || '').toLowerCase();
  const pend = ALUMNOS.filter(u => u.pendiente);
  const htmlPend = pend.length ? `<div class="card oro" style="margin-bottom:16px"><div class="eyebrow">Por aprobar (${pend.length})</div>${pend.map(u => `<div class="lista-item" style="margin-top:10px;flex-wrap:wrap"><div class="avatar">${esc((u.name || u.email)[0].toUpperCase())}</div><div style="flex:1;min-width:180px"><b style="font-weight:600">${esc(u.name || '')}</b><div class="tenue" style="font-size:12px">${esc(u.email)}${u.whatsapp ? ' · ' + esc(u.whatsapp) : ''} · se registró el ${new Date(u.created).toLocaleDateString('es-AR')}</div></div><button class="btn oro chico" data-aprobar="${u.id}">Aprobar</button><button class="btn linea chico" data-rechazar="${u.id}">Rechazar</button></div>`).join('')}</div>` : '';
  const l = ALUMNOS.filter(u => !u.pendiente && ((u.name || '') + ' ' + u.email).toLowerCase().includes(q));
  el.innerHTML = htmlPend + (l.length ? l.map(u => `<div class="lista-item" style="margin-bottom:8px;flex-wrap:wrap"><div class="avatar">${esc((u.name || u.email)[0].toUpperCase())}</div>
    <div style="flex:1;min-width:180px"><b style="font-weight:600">${esc(u.name || '(sin nombre)')}</b>${u.es_admin ? ' <span class="tag oro">Admin</span>' : ''}<div class="tenue" style="font-size:12px">${esc(u.email)}${u.whatsapp ? ' · ' + esc(u.whatsapp) : ''} · ${(u.perfil && u.perfil.onboarding) ? 'ya entró' : 'todavía no entró'}</div></div>
    <span class="tag">${RANGOS[u.rango || 0].n}${(u.cursos || []).length ? ' + ' + u.cursos.length + ' curso' + (u.cursos.length > 1 ? 's' : '') : ''}</span>
    <button class="btn linea chico" data-alumno="${u.id}">Editar</button></div>`).join('') : '<p class="muted">No hay alumnos todavía.</p>');
  el.querySelectorAll('[data-aprobar],[data-rechazar]').forEach(b => b.onclick = async () => { const ok = !!b.dataset.aprobar, id = b.dataset.aprobar || b.dataset.rechazar; if (!ok && !confirm('¿Rechazar este registro? Se borra la cuenta.')) return; b.disabled = true; try { await pb.send('/api/sinapsis/aprobar/' + id, { method: 'POST', body: { aprobar: ok } }); toast(ok ? 'Aprobado: le llegó un mail avisándole' : 'Registro rechazado'); cargarAlumnos(); } catch (e) { toast('Error: ' + (e?.response?.motivo || e.message)); b.disabled = false; } });
  el.querySelectorAll('[data-alumno]').forEach(b => b.onclick = () => formAlumno(ALUMNOS.find(u => u.id === b.dataset.alumno)));
}
function mensajeAcceso(nombre, email, clave) {
  return `¡Hola ${(nombre || '').split(' ')[0]}! 🧠 Ya tenés tu acceso a SINAPSIS.\n\nEntrá acá: ${SERVIDOR}\nCorreo: ${email}\nContraseña: ${clave}\n\nAl entrar te pide tu fecha, hora y lugar de nacimiento para armar tu mapa personal. Después podés cambiar la contraseña desde tu perfil.`;
}
function formAlumno(u) {
  const nuevo = !u; u = u || { rango: 0, cursos: [] };
  const m = modal(`<div class="cab"><h3>${nuevo ? 'Dar <em>acceso</em>' : 'Editar alumno'}</h3><button class="btn linea chico" data-cerrar>Cerrar</button></div>
    <form id="fa"><div class="grid g2" style="gap:12px"><div class="campo"><label>Nombre</label><input name="name" value="${esc(u.name || '')}" required></div>
      <div class="campo"><label>WhatsApp</label><input name="whatsapp" value="${esc(u.whatsapp || '')}" placeholder="+54 9 11 …"></div></div>
    <div class="campo"><label>Correo</label><input name="email" type="email" value="${esc(u.email || '')}" ${nuevo ? 'required' : 'disabled'}></div>
    <div class="campo"><label>Rango</label><select name="rango">${RANGOS.map((r, i) => `<option value="${i}" ${(u.rango || 0) === i ? 'selected' : ''}>${r.n} · ${r.precio}</option>`).join('')}</select></div>
    <div class="campo"><label>Cursos comprados sueltos (quedan para siempre)</label><div class="opciones" id="fa-cursos">${D.cursos.map(c => `<button type="button" data-c="${c.id}" class="${(u.cursos || []).includes(c.id) ? 'on' : ''}">${esc(c.titulo)}</button>`).join('') || '<span class="tenue">Todavía no hay cursos</span>'}</div></div>
    ${nuevo ? '' : '<label class="fila" style="margin:4px 0 14px;cursor:pointer"><input type="checkbox" name="reset" style="width:auto"> Generar contraseña nueva</label>'}
    <div class="fila"><button class="btn oro" style="flex:1" id="fa-ok">${nuevo ? 'Crear acceso' : 'Guardar'}</button>${!nuevo && !u.es_admin ? '<button type="button" class="btn linea" id="fa-del" style="color:#d27a62;border-color:#5a2e22">Quitar acceso</button>' : ''}</div></form>`, 600);
  m.querySelectorAll('#fa-cursos button').forEach(b => b.onclick = () => b.classList.toggle('on'));
  if (m.querySelector('#fa-del')) m.querySelector('#fa-del').onclick = async () => { if (!confirm('¿Quitarle el acceso a ' + (u.name || u.email) + '? Se borra su cuenta.')) return; await pb.collection('users').delete(u.id); m.remove(); toast('Acceso quitado'); cargarAlumnos(); };
  m.querySelector('#fa').onsubmit = async e => {
    e.preventDefault(); const f = e.target;
    const datos = { name: f.name.value.trim(), whatsapp: f.whatsapp.value.trim(), rango: +f.rango.value, cursos: [...m.querySelectorAll('#fa-cursos button.on')].map(b => b.dataset.c) };
    let clave = null;
    if (nuevo || (f.reset && f.reset.checked)) { clave = claveNueva(); Object.assign(datos, { password: clave, passwordConfirm: clave }); }
    m.querySelector('#fa-ok').disabled = true;
    try {
      const r = nuevo ? await pb.collection('users').create(Object.assign(datos, { email: f.email.value.trim().toLowerCase(), emailVisibility: true, verified: true, perfil: {} }))
                      : await pb.collection('users').update(u.id, datos);
      m.remove(); cargarAlumnos();
      if (clave) {
        const txt = mensajeAcceso(r.name, r.email, clave);
        const m2 = modal(`<div class="eyebrow">Acceso listo</div><h3 style="margin:8px 0 12px">Mandale esto a ${esc(r.name)}</h3><div class="codigo" style="white-space:pre-wrap">${esc(txt)}</div>
          <div class="fila" style="margin-top:14px;flex-wrap:wrap"><button class="btn linea" id="m2-cp">Copiar mensaje</button>${r.whatsapp ? `<a class="btn oro" target="_blank" href="${wa(r.whatsapp, txt)}">${ico('wa', 'style="width:15px;height:15px;stroke:currentColor;fill:none"')} Enviar por WhatsApp</a>` : ''}<button class="btn linea" data-cerrar>Listo</button></div>
          <p class="tenue" style="font-size:12px;margin-top:10px">La contraseña no se vuelve a mostrar. Si la pierde, generá una nueva desde Editar.</p>`, 560);
        m2.querySelector('#m2-cp').onclick = () => copiar(txt);
      } else toast('Guardado');
    } catch (err) { toast('Error: ' + (err.response?.data?.email?.message || err.message)); m.querySelector('#fa-ok').disabled = false; }
  };
}

/* ---------------- RENDER ---------------- */
async function arrancar() {
  try { await pb.collection('users').authRefresh(); PERF = null; } catch (e) { pb.authStore.clear(); return vistaLogin(); }
  if (yo().pendiente) return vistaPendiente();
  if (!P().onboarding) { if (!OB.d.nombre) OB = { paso: 0, d: { nombre: yo().name || '', wa: yo().whatsapp || '' } }; return vistaOnboarding(); }
  $('#app').innerHTML = `<div style="min-height:100vh;display:grid;place-items:center"><div style="animation:latido 1.4s ease-in-out infinite">${logoSinapsis(120, true)}</div></div>`;
  try { await cargar(); } catch (e) { toast('No se pudo cargar: ' + e.message); D.cargado = true; }
  render();
}
function vistasMarca(a1) {
  const M = window.__MARCA; if (!M) return {};
  const o = {};
  for (const k of Object.keys(M.vistas)) o[k] = () => tieneHerr('marca') ? M.vistas[k](a1) : paginaBloqueada('marca', M.bloqueo.adn, M.bloqueo.items, false);
  return o;
}
function render() {
  ruta = location.hash.slice(1) || 'inicio';
  if (ruta.startsWith('reset/')) return vistaReset(ruta.slice(6));
  if (ruta.startsWith('unirme/')) return vistaUnirme(ruta.slice(7));
  if (!pb.authStore.isValid) return vistaLogin();
  if (yo().pendiente) return vistaPendiente();
  if (!P().onboarding) return vistaOnboarding();
  if (!D.cargado) return arrancar();
  const [base, a1, a2] = ruta.split('/');
  const V = { inicio: vInicio, carta: vCarta, biblioteca: vBiblioteca, curso: () => vCurso(a1, a2), estudio: vEstudio, landing: vLanding, orbita: vOrbita, anuncios: vAnuncios, mentoria: vMentoria, growth: vGrowth, camino: vInicio, insignias: vInicio, perfil: vPerfil, ajustes: vAjustes, admin: () => vAdmin(a1), ...vistasMarca(a1) }[base] || vInicio;
  let html; try { html = V(); } catch (e) { console.error(e); html = `<div class="card">Error: ${esc(e.message)}</div>`; }
  shell(html);
  window.scrollTo(0, 0);
  document.querySelectorAll('[data-go]').forEach(b => b.addEventListener('click', e => { e.stopPropagation(); ir(b.dataset.go); }));
  document.querySelectorAll('[data-tab]').forEach(b => b.onclick = () => { tabCarta = b.dataset.tab; render(); });
  document.querySelectorAll('[data-sl]').forEach(b => b.onclick = () => { slideDH = Math.max(0, slideDH + +b.dataset.sl); render(); window.scrollTo(0, 0); });
  document.querySelectorAll('[data-sldot]').forEach(b => b.onclick = () => { slideDH = +b.dataset.sldot; render(); });
  document.querySelectorAll('[data-tabp]').forEach(b => b.onclick = () => { tabPerfil = b.dataset.tabp; render(); });
  document.querySelectorAll('[data-tabm]').forEach(b => b.onclick = () => { tabMent = b.dataset.tabm; render(); });
  document.querySelectorAll('[data-taba]').forEach(b => b.onclick = () => { tabAdmin = b.dataset.taba; render(); });
  document.querySelectorAll('[data-paso]').forEach(b => b.onclick = () => { pasoEstudio = b.dataset.paso; render(); });
  document.querySelectorAll('[data-filtro]').forEach(b => b.onclick = () => { filtroBib = b.dataset.filtro; render(); });
  document.querySelectorAll('[data-curso]').forEach(b => b.onclick = () => { const c = D.cursos.find(x => x.id === b.dataset.curso); tieneCurso(c) ? ir('curso/' + c.id) : ventaCurso(c); });
  const q = $('#bib-q'); if (q) q.oninput = () => document.querySelectorAll('#bib-grid [data-busca]').forEach(c => c.style.display = c.dataset.busca.includes(q.value.toLowerCase()) ? '' : 'none');
  document.querySelectorAll('[data-kit]').forEach(b => b.onclick = () => descargarKit(b));
  const cmb = $('#corregir-mapa'); if (cmb) cmb.onclick = corregirMapa;
  const fa = $('#foco-ahora'); if (fa) fa.onchange = () => { guardarPerfil({ focoAhora: fa.value }); toast('Foco guardado'); };
  document.querySelectorAll('#aplicar').forEach(b => b.onclick = () => aplicarMentoria());
  document.querySelectorAll('[data-aplicar]').forEach(b => b.onclick = () => aplicarMentoria(b.dataset.aplicar));
  const ped = $('#ped-ok'); if (ped) ped.onclick = () => window.open(wa(WHATSAPP_SOPORTE, 'Pedido de formato para Estudio de Edición: ' + $('#ped').value), '_blank');
  const mk = $('#marcar'); if (mk) mk.onclick = () => marcarVista(mk.dataset.clase);
  const rep = $('#reproductor'); if (rep && mk) rep.onended = () => marcarVista(mk.dataset.clase);
  const st = $('#st-ok'); if (st) st.onclick = () => { guardarPerfil({ stats: { videos: +$('#st-videos').value || 0, vistas: +$('#st-vistas').value || 0, ventas: +$('#st-ventas').value || 0 } }); toast('Números guardados'); setTimeout(render, 600); };
  const pw = $('#pw-ok'); if (pw) pw.onclick = async () => { const n = $('#pw-1').value; if (n.length < 8) return toast('Mínimo 8 caracteres'); try { await pb.collection('users').update(yo().id, { oldPassword: $('#pw-0').value, password: n, passwordConfirm: n }); toast('Contraseña cambiada. Volvé a entrar.'); pb.authStore.clear(); D.cargado = false; render(); } catch (e) { toast('La contraseña actual no es correcta'); } };
  const rh = $('#rehacer'); if (rh) rh.onclick = () => { const n = P().nacimiento || {}; OB = { paso: 1, d: { nombre: yo().name, wa: yo().whatsapp, fecha: n.fecha, hora: n.hora, sinHora: n.horaConocida === false, lugar: n.lugar, lat: n.lat, lon: n.lon, zona: n.zona, ...(P().negocio || {}) } }; PERF = Object.assign({}, P(), { onboarding: false }); vistaOnboarding(); };
  const sl = $('#salir'); if (sl) sl.onclick = cerrarSesion;
  if (base === 'ajustes') enlazarAjustes();
  // admin
  const nc = $('#nuevo-curso'); if (nc) nc.onclick = () => formCurso();
  const ec = $('#editar-curso'); if (ec) ec.onclick = () => formCurso(D.cursos.find(x => x.id === a1));
  const pc = $('#pub-curso'); if (pc) pc.onclick = async () => { const c = D.cursos.find(x => x.id === a1); await pb.collection('cursos').update(c.id, { publicado: !c.publicado }); await cargar(); render(); toast(c.publicado ? 'Pasó a borrador' : '¡Curso publicado!'); };
  const bc = $('#borrar-curso'); if (bc) bc.onclick = async () => { const c = D.cursos.find(x => x.id === a1); if (!confirm('¿Borrar "' + c.titulo + '" y todas sus clases? No se puede deshacer.')) return; await pb.collection('cursos').delete(c.id); await cargar(); ir('admin'); };
  const ncl = $('#nueva-clase'); if (ncl) ncl.onclick = () => formClase(a1);
  document.querySelectorAll('[data-editclase]').forEach(b => b.onclick = () => formClase(a1, D.clases.find(x => x.id === b.dataset.editclase)));
  document.querySelectorAll('[data-pubclase]').forEach(b => b.onclick = async () => { const x = D.clases.find(y => y.id === b.dataset.pubclase); await pb.collection('clases').update(x.id, { publicado: !x.publicado }); await cargar(); render(); });
  document.querySelectorAll('[data-mover]').forEach(b => b.onclick = () => moverOrden('cursos', D.cursos, b.dataset.mover, +b.dataset.dir));
  document.querySelectorAll('[data-moverc]').forEach(b => b.onclick = () => moverOrden('clases', D.clases.filter(x => x.curso === a1), b.dataset.moverc, +b.dataset.dir));
  const na = $('#nuevo-alumno'); if (na) na.onclick = () => formAlumno();
  if (base === 'admin' && !a1 && tabAdmin === 'alumnos') { cargarAlumnos().catch(e => toast(e.message)); $('#al-q').oninput = pintarAlumnos; }
  if (base === 'admin' && !a1 && tabAdmin === 'invitaciones') { cargarInvitaciones().catch(e => toast(e.message)); const ni = $('#nueva-inv'); if (ni) ni.onclick = formInvitacion; }
  { const sh = document.querySelector('.shell'); if (sh) sh.classList.toggle('orb-grande', base === 'orbita' && a1 === 'grande'); }
  if (base === 'orbita') { const oc = $('#orb-conectar'); if (oc) oc.onclick = orbConectar; if (esAdmin() && !VER) orbResultadoFb(); const ok = $('#orb-comprobar'); if (ok) ok.onclick = orbComprobar; }
  if (base === 'orbita' && esAdmin() && !VER) cargarOrbita().catch(e => { const r = $('#orb-root'); if (r) r.innerHTML = '<div class="card">No pude leer Órbita: ' + esc(e.message) + '</div>'; });
  if (window.__MARCA && window.__MARCA.vistas[base] && tieneHerr('marca')) window.__MARCA.enlazar(base, a1);
  if (base === 'landing' && esAdmin() && !VER && window.__LANDING) window.__LANDING.enlazar();
  if (base === 'inicio') animarInicio();
  if (base === 'inicio') { clearInterval(window.__cd); window.__cd = setInterval(() => { const el = $('#cuenta-directo'); if (el) el.textContent = cuentaAtras(proximoDirecto()); }, 30000); }
}
addEventListener('hashchange', render);
/* ojito para mostrar/ocultar la contraseña en todos los campos de contraseña */
const OJO_ABIERTO = '<svg viewBox="0 0 24 24"><path d="M2 12s3.6-7 10-7 10 7 10 7-3.6 7-10 7S2 12 2 12z"/><circle cx="12" cy="12" r="3"/></svg>';
const OJO_CERRADO = '<svg viewBox="0 0 24 24"><path d="M3 3l18 18"/><path d="M10.6 5.1A10 10 0 0 1 12 5c6.4 0 10 7 10 7a17 17 0 0 1-3.2 4.1M6.6 6.6A17 17 0 0 0 2 12s3.6 7 10 7a9.7 9.7 0 0 0 5.4-1.6"/><path d="M9.9 9.9a3 3 0 0 0 4.2 4.2"/></svg>';
function ponerOjos(raiz) {
  raiz.querySelectorAll('input[type=password]:not([data-ojo])').forEach(inp => {
    inp.dataset.ojo = '1';
    const w = document.createElement('div'); w.className = 'clave-wrap';
    inp.parentNode.insertBefore(w, inp); w.appendChild(inp);
    const b = document.createElement('button'); b.type = 'button'; b.className = 'ojo'; b.title = 'Ver contraseña'; b.innerHTML = OJO_CERRADO;
    b.onclick = () => { const ver = inp.type === 'password'; inp.type = ver ? 'text' : 'password'; b.innerHTML = ver ? OJO_ABIERTO : OJO_CERRADO; b.classList.toggle('visible', ver); b.title = ver ? 'Ocultar contraseña' : 'Ver contraseña'; inp.focus(); };
    w.appendChild(b);
  });
}
new MutationObserver(() => ponerOjos(document.body)).observe(document.body, { childList: true, subtree: true });
addEventListener('keydown', e => { if (ruta === 'carta' && tabCarta === 'dh' && !e.target.closest('input,textarea,select')) { if (e.key === 'ArrowRight' && slideDH < 8) { slideDH++; render(); } if (e.key === 'ArrowLeft' && slideDH > 0) { slideDH--; render(); } } });
/* aviso de version nueva: compara version.txt con la que cargo esta pestaña */
let VERSION_CARGADA = null;
async function revisarVersion() {
  try {
    const v = (await (await fetch('/version.txt?t=' + Date.now(), { cache: 'no-store' })).text()).trim();
    if (!VERSION_CARGADA) { VERSION_CARGADA = v; return; }
    if (v && v !== VERSION_CARGADA && !document.getElementById('aviso-version')) {
      const d = document.createElement('div'); d.id = 'aviso-version'; d.className = 'toast';
      d.style.cssText += ';display:flex;gap:14px;align-items:center;bottom:96px;z-index:70';
      d.innerHTML = '<span>Hay una versión nueva de SINAPSIS</span><button class="btn oro chico" onclick="location.reload()">Actualizar</button>';
      document.body.appendChild(d);
    }
  } catch (e) {}
}
if (location.protocol.startsWith('http')) { revisarVersion(); setInterval(revisarVersion, 5 * 60 * 1000); document.addEventListener('visibilitychange', () => { if (!document.hidden) revisarVersion(); }); }
window.__S = { pb, esc, ico, toast, modal, yo, P, guardarPerfil, esAdmin, rango, tieneHerr, ir, render: () => render() };
estrellas();
(pb.authStore.isValid && !/^#(reset|unirme)\//.test(location.hash)) ? arrancar() : render();
})();

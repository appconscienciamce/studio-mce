/* SINAPSIS — prototipo del centro del alumno. Todo local (localStorage). */
(() => {
const $ = s => document.querySelector(s);
const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const CLAVE = 'sinapsis_v1';

/* ---------------- datos ---------------- */
const RANGOS = [
  { id: 'destello', n: 'Destello', d: 'Compraste una herramienta suelta. Es tuya para siempre.', precio: 'Compra única' },
  { id: 'chispa', n: 'Chispa', d: 'Tu primer mes adentro: biblioteca, directos y comunidad.', precio: 'Primer mes' },
  { id: 'llama', n: 'Llama', d: 'Miembro activo. Todo lo de la biblioteca y los directos mensuales.', precio: 'Mensual' },
  { id: 'fuego', n: 'Fuego', d: 'Compromiso anual. Suma Órbita: tus cuentas en piloto automático.', precio: 'Anual' },
  { id: 'sol', n: 'Sol', d: 'Mentoría 1 a 1: sesiones en vivo, plan propio y revisión de todo lo tuyo.', precio: 'Mentoría' },
  { id: 'constelacion', n: 'Constelación', d: 'Círculo interno: socios y alumnos que ya escalaron.', precio: 'Por invitación' }
];
const PIEZAS = [
  { id: 'estudio', tit: 'Estudio Lumen', sub: 'Tu editor de video con IA', tipo: 'Herramienta', min: 2, precio: 97, ruta: 'estudio', fecha: '18 nov 2026', fondo: 'radial-gradient(circle at 70% 40%,#3a2a10,#0d0b08 70%)', icono: 'film' },
  { id: 'orbita', tit: 'Órbita', sub: 'Tus cuentas publican solas', tipo: 'Herramienta', min: 3, precio: 147, ruta: 'orbita', fecha: '21 nov 2026', nuevo: true, fondo: 'radial-gradient(circle at 30% 30%,#2b2a26,#0b0b0d 65%),conic-gradient(from 0deg,#0b0b0d,#3a2d12,#0b0b0d)', icono: 'orbita' },
  { id: 'carta-contenido', tit: 'Tu carta aplicada', sub: 'Cómo crear según tu diseño', tipo: 'Formación', min: 0, precio: null, fecha: '20 nov 2026', fondo: 'radial-gradient(circle at 50% 120%,#5a3f12,#0b0b0d 60%)', icono: 'estrella', lecciones: 5 },
  { id: 'ruta30', tit: 'Tu marca en 30 días', sub: 'De cero a publicar todos los días', tipo: 'Ruta', min: 1, precio: 37, fecha: '10 nov 2026', fondo: 'linear-gradient(135deg,#1d1a14,#0b0b0d 60%,#2c2210)', icono: 'ruta', lecciones: 12 },
  { id: 'formatos', tit: 'Formatos que se viralizan', sub: '12 formatos desarmados', tipo: 'Formación', min: 2, precio: 27, fecha: '3 nov 2026', fondo: 'radial-gradient(circle at 80% 20%,#3b2f19,#0b0b0d 60%)', icono: 'play', lecciones: 12 },
  { id: 'guiones', tit: 'Guiones que venden', sub: 'Plantillas de guion por objetivo', tipo: 'Plantilla', min: 2, precio: 23, fecha: '28 oct 2026', fondo: 'linear-gradient(160deg,#241e13,#0b0b0d 70%)', icono: 'doc' },
  { id: 'ganchos', tit: 'Banco de 300 ganchos', sub: 'Primeras frases que frenan el dedo', tipo: 'Plantilla', min: 1, precio: 17, fecha: '20 oct 2026', fondo: 'radial-gradient(circle at 20% 80%,#3a2a10,#0b0b0d 60%)', icono: 'rayo' },
  { id: 'prompts', tit: 'Prompts de marca personal', sub: '40 prompts para tu contenido', tipo: 'Plantilla', min: 1, precio: 13, fecha: '12 oct 2026', fondo: 'linear-gradient(200deg,#1f1c16,#0b0b0d 70%)', icono: 'chispa' }
];
const PERFILES_DEMO = {
  comprador: { rango: 0, compras: ['estudio'], etiqueta: 'Compró el editor (Destello)' },
  miembro: { rango: 2, compras: ['estudio'], etiqueta: 'Miembro mensual (Llama)' },
  mentoria: { rango: 4, compras: ['estudio', 'orbita'], etiqueta: 'Mentoría 1 a 1 (Sol)' }
};
const STATS = { videos: 14, vistas: 38400, ventas: 3, racha: 5, referidos: 0, cuentas: 1 };
const INSIGNIAS = [
  { fam: 'Contenido', items: [['Primer video', 'videos', 1], ['10 videos', 'videos', 10], ['50 videos', 'videos', 50], ['100 videos', 'videos', 100]] },
  { fam: 'Alcance', items: [['10 mil vistas', 'vistas', 1e4], ['100 mil vistas', 'vistas', 1e5], ['1 millón', 'vistas', 1e6]] },
  { fam: 'Ventas', items: [['Primera venta', 'ventas', 1], ['10 ventas', 'ventas', 10], ['100 ventas', 'ventas', 100]] },
  { fam: 'Constancia', items: [['Racha de 7 días', 'racha', 7], ['Racha de 30 días', 'racha', 30]] },
  { fam: 'Comunidad', items: [['Primer referido', 'referidos', 1], ['5 referidos', 'referidos', 5]] }
];

/* ---------------- estado ---------------- */
let S = JSON.parse(localStorage.getItem(CLAVE) || 'null') || { sesion: false };
let ruta = location.hash.slice(1) || 'inicio';
const guardar = () => localStorage.setItem(CLAVE, JSON.stringify(S));
const rango = () => S.rango ?? 2;
const tiene = p => (S.compras || []).includes(p.id) || rango() >= p.min;

/* ---------------- íconos ---------------- */
const IC = {
  casa: '<path d="M3 11l9-7 9 7v9a1 1 0 0 1-1 1h-5v-6H9v6H4a1 1 0 0 1-1-1z"/>',
  estrella: '<circle cx="12" cy="12" r="3.5"/><path d="M12 2v3M12 19v3M2 12h3M19 12h3M4.9 4.9l2.1 2.1M17 17l2.1 2.1M4.9 19.1L7 17M17 7l2.1-2.1"/>',
  libro: '<path d="M4 5a2 2 0 0 1 2-2h13v16H6a2 2 0 0 0-2 2z"/><path d="M4 19V5"/>',
  film: '<rect x="3" y="5" width="18" height="14" rx="2"/><path d="M10 9l5 3-5 3z"/>',
  orbita: '<circle cx="12" cy="12" r="2.5"/><ellipse cx="12" cy="12" rx="10" ry="4.5" transform="rotate(-25 12 12)"/>',
  corona: '<path d="M3 8l4 4 5-7 5 7 4-4-2 11H5z"/>',
  escalera: '<path d="M4 20h4v-4h4v-4h4V8h4V4"/>',
  medalla: '<circle cx="12" cy="14" r="6"/><path d="M8.5 3h7l-2 6h-3z"/>',
  usuario: '<circle cx="12" cy="8" r="4"/><path d="M4 21c1.5-4 4.5-6 8-6s6.5 2 8 6"/>',
  campana: '<path d="M6 16V11a6 6 0 0 1 12 0v5l2 2H4z"/><path d="M10 21h4"/>',
  candado: '<rect x="5" y="11" width="14" height="10" rx="2"/><path d="M8 11V8a4 4 0 0 1 8 0v3"/>',
  ruta: '<circle cx="6" cy="19" r="2"/><circle cx="18" cy="5" r="2"/><path d="M8 19h6a4 4 0 0 0 0-8h-4a4 4 0 0 1 0-8h6"/>',
  play: '<circle cx="12" cy="12" r="9"/><path d="M10 8.5l5 3.5-5 3.5z"/>',
  doc: '<path d="M6 3h9l4 4v14H6z"/><path d="M9 12h7M9 16h7M9 8h3"/>',
  rayo: '<path d="M13 2L4 14h7l-1 8 9-12h-7z"/>',
  chispa: '<path d="M12 3l2 7 7 2-7 2-2 7-2-7-7-2 7-2z"/>',
  wa: '<path d="M4 20l1.3-4A8 8 0 1 1 8 19z"/><path d="M9 9c0 3 3 6 6 6l1-1.5-2-1-1 1c-1-.5-2-1.5-2.5-2.5l1-1-1-2z"/>',
  calendario: '<rect x="3" y="5" width="18" height="16" rx="2"/><path d="M3 10h18M8 3v4M16 3v4"/>',
  sonido: '<path d="M4 9v6h4l5 4V5L8 9z"/><path d="M16 9a4 4 0 0 1 0 6M18.5 6.5a8 8 0 0 1 0 11"/>',
  salir: '<path d="M15 4h4v16h-4M10 8l-4 4 4 4M6 12h10"/>'
};
const ico = (n, extra = '') => `<svg viewBox="0 0 24 24" ${extra}>${IC[n] || ''}</svg>`;

/* ---------------- utilidades ---------------- */
function toast(t) { const d = document.createElement('div'); d.className = 'toast'; d.textContent = t; document.body.appendChild(d); setTimeout(() => d.remove(), 2600); }
function modal(html) {
  const f = document.createElement('div'); f.className = 'modal-fondo';
  f.innerHTML = `<div class="card oro modal">${html}</div>`;
  f.addEventListener('click', e => { if (e.target === f || e.target.closest('[data-cerrar]')) f.remove(); });
  document.body.appendChild(f); return f;
}
const fmt = n => n >= 1e6 ? (n / 1e6).toFixed(1).replace('.', ',') + ' M' : n >= 1e3 ? (n / 1e3).toFixed(1).replace('.', ',').replace(',0', '') + ' mil' : String(n);
function saludo() { const h = new Date().getHours(); return h < 6 ? 'Buenas noches' : h < 13 ? 'Buen día' : h < 20 ? 'Buenas tardes' : 'Buenas noches'; }
function proximoDirecto() { const d = new Date(); const dias = (4 - d.getDay() + 7) % 7 || 7; const x = new Date(d); x.setDate(d.getDate() + dias); x.setHours(19, 0, 0, 0); return x; }
function cuentaAtras(f) { let s = Math.max(0, (f - new Date()) / 1000); const d = Math.floor(s / 86400); s -= d * 86400; const h = Math.floor(s / 3600); const m = Math.floor((s - h * 3600) / 60); return `${d}d ${h}h ${m}m`; }
function copiar(t) { navigator.clipboard?.writeText(t).then(() => toast('Copiado'), () => toast('Copiado')); }
window.__copiar = copiar;

/* ---------------- estrellas ---------------- */
function estrellas() {
  const c = $('#estrellas'), x = c.getContext('2d');
  const dib = () => { c.width = innerWidth; c.height = innerHeight; x.clearRect(0, 0, c.width, c.height);
    let seed = 7; const r = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
    for (let i = 0; i < 140; i++) { x.fillStyle = `rgba(237,230,216,${0.15 + r() * 0.5})`; x.beginPath(); x.arc(r() * c.width, r() * c.height, r() * 1.1, 0, 7); x.fill(); } };
  dib(); addEventListener('resize', dib);
}

/* ---------------- sala de sonido (WebAudio, sin archivos) ---------------- */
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
  const osc = (f, g, pan = 0, type = 'sine') => { const o = ctx.createOscillator(); o.type = type; o.frequency.value = f; const gg = ctx.createGain(); gg.gain.value = g; const p = ctx.createStereoPanner(); p.pan.value = pan; o.connect(gg).connect(p).connect(master); o.start(); SONIDO.nodos.push(o); return gg; };
  if (id === 'foco') { osc(200, .5, -1); osc(214, .5, 1); const n = ruido(ctx, 'brown'); const g = ctx.createGain(); g.gain.value = .25; n.connect(g).connect(master); n.start(); SONIDO.nodos.push(n); }
  if (id === 'calma') { const a = osc(108, .5), b = osc(216, .35), c = osc(324, .12); const l = ctx.createOscillator(); l.frequency.value = .08; const lg = ctx.createGain(); lg.gain.value = .25; l.connect(lg).connect(b.gain); l.start(); SONIDO.nodos.push(l); }
  if (id === 'flujo') { osc(132, .45); osc(264, .18); osc(528, .05); const n = ruido(ctx, 'white'); const f = ctx.createBiquadFilter(); f.type = 'bandpass'; f.frequency.value = 900; f.Q.value = .6; const g = ctx.createGain(); g.gain.value = .12; n.connect(f).connect(g).connect(master); n.start(); SONIDO.nodos.push(n); }
  if (id === 'lluvia') { const n = ruido(ctx, 'white'); const f = ctx.createBiquadFilter(); f.type = 'lowpass'; f.frequency.value = 1400; const g = ctx.createGain(); g.gain.value = .9; n.connect(f).connect(g).connect(master); n.start(); SONIDO.nodos.push(n); const n2 = ruido(ctx, 'brown'); n2.connect(master); n2.start(); SONIDO.nodos.push(n2); }
  SONIDO.master = master; SONIDO.pista = id; pintarPlayer();
}
function pararSonido() { SONIDO.nodos.forEach(n => { try { n.stop(); } catch (e) {} }); SONIDO.nodos = []; if (SONIDO.master) SONIDO.master.disconnect(); SONIDO.pista = null; pintarPlayer(); }
function pintarPlayer() {
  let p = $('#player');
  if (!S.sesion || !S.onboarding) { p && p.remove(); return; }
  if (!p) { p = document.createElement('div'); p.id = 'player'; p.className = 'player'; document.body.appendChild(p); }
  const pi = PISTAS.find(x => x.id === SONIDO.pista);
  p.classList.toggle('sonando', !!pi);
  p.innerHTML = `<button class="disco" title="Sala de sonido" onclick="__ir('inicio');setTimeout(()=>document.getElementById('sala')?.scrollIntoView({behavior:'smooth'}),80)"></button>
    <div style="min-width:110px"><div class="eyebrow" style="font-size:9px">Sala de sonido</div><div class="serif" style="font-size:17px">${pi ? pi.n : 'En pausa'}</div></div>
    <div class="ondas"><i></i><i></i><i></i><i></i></div>
    <button class="icono-btn" onclick="__sonar('${pi ? pi.id : 'calma'}')" title="${pi ? 'Pausar' : 'Reproducir'}">${pi ? '<svg viewBox="0 0 24 24"><path d="M8 5v14M16 5v14"/></svg>' : '<svg viewBox="0 0 24 24"><path d="M8 5l11 7-11 7z"/></svg>'}</button>`;
  document.querySelectorAll('.pista').forEach(b => b.classList.toggle('on', b.dataset.id === SONIDO.pista));
}
window.__sonar = sonar;

/* ---------------- carta ---------------- */
function calcularCarta() {
  const n = S.nacimiento; if (!n) return null;
  const utc = Carta.localAUTC(n.fecha, n.horaConocida ? n.hora : '12:00', n.zona || 'America/Argentina/Buenos_Aires');
  return { dh: Carta.disenoHumano(utc), astro: Carta.cartaAstral(utc, n.lat, n.lon, n.horaConocida), utc };
}
let CARTA = null;
const carta = () => CARTA || (CARTA = calcularCarta());

function bodygraph(dh, ancho = 320) {
  const P = { cabeza: [160, 42], ajna: [160, 118], garganta: [160, 198], g: [160, 285], corazon: [224, 312], sacro: [160, 388], bazo: [60, 352], plexo: [260, 352], raiz: [160, 452] };
  const pS = new Set(dh.puertasP), dS = new Set(dh.puertasD), def = new Set(dh.definidos);
  const grupos = {};
  Carta.CANALES.forEach(c => { const k = [Carta.CENTRO_DE[c[0]], Carta.CENTRO_DE[c[1]]].sort().join('-'); (grupos[k] = grupos[k] || []).push(c); });
  let lineas = '';
  for (const k in grupos) {
    const lista = grupos[k];
    lista.forEach((c, i) => {
      const a = P[Carta.CENTRO_DE[c[0]]], b = P[Carta.CENTRO_DE[c[1]]];
      const dx = b[0] - a[0], dy = b[1] - a[1], L = Math.hypot(dx, dy) || 1, nx = -dy / L, ny = dx / L;
      const off = (i - (lista.length - 1) / 2) * 7;
      const A = [a[0] + nx * off, a[1] + ny * off], B = [b[0] + nx * off, b[1] + ny * off], M = [(A[0] + B[0]) / 2, (A[1] + B[1]) / 2];
      const mitad = (g, x1, y1, x2, y2) => {
        const p = pS.has(g), d = dS.has(g);
        if (p && d) return `<line x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}" stroke="#EDE6D8" stroke-width="4.5" stroke-linecap="round"/><line x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}" stroke="#B5523B" stroke-width="4.5" stroke-dasharray="5 5"/>`;
        return `<line x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}" stroke="${p ? '#EDE6D8' : d ? '#B5523B' : '#2a2824'}" stroke-width="${p || d ? 4.5 : 3}" stroke-linecap="round"/>`;
      };
      lineas += mitad(c[0], A[0], A[1], M[0], M[1]) + mitad(c[1], M[0], M[1], B[0], B[1]);
    });
  }
  const tri = (x, y, s, dir) => { const h = s * .9; if (dir === 'up') return `${x},${y - h * .65} ${x - s * .6},${y + h * .45} ${x + s * .6},${y + h * .45}`; if (dir === 'down') return `${x},${y + h * .65} ${x - s * .6},${y - h * .45} ${x + s * .6},${y - h * .45}`; if (dir === 'right') return `${x + h * .65},${y} ${x - h * .45},${y - s * .6} ${x - h * .45},${y + s * .6}`; return `${x - h * .65},${y} ${x + h * .45},${y - s * .6} ${x + h * .45},${y + s * .6}`; };
  const fill = c => def.has(c) ? 'url(#oroGrad)' : '#121214', st = c => def.has(c) ? '#F0C873' : '#4a443a';
  const forma = (c) => {
    const [x, y] = P[c];
    if (c === 'cabeza') return `<polygon points="${tri(x, y, 58, 'up')}" fill="${fill(c)}" stroke="${st(c)}"/>`;
    if (c === 'ajna') return `<polygon points="${tri(x, y, 58, 'down')}" fill="${fill(c)}" stroke="${st(c)}"/>`;
    if (c === 'g') return `<rect x="${x - 25}" y="${y - 25}" width="50" height="50" transform="rotate(45 ${x} ${y})" fill="${fill(c)}" stroke="${st(c)}"/>`;
    if (c === 'corazon') return `<polygon points="${tri(x, y, 36, 'up')}" fill="${fill(c)}" stroke="${st(c)}"/>`;
    if (c === 'bazo') return `<polygon points="${tri(x, y, 64, 'right')}" fill="${fill(c)}" stroke="${st(c)}"/>`;
    if (c === 'plexo') return `<polygon points="${tri(x, y, 64, 'left')}" fill="${fill(c)}" stroke="${st(c)}"/>`;
    return `<rect x="${x - 29}" y="${y - 29}" width="58" height="58" rx="6" fill="${fill(c)}" stroke="${st(c)}"/>`;
  };
  return `<svg viewBox="0 0 320 500" width="${ancho}" style="max-width:100%;display:block;margin:auto">
    <defs><radialGradient id="oroGrad" cx="40%" cy="35%"><stop offset="0" stop-color="#F0C873"/><stop offset=".6" stop-color="#D9A441"/><stop offset="1" stop-color="#8A6420"/></radialGradient>
    <filter id="brillo"><feGaussianBlur stdDeviation="6"/></filter></defs>
    <ellipse cx="160" cy="260" rx="150" ry="240" fill="rgba(217,164,65,.04)"/>
    ${lineas}${Object.keys(P).map(forma).join('')}</svg>`;
}

function rueda(astro, tam = 380) {
  const c = tam / 2, R = c - 8, r1 = R - 34, rp = r1 - 26;
  const base = astro.asc ? astro.asc.lon : 0;
  const ang = lon => (180 + (lon - base)) * Math.PI / 180; // ASC a la izquierda, sentido antihorario
  const pt = (lon, rad) => [c + rad * Math.cos(ang(lon)), c - rad * Math.sin(ang(lon))];
  let s = `<svg viewBox="0 0 ${tam} ${tam}" width="${tam}" style="max-width:100%;display:block;margin:auto">
    <circle cx="${c}" cy="${c}" r="${R}" fill="rgba(217,164,65,.03)" stroke="#5a4a2a"/><circle cx="${c}" cy="${c}" r="${r1}" fill="none" stroke="#3a3326"/><circle cx="${c}" cy="${c}" r="${rp - 22}" fill="none" stroke="#24221d"/>`;
  for (let i = 0; i < 12; i++) {
    const [x1, y1] = pt(i * 30, r1), [x2, y2] = pt(i * 30, R); s += `<line x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}" stroke="#3a3326"/>`;
    const [gx, gy] = pt(i * 30 + 15, (R + r1) / 2); s += `<text x="${gx}" y="${gy}" fill="#D9A441" font-size="15" text-anchor="middle" dominant-baseline="central">${TX.glifoSigno[i]}&#xFE0E;</text>`;
  }
  if (astro.asc) {
    [[astro.asc.lon, 'ASC'], [astro.mc.lon, 'MC']].forEach(([l, t]) => {
      const [x1, y1] = pt(l, 0), [x2, y2] = pt(l, R + 4), [x3, y3] = pt(l + 180, rp - 22);
      s += `<line x1="${x3}" y1="${y3}" x2="${x2}" y2="${y2}" stroke="#F0C873" stroke-width="1" stroke-dasharray="${t === 'MC' ? '3 4' : ''}" opacity=".7"/>`;
      const [tx, ty] = pt(l, rp - 34); s += `<text x="${tx}" y="${ty}" fill="#F0C873" font-size="9" letter-spacing="2" text-anchor="middle" dominant-baseline="central">${t}</text>`;
    });
  }
  const pl = Object.entries(astro.planetas).map(([k, v]) => ({ k, lon: v.lon, pos: v.lon })).sort((a, b) => a.lon - b.lon);
  for (let it = 0; it < 4; it++) for (let i = 1; i < pl.length; i++) if (pl[i].pos - pl[i - 1].pos < 8) pl[i].pos = pl[i - 1].pos + 8;
  pl.forEach(p => {
    const [x, y] = pt(p.pos, rp), [mx, my] = pt(p.lon, r1 - 2), [mx2, my2] = pt(p.lon, r1 - 8);
    s += `<line x1="${mx}" y1="${my}" x2="${mx2}" y2="${my2}" stroke="#EDE6D8"/><circle cx="${x}" cy="${y}" r="11" fill="#0B0B0D" stroke="#3a3326"/><text x="${x}" y="${y}" fill="#EDE6D8" font-size="13" text-anchor="middle" dominant-baseline="central">${TX.glifos[p.k]}&#xFE0E;</text>`;
  });
  return s + `<circle cx="${c}" cy="${c}" r="3" fill="#D9A441"/></svg>`;
}

/* ---------------- vistas: acceso ---------------- */
function vistaLogin(modo = 'entrar') {
  const arte = `<div class="arte">
      <div style="position:absolute;inset:0;background:radial-gradient(600px 420px at 60% 35%,rgba(217,164,65,.22),transparent 70%)"></div>
      <div style="position:absolute;top:7%;left:50%;transform:translateX(-50%);text-align:center"><div style="animation:latido 4s ease-in-out infinite">${logoSinapsis(300, true)}</div><div style="font-family:'Cormorant Garamond',serif;font-weight:600;font-size:58px;letter-spacing:.3em;padding-left:.3em;margin-top:6px;line-height:1;background:linear-gradient(180deg,#F7DC9A,#D9A441);-webkit-background-clip:text;background-clip:text;-webkit-text-fill-color:transparent">SINAPSIS</div><div style="font-family:var(--ancha);font-weight:700;font-size:10px;letter-spacing:.45em;color:#8a826f;margin-top:10px;padding-left:.45em">CENTRO DE CREADORES</div></div>
      <div style="position:relative">
        
        <h1 style="margin:10px 0 12px">Tu contenido,<br>en piloto <em>automático</em>.</h1>
        <p class="muted" style="max-width:440px">Herramientas para editar y publicar con IA, formación para crear tu marca <b style="color:var(--oro2);font-weight:600">auténtica</b> y un mapa personal para que puedas crear desde tu <b style="color:var(--oro2);font-weight:600">diseño original</b>.</p>
      </div></div>`;
  const entrar = `<div class="eyebrow">Bienvenido de vuelta</div><h2 style="margin:8px 0 22px">Entrá a tu <em>cerebro</em></h2>
      <div class="campo"><label>Correo</label><input id="li-mail" type="email" placeholder="tu@correo.com" value="${esc(S.email || '')}"></div>
      <div class="campo"><label>Contraseña</label><input id="li-pass" type="password" placeholder="••••••••"></div>
      <button class="btn oro" style="width:100%;margin-top:6px" id="li-ok">Entrar</button>
      <div style="text-align:right;margin-top:10px"><a href="#" id="li-olvide" style="font-size:12.5px">Olvidé mi contraseña</a></div>
      <div class="sep"></div>
      <div class="card" style="padding:16px"><b class="serif" style="font-size:18px">¿Acabás de comprar?</b>
      <p class="muted" style="font-size:13px;margin:4px 0 12px">Te llegó un correo con tu código de acceso. Activá tu cuenta en un minuto.</p>
      <button class="btn linea chico" id="li-activar">Activar mi acceso</button></div>`;
  const activar = `<div class="eyebrow">Paso 1 de 1</div><h2 style="margin:8px 0 8px">Activá tu <em>acceso</em></h2>
      <p class="muted" style="margin-bottom:20px">Usá el correo con el que pagaste y el código que te llegó.</p>
      <div class="campo"><label>Correo de la compra</label><input id="ac-mail" type="email" placeholder="tu@correo.com"></div>
      <div class="campo"><label>Código de acceso</label><input id="ac-cod" placeholder="SIN-XXXX-XXXX" value="SIN-7Q2K-91AF"></div>
      <div class="campo"><label>Creá tu contraseña</label><input id="ac-pass" type="password" placeholder="Mínimo 8 caracteres"></div>
      <button class="btn oro" style="width:100%" id="ac-ok">Activar y entrar</button>
      <div style="margin-top:14px"><a href="#" id="ac-volver" style="font-size:12.5px">← Ya tengo cuenta</a></div>`;
  $('#app').innerHTML = `<div class="auth vista">${arte}<div class="form"><div class="caja">${modo === 'entrar' ? entrar : activar}</div></div></div>`;
  const ok = (mail) => { S.sesion = true; S.email = mail || 'alumno@correo.com'; if (S.rango == null) { Object.assign(S, { rango: 2, compras: ['estudio'], demo: 'miembro' }); } guardar(); render(); };
  if (modo === 'entrar') {
    $('#li-ok').onclick = () => ok($('#li-mail').value.trim());
    $('#li-activar').onclick = e => { e.preventDefault(); vistaLogin('activar'); };
    $('#li-olvide').onclick = e => { e.preventDefault(); toast('Te mandamos un enlace para crear una contraseña nueva'); };
    $('#li-pass').onkeydown = e => { if (e.key === 'Enter') $('#li-ok').click(); };
  } else {
    $('#ac-ok').onclick = () => { S.onboarding = false; ok($('#ac-mail').value.trim()); };
    $('#ac-volver').onclick = e => { e.preventDefault(); vistaLogin('entrar'); };
  }
}

/* ---------------- onboarding ---------------- */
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
  const opc = (campo, lista, multi) => `<div class="opciones" data-campo="${campo}" data-multi="${multi ? 1 : ''}">${lista.map(o => `<button class="${(multi ? (d[campo] || []).includes(o) : d[campo] === o) ? 'on' : ''}">${o}</button>`).join('')}</div>`;
  const pasos = [
    `<div class="eyebrow">Paso 1 · Vos</div><h2 style="margin:8px 0 6px">Empecemos por <em>vos</em></h2><p class="muted" style="margin-bottom:22px">Así personalizamos todo tu centro.</p>
     <div class="campo"><label>Nombre y apellido</label><input id="ob-nombre" value="${esc(d.nombre || '')}" placeholder="Cómo te llamás"></div>
     <div class="campo"><label>WhatsApp</label><input id="ob-wa" value="${esc(d.wa || '')}" placeholder="+54 9 11 ..."></div>
     <div class="campo"><label>¿Cómo te gusta que te traten?</label>${opc('trato', ['Femenino', 'Masculino', 'Neutro'])}</div>`,
    `<div class="eyebrow">Paso 2 · Tu nacimiento</div><h2 style="margin:8px 0 6px">Tu carta <em>personal</em></h2><p class="muted" style="margin-bottom:22px">Con tu fecha, hora y lugar calculamos tu Diseño Humano y tu carta astral. Te dicen cómo crear y vender a tu manera.</p>
     <div class="grid g2" style="gap:12px"><div class="campo"><label>Fecha</label><input id="ob-fecha" type="date" value="${esc(d.fecha || '')}"></div>
     <div class="campo"><label>Hora</label><input id="ob-hora" type="time" value="${esc(d.hora || '')}" ${d.sinHora ? 'disabled' : ''}></div></div>
     <label class="fila" style="font-size:13px;margin:-4px 0 14px;cursor:pointer"><input type="checkbox" id="ob-sinhora" style="width:auto" ${d.sinHora ? 'checked' : ''}> No sé mi hora exacta <span class="tenue">(la carta sale igual, sin ascendente)</span></label>
     <div class="campo"><label>Ciudad de nacimiento</label><input id="ob-lugar" autocomplete="off" value="${esc(d.lugar || '')}" placeholder="Escribí tu ciudad"><div id="ob-sug"></div></div>`,
    `<div class="eyebrow">Paso 3 · Tu proyecto</div><h2 style="margin:8px 0 6px">Tu proyecto <em>hoy</em></h2><p class="muted" style="margin-bottom:18px">Para mostrarte primero lo que más te sirve.</p>
     <div class="campo"><label>¿Qué hacés?</label>${opc('modelo', ['Marca personal', 'Servicios', 'Infoproductos', 'Tienda online', 'Recién empiezo'])}</div>
     <div class="campo"><label>¿Cuánto publicás hoy?</label>${opc('publica', ['Nada', '1-2 por semana', '3-5 por semana', 'Todos los días'])}</div>
     <div class="campo"><label>Facturación mensual</label>${opc('factura', ['Todavía no vendo', 'Hasta USD 1.000', 'USD 1.000 – 5.000', 'USD 5.000 – 20.000', 'Más de USD 20.000'])}</div>
     <div class="campo"><label>¿Qué te frena? (elegí los que quieras)</label>${opc('retos', ['Editar me lleva horas', 'No sé qué publicar', 'No soy constante', 'Me da vergüenza la cámara', 'No vendo con mi contenido', 'La tecnología'], true)}</div>
     <div class="campo"><label>Tu perfil</label>${opc('clase', ['Creativo', 'Vendedor', 'Operador', 'Técnico'])}</div>`
  ];
  $('#app').innerHTML = `<div class="auth vista"><div class="arte"><div style="position:absolute;inset:0;background:radial-gradient(500px 400px at 50% 40%,rgba(217,164,65,.18),transparent 70%)"></div>
     <div style="position:absolute;top:8%;left:50%;transform:translateX(-50%);opacity:.9">${OB.vistaPrev || ''}</div>
     <div style="position:relative"><div class="eyebrow">Tu centro se está armando</div><h2 style="margin:10px 0">Tres pasos y entrás.</h2>
     <p class="muted" style="max-width:420px">Lo que completes acá arma tu inicio, tu carta y tu plan. Podés cambiarlo cuando quieras desde tu perfil.</p></div></div>
     <div class="form"><div class="caja"><div class="progreso-pasos">${[0, 1, 2].map(i => `<i class="${i <= p ? 'on' : ''}"></i>`).join('')}</div>
     ${pasos[p]}<div class="fila" style="margin-top:20px">${p > 0 ? '<button class="btn linea" id="ob-atras">Atrás</button>' : ''}<button class="btn oro" style="flex:1" id="ob-sig">${p < 2 ? 'Siguiente' : 'Calcular mi carta y entrar'}</button></div></div></div></div>`;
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
    let tmo;
    $('#ob-lugar').oninput = e => { clearTimeout(tmo); const q = e.target.value.trim(); d.lugar = null; if (q.length < 3) { $('#ob-sug').innerHTML = ''; return; } tmo = setTimeout(() => buscarCiudad(q), 300); };
  }
  function buscarCiudad(q) {
    const locales = CIUDADES.filter(c => c[0].toLowerCase().includes(q.toLowerCase())).map(c => ({ n: c[0], lat: c[1], lon: c[2], tz: c[3] }));
    const pintar = lista => { $('#ob-sug').innerHTML = lista.length ? `<div class="sugerencias">${lista.slice(0, 6).map((c, i) => `<button data-i="${i}">${esc(c.n)}</button>`).join('')}</div>` : '';
      $('#ob-sug').querySelectorAll('button').forEach(b => b.onclick = () => { const c = lista[+b.dataset.i]; Object.assign(d, { lugar: c.n, lat: c.lat, lon: c.lon, zona: c.tz }); $('#ob-lugar').value = c.n; $('#ob-sug').innerHTML = ''; }); };
    pintar(locales);
    fetch(`https://geocoding-api.open-meteo.com/v1/search?name=${encodeURIComponent(q)}&count=6&language=es`).then(r => r.json()).then(j => {
      if (!j.results) return; pintar(j.results.map(r => ({ n: [r.name, r.admin1, r.country].filter(Boolean).join(', '), lat: r.latitude, lon: r.longitude, tz: r.timezone })));
    }).catch(() => {});
  }
  if (p > 0) $('#ob-atras').onclick = () => { leer(); OB.paso--; vistaOnboarding(); };
  $('#ob-sig').onclick = () => {
    leer();
    if (p === 0 && !d.nombre) return toast('Escribí tu nombre');
    if (p === 1) {
      if (!d.fecha) return toast('Falta tu fecha de nacimiento');
      if (!d.sinHora && !d.hora) return toast('Poné tu hora o marcá "No sé mi hora"');
      if (!d.lugar) { const c = CIUDADES.find(c => c[0].toLowerCase().startsWith((d.lugarTxt || '').toLowerCase().split(',')[0]) && d.lugarTxt); if (c) Object.assign(d, { lugar: c[0], lat: c[1], lon: c[2], zona: c[3] }); else return toast('Elegí tu ciudad de la lista'); }
      try { S.nacimiento = { fecha: d.fecha, hora: d.hora, horaConocida: !d.sinHora, lugar: d.lugar, lat: d.lat, lon: d.lon, zona: d.zona }; CARTA = null; OB.vistaPrev = bodygraph(carta().dh, 230); } catch (e) { console.error(e); }
    }
    if (p < 2) { OB.paso++; vistaOnboarding(); return; }
    S.nombre = d.nombre; S.wa = d.wa; S.trato = d.trato; S.negocio = { modelo: d.modelo, publica: d.publica, factura: d.factura, retos: d.retos || [], clase: d.clase };
    S.onboarding = true; S.miembroDesde = S.miembroDesde || new Date().toISOString(); guardar();
    calculando();
  };
}
function calculando() {
  $('#app').innerHTML = `<div style="min-height:100vh;display:grid;place-items:center;text-align:center" class="vista"><div>
    <div style="margin:0 auto 26px;width:150px;animation:latido 1.4s ease-in-out infinite">${logoSinapsis(150, true)}</div>
    <div class="eyebrow">Calculando</div><h2 style="margin-top:10px" id="calc-t">Ubicando el cielo de tu nacimiento…</h2></div></div>`;
  const frases = ['Ubicando el cielo de tu nacimiento…', 'Conectando tus 26 activaciones…', 'Armando tu carta astral…', 'Preparando tu centro…'];
  let i = 0; const t = setInterval(() => { i++; if (i >= frases.length) { clearInterval(t); location.hash = 'carta'; render(); return; } $('#calc-t').textContent = frases[i]; }, 850);
}

/* ---------------- shell ---------------- */
const NAV = [
  ['grupo', 'Tu centro'], ['inicio', 'Inicio', 'casa'], ['carta', 'Tu carta', 'estrella'], ['biblioteca', 'Biblioteca', 'libro'],
  ['grupo', 'Herramientas'], ['estudio', 'Estudio Lumen', 'film'], ['orbita', 'Órbita', 'orbita', 'nuevo'],
  ['grupo', 'Crecer'], ['mentoria', 'Mentoría', 'corona'], ['camino', 'Tu camino', 'escalera'], ['insignias', 'Insignias', 'medalla']
];
function shell(contenido) {
  const ini = (S.nombre || 'A').trim()[0].toUpperCase();
  const nav = NAV.map(n => {
    if (n[0] === 'grupo') return `<div class="grupo">${n[1]}</div>`;
    const p = PIEZAS.find(x => x.ruta === n[0]);
    const bloq = (p && !tiene(p)) || (n[0] === 'mentoria' && rango() < 4);
    const chip = n[0] === 'mentoria' && rango() < 4 ? '<span class="chip nuevo">Aplicar</span>' : bloq ? `<span class="chip">${ico('candado', 'style="width:11px;height:11px"')}</span>` : n[3] === 'nuevo' ? '<span class="chip nuevo">Nuevo</span>' : '';
    return `<button class="${ruta === n[0] ? 'on' : ''}" data-ir="${n[0]}">${ico(n[2])}<span>${n[1]}</span>${chip}</button>`;
  }).join('');
  const r = RANGOS[rango()];
  $('#app').innerHTML = `<div class="shell">
    <aside class="side"><div class="marca"><div class="logo">${logoSinapsis(84, true)}</div><div><b>SINAPSIS</b><small>Centro de creadores</small></div></div>
      <nav class="nav">${nav}</nav>
      <div class="pie"><button class="mini-yo" data-ir="perfil" style="width:100%"><div class="avatar">${esc(ini)}</div><div style="text-align:left"><div style="font-size:13.5px">${esc(S.nombre || 'Tu perfil')}</div><div class="tenue" style="font-size:11px;letter-spacing:.15em;text-transform:uppercase">${r.n}</div></div></button>
      <div class="ayuda">¿Te trabaste con algo? Respondemos en el día.<button onclick="__toast('Abriría WhatsApp de soporte')">${ico('wa', 'style="width:13px;height:13px;stroke:currentColor;fill:none;vertical-align:-2px"')} WhatsApp</button></div></div>
    </aside>
    <main class="main"><div class="topbar"><span class="punto"></span><span class="eyebrow" style="color:var(--hueso2)">${tituloRuta()}</span><span class="sp"></span>
      <div class="demo"><span>Ver como:</span><select id="demo-sel">${Object.entries(PERFILES_DEMO).map(([k, v]) => `<option value="${k}" ${S.demo === k ? 'selected' : ''}>${v.etiqueta}</option>`).join('')}</select></div>
      <span class="tenue" id="reloj" style="font-size:12px;letter-spacing:.12em"></span>
      <button class="icono-btn" id="btn-notif" title="Avisos">${ico('campana')}<span class="badge"></span></button></div>
      <div class="vista">${contenido}</div></main>
    <nav class="bnav">${[['inicio', 'Inicio', 'casa'], ['biblioteca', 'Biblioteca', 'libro'], ['estudio', 'Estudio', 'film'], ['carta', 'Carta', 'estrella'], ['perfil', 'Perfil', 'usuario']].map(n => `<button class="${ruta === n[0] ? 'on' : ''}" data-ir="${n[0]}">${ico(n[2])}${n[1]}</button>`).join('')}</nav>
  </div>
`;
  document.querySelectorAll('[data-ir]').forEach(b => b.onclick = () => ir(b.dataset.ir));
  $('#demo-sel').onchange = e => { const v = PERFILES_DEMO[e.target.value]; S.demo = e.target.value; S.rango = v.rango; S.compras = [...v.compras]; guardar(); render(); toast('Ahora ves la app como: ' + v.etiqueta); };
  $('#btn-notif').onclick = avisos;
  const reloj = () => { const el = $('#reloj'); if (el) el.textContent = new Date().toLocaleString('es-AR', { weekday: 'long', day: 'numeric', month: 'long', hour: '2-digit', minute: '2-digit' }); };
  reloj(); clearInterval(window.__rl); window.__rl = setInterval(reloj, 30000);
  pintarPlayer();
}
function tituloRuta() { return { inicio: 'Centro de operaciones', carta: 'Tu carta', biblioteca: 'Biblioteca', estudio: 'Estudio Lumen', orbita: 'Órbita', mentoria: 'Mentoría 1 a 1', camino: 'Tu camino', insignias: 'Insignias', perfil: 'Tu perfil' }[ruta] || ''; }
function ir(r) { location.hash = r; }
window.__ir = ir; window.__toast = toast;
function avisos() {
  modal(`<div class="cab"><h3>Avisos</h3><button class="btn linea chico" data-cerrar>Cerrar</button></div>
   ${[['calendario', 'Directo del jueves 19:00', 'Revisión de videos en vivo. Te mandamos el link 1 h antes.'], ['film', 'Formato nuevo en Estudio Lumen', '"Lista de etapas": el formato de los reels que más se guardan.'], ['medalla', 'Te faltan 2 días para "Racha de 7 días"', 'Publicá hoy y mañana para ganarla.']]
     .map(a => `<div class="lista-item" style="margin-bottom:8px"><div class="ico">${ico(a[0])}</div><div><b style="font-weight:500">${a[1]}</b><div class="muted" style="font-size:12.5px">${a[2]}</div></div></div>`).join('')}`);
}

/* ---------------- INICIO ---------------- */
function vInicio() {
  const c = carta(), dh = c?.dh, r = RANGOS[rango()];
  const hoy = Carta.cartaAstral(new Date(), null, null, false), solHoy = Carta.puerta(Carta.lonSol(Astronomy.MakeTime(new Date())));
  const focos = S.focos || (S.focos = {});
  const tareas = [
    ['instalar', 'Instalá Estudio Lumen', 'Un texto para pegar en Claude Code. 5 minutos.', 'estudio'],
    ['primer', 'Editá tu primer video', 'Mandá un video crudo y pedí un formato.', 'estudio'],
    ['carta', 'Leé cómo crear según tu carta', `Sos ${dh ? dh.tipo : '—'}: tu forma de grabar es distinta.`, 'carta'],
    ['cuenta', 'Conectá tu primera cuenta a Órbita', 'Para que publique sola todos los días.', 'orbita']
  ];
  const hechas = tareas.filter(t => focos[t[0]]).length;
  const siguiente = tareas.find(t => !focos[t[0]]);
  const piezasMias = PIEZAS.filter(tiene), completas = piezasMias.filter(p => (S.completas || []).includes(p.id)).length;
  const pct = piezasMias.length ? Math.round(completas / piezasMias.length * 100) : 0;
  const prox = proximaInsignia();
  return `
  <div class="fila" style="justify-content:space-between;margin-bottom:22px;flex-wrap:wrap;gap:10px">
    <div><div class="eyebrow">${saludo()}</div><h1 style="margin-top:6px">${esc((S.nombre || '').split(' ')[0] || 'Hola')}, este es tu <em>centro</em>.</h1></div>
    <div class="card" style="padding:12px 16px;display:flex;gap:14px;align-items:center"><span style="font-size:22px;color:var(--oro)">☽&#xFE0E;</span>
      <div style="font-size:12.5px"><div class="tenue" style="font-size:10px;letter-spacing:.2em;text-transform:uppercase">Hoy en el cielo</div>Luna en <b>${hoy.planetas.Moon.signo}</b> · Sol en puerta <b>${solHoy.puerta}</b></div></div>
  </div>

  <div class="grid g12">
    <div class="card oro ficha">
      <div class="eyebrow" style="font-size:9.5px">${new Date().toLocaleDateString('es-AR', { weekday: 'long', day: 'numeric', month: 'long' })}</div>
      <div class="sello">${dh ? bodygraph(dh, 110) : ''}</div>
      <h2>${esc(S.nombre || '')}</h2>
      <div class="tags"><span class="tag oro">● ${r.n}</span>${dh ? `<span class="tag">${dh.tipo}</span><span class="tag">${dh.perfil}</span>` : ''}${c?.astro.asc ? `<span class="tag">Asc. ${c.astro.asc.signo}</span>` : ''}</div>
      <button class="btn linea" style="width:100%" data-go="carta">Ver mi carta completa</button>
    </div>
    <div class="card">
      <div class="cab"><div class="eyebrow">Tu foco de hoy</div><span class="tenue" style="font-size:12px">${hechas}/${tareas.length} hechos</span></div>
      ${siguiente ? `<div class="foco" style="margin-bottom:16px"><div class="n">${tareas.indexOf(siguiente) + 1}</div><div style="flex:1"><h3>${siguiente[1]}</h3><p class="muted">${siguiente[2]}</p></div><button class="btn oro chico" data-go="${siguiente[3]}">Ir</button></div>` : '<h3 style="margin-bottom:12px">Todo al día. Hoy, a crear.</h3>'}
      ${tareas.map(t => `<label class="lista-item" style="margin-bottom:8px;cursor:pointer;padding:11px 14px"><input type="checkbox" data-foco="${t[0]}" ${focos[t[0]] ? 'checked' : ''} style="width:auto;accent-color:#D9A441"><span style="${focos[t[0]] ? 'text-decoration:line-through;color:var(--tenue)' : ''}">${t[1]}</span><span class="flecha">›</span></label>`).join('')}
    </div>
  </div>

  <div class="grid g3" style="margin-top:18px">
    ${['estudio', 'orbita'].map(id => { const p = PIEZAS.find(x => x.id === id), ok = tiene(p); return `
      <button class="card pieza ${ok ? '' : 'bloq'}" data-go="${p.ruta}" style="text-align:left">
        <div class="portada" style="background:${p.fondo};height:110px">${ok ? '' : `<div class="candado">${ico('candado')}</div>`}<div class="tit" style="font-size:24px">${p.tit}</div></div>
        <div class="cuerpo"><span class="muted">${p.sub}</span><span class="tag ${ok ? 'ok' : 'oro'}" style="align-self:flex-start">${ok ? 'Abrir' : 'Ver qué incluye'}</span></div></button>`; }).join('')}
    <div class="card">
      <div class="eyebrow">Próximo directo</div><h3 style="margin:8px 0 4px">Revisión de videos en vivo</h3>
      <p class="muted" style="font-size:13px">Jueves 19:00 (hora de Argentina). Traé un video y lo editamos juntos.</p>
      <div class="serif" style="font-size:30px;color:var(--oro2);margin:10px 0" id="cuenta-directo">${cuentaAtras(proximoDirecto())}</div>
      <button class="btn linea chico" onclick="__toast('Agregado a tu calendario')">${ico('calendario', 'style="width:14px;height:14px;stroke:currentColor;fill:none"')} Agendar</button>
    </div>
  </div>

  <div class="grid g2" style="margin-top:18px">
    <div class="card"><div class="cab"><div class="eyebrow">Tu formación</div><button class="btn linea chico" data-go="biblioteca">Biblioteca</button></div>
      <div class="fila" style="gap:24px">${anillo(pct, 'Completo')}<div style="flex:1">${piezasMias.slice(0, 4).map(p => { const v = (S.completas || []).includes(p.id) ? 100 : (S.avance?.[p.id] || 0); return `<div style="margin-bottom:12px"><div class="fila" style="justify-content:space-between;font-size:13px"><span>${p.tit}</span><span class="tenue">${v}%</span></div><div class="barra" style="margin-top:5px"><i style="width:${v}%"></i></div></div>`; }).join('')}</div></div>
    </div>
    <div class="card"><div class="cab"><div class="eyebrow">Tu próxima insignia</div><button class="btn linea chico" data-go="insignias">Ver todas</button></div>
      ${prox ? `<div class="fila" style="gap:18px"><div class="medalla no" style="margin:0">${prox.ini}</div><div style="flex:1"><h3>${prox.n}</h3><p class="muted" style="font-size:13px">${prox.falta}</p><div class="barra" style="margin-top:8px"><i style="width:${prox.pct}%"></i></div></div></div>` : ''}
      <div class="sep"></div>
      <div class="fila" style="justify-content:space-between"><div><div class="tenue" style="font-size:11px;letter-spacing:.2em;text-transform:uppercase">Tu rango</div><div class="serif" style="font-size:24px;color:var(--oro2)">${r.n}</div></div>
      ${rango() < 5 ? `<div style="text-align:right"><div class="tenue" style="font-size:12px">Siguiente: ${RANGOS[rango() + 1].n}</div><button class="btn linea chico" style="margin-top:6px" data-go="camino">Qué desbloquea</button></div>` : ''}</div>
    </div>
  </div>

  <div class="card" style="margin-top:18px" id="sala"><div class="cab"><div><div class="eyebrow">Sala de sonido</div><h3 style="margin-top:6px">Ambiente para crear</h3></div><span class="tenue" style="font-size:12px">Sigue sonando mientras navegás</span></div>
    <div class="pistas">${PISTAS.map(p => `<button class="pista ${SONIDO.pista === p.id ? 'on' : ''}" data-id="${p.id}" onclick="__sonar('${p.id}')"><b>${p.n}</b><span class="muted" style="font-size:12px">${p.d}</span></button>`).join('')}</div>
  </div>`;
}
function anillo(pct, lbl, tam = 150) {
  const r = tam / 2 - 9, C = 2 * Math.PI * r;
  return `<div class="anillo" style="width:${tam}px;height:${tam}px"><svg width="${tam}" height="${tam}"><circle cx="${tam / 2}" cy="${tam / 2}" r="${r}" stroke="#26241f" stroke-width="6" fill="none"/><circle cx="${tam / 2}" cy="${tam / 2}" r="${r}" stroke="url(#ag)" stroke-width="6" fill="none" stroke-linecap="round" stroke-dasharray="${C}" stroke-dashoffset="${C * (1 - pct / 100)}"/><defs><linearGradient id="ag"><stop offset="0" stop-color="#8A6420"/><stop offset="1" stop-color="#F0C873"/></linearGradient></defs></svg><div class="num"><div>${pct}%<small>${lbl}</small></div></div></div>`;
}
function proximaInsignia() {
  for (const f of INSIGNIAS) for (const [n, k, meta] of f.items) { const v = STATS[k]; if (v < meta) { const fal = meta - v; return { n, ini: n.split(' ').map(w => w[0]).join('').slice(0, 2).toUpperCase(), pct: Math.round(v / meta * 100), falta: `Te ${fal === 1 ? 'falta' : 'faltan'} ${k === 'vistas' ? fmt(fal) + ' vistas' : fal + ' ' + ({ videos: 'videos', ventas: 'ventas', racha: 'días seguidos', referidos: 'referidos' }[k])}.` }; } }
}

/* ---------------- CARTA ---------------- */
let tabCarta = 'dh';
function vCarta() {
  const c = carta();
  if (!c) return `<div class="card"><h3>Completá tus datos de nacimiento</h3><button class="btn oro" style="margin-top:12px" data-go="perfil">Ir a mi perfil</button></div>`;
  const { dh, astro } = c, n = S.nacimiento, t = TX.tipos[dh.tipo];
  const tabs = `<div class="tabs">${[['dh', 'Diseño Humano'], ['astro', 'Carta astral'], ['aplicado', 'Aplicado a tu contenido']].map(x => `<button class="${tabCarta === x[0] ? 'on' : ''}" data-tab="${x[0]}">${x[1]}</button>`).join('')}</div>`;
  const cab = `<div class="eyebrow">Tu carta</div><h1 style="margin:6px 0 4px">${esc((S.nombre || '').split(' ')[0])}, sos <em>${dh.tipo}</em> ${dh.perfil}</h1>
    <p class="muted">Nacimiento: ${new Date(n.fecha + 'T12:00').toLocaleDateString('es-AR', { day: 'numeric', month: 'long', year: 'numeric' })}${n.horaConocida ? ' · ' + n.hora + ' h' : ' · hora desconocida'} · ${esc(n.lugar)}</p>
    ${n.horaConocida ? '' : '<p class="tag oro" style="margin-top:10px">Sin hora exacta: el ascendente no se calcula y algunas líneas pueden variar</p>'}`;
  let cuerpo = '';
  if (tabCarta === 'dh') {
    const act = (lado) => Object.entries(dh.activaciones[lado]).map(([k, v]) => `<tr><td>${TX.glifos[k]}&#xFE0E;</td><td>${TX.nombresPl[k]}</td><td style="text-align:right;color:${lado === 'personalidad' ? '#EDE6D8' : '#d27a62'}">${v.puerta}.${v.linea}</td></tr>`).join('');
    const [l1, l2] = dh.perfil.split('/');
    cuerpo = `<div class="carta-grid">
      <div class="card oro">${bodygraph(dh, 360)}<div class="leyenda"><span><i style="background:#EDE6D8"></i>Personalidad (consciente)</span><span><i style="background:#B5523B"></i>Diseño (inconsciente)</span></div></div>
      <div class="grid" style="gap:18px">
        <div class="datos-carta">
          <div class="dato"><small>Tipo</small><b>${dh.tipo}</b></div><div class="dato"><small>Estrategia</small><b>${t.estrategia}</b></div>
          <div class="dato"><small>Autoridad</small><b>${dh.autoridad}</b></div><div class="dato"><small>Perfil</small><b>${dh.perfil}</b></div>
          <div class="dato"><small>Definición</small><b>${dh.definicion}</b></div><div class="dato"><small>Cruz</small><b style="font-size:19px">${dh.cruz[0]}/${dh.cruz[1]} | ${dh.cruz[2]}/${dh.cruz[3]}</b></div>
        </div>
        <div class="card"><div class="eyebrow">Qué significa</div>
          <h3 style="margin:8px 0 6px">${dh.tipo}</h3><p class="muted">${t.esencia}</p>
          <div class="grid g2" style="margin-top:14px;gap:12px"><div class="dato"><small>Cuando vas bien sentís</small><b style="font-size:20px">${t.firma}</b></div><div class="dato"><small>Señal de que te desviaste</small><b style="font-size:20px">${t.nosi}</b></div></div>
          <div class="sep"></div><h3 style="font-size:19px">Tu autoridad: ${dh.autoridad}</h3><p class="muted">${TX.autoridades[dh.autoridad]}</p>
          <div class="sep"></div><h3 style="font-size:19px">Tu perfil ${dh.perfil}</h3><p class="muted">Línea ${l1} · ${TX.lineas[l1]}<br>Línea ${l2} · ${TX.lineas[l2]}</p>
        </div>
      </div></div>
      <div class="grid g2" style="margin-top:18px">
        <div class="card"><div class="eyebrow">Tus 9 centros</div><div style="margin-top:12px">${Object.keys(TX.centros).map(k => { const d = dh.definidos.includes(k), x = TX.centros[k]; return `<div class="fila" style="padding:9px 0;border-bottom:1px solid #201f1c;align-items:flex-start"><span style="width:10px;height:10px;border-radius:50%;margin-top:6px;flex:none;${d ? 'background:var(--oro)' : 'border:1px solid #4a443a'}"></span><div><b style="font-weight:500">${x[0]}</b> <span class="tenue" style="font-size:11px">${d ? 'DEFINIDO' : 'ABIERTO'}</span><div class="muted" style="font-size:12.5px">${d ? x[1] : x[2]}</div></div></div>`; }).join('')}</div></div>
        <div class="card"><div class="eyebrow">Tus activaciones</div><div class="grid g2" style="gap:14px;margin-top:10px"><div><div class="tenue" style="font-size:11px;letter-spacing:.2em;margin-bottom:6px">PERSONALIDAD</div><table class="tabla-act">${act('personalidad')}</table></div><div><div class="tenue" style="font-size:11px;letter-spacing:.2em;margin-bottom:6px">DISEÑO</div><table class="tabla-act">${act('diseno')}</table></div></div>
        <p class="tenue" style="font-size:11.5px;margin-top:12px">Canales definidos: ${dh.canales.map(c => c.join('-')).join(' · ') || 'ninguno'}</p></div>
      </div>`;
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
    </div>
    <div class="card" style="margin-top:18px;display:flex;align-items:center;gap:18px;flex-wrap:wrap"><div style="flex:1;min-width:240px"><div class="eyebrow">Formación incluida</div><h3 style="margin-top:6px">Tu carta aplicada: 5 clases cortas</h3><p class="muted">Cómo grabar, cuánto publicar y cómo vender según tu diseño.</p></div><button class="btn oro" data-go="biblioteca">Empezar</button></div>`;
  }
  return cab + tabs + cuerpo;
}

/* ---------------- BIBLIOTECA ---------------- */
let filtroBib = 'Todas';
function vBiblioteca() {
  const tipos = ['Todas', 'Herramienta', 'Formación', 'Ruta', 'Plantilla'];
  const lista = PIEZAS.filter(p => filtroBib === 'Todas' || p.tipo === filtroBib);
  return `<div class="eyebrow">Biblioteca</div><h1 style="margin:6px 0">Todo lo que tenés para <em>crear</em></h1>
  <p class="muted">Lo que compraste es tuyo para siempre. Lo demás se abre con tu membresía o se compra suelto.</p>
  <div class="fila" style="margin-top:18px"><input placeholder="Buscar por título o tema…" id="bib-q" style="max-width:420px"></div>
  <div class="filtros">${tipos.map(t => `<button class="${filtroBib === t ? 'on' : ''}" data-filtro="${t}">${t}</button>`).join('')}</div>
  <div class="grid g3" id="bib-grid">${lista.map(tarjetaPieza).join('')}</div>`;
}
function tarjetaPieza(p) {
  const ok = tiene(p), hecha = (S.completas || []).includes(p.id);
  return `<div class="card pieza ${ok ? '' : 'bloq'}" data-pieza="${p.id}" data-busca="${esc((p.tit + ' ' + p.sub + ' ' + p.tipo).toLowerCase())}">
    <div class="portada" style="background:${p.fondo}">${ok ? '' : `<div class="candado">${ico('candado')}</div>`}
      <div style="position:absolute;right:18px;bottom:14px;opacity:.5">${ico(p.icono, 'style="width:54px;height:54px;stroke:#D9A441;fill:none;stroke-width:1"')}</div>
      <div class="tit">${p.tit}</div></div>
    <div class="cuerpo"><div class="fila" style="justify-content:space-between"><span class="tenue" style="font-size:10.5px;letter-spacing:.2em;text-transform:uppercase">${p.fecha}</span>
      ${ok ? (hecha ? '<span class="tag ok">✓ Completada</span>' : '<span class="tag ok">Tuya</span>') : `<span class="tag oro">${RANGOS[p.min].n}+</span>`}</div>
      <span class="muted">${p.sub}</span><span class="tag" style="align-self:flex-start;margin-top:auto">${p.tipo}${p.lecciones ? ' · ' + p.lecciones + ' clases' : ''}</span>
      ${ok ? '' : `<div class="fila" style="margin-top:8px">${p.precio ? `<button class="btn oro chico" style="flex:1" data-comprar="${p.id}">Desbloquear · USD ${p.precio}</button>` : ''}<button class="btn linea chico" data-vista="${p.id}">Qué incluye</button></div>`}
    </div></div>`;
}
function abrirPieza(id) {
  const p = PIEZAS.find(x => x.id === id);
  if (!tiene(p)) return ventaPieza(p);
  if (p.ruta) return ir(p.ruta);
  const n = p.lecciones || 6, av = S.avance?.[p.id] || 0, hechas = Math.round(av / 100 * n);
  const m = modal(`<div class="cab"><div><div class="eyebrow">${p.tipo}</div><h2 style="margin-top:6px">${p.tit}</h2></div><button class="btn linea chico" data-cerrar>Cerrar</button></div>
    <p class="muted">${p.sub}</p><div class="barra" style="margin:14px 0"><i style="width:${av}%"></i></div>
    ${Array.from({ length: Math.min(n, 6) }, (_, i) => `<div class="lista-item" style="margin-bottom:7px;padding:10px 14px"><div class="ico" style="width:30px;height:30px">${i < hechas ? '✓' : ico('play')}</div><span>Clase ${i + 1}</span><span class="flecha">${i < hechas ? 'Vista' : '4 min'}</span></div>`).join('')}
    <button class="btn oro" style="width:100%;margin-top:10px" id="pz-av">${av >= 100 ? 'Repasar' : 'Marcar la próxima clase como vista'}</button>`);
  m.querySelector('#pz-av').onclick = () => { S.avance = S.avance || {}; S.avance[p.id] = Math.min(100, av + Math.ceil(100 / n)); if (S.avance[p.id] >= 100) { S.completas = [...new Set([...(S.completas || []), p.id])]; toast('¡Completaste ' + p.tit + '!'); } guardar(); m.remove(); render(); };
}
function ventaPieza(p) {
  const incluye = { orbita: ['Cuentas automáticas por producto o nicho', 'Kit de cuenta: logo, portada, fijados y destacadas', 'Publica sola en Instagram y Facebook', 'Variantes automáticas de lo que funciona', 'Panel de vistas → clics → ventas'], ruta30: ['30 días con una tarea por día', 'Plantillas de guion para cada día', 'Revisión en el directo mensual'], formatos: ['12 formatos desarmados plano por plano', 'Cuándo usar cada uno', 'El pedido exacto para Estudio Lumen'], guiones: ['Guiones para vender, educar y conectar', 'Estructura de 30, 60 y 90 segundos'], ganchos: ['300 primeras frases por objetivo', 'Ordenadas por nicho'], prompts: ['40 prompts probados', 'Para ideas, guiones y descripciones'], estudio: ['Editor con IA instalado en tu compu', '12 formatos listos', 'Editor visual'] }[p.id] || [];
  const m = modal(`<div class="portada" style="background:${p.fondo};height:130px;margin:-22px -22px 18px;border-bottom:1px solid var(--linea);position:relative"><div class="tit serif" style="position:absolute;left:22px;bottom:14px;font-size:30px">${p.tit}</div></div>
    <p class="muted">${p.sub}</p><div style="margin:14px 0">${incluye.map(i => `<div class="check"><i>✓</i><span>${i}</span></div>`).join('')}</div>
    <div class="dato" style="margin-bottom:14px"><small>Incluida desde el rango</small><b style="font-size:20px">${RANGOS[p.min].n}</b></div>
    <div class="fila">${p.precio ? `<button class="btn oro" style="flex:1" id="vp-comprar">Comprar suelto · USD ${p.precio}</button>` : ''}<button class="btn linea" data-cerrar>Ahora no</button></div>
    <p class="tenue" style="font-size:11.5px;margin-top:10px">Pago único. Queda tuyo para siempre, aunque después no sigas en la membresía.</p>`);
  const b = m.querySelector('#vp-comprar'); if (b) b.onclick = () => comprar(p.id, m);
}
function comprar(id, m) {
  const p = PIEZAS.find(x => x.id === id);
  (m || document).querySelector?.('.modal') ;
  const f = modal(`<div class="eyebrow">Pago seguro</div><h3 style="margin:8px 0 14px">${p.tit} · USD ${p.precio}</h3>
    <div class="campo"><label>Tarjeta</label><input value="4242 4242 4242 4242"></div><div class="grid g2" style="gap:12px"><div class="campo"><label>Vence</label><input value="12/29"></div><div class="campo"><label>CVC</label><input value="123"></div></div>
    <button class="btn oro" style="width:100%" id="pg-ok">Pagar USD ${p.precio}</button><p class="tenue" style="font-size:11.5px;margin-top:8px">Prototipo: no se cobra nada.</p>`);
  f.querySelector('#pg-ok').onclick = () => { S.compras = [...new Set([...(S.compras || []), id])]; guardar(); f.remove(); m && m.remove(); toast('Listo: ' + p.tit + ' ya es tuya'); render(); };
}

/* ---------------- ESTUDIO LUMEN ---------------- */
let pasoEstudio = 'instalar';
const FORMATOS = [
  ['Místico · tarjetas neón', 'Imágenes en tarjetas con borde de luz que flotan sobre tu cabeza o donde apuntás. Subtítulo blanco una palabra por vez.', 'Editame este video en formato místico'],
  ['Cinético · ilustración', 'Palabras que se suman y una palabra clave gigante; ilustraciones de puntitos a pantalla completa.', 'Editalo en formato cinético'],
  ['Motion UI · presentador', 'Te achica en un marco y aparecen paneles animados, textos detrás tuyo y capas 3D.', 'Hacelo en formato motion con presentador'],
  ['Lista de etapas', 'Una lista numerada con imagen oscura por etapa y tipografía serif. El que más se guarda.', 'Armalo como lista de etapas'],
  ['Corte limpio', 'Saca silencios, retomas y muletillas sin cortar palabras. Ideal para hablar a cámara.', 'Hacé solo el corte limpio'],
  ['Largo a cortos', 'De un video largo elige los mejores momentos y te arma varios reels.', 'Sacame 5 reels de este video largo']
];
function vEstudio() {
  const p = PIEZAS.find(x => x.id === 'estudio');
  if (!tiene(p)) return paginaBloqueada(p, 'Editá tus videos pidiéndolo con palabras.', ['Subís el video crudo, elegís un formato, recibís el video listo para subir.', 'Corta silencios y retomas sin partir palabras.', '12 formatos con el estilo de los reels que funcionan.']);
  const llave = 'SN-' + (S.email || 'demo').split('@')[0].slice(0, 4).toUpperCase() + '-8F3A';
  const pasos = [['instalar', 'Instalar'], ['usar', 'Usarlo'], ['formatos', 'Formatos'], ['videos', 'Tus videos'], ['pedidos', 'Pedí una mejora']];
  let c = '';
  if (pasoEstudio === 'instalar') c = `<h2>Instalalo <em>una vez</em></h2><p class="muted" style="margin:6px 0 18px">Copiá este texto, abrí Claude Code en una carpeta nueva, pegalo y apretá Enter. Se instala solo.</p>
    <div class="codigo">Instalá Estudio Lumen con este comando y seguí los pasos que te muestre:
irm https://estudio.tudominio.com/instalar/${llave} | iex<button class="btn linea chico copiar" onclick="__copiar('Instalá Estudio Lumen con este comando: irm https://estudio.tudominio.com/instalar/${llave} | iex')">Copiar</button></div>
    <p class="tenue" style="font-size:12px;margin:8px 0 18px">Tu llave (${llave}) es personal. Si se comparte, se desactiva.</p>
    ${['Abrí Claude Code', 'Elegí o creá una carpeta "Mis videos"', 'Pegá el texto y Enter', 'Esperá ~5 minutos mientras instala', 'Contale tu marca: nombre, colores y tipografía'].map((t, i) => `<div class="check"><i>${i + 1}</i><span>${t}</span></div>`).join('')}
    <div class="card" style="margin-top:16px;padding:16px"><b>Qué se instala:</b> <span class="muted">el editor, el cortador de silencios, los subtítulos, la música por emoción, el quitafondos, los formatos y el editor visual.</span></div>`;
  if (pasoEstudio === 'usar') c = `<h2>Usarlo es <em>pedirlo</em></h2><p class="muted" style="margin:6px 0 18px">Dejá tu video crudo en la carpeta <b>crudos</b> y pedí con palabras.</p><div class="fila" style="flex-wrap:wrap;gap:12px;margin-bottom:20px"><span class="tag oro" style="font-size:12px;padding:9px 18px">📱 Vos grabás</span><span style="color:var(--oro)">→</span><span class="tag oro" style="font-size:12px;padding:9px 18px">🧠 Claude edita</span><span style="color:var(--oro)">→</span><span class="tag oro" style="font-size:12px;padding:9px 18px">🎬 Video listo</span></div>
    <div class="grid g3" style="gap:12px;margin-bottom:18px">${[['1', 'Grabá', 'Con el celular, sin editar nada.'], ['2', 'Pedí', '"Editame este video en formato místico."'], ['3', 'Recibí', 'El video listo en la carpeta videos, en v1, v2…']].map(x => `<div class="dato"><small>Paso ${x[0]}</small><b>${x[1]}</b><div class="muted" style="font-size:12.5px">${x[2]}</div></div>`).join('')}</div>
    <div class="eyebrow" style="margin-bottom:8px">Ejemplos para copiar</div>
    ${['Editame el último video en formato lista de etapas', 'Más ritmo y sacá la parte donde me trabo', 'Hacé 3 versiones con distinta música', 'Sacame la miniatura con mi cara y el título grande'].map(t => `<div class="codigo" style="margin-bottom:8px">${t}<button class="btn linea chico copiar" onclick="__copiar('${t}')">Copiar</button></div>`).join('')}
    <p class="muted" style="margin-top:12px;font-size:13px">También desde el celular: con el control remoto de Claude Code le pedís ediciones mientras estás afuera.</p>`;
  if (pasoEstudio === 'formatos') c = `<h2>Formatos</h2><p class="muted" style="margin:6px 0 18px">Cada formato tiene su frase. Copiala y pegala en Claude Code.</p>
    <div class="grid g3">${FORMATOS.map((f, i) => `<div class="card formato"><div class="prev"><div class="tel">${previewFormato(i)}</div></div><div class="cuerpo"><h3 style="font-size:20px">${f[0]}</h3><p class="muted" style="font-size:12.5px;margin:4px 0 10px">${f[1]}</p><button class="btn linea chico" onclick="__copiar('${f[2]}')">Copiar pedido</button></div></div>`).join('')}</div>`;
  if (pasoEstudio === 'videos') c = `<h2>Tus videos</h2><p class="muted" style="margin:6px 0 18px">Lo que editó tu Estudio (se sincroniza con tu carpeta).</p>
    ${[['despertar-v2.mp4', 'Lista de etapas', 'Hoy', 'Listo'], ['despertar-v1.mp4', 'Lista de etapas', 'Hoy', 'Reemplazado'], ['caso-cliente-v1.mp4', 'Motion UI', 'Ayer', 'Listo'], ['rutina-mañana.mp4', 'Místico', 'Lun', 'Listo']].map(v => `<div class="lista-item" style="margin-bottom:8px"><div class="ico">${ico('film')}</div><div><b style="font-weight:500">${v[0]}</b><div class="tenue" style="font-size:12px">${v[1]} · ${v[2]}</div></div><span class="tag ${v[3] === 'Listo' ? 'ok' : ''}" style="margin-left:auto">${v[3]}</span></div>`).join('')}`;
  if (pasoEstudio === 'pedidos') c = `<h2>Pedí una mejora</h2><p class="muted" style="margin:6px 0 18px">¿Viste un reel que te gustaría replicar? Pegá el link. Los pedidos más votados se suman como formato nuevo.</p>
    <div class="campo"><label>Link del reel o idea</label><input id="ped" placeholder="https://instagram.com/reel/…"></div><button class="btn oro" onclick="__toast('Recibido. Te avisamos cuando esté.')">Enviar pedido</button>
    <div class="sep"></div><div class="eyebrow" style="margin-bottom:10px">Más pedidos</div>
    ${[['Subtítulos tipo karaoke', 34], ['Formato podcast con 2 cámaras', 21], ['Antes y después', 12]].map(x => `<div class="lista-item" style="margin-bottom:8px"><span>${x[0]}</span><button class="btn linea chico" style="margin-left:auto" onclick="this.textContent='▲ ${x[1] + 1}'">▲ ${x[1]}</button></div>`).join('')}`;
  return `<div class="fila" style="justify-content:space-between;flex-wrap:wrap;gap:10px"><div><div class="eyebrow">Herramienta</div><h1 style="margin:6px 0 4px">Estudio <em>Lumen</em></h1><p class="muted">Tu editor de video con IA. Grabás, pedís, publicás.</p></div><span class="tag ok">Instalado</span></div>
  <div class="pasos" style="margin-top:22px"><nav>${pasos.map((x, i) => `<button class="${pasoEstudio === x[0] ? 'on' : ''}" data-paso="${x[0]}"><b>${i + 1}</b>${x[1]}</button>`).join('')}</nav><div class="card">${c}</div></div>`;
}
function previewFormato(i) {
  const st = [
    `<div style="position:absolute;top:22px;left:14px;right:14px;height:44px;border:1px solid #F0C873;border-radius:6px;box-shadow:0 0 12px #D9A441;background:#2a1f0e"></div><div style="position:absolute;bottom:40px;left:0;right:0;text-align:center;font:700 13px Inter;color:#fff">DESPERTAR</div>`,
    `<div style="position:absolute;inset:0;background:radial-gradient(circle,#555 1px,transparent 1.2px) 0 0/5px 5px;opacity:.5"></div><div style="position:absolute;top:60px;left:0;right:0;text-align:center;font:900 24px Inter;color:#fff">YA</div>`,
    `<div style="position:absolute;inset:16px 12px 70px;border:1px solid #D9A441;border-radius:8px"></div><div style="position:absolute;bottom:22px;left:12px;right:12px;height:30px;border-radius:6px;background:#1d1a14;border:1px solid #3a352c"></div>`,
    `${[0, 1, 2].map(k => `<div style="position:absolute;left:12px;right:12px;top:${24 + k * 42}px;height:34px;border-radius:5px;background:linear-gradient(90deg,#2b2214,#0c0b0a);font:500 10px 'Cormorant Garamond';color:#F0C873;padding:9px">${k + 1} · Etapa</div>`).join('')}`,
    `<div style="position:absolute;inset:30px 20px;border-radius:50% 50% 8px 8px;background:#2a2620"></div><div style="position:absolute;bottom:30px;left:0;right:0;text-align:center;font:600 11px Inter;color:#fff">sin silencios</div>`,
    `${[0, 1, 2].map(k => `<div style="position:absolute;top:${30 + k * 8}px;left:${16 + k * 10}px;width:56px;height:96px;border-radius:8px;border:1px solid #3a352c;background:#16130f"></div>`).join('')}`
  ];
  return st[i] || '';
}

/* ---------------- ÓRBITA ---------------- */
function vOrbita() {
  const p = PIEZAS.find(x => x.id === 'orbita');
  if (!tiene(p)) return paginaBloqueada(p, 'Cuentas que publican solas y te traen ventas.', ['Le das una idea o un producto y arma la cuenta completa: logo, portada, fijados y destacadas.', 'Publica sola en Instagram y Facebook, todos los días, en los mejores horarios.', 'Cuando un reel funciona, crea variantes automáticamente y las programa.', 'Un panel con el camino completo: vistas → perfil → clic → venta.']);
  const cuentas = [['@rutina.consciente', 'Bienestar', 8420, 12, 'Publicando'], ['@editaconia', 'Edición con IA', 2310, 9, 'Publicando'], ['@codigo.hormonal', 'Salud mujer 40+', 640, 7, 'Armando kit']];
  const dias = ['Lun', 'Mar', 'Mié', 'Jue', 'Vie', 'Sáb', 'Dom'];
  return `<div class="fila" style="justify-content:space-between;flex-wrap:wrap;gap:10px"><div><div class="eyebrow">Herramienta</div><h1 style="margin:6px 0 4px"><em>Órbita</em></h1><p class="muted">Tus cuentas publican solas. Vos mirás el panel.</p></div>
    <div class="fila"><button class="btn linea chico" onclick="__toast('Abriría el asistente: idea → cuenta completa')">+ Nueva cuenta</button><button class="btn oro chico" onclick="__toast('Sesión de alta en vivo agendada')">Agendar alta en vivo</button></div></div>
  <div class="grid" style="grid-template-columns:repeat(4,1fr);margin-top:22px">${[['Cuentas activas', '3', ''], ['Reels programados', '42', 'próximos 14 días'], ['Vistas · 7 días', '128 mil', '+38 %'], ['Clics a tu página', '1.940', '+22 %']].map(k => `<div class="card kpi"><div class="tenue" style="font-size:10.5px;letter-spacing:.2em;text-transform:uppercase">${k[0]}</div><div class="v">${k[1]}</div><div class="d">${k[2]}</div></div>`).join('')}</div>
  <div class="grid g12" style="margin-top:18px">
    <div class="card"><div class="eyebrow">El camino a la venta · 7 días</div><div class="embudo" style="margin-top:16px">${[['Vistas', 128000, 100], ['Visitas al perfil', 9100, 62], ['Clic en el link', 1940, 40], ['Llegaron a la página', 1720, 34], ['Ventas', 41, 18]].map(e => `<div class="paso"><div class="b" style="width:${e[2]}%">${fmt(e[1])}</div><span class="muted" style="font-size:12.5px">${e[0]}</span></div>`).join('')}</div>
    <p class="tenue" style="font-size:12px;margin-top:12px">Conversión de vista a venta: 0,03 % · el cuello de botella hoy es perfil → clic.</p></div>
    <div class="card"><div class="eyebrow">Tus cuentas</div>${cuentas.map(c => `<div class="lista-item" style="margin-top:10px"><div class="avatar" style="width:40px;height:40px">${c[0][1].toUpperCase()}</div><div><b style="font-weight:500">${c[0]}</b><div class="tenue" style="font-size:12px">${c[1]} · ${fmt(c[2])} seguidores · ${c[3]} en cola</div></div><span class="tag ${c[4] === 'Publicando' ? 'ok' : 'oro'}" style="margin-left:auto">${c[4]}</span></div>`).join('')}</div>
  </div>
  <div class="grid g2" style="margin-top:18px">
    <div class="card"><div class="eyebrow">Esta semana</div><div class="grid" style="grid-template-columns:repeat(7,1fr);gap:8px;margin-top:14px">${dias.map((d, i) => `<div style="text-align:center"><div class="tenue" style="font-size:11px">${d}</div>${[0, 1, 2].map(k => `<div style="height:26px;margin-top:6px;border-radius:6px;border:1px solid var(--linea);background:${(i + k) % 4 === 0 ? 'rgba(217,164,65,.25)' : 'rgba(237,230,216,.04)'}"></div>`).join('')}</div>`).join('')}</div><p class="tenue" style="font-size:12px;margin-top:10px">3 publicaciones por día por cuenta · dorado = variante automática</p></div>
    <div class="card"><div class="eyebrow">Reglas automáticas</div>
      ${[['Si un reel pasa 5.000 vistas, crear 5 variantes', true], ['Cambiar texto del gancho en cada variante', true], ['Probar otra música en cada variante', false], ['Avisarme por WhatsApp cuando algo explota', true]].map((r, i) => `<label class="lista-item" style="margin-top:10px;cursor:pointer"><span>${r[0]}</span><input type="checkbox" ${r[1] ? 'checked' : ''} style="width:auto;margin-left:auto;accent-color:#D9A441"></label>`).join('')}
    </div>
  </div>`;
}
function paginaBloqueada(p, promesa, items) {
  return `<div class="card oro" style="padding:0;overflow:hidden"><div style="height:220px;background:${p.fondo};position:relative;border-bottom:1px solid var(--linea)"><div class="candado" style="width:44px;height:44px;top:20px;right:20px">${ico('candado')}</div>
    <div style="position:absolute;left:32px;bottom:26px"><div class="eyebrow">${p.tipo}</div><h1 style="margin-top:6px">${p.tit}</h1></div></div>
    <div style="padding:28px 32px" class="grid g2"><div><h3>${promesa}</h3><div style="margin-top:14px">${items.map(i => `<div class="check"><i>✓</i><span>${i}</span></div>`).join('')}</div></div>
    <div><div class="dato"><small>Incluida desde</small><b>${RANGOS[p.min].n}</b><div class="muted" style="font-size:12.5px">${RANGOS[p.min].d}</div></div>
    <div class="fila" style="margin-top:14px;flex-wrap:wrap">${p.precio ? `<button class="btn oro" data-comprar="${p.id}">Comprar suelto · USD ${p.precio}</button>` : ''}<button class="btn linea" data-go="camino">Ver membresías</button></div>
    <p class="tenue" style="font-size:12px;margin-top:10px">¿Dudas? Escribinos por WhatsApp y te mostramos una demo en vivo.</p></div></div></div>`;
}

/* ---------------- MENTORÍA ---------------- */
function vMentoria() {
  const fases = [['Diagnóstico', 'Tu carta, tu marca y tus números de hoy.'], ['Marca', 'Mensaje, tono y estética propios.'], ['Sistema de contenido', 'Estudio Lumen + Órbita armados para vos.'], ['Oferta', 'Tu producto y tu embudo de venta.'], ['Escala', 'Anuncios, equipo y automatización.']];
  if (rango() < 4) return `<div class="card oro" style="padding:40px;position:relative;overflow:hidden">
      <div style="position:absolute;right:-80px;top:-80px;width:320px;height:320px;border-radius:50%;background:radial-gradient(circle,rgba(217,164,65,.25),transparent 70%)"></div>
      <div class="eyebrow">Mentoría 1 a 1 · Rango Sol</div><h1 style="margin:10px 0;max-width:640px">Armamos tu marca y tu sistema de ventas, <em>juntos</em>.</h1>
      <p class="muted" style="max-width:560px">Sesiones en vivo conmigo, un plan propio según tu carta y tu negocio, y revisión de todo lo que publicás. Cupos limitados por mes.</p>
      <div class="fila" style="margin-top:22px;flex-wrap:wrap"><button class="btn oro" id="aplicar">Aplicar a la mentoría</button><span class="tenue" style="font-size:12.5px">Te respondemos en 24 h por WhatsApp</span></div></div>
    <div class="grid g2" style="margin-top:18px"><div class="card"><div class="eyebrow">El camino</div>${fases.map((f, i) => `<div class="fila" style="padding:12px 0;border-bottom:1px solid #201f1c;align-items:flex-start"><span class="serif" style="font-size:28px;color:var(--oro);width:30px">${i + 1}</span><div><b style="font-weight:500">${f[0]}</b><div class="muted" style="font-size:13px">${f[1]}</div></div></div>`).join('')}</div>
    <div class="card"><div class="eyebrow">Qué incluye</div>${['2 sesiones 1 a 1 por mes (grabadas, con resumen)', 'Plan de acción propio en tu panel', 'Órbita incluida con alta en vivo', 'WhatsApp directo para dudas', 'Revisión de videos, guiones y anuncios', 'Acceso a todo lo de la biblioteca'].map(i => `<div class="check"><i>✓</i><span>${i}</span></div>`).join('')}</div></div>`;
  const actual = 2;
  return `<div class="fila" style="justify-content:space-between;flex-wrap:wrap;gap:10px"><div><div class="eyebrow">Mentoría 1 a 1</div><h1 style="margin:6px 0 4px">Tu <em>plan</em></h1><p class="muted">Fase ${actual + 1} de ${fases.length}: ${fases[actual][0]}</p></div><button class="btn oro" id="reservar">Reservar sesión</button></div>
  <div class="card" style="margin-top:22px"><div class="grid" style="grid-template-columns:repeat(5,1fr);gap:10px">${fases.map((f, i) => `<div style="text-align:center"><div style="height:6px;border-radius:6px;background:${i < actual ? 'var(--oroOsc)' : i === actual ? 'linear-gradient(90deg,var(--oro),var(--oro2))' : '#26241f'}"></div><div style="margin-top:10px;font-size:13px;${i === actual ? 'color:var(--oro2)' : i < actual ? '' : 'color:var(--tenue)'}">${i < actual ? '✓ ' : ''}${f[0]}</div></div>`).join('')}</div></div>
  <div class="grid g2" style="margin-top:18px">
    <div class="card oro"><div class="eyebrow">Próxima sesión</div><h3 style="margin:8px 0">Martes 25 de noviembre · 18:00</h3><p class="muted">Tema: armar tus 3 cuentas en Órbita y la regla de variantes.</p>
      <div class="serif" style="font-size:32px;color:var(--oro2);margin:12px 0">${cuentaAtras(new Date(Date.now() + 4.2 * 864e5))}</div>
      <div class="fila"><button class="btn oro chico" onclick="__toast('Abriría el link de la videollamada')">Entrar a la sesión</button><button class="btn linea chico" onclick="__toast('Elegí otro horario')">Reprogramar</button></div></div>
    <div class="card"><div class="eyebrow">Tus tareas de esta fase</div>${['Grabar 6 videos crudos para la cuenta principal', 'Elegir 2 formatos de Estudio Lumen', 'Pasar tus números de ventas de noviembre'].map((t, i) => `<label class="lista-item" style="margin-top:10px;cursor:pointer"><input type="checkbox" ${i === 0 ? 'checked' : ''} style="width:auto;accent-color:#D9A441"><span>${t}</span></label>`).join('')}</div>
  </div>
  <div class="card" style="margin-top:18px"><div class="eyebrow">Sesiones anteriores</div>${[['11 nov', 'Diagnóstico de marca', 'Definimos tu tono: cercano, místico, sin vueltas.'], ['4 nov', 'Tu carta aplicada', 'Sos Generador: tandas de grabación los lunes.']].map(s => `<div class="lista-item" style="margin-top:10px"><div class="ico">${ico('play')}</div><div><b style="font-weight:500">${s[1]}</b><div class="tenue" style="font-size:12px">${s[0]} · ${s[2]}</div></div><span class="flecha">Ver grabación ›</span></div>`).join('')}</div>`;
}
function aplicarMentoria() {
  const m = modal(`<div class="cab"><h3>Aplicá a la mentoría</h3><button class="btn linea chico" data-cerrar>Cerrar</button></div>
    <div class="campo"><label>¿Qué querés lograr en 90 días?</label><textarea rows="3"></textarea></div>
    <div class="campo"><label>¿Cuánto facturás hoy por mes?</label><select>${['Todavía no vendo', 'Hasta USD 1.000', 'USD 1.000 – 5.000', 'USD 5.000 – 20.000', 'Más de USD 20.000'].map(o => `<option ${S.negocio?.factura === o ? 'selected' : ''}>${o}</option>`).join('')}</select></div>
    <div class="campo"><label>¿Podés invertir en tu crecimiento este mes?</label><select><option>Sí, estoy listo</option><option>Sí, en cuotas</option><option>Todavía no</option></select></div>
    <button class="btn oro" style="width:100%" id="ap-ok">Enviar aplicación</button>`);
  m.querySelector('#ap-ok').onclick = () => { m.remove(); toast('Recibimos tu aplicación. Te escribimos por WhatsApp en 24 h.'); };
}

/* ---------------- CAMINO (rangos) ---------------- */
function vCamino() {
  const r = rango();
  const desbloquea = ['Lo que compraste, para siempre', 'Biblioteca básica + directos', 'Toda la biblioteca + Estudio Lumen', 'Órbita incluida', 'Mentoría 1 a 1 + plan propio', 'Círculo interno y alianzas'];
  return `<div class="eyebrow">Tu camino</div><h1 style="margin:6px 0 4px">De Destello a <em>Constelación</em></h1><p class="muted" style="margin-bottom:22px">Cada rango suma herramientas y acompañamiento. Lo que comprás suelto queda tuyo en cualquier rango.</p>
  <div class="grid g12"><div class="escalera">${RANGOS.map((x, i) => i).reverse().map(i => { const x = RANGOS[i]; return `<div class="peldano ${i === r ? 'aca' : i < r ? 'hecho' : ''}"><div class="fila" style="justify-content:space-between"><h3>${x.n}</h3>${i === r ? '<span class="tag oro">Estás acá</span>' : `<span class="tenue" style="font-size:11px;letter-spacing:.2em;text-transform:uppercase">${x.precio}</span>`}</div><p class="muted" style="font-size:13px">${x.d}</p><p style="font-size:12.5px;margin-top:6px;color:var(--oro)">→ ${desbloquea[i]}</p></div>`; }).join('')}</div>
  <div class="card oro" style="align-self:start;position:sticky;top:20px">${r < 5 ? `<div class="eyebrow">Tu siguiente paso</div><h2 style="margin:8px 0">${RANGOS[r + 1].n}</h2><p class="muted">${RANGOS[r + 1].d}</p><div class="sep"></div><div class="check"><i>✓</i><span>${desbloquea[r + 1]}</span></div>
    <button class="btn oro" style="width:100%;margin-top:16px" ${r + 1 >= 4 ? 'id="aplicar"' : 'onclick="__toast(\'Abriría el pago de la membresía\')"'}>${r + 1 >= 4 ? 'Aplicar' : 'Subir a ' + RANGOS[r + 1].n}</button>` : '<h2>Llegaste a la cima</h2>'}</div></div>`;
}

/* ---------------- INSIGNIAS ---------------- */
function vInsignias() {
  return `<div class="eyebrow">Insignias</div><h1 style="margin:6px 0 4px">Tus logros <em>reales</em></h1><p class="muted" style="margin-bottom:12px">Se ganan con resultados: videos publicados, vistas, ventas y constancia. No por mirar clases.</p>
  ${INSIGNIAS.map(f => `<div class="eyebrow" style="margin:26px 0 12px">${f.fam}</div><div class="grid" style="grid-template-columns:repeat(auto-fill,minmax(170px,1fr))">${f.items.map(([n, k, meta]) => { const v = STATS[k], ok = v >= meta, pct = Math.min(100, Math.round(v / meta * 100)); return `<div class="card insignia"><div class="medalla ${ok ? 'si' : 'no'}">${ok ? '✦' : pct + '%'}</div><b style="font-weight:500">${n}</b><div class="tenue" style="font-size:11.5px;margin:4px 0 8px">${ok ? 'Ganada' : (k === 'vistas' ? fmt(v) : v) + ' de ' + (k === 'vistas' ? fmt(meta) : meta)}</div>${ok ? '' : `<div class="barra"><i style="width:${pct}%"></i></div>`}</div>`; }).join('')}</div>`).join('')}`;
}

/* ---------------- PERFIL ---------------- */
let tabPerfil = 'ficha';
function vPerfil() {
  const c = carta(), r = RANGOS[rango()], neg = S.negocio || {};
  const tabs = `<div class="tabs">${[['ficha', 'Ficha'], ['progreso', 'Progreso'], ['pagos', 'Pagos'], ['avisos', 'Avisos'], ['cuenta', 'Cuenta']].map(x => `<button class="${tabPerfil === x[0] ? 'on' : ''}" data-tabp="${x[0]}">${x[1]}</button>`).join('')}</div>`;
  let cu = '';
  if (tabPerfil === 'ficha') {
    const clases = ['Creativo', 'Vendedor', 'Operador', 'Técnico'], val = clases.map(x => x === neg.clase ? 0.95 : 0.35 + ((x.length * 7) % 5) / 10);
    const radar = (() => { const cx = 110, cy = 110, R = 80; const pts = val.map((v, i) => { const a = -Math.PI / 2 + i * Math.PI / 2; return [cx + Math.cos(a) * R * v, cy + Math.sin(a) * R * v]; }); return `<svg viewBox="0 0 220 220" width="220">${[.33, .66, 1].map(k => `<polygon points="${[0, 1, 2, 3].map(i => { const a = -Math.PI / 2 + i * Math.PI / 2; return (cx + Math.cos(a) * R * k) + ',' + (cy + Math.sin(a) * R * k); }).join(' ')}" fill="none" stroke="#2a2824"/>`).join('')}<polygon points="${pts.map(p => p.join(',')).join(' ')}" fill="rgba(217,164,65,.25)" stroke="#D9A441"/>${clases.map((x, i) => { const a = -Math.PI / 2 + i * Math.PI / 2; return `<text x="${cx + Math.cos(a) * 100}" y="${cy + Math.sin(a) * 100 + 4}" fill="#B9B2A4" font-size="11" text-anchor="middle">${x}</text>`; }).join('')}</svg>`; })();
    cu = `<div class="grid g12"><div class="card oro ficha"><div class="avatar" style="width:96px;height:96px;font-size:44px;margin:0 auto 14px">${esc((S.nombre || 'A')[0])}</div><h2>${esc(S.nombre || '')}</h2><div class="tags"><span class="tag oro">${r.n}</span>${c ? `<span class="tag">${c.dh.tipo} ${c.dh.perfil}</span>` : ''}</div>
      <p class="tenue" style="font-size:12px">Miembro desde ${new Date(S.miembroDesde || Date.now()).toLocaleDateString('es-AR', { month: 'long', year: 'numeric' })}</p>
      <div class="campo" style="margin-top:16px;text-align:left"><label>Tu foco de ahora</label><input id="foco-ahora" value="${esc(S.focoAhora || '')}" placeholder="Ej: publicar 1 reel por día durante noviembre"></div></div>
      <div class="grid" style="gap:18px"><div class="card"><div class="eyebrow">Tu proyecto</div><div class="datos-carta" style="margin-top:12px">
        <div class="dato"><small>Qué hacés</small><b style="font-size:19px">${esc(neg.modelo || '—')}</b></div><div class="dato"><small>Facturación</small><b style="font-size:19px">${esc(neg.factura || '—')}</b></div>
        <div class="dato"><small>Publicás</small><b style="font-size:19px">${esc(neg.publica || '—')}</b></div><div class="dato"><small>Te frena</small><b style="font-size:16px">${esc((neg.retos || []).join(', ') || '—')}</b></div></div></div>
        <div class="card fila" style="gap:20px;flex-wrap:wrap"><div>${radar}</div><div style="flex:1;min-width:200px"><div class="eyebrow">Tu clase</div><h3 style="margin:6px 0">${esc(neg.clase || 'Sin definir')}</h3><p class="muted" style="font-size:13px">Tu fuerte natural. Lo usamos para recomendarte por dónde empezar y qué delegar a la automatización.</p></div></div></div></div>`;
  }
  if (tabPerfil === 'progreso') {
    const mejoras = [];
    const ret = neg.retos || [];
    if (ret.includes('Editar me lleva horas')) mejoras.push(['Dejá de editar a mano', 'Pasá tus próximos 3 videos por Estudio Lumen en formato corte limpio.', 'estudio']);
    if (ret.includes('No sé qué publicar')) mejoras.push(['Banco de ideas', 'Usá el Banco de 300 ganchos: elegí 7 para esta semana.', 'biblioteca']);
    if (ret.includes('No soy constante')) mejoras.push(['Constancia sin fuerza de voluntad', 'Conectá Órbita: publica sola aunque vos no estés.', 'orbita']);
    if (ret.includes('No vendo con mi contenido')) mejoras.push(['Contenido que vende', 'Mirá "Guiones que venden" y sumá un llamado al final de cada reel.', 'biblioteca']);
    if (c) mejoras.push([`Crear como ${c.dh.tipo}`, TX.tipos[c.dh.tipo].contenido, 'carta']);
    cu = `<div class="grid" style="grid-template-columns:repeat(4,1fr)">${[['Videos editados', STATS.videos], ['Vistas totales', fmt(STATS.vistas)], ['Ventas', STATS.ventas], ['Racha', STATS.racha + ' días']].map(k => `<div class="card kpi"><div class="tenue" style="font-size:10.5px;letter-spacing:.2em;text-transform:uppercase">${k[0]}</div><div class="v">${k[1]}</div></div>`).join('')}</div>
      <div class="grid g2" style="margin-top:18px"><div class="card"><div class="eyebrow">Qué podés mejorar</div>${mejoras.map(m => `<button class="lista-item" style="margin-top:10px" data-go="${m[2]}"><div class="ico">${ico('chispa')}</div><div><b style="font-weight:500">${m[0]}</b><div class="muted" style="font-size:12.5px">${m[1]}</div></div><span class="flecha">›</span></button>`).join('')}</div>
      <div class="card"><div class="eyebrow">Tu actividad · últimas 12 semanas</div><div style="display:grid;grid-template-columns:repeat(12,1fr);gap:4px;margin-top:16px">${Array.from({ length: 84 }, (_, i) => { const v = (Math.sin(i * 1.7) + Math.cos(i * .6) + 2) / 4; return `<div style="aspect-ratio:1;border-radius:3px;background:rgba(217,164,65,${(v * .85).toFixed(2)})"></div>`; }).join('')}</div><p class="tenue" style="font-size:12px;margin-top:10px">Cada cuadro es un día con video publicado o clase vista.</p></div></div>`;
  }
  if (tabPerfil === 'pagos') {
    const mias = PIEZAS.filter(p => (S.compras || []).includes(p.id));
    cu = `<div class="grid g3"><div class="card oro"><div class="eyebrow">Tu acceso ahora</div><h2 style="margin:8px 0">${r.n}</h2><p class="muted" style="font-size:13px">${r.d}</p>${rango() >= 1 ? '<p class="tenue" style="font-size:12px;margin-top:8px">Próximo cobro: 20 dic 2026</p>' : ''}</div>
      <div class="card"><div class="eyebrow">Tuyo para siempre</div>${mias.map(p => `<div class="check"><i>✓</i><span>${p.tit}</span></div>`).join('') || '<p class="muted">Nada todavía.</p>'}<p class="tenue" style="font-size:12px;margin-top:8px">Lo que compraste suelto no vence nunca.</p></div>
      <div class="card"><div class="eyebrow">Depende de tu membresía</div>${['Directos mensuales', 'Biblioteca completa', 'Comunidad', 'Órbita (desde Fuego)'].map(x => `<div class="check"><i>·</i><span>${x}</span></div>`).join('')}</div></div>
      <div class="card" style="margin-top:18px"><div class="eyebrow">Gestionar</div><div class="fila" style="margin-top:12px;flex-wrap:wrap"><button class="btn linea chico" onclick="__toast('Abriría el portal de pagos (cambiar tarjeta)')">Cambiar tarjeta</button><button class="btn linea chico" onclick="__toast('Abriría tus facturas')">Facturas</button><button class="btn linea chico" onclick="__toast('Pausa de 1 mes activada')">Pausar 1 mes</button><button class="btn linea chico" onclick="__toast('Abriría la baja (con oferta de pausa antes)')">Dar de baja</button></div><p class="tenue" style="font-size:12px;margin-top:10px">Todo lo hacés vos desde acá, sin escribirle a nadie.</p></div>`;
  }
  if (tabPerfil === 'avisos') {
    const filas = [['Directo nuevo', 1, 1, 0], ['Recordatorio 24 h antes', 1, 1, 0], ['Recordatorio 1 h antes (con link)', 1, 0, 1], ['Estamos en vivo', 1, 0, 1], ['Sesión 1 a 1 · 24 h / 30 min', 1, 1, 1], ['Un reel tuyo explotó (Órbita)', 1, 0, 1], ['Formato nuevo en Estudio Lumen', 1, 1, 0]];
    cu = `<div class="card"><table class="tabla-act" style="font-size:13.5px"><tr><td style="width:auto"></td><td class="tenue" style="font-size:10.5px;letter-spacing:.2em">APP</td><td class="tenue" style="font-size:10.5px;letter-spacing:.2em">CORREO</td><td class="tenue" style="font-size:10.5px;letter-spacing:.2em">WHATSAPP</td></tr>
      ${filas.map(f => `<tr><td style="color:var(--hueso);font-size:13.5px;width:auto;padding:12px 6px">${f[0]}</td>${f.slice(1).map(v => `<td><input type="checkbox" ${v ? 'checked' : ''} style="width:auto;accent-color:#D9A441"></td>`).join('')}</tr>`).join('')}</table></div>`;
  }
  if (tabPerfil === 'cuenta') {
    const n = S.nacimiento || {};
    cu = `<div class="grid g2"><div class="card"><div class="eyebrow">Datos de acceso</div><div class="campo" style="margin-top:12px"><label>Correo</label><input value="${esc(S.email || '')}"></div><div class="campo"><label>Contraseña</label><input type="password" value="12345678"></div><button class="btn linea chico" onclick="__toast('Guardado')">Guardar</button></div>
      <div class="card"><div class="eyebrow">Datos de nacimiento</div><p class="muted" style="margin:10px 0">${esc(n.fecha || '—')} · ${n.horaConocida ? esc(n.hora) : 'hora desconocida'} · ${esc(n.lugar || '—')}</p><button class="btn linea chico" id="rehacer">Corregir y recalcular mi carta</button>
      <div class="sep"></div><button class="btn linea chico" id="salir">${ico('salir', 'style="width:14px;height:14px;stroke:currentColor;fill:none"')} Cerrar sesión</button> <button class="btn linea chico" id="reset" style="margin-left:6px">Borrar datos del prototipo</button></div></div>`;
  }
  return `<div class="eyebrow">Tu perfil</div><h1 style="margin:6px 0 0">${esc(S.nombre || '')}</h1>${tabs}${cu}`;
}

/* ---------------- render ---------------- */
function render() {
  ruta = location.hash.slice(1) || 'inicio';
  if (!S.sesion) return vistaLogin();
  if (!S.onboarding) return vistaOnboarding();
  const V = { inicio: vInicio, carta: vCarta, biblioteca: vBiblioteca, estudio: vEstudio, orbita: vOrbita, mentoria: vMentoria, camino: vCamino, insignias: vInsignias, perfil: vPerfil }[ruta] || vInicio;
  let html; try { html = V(); } catch (e) { console.error(e); html = `<div class="card">Error: ${esc(e.message)}</div>`; }
  shell(html);
  window.scrollTo(0, 0);
  // eventos de la vista
  document.querySelectorAll('[data-go]').forEach(b => b.addEventListener('click', e => { e.stopPropagation(); ir(b.dataset.go); }));
  document.querySelectorAll('[data-foco]').forEach(b => b.onchange = () => { S.focos[b.dataset.foco] = b.checked; guardar(); render(); });
  document.querySelectorAll('[data-tab]').forEach(b => b.onclick = () => { tabCarta = b.dataset.tab; render(); });
  document.querySelectorAll('[data-tabp]').forEach(b => b.onclick = () => { tabPerfil = b.dataset.tabp; render(); });
  document.querySelectorAll('[data-paso]').forEach(b => b.onclick = () => { pasoEstudio = b.dataset.paso; render(); });
  document.querySelectorAll('[data-filtro]').forEach(b => b.onclick = () => { filtroBib = b.dataset.filtro; render(); });
  document.querySelectorAll('[data-pieza]').forEach(b => b.onclick = e => { if (e.target.closest('[data-comprar],[data-vista]')) return; abrirPieza(b.dataset.pieza); });
  document.querySelectorAll('[data-comprar]').forEach(b => b.onclick = e => { e.stopPropagation(); comprar(b.dataset.comprar); });
  document.querySelectorAll('[data-vista]').forEach(b => b.onclick = e => { e.stopPropagation(); ventaPieza(PIEZAS.find(x => x.id === b.dataset.vista)); });
  const q = $('#bib-q'); if (q) q.oninput = () => document.querySelectorAll('#bib-grid [data-busca]').forEach(c => c.style.display = c.dataset.busca.includes(q.value.toLowerCase()) ? '' : 'none');
  const fa = $('#foco-ahora'); if (fa) fa.onchange = () => { S.focoAhora = fa.value; guardar(); toast('Foco guardado'); };
  document.querySelectorAll('#aplicar').forEach(b => b.onclick = aplicarMentoria);
  const rs = $('#reservar'); if (rs) rs.onclick = () => modal(`<div class="cab"><h3>Elegí tu horario</h3><button class="btn linea chico" data-cerrar>Cerrar</button></div><div class="grid g3" style="gap:8px">${['Lun 24 · 10:00', 'Lun 24 · 18:00', 'Mar 25 · 18:00', 'Mié 26 · 11:00', 'Jue 27 · 16:00', 'Vie 28 · 10:00'].map(h => `<button class="btn linea chico" onclick="__toast('Sesión reservada: ${h}');this.closest('.modal-fondo').remove()">${h}</button>`).join('')}</div>`);
  const rh = $('#rehacer'); if (rh) rh.onclick = () => { S.onboarding = false; OB = { paso: 1, d: { nombre: S.nombre, wa: S.wa, trato: S.trato, fecha: S.nacimiento?.fecha, hora: S.nacimiento?.hora, lugar: S.nacimiento?.lugar, lat: S.nacimiento?.lat, lon: S.nacimiento?.lon, zona: S.nacimiento?.zona, ...(S.negocio || {}) } }; render(); };
  const sl = $('#salir'); if (sl) sl.onclick = () => { S.sesion = false; guardar(); pararSonido(); render(); };
  const rst = $('#reset'); if (rst) rst.onclick = () => { localStorage.removeItem(CLAVE); location.hash = ''; location.reload(); };
  if (ruta === 'inicio') { clearInterval(window.__cd); window.__cd = setInterval(() => { const el = $('#cuenta-directo'); if (el) el.textContent = cuentaAtras(proximoDirecto()); }, 30000); }
}
addEventListener('hashchange', render);
estrellas();
render();
})();

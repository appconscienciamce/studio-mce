/* STUDIO MCE · formatos de landing de Consciencia MCE (2026-12-14, pedido de Creador).
   Se carga DESPUÉS de landing-formatos.js (motor de SINAPSIS) y deja solo estos tres:
   - Escritorio: el del motor, modelado sobre bootcamp.conscienciamce.com (única que viene de lo nuestro).
   - Granate y Esmeralda: estructura y estética de dos landings de evento en vivo que pasó Creador
     como referencia. Textos, dibujos y código propios: de las referencias solo se toma el orden y el estilo.
   Mismos datos para los tres (se cambia de formato sin reescribir) + dos bloques opcionales:
   evento {fecha, hora, inicio (fecha ISO para la cuenta regresiva y la hora local), modalidad, estado, horarios:[{pais,hora}]}
   guia {nombre, rol, texto}. La foto (d.imagen) es la de quien guía. */
(() => {
const BASE = window.LANDING_FORMATOS;
if (!BASE) { console.warn('landing-formatos-mce: falta landing-formatos.js'); return; }
const e = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const hex = (h, d) => /^#[0-9a-f]{6}$/i.test(h || '') ? h : d;

const EJEMPLO = Object.assign(JSON.parse(JSON.stringify(BASE.ejemplo)), {
  evento: { estado: 'En vivo', fecha: '20 de diciembre', hora: '19:00 (hora de Argentina)', inicio: '', modalidad: 'Online por Zoom',
    horarios: [{ pais: 'Argentina', hora: '19:00' }, { pais: 'México', hora: '16:00' }, { pais: 'Colombia', hora: '17:00' }, { pais: 'España', hora: '23:00' }] },
  guia: { nombre: 'Luna Ríos', rol: 'Fotógrafa y mentora', texto: 'Hace 12 años que fotografío familias y hace 5 que enseño a otras fotógrafas a encontrar su estilo. Empecé copiando a todas; hoy me buscan por cómo miro.' }
});

const FORMATOS = [
  Object.assign({}, BASE.lista.find(f => f.id === 'escritorio') || { id: 'escritorio', colores: { fondo: '#141414', a1: '#d9a740', a2: '#efede6', a3: '#8a6b2e' } },
    { nombre: 'Escritorio', desc: 'Tu página es una compu, como la del bootcamp: ventanas que se arrastran, carpetas, notas y un mapa de capítulos.' }),
  { id: 'granate', nombre: 'Granate', desc: 'Evento en vivo cálido: bordó y crema que se alternan, dorado en los títulos, horarios por país y barra fija para anotarse.', colores: { fondo: '#4a1426', a1: '#e8c677', a2: '#fbf6f1', a3: '#c97b7b' } },
  { id: 'esmeralda', nombre: 'Esmeralda', desc: 'Seminario solemne: verde profundo, letras de piedra doradas, cuenta regresiva, temario en módulos y ficha de inscripción.', colores: { fondo: '#0b1a13', a1: '#e9c46a', a2: '#f3ead2', a3: '#1e3b2e' } }
];

/* ---------- partes comunes ---------- */
function accion(d, texto) {
  const c = d.contacto || {};
  if (c.linkPago) return c.linkPago;
  if (c.whatsapp) return `https://wa.me/${String(c.whatsapp).replace(/\D/g, '')}?text=${encodeURIComponent(`Hola! Vi tu página de ${d.marca || ''} y quiero: ${texto || 'más información'}`)}`;
  if (c.email) return `mailto:${c.email}`;
  return '#oferta';
}
const partes = d => ({
  H: d.hero || {}, P: d.problema || {}, PI: d.pilares || {}, O: d.oferta || {}, C: d.cierre || {}, G: d.guia || {}, EV: d.evento || {},
  tes: (d.testimonios || []).filter(t => t && t.texto), faq: (d.faq || []).filter(x => x && x.p)
});
const PIXEL = px => px ? `<script>!function(f,b,e,v,n,t,s){if(f.fbq)return;n=f.fbq=function(){n.callMethod?n.callMethod.apply(n,arguments):n.queue.push(arguments)};if(!f._fbq)f._fbq=n;n.push=n;n.loaded=!0;n.version='2.0';n.queue=[];t=b.createElement(e);t.async=!0;t.src=v;s=b.getElementsByTagName(e)[0];s.parentNode.insertBefore(t,s)}(window,document,'script','https://connect.facebook.net/en_US/fbevents.js');fbq('init','${String(px).replace(/\D/g, '')}');fbq('track','PageView');<\/script>` : '';
// aparición al bajar + cuenta regresiva + hora local (si hay evento.inicio)
const VIVO = `<script>(()=>{const io=new IntersectionObserver(es=>es.forEach(x=>{if(x.isIntersecting){x.target.classList.add('vis');io.unobserve(x.target)}}),{threshold:.12});
document.querySelectorAll('.sube').forEach(el=>io.observe(el));setTimeout(()=>document.querySelectorAll('.sube').forEach(el=>{if(el.getBoundingClientRect().top<innerHeight)el.classList.add('vis')}),60);
const ini=document.body.dataset.inicio,t=ini?new Date(ini):null;if(t&&!isNaN(t)){
document.querySelectorAll('[data-hora-local]').forEach(el=>{el.textContent=t.toLocaleString(undefined,{weekday:'long',day:'numeric',month:'long',hour:'2-digit',minute:'2-digit'})+' en tu país';el.hidden=false});
const cd=[...document.querySelectorAll('[data-cd]')];if(cd.length){const p=n=>String(n).padStart(2,'0');const tick=()=>{let s=Math.max(0,Math.floor((t-Date.now())/1e3));const v={d:Math.floor(s/86400),h:Math.floor(s%86400/3600),m:Math.floor(s%3600/60),s:s%60};cd.forEach(el=>el.textContent=p(v[el.dataset.cd]))};tick();setInterval(tick,1000)}}
else document.querySelectorAll('.solo-cuenta').forEach(el=>el.remove())})();<\/script>`;
function doc(d, fmt, fuentes, css, cuerpo, js) {
  const c = Object.assign({}, fmt.colores, d.colores || {});
  const vars = `:root{--bg:${hex(c.fondo, fmt.colores.fondo)};--a1:${hex(c.a1, fmt.colores.a1)};--a2:${hex(c.a2, fmt.colores.a2)};--a3:${hex(c.a3, fmt.colores.a3)}}`;
  const desc = (d.hero?.bajada || '').slice(0, 160), ini = (d.evento || {}).inicio || '';
  return `<!DOCTYPE html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>${e(d.marca)}${d.hero?.titulo ? ' · ' + e(d.hero.titulo) : ''}</title><meta name="description" content="${e(desc)}">
<meta property="og:title" content="${e(d.marca)}"><meta property="og:description" content="${e(desc)}">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link href="https://fonts.googleapis.com/css2?${fuentes}&display=swap" rel="stylesheet">
${PIXEL(d.pixel)}<style>${vars}*{box-sizing:border-box;margin:0;padding:0}html{scroll-behavior:smooth}body{overflow-x:hidden;-webkit-font-smoothing:antialiased;line-height:1.55}a{color:inherit;text-decoration:none}img{display:block;max-width:100%}
.sube{opacity:0;transform:translateY(24px);transition:opacity .9s,transform .9s cubic-bezier(.2,.8,.2,1)}.sube.vis{opacity:1;transform:none}
@media(prefers-reduced-motion:reduce){.sube{transition:none!important;transform:none!important;opacity:1!important}}${css}</style></head>
<body${ini ? ` data-inicio="${e(ini)}"` : ''}>${cuerpo}${VIVO}${js || ''}</body></html>`;
}
const inicial = d => e(String(d.marca || '·').trim().charAt(0).toUpperCase());
const romano = n => ['I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII'][n] || String(n + 1);

/* ================= GRANATE ================= */
const G_CSS = `body{background:var(--bg);color:#fff;font-family:'Plus Jakarta Sans',system-ui,sans-serif;font-size:16.5px}
.osc{background:radial-gradient(40% 45% at 0% 100%,color-mix(in srgb,var(--a1) 14%,transparent),transparent 70%),radial-gradient(45% 40% at 88% 35%,color-mix(in srgb,var(--a3) 30%,transparent),transparent 70%),var(--bg);color:#fff}
.claro{background:radial-gradient(40% 30% at 90% 25%,color-mix(in srgb,var(--a3) 22%,transparent),transparent 70%),var(--a2);color:#2b1a1f}
.rosa{background:color-mix(in srgb,var(--a2) 78%,var(--a3) 22%);color:#2b1a1f}
section{position:relative;padding:120px 7vw}.in{max-width:1120px;margin:0 auto}
h1,h2{font-weight:700;letter-spacing:-.025em;line-height:1.08}h1{font-size:clamp(38px,4.6vw,60px)}h2{font-size:clamp(32px,3.6vw,48px);max-width:780px}
h1 em{font-style:normal;color:var(--a1)}h2 em{font-family:'Playfair Display',serif;font-style:italic;font-weight:600;color:var(--a1)}.claro h2 em,.rosa h2 em{color:color-mix(in srgb,var(--bg) 70%,var(--a3))}
.chip{display:inline-flex;align-items:center;gap:8px;font-size:11.5px;font-weight:700;letter-spacing:.14em;text-transform:uppercase;padding:8px 14px;border-radius:6px;background:color-mix(in srgb,var(--a1) 16%,transparent);color:var(--a1);margin-bottom:26px}
.claro .chip,.rosa .chip{background:color-mix(in srgb,var(--bg) 10%,transparent);color:var(--bg)}
.texto{font-size:18px;line-height:1.65;max-width:640px;margin-top:22px;opacity:.86}
.boton{display:inline-flex;align-items:center;gap:14px;padding:16px 18px 16px 30px;border-radius:999px;font-weight:700;font-size:14px;letter-spacing:.08em;text-transform:uppercase;color:#2b1a1f;
background:linear-gradient(105deg,color-mix(in srgb,var(--a1) 72%,#5a3a10) 0%,var(--a1) 40%,color-mix(in srgb,var(--a1) 55%,#fff) 60%,var(--a1) 100%);box-shadow:0 10px 30px color-mix(in srgb,var(--a1) 30%,transparent);transition:transform .3s,box-shadow .3s}
.boton:hover{transform:translateY(-2px);box-shadow:0 16px 40px color-mix(in srgb,var(--a1) 42%,transparent)}
.boton .fl{display:grid;place-items:center;width:30px;height:30px;border-radius:50%;background:var(--bg);color:var(--a1);font-size:14px}
.boton.chico{padding:9px 10px 9px 20px;font-size:12px}.boton.chico .fl{width:24px;height:24px}
.barra{position:fixed;top:14px;left:50%;transform:translateX(-50%);z-index:50;display:flex;align-items:center;gap:18px;padding:7px 8px 7px 22px;border-radius:999px;
background:color-mix(in srgb,var(--bg) 82%,transparent);backdrop-filter:blur(14px);border:1px solid color-mix(in srgb,var(--a1) 30%,transparent);box-shadow:0 10px 30px rgba(0,0,0,.3);white-space:nowrap}
.barra small{display:flex;align-items:center;gap:6px;font-size:10px;font-weight:700;letter-spacing:.14em;text-transform:uppercase;color:var(--a1)}.barra b{font-size:14px;font-weight:600}
.punto{width:7px;height:7px;border-radius:50%;background:#ff4d5e;box-shadow:0 0 0 0 rgba(255,77,94,.6);animation:late 1.8s infinite}@keyframes late{70%{box-shadow:0 0 0 8px transparent}}
.hero{min-height:100vh;display:flex;align-items:center;padding-top:130px}.hero .in{display:grid;grid-template-columns:1.05fr .95fr;gap:5vw;align-items:center;width:100%}
.firma{display:flex;align-items:center;gap:14px;margin-bottom:28px}.firma i{display:grid;place-items:center;width:52px;height:52px;border-radius:50%;border:1.5px solid var(--a1);color:var(--a1);font-family:'Playfair Display',serif;font-style:normal;font-size:24px}
.firma span{font-size:13px;font-weight:700;letter-spacing:.16em;text-transform:uppercase;line-height:1.3}.firma span b{display:block;color:var(--a1);font-weight:700}
.hero .bajada{font-size:17.5px;line-height:1.65;opacity:.88;margin:24px 0 26px;max-width:560px}
.horas{display:grid;grid-template-columns:repeat(2,minmax(0,220px));gap:10px;margin-bottom:30px}.horas div{display:flex;justify-content:space-between;gap:10px;padding:10px 14px;border-radius:8px;background:rgba(255,255,255,.05);border:1px solid rgba(255,255,255,.1);font-size:14px}.horas b{font-weight:600}.horas span{opacity:.75}
.local{font-size:13px;opacity:.7;margin-top:14px}
.foto{position:relative;aspect-ratio:4/5;max-height:78vh;margin-left:auto;width:100%}.foto img{width:100%;height:100%;object-fit:cover;border-radius:28px 28px 220px 220px;box-shadow:0 40px 80px rgba(0,0,0,.35)}
.foto::before{content:'';position:absolute;inset:-6% -6% 20% -6%;border-radius:50%;background:radial-gradient(circle,color-mix(in srgb,var(--a1) 30%,transparent),transparent 65%);filter:blur(10px);z-index:-1}
.aros{position:relative;width:100%;aspect-ratio:1}.aros i{position:absolute;inset:calc(var(--k)*9%);border-radius:50%;border:1px solid color-mix(in srgb,var(--a1) calc(60% - var(--k)*10%),transparent);animation:gira calc(30s + var(--k)*8s) linear infinite}
.aros i::after{content:'';position:absolute;top:-4px;left:50%;width:8px;height:8px;border-radius:50%;background:var(--a1)}.aros b{position:absolute;inset:38%;display:grid;place-items:center;border-radius:50%;background:radial-gradient(circle at 35% 30%,color-mix(in srgb,var(--a1) 70%,#fff),var(--a1) 45%,color-mix(in srgb,var(--a1) 50%,#000));color:var(--bg);font-family:'Playfair Display',serif;font-size:clamp(40px,6vw,80px)}
@keyframes gira{to{transform:rotate(360deg)}}
.puntos{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:16px;margin-top:44px}.puntos div{display:flex;gap:14px;padding:22px;border-radius:18px;background:#fff;box-shadow:0 10px 30px rgba(74,20,38,.08);font-size:16px;line-height:1.5}
.puntos div::before{content:'✓';flex:none;display:grid;place-items:center;width:28px;height:28px;border-radius:50%;background:color-mix(in srgb,var(--a3) 25%,transparent);color:var(--bg);font-weight:800;font-size:13px}
.pasos{display:grid;grid-template-columns:repeat(auto-fit,minmax(230px,1fr));gap:18px;margin-top:48px}.paso{padding:30px 26px;border-radius:22px;background:rgba(255,255,255,.05);border:1px solid rgba(255,255,255,.1);transition:transform .35s,border-color .35s}.paso:hover{transform:translateY(-4px);border-color:color-mix(in srgb,var(--a1) 50%,transparent)}
.paso .n{font-family:'Playfair Display',serif;font-style:italic;font-size:42px;color:var(--a1);line-height:1}.paso b{display:block;font-size:20px;margin:14px 0 8px}.paso p{opacity:.8;font-size:15.5px}
.guia .in{display:grid;grid-template-columns:.8fr 1.2fr;gap:6vw;align-items:center}.guia img,.guia .sinfoto{width:100%;aspect-ratio:4/5;object-fit:cover;border-radius:220px 220px 28px 28px}.guia .sinfoto{display:grid;place-items:center;background:var(--bg);color:var(--a1);font-family:'Playfair Display',serif;font-size:120px}
.guia .rol{font-family:'Playfair Display',serif;font-style:italic;font-size:22px;color:color-mix(in srgb,var(--bg) 70%,var(--a3));margin-top:8px}
.oferta .in{display:grid;grid-template-columns:1fr 1fr;gap:5vw;align-items:center}.caja{padding:40px 36px;border-radius:28px;background:linear-gradient(160deg,rgba(255,255,255,.09),rgba(255,255,255,.03));border:1px solid color-mix(in srgb,var(--a1) 35%,transparent)}
.caja .nom{font-size:13px;font-weight:700;letter-spacing:.16em;text-transform:uppercase;color:var(--a1)}.caja ul{list-style:none;display:grid;gap:14px;margin:24px 0 30px}.caja li{display:flex;gap:12px;font-size:16px}.caja li::before{content:'✦';color:var(--a1)}
.precio{display:flex;align-items:baseline;gap:14px;margin-bottom:24px}.precio b{font-size:54px;font-weight:800;letter-spacing:-.03em}.precio s{opacity:.5;font-size:20px}.nota{font-size:13.5px;opacity:.7;margin-top:16px}
.voces{display:grid;grid-template-columns:repeat(auto-fit,minmax(280px,1fr));gap:18px;margin-top:44px}.voz{padding:28px;border-radius:20px;background:#fff;box-shadow:0 14px 34px rgba(74,20,38,.08)}
.voz blockquote{font-family:'Playfair Display',serif;font-style:italic;font-size:19px;line-height:1.5}.voz figcaption{margin-top:16px;font-size:13.5px;opacity:.7}.voz figcaption b{opacity:1;display:block;font-size:15px;color:var(--bg)}
.cierre{text-align:center}.cierre h2{margin:0 auto}.cierre .boton{margin-top:38px}
.faq{max-width:760px;margin:64px auto 0;text-align:left}.faq details{border-bottom:1px solid rgba(255,255,255,.14);padding:20px 0}.faq summary{cursor:pointer;font-weight:600;list-style:none;font-size:17px}.faq summary::after{content:'+';float:right;color:var(--a1);font-size:22px;line-height:1}.faq details[open] summary::after{content:'−'}.faq p{margin-top:10px;opacity:.78}
footer{padding:40px 7vw;background:color-mix(in srgb,var(--bg) 75%,#000);display:flex;justify-content:space-between;flex-wrap:wrap;gap:10px;font-size:13.5px;opacity:.85}
@media(max-width:880px){section{padding:90px 22px}.hero .in,.guia .in,.oferta .in{grid-template-columns:1fr}.hero{padding-top:110px}.foto{max-width:420px;margin:0 auto}.horas{grid-template-columns:1fr 1fr}.barra{gap:10px;padding-left:16px;max-width:calc(100vw - 20px)}.barra small{display:none}.barra b{font-size:12.5px;overflow:hidden;text-overflow:ellipsis}}`;
function granate(d, fmt) {
  const { H, P, PI, O, C, G, EV, tes, faq } = partes(d);
  const cuando = [EV.fecha, EV.hora].filter(Boolean).join(' · ');
  const btn = (txt, ref, cl = '') => `<a class="boton ${cl}" href="${e(accion(d, ref || txt))}">${e(txt || 'Quiero empezar')} <span class="fl">↗</span></a>`;
  const visual = d.imagen ? `<div class="foto sube"><img src="${e(d.imagen)}" alt="${e(G.nombre || d.marca)}"></div>`
    : `<div class="aros sube">${[0, 1, 2, 3].map(k => `<i style="--k:${k}"></i>`).join('')}<b>${inicial(d)}</b></div>`;
  let s = `<div class="barra"><div>${cuando ? `<small><i class="punto"></i>${e(EV.estado || 'En vivo')}</small><b>${e(cuando)}</b>` : `<b>${e(d.marca)}</b>`}</div>${btn(H.cta, H.cta, 'chico')}</div>`;
  s += `<section class="hero osc" id="inicio"><div class="in"><div>
    <div class="firma sube"><i>${inicial(d)}</i><span>${e(d.marca)}${H.kicker ? `<b>${e(H.kicker)}</b>` : ''}</span></div>
    ${EV.fecha || EV.modalidad ? `<div class="chip sube">${e([EV.fecha, EV.modalidad].filter(Boolean).join(' · '))}</div>` : ''}
    <h1 class="sube">${e(H.titulo)} <em>${e(H.destacado)}</em></h1>
    ${H.bajada ? `<p class="bajada sube">${e(H.bajada)}</p>` : ''}
    ${(EV.horarios || []).length ? `<div class="horas sube">${EV.horarios.filter(x => x && x.pais).map(x => `<div><b>${e(x.pais)}</b><span>${e(x.hora)}</span></div>`).join('')}</div>` : ''}
    <div class="sube">${btn(H.cta)}</div><p class="local solo-cuenta" data-hora-local hidden></p></div>${visual}</div></section>`;
  if (P.titulo || P.texto) s += `<section class="claro" id="problema"><div class="in"><div class="chip sube">Lo que te está pasando</div><h2 class="sube">${e(P.titulo)} <em>${e(P.destacado)}</em></h2>
    ${P.texto ? `<p class="texto sube">${e(P.texto)}</p>` : ''}${(P.puntos || []).length ? `<div class="puntos">${P.puntos.map(x => `<div class="sube">${e(x)}</div>`).join('')}</div>` : ''}</div></section>`;
  if ((PI.items || []).length) s += `<section class="osc" id="como"><div class="in"><div class="chip sube">La experiencia</div><h2 class="sube">${e(PI.titulo)} <em>${e(PI.destacado)}</em></h2>
    <div class="pasos">${PI.items.map((x, i) => `<div class="paso sube"><div class="n">0${i + 1}</div><b>${e(x.titulo)}</b><p>${e(x.texto)}</p></div>`).join('')}</div></div></section>`;
  if (G.nombre) s += `<section class="claro guia" id="guia"><div class="in">${d.imagen ? `<img class="sube" src="${e(d.imagen)}" alt="${e(G.nombre)}">` : `<div class="sinfoto sube">${e(G.nombre.charAt(0))}</div>`}
    <div><div class="chip sube">Quién te guía</div><h2 class="sube">${e(G.nombre)}</h2>${G.rol ? `<p class="rol sube">${e(G.rol)}</p>` : ''}${G.texto ? `<p class="texto sube">${e(G.texto)}</p>` : ''}</div></div></section>`;
  if (O.nombre || O.precio) s += `<section class="osc oferta" id="oferta"><div class="in"><div><div class="chip sube">La propuesta</div><h2 class="sube">${e(O.titulo)} <em>${e(O.destacado)}</em></h2>${O.nota ? `<p class="texto sube">${e(O.nota)}</p>` : ''}</div>
    <div class="caja sube"><div class="nom">${e(O.nombre)}</div><ul>${(O.incluye || []).map(x => `<li>${e(x)}</li>`).join('')}</ul>
    ${O.precio ? `<div class="precio">${O.precioAntes ? `<s>${e(O.precioAntes)}</s>` : ''}<b>${e(O.precio)}</b></div>` : ''}${btn(O.cta || 'Lo quiero', O.nombre)}</div></div></section>`;
  if (tes.length) s += `<section class="rosa" id="voces"><div class="in"><div class="chip sube">Lo que dicen</div><h2 class="sube">Lo que cuentan <em>quienes ya pasaron.</em></h2>
    <div class="voces">${tes.map(t => `<figure class="voz sube"><blockquote>“${e(t.texto)}”</blockquote><figcaption><b>${e(t.nombre)}</b>${e(t.rol || '')}</figcaption></figure>`).join('')}</div></div></section>`;
  s += `<section class="osc cierre" id="cierre"><div class="in"><h2 class="sube">${e(C.titulo)} <em>${e(C.destacado)}</em></h2><div class="sube">${btn(C.cta)}</div>
    ${faq.length ? `<div class="faq sube">${faq.map(x => `<details><summary>${e(x.p)}</summary><p>${e(x.r)}</p></details>`).join('')}</div>` : ''}</div></section>
    <footer><b>${e(d.marca)}</b><span>© ${new Date().getFullYear()} ${e(d.marca)}${d.contacto?.email ? ' · ' + e(d.contacto.email) : ''}</span></footer>`;
  return doc(d, fmt, 'family=Plus+Jakarta+Sans:wght@400;500;600;700;800&family=Playfair+Display:ital,wght@0,600;1,500;1,600', G_CSS, s);
}

/* ================= ESMERALDA ================= */
const E_CSS = `body{background:#080808;color:var(--a2);font-family:'Manrope',system-ui,sans-serif;font-size:16.5px}
.verde{background:linear-gradient(rgba(255,255,255,.035) 1px,transparent 1px) 0 0/56px 56px,linear-gradient(90deg,rgba(255,255,255,.035) 1px,transparent 1px) 0 0/56px 56px,radial-gradient(60% 50% at 50% 0%,color-mix(in srgb,var(--a3) 90%,#000),var(--bg) 75%)}
.hondo{background:linear-gradient(rgba(255,255,255,.04) 1px,transparent 1px) 0 0/56px 56px,linear-gradient(90deg,rgba(255,255,255,.04) 1px,transparent 1px) 0 0/56px 56px,var(--a3)}
section{position:relative;padding:120px 7vw}.in{max-width:1100px;margin:0 auto}.centro{text-align:center}.centro h2,.centro .texto{margin-left:auto;margin-right:auto}
.piedra{font-family:'Cinzel',serif;font-weight:600;color:var(--a1);letter-spacing:.04em;line-height:1.12}
h2{font-family:'Cinzel',serif;font-weight:600;color:var(--a1);font-size:clamp(30px,3.4vw,46px);line-height:1.15;max-width:820px}h2 em{font-style:normal;color:var(--a2)}
.sobre{display:flex;align-items:center;justify-content:center;gap:14px;font-family:'Cinzel',serif;font-size:12px;letter-spacing:.32em;text-transform:uppercase;color:var(--a1);margin-bottom:18px}.sobre::before,.sobre::after{content:'';width:34px;height:1px;background:var(--a1);opacity:.6}
.texto{font-size:17.5px;line-height:1.7;max-width:680px;margin-top:22px;color:color-mix(in srgb,var(--a2) 82%,transparent)}
.boton{display:inline-flex;align-items:center;justify-content:center;gap:10px;padding:19px 42px;border-radius:8px;font-family:'Cinzel',serif;font-weight:700;font-size:15px;letter-spacing:.1em;color:#1a1408;
background:linear-gradient(180deg,color-mix(in srgb,var(--a1) 60%,#fff),var(--a1) 45%,color-mix(in srgb,var(--a1) 70%,#6b4a12));box-shadow:0 0 0 1px color-mix(in srgb,var(--a1) 60%,#000),0 14px 34px color-mix(in srgb,var(--a1) 25%,transparent);transition:transform .3s,box-shadow .3s}
.boton:hover{transform:translateY(-2px);box-shadow:0 0 0 1px color-mix(in srgb,var(--a1) 60%,#000),0 18px 44px color-mix(in srgb,var(--a1) 40%,transparent)}
.tope{position:sticky;top:0;z-index:50;display:flex;justify-content:space-between;align-items:center;gap:16px;padding:12px 6vw;background:color-mix(in srgb,var(--bg) 88%,transparent);backdrop-filter:blur(12px);border-bottom:1px solid color-mix(in srgb,var(--a1) 30%,transparent)}
.logo{font-size:clamp(18px,2vw,26px);font-weight:500;letter-spacing:-.01em}.logo b{color:var(--a1);font-weight:800}
.cuenta{display:flex;gap:8px}.cuenta div{min-width:52px;padding:6px 6px 5px;text-align:center;border-radius:6px;background:rgba(255,255,255,.06);border:1px solid rgba(255,255,255,.1)}.cuenta b{display:block;font-size:20px;font-weight:800;line-height:1.1}.cuenta small{font-size:9px;letter-spacing:.14em;text-transform:uppercase;opacity:.6}
.hero{min-height:calc(100vh - 66px);display:flex;align-items:center;overflow:hidden}.hero .in{display:grid;grid-template-columns:1.1fr .9fr;gap:4vw;align-items:center;width:100%}
.chips{display:flex;flex-wrap:wrap;gap:8px;margin-bottom:30px}.chips span{display:inline-flex;align-items:center;gap:7px;padding:6px 12px;border-radius:6px;border:1px solid rgba(255,255,255,.16);font-size:11px;font-weight:700;letter-spacing:.12em;text-transform:uppercase;background:rgba(0,0,0,.2)}
.chips .vivo::before{content:'';width:7px;height:7px;border-radius:50%;background:#ff4d4d;box-shadow:0 0 10px #ff4d4d}
.hero h1{font-size:clamp(38px,5vw,68px)}.orla{display:flex;align-items:center;gap:12px;margin:14px 0 26px;font-family:'Cinzel',serif;font-size:11px;letter-spacing:.3em;text-transform:uppercase;color:color-mix(in srgb,var(--a1) 80%,transparent)}.orla::before,.orla::after{content:'';flex:1;max-width:90px;height:1px;background:currentColor;opacity:.5}
.lema{font-size:clamp(20px,2vw,26px);line-height:1.35;color:#fff}.lema b{font-weight:800}
.baj{margin:22px 0 34px;padding-left:18px;border-left:2px solid var(--a1);font-size:17px;line-height:1.65;color:color-mix(in srgb,var(--a2) 85%,transparent);max-width:520px}
.local{margin-top:14px;font-size:12px;letter-spacing:.12em;text-transform:uppercase;opacity:.65}
.retrato{position:relative;aspect-ratio:4/5;width:100%}.retrato img{width:100%;height:100%;object-fit:cover;border-radius:4px;-webkit-mask-image:linear-gradient(180deg,#000 70%,transparent);mask-image:linear-gradient(180deg,#000 70%,transparent)}
.retrato::after{content:'';position:absolute;inset:-1px;border:1px solid color-mix(in srgb,var(--a1) 30%,transparent);border-radius:4px;transform:translate(14px,14px);z-index:-1}
.medalla{position:relative;aspect-ratio:1;width:100%;display:grid;place-items:center}.medalla svg{position:absolute;inset:0;width:100%;height:100%;animation:gira 80s linear infinite}@keyframes gira{to{transform:rotate(360deg)}}
.medalla b{font-family:'Cinzel',serif;font-size:clamp(60px,9vw,130px);color:var(--a1);text-shadow:0 0 40px color-mix(in srgb,var(--a1) 40%,transparent)}
.lista{list-style:none;display:grid;gap:0;margin-top:40px;max-width:760px}.lista li{display:flex;gap:16px;padding:20px 0;border-bottom:1px solid rgba(255,255,255,.1);font-size:17px}.lista li::before{content:'✦';color:var(--a1)}
.modulos{display:flex;gap:16px;margin-top:56px;min-height:420px}.mod{flex:1;position:relative;padding:30px 26px;border-radius:18px;border:1px solid color-mix(in srgb,var(--a1) 22%,transparent);background:linear-gradient(170deg,rgba(255,255,255,.06),rgba(0,0,0,.2));cursor:pointer;overflow:hidden;transition:flex .6s cubic-bezier(.2,.8,.2,1),border-color .4s;text-align:left}
.mod.on{flex:3.2;border-color:color-mix(in srgb,var(--a1) 55%,transparent)}.mod .num{font-family:'Cinzel',serif;font-size:76px;color:var(--a1);line-height:1}.mod .et{margin-top:18px;font-family:'Cinzel',serif;font-size:10.5px;letter-spacing:.3em;color:color-mix(in srgb,var(--a1) 70%,transparent)}
.mod .ti{color:var(--a1);font-weight:700;margin-top:4px;font-size:15px}.mod .cu{max-height:0;opacity:0;transition:opacity .5s .15s;overflow:hidden}.mod.on .cu{max-height:400px;opacity:1}.mod .cu b{display:block;font-size:24px;color:#fff;margin:34px 0 10px;line-height:1.25}.mod .cu p{color:color-mix(in srgb,var(--a2) 80%,transparent)}
.mod::before{content:'';position:absolute;left:-60px;top:-60px;width:220px;height:220px;border-radius:50%;border:1px solid color-mix(in srgb,var(--a1) 20%,transparent)}
.guia .in{display:grid;grid-template-columns:.8fr 1.2fr;gap:6vw;align-items:center}.guia img,.guia .sinfoto{width:100%;aspect-ratio:4/5;object-fit:cover;border-radius:4px;border:1px solid color-mix(in srgb,var(--a1) 30%,transparent)}.guia .sinfoto{display:grid;place-items:center;font-family:'Cinzel',serif;font-size:110px;color:var(--a1);background:rgba(0,0,0,.25)}
.guia .rol{font-family:'Cinzel',serif;letter-spacing:.2em;text-transform:uppercase;font-size:12px;color:color-mix(in srgb,var(--a1) 80%,transparent);margin-top:10px}
.ficha{max-width:640px;margin:56px auto 0;padding:10px;border:1px solid color-mix(in srgb,var(--a1) 55%,transparent);border-radius:6px}.ficha>div{padding:44px 40px;border:1px solid color-mix(in srgb,var(--a1) 30%,transparent);border-radius:3px;background:linear-gradient(170deg,rgba(255,255,255,.05),rgba(0,0,0,.25));text-align:center}
.ficha .nom{font-family:'Cinzel',serif;font-size:26px;color:var(--a1)}.ficha ul{list-style:none;text-align:left;display:grid;gap:12px;margin:28px 0;padding:24px 0;border-top:1px solid rgba(255,255,255,.1);border-bottom:1px solid rgba(255,255,255,.1)}.ficha li{display:flex;gap:12px}.ficha li::before{content:'✦';color:var(--a1)}
.ficha .pr{font-family:'Cinzel',serif;font-size:52px;color:#fff;margin-bottom:24px}.ficha .pr s{font-size:20px;opacity:.45;margin-right:12px}.nota{margin-top:16px;font-size:13px;opacity:.65}
.voces{display:grid;grid-template-columns:repeat(auto-fit,minmax(280px,1fr));gap:18px;margin-top:48px}.voz{padding:28px;border-radius:14px;background:rgba(0,0,0,.25);border:1px solid rgba(255,255,255,.1)}.voz blockquote{font-size:17px;line-height:1.6;color:#fff}.voz figcaption{margin-top:16px;font-size:13px;opacity:.7}.voz b{display:block;color:var(--a1);font-family:'Cinzel',serif;font-size:15px;opacity:1}
.faq{max-width:760px;margin:48px auto 0;text-align:left}.faq details{border-bottom:1px solid rgba(255,255,255,.12);padding:20px 0}.faq summary{cursor:pointer;font-weight:700;list-style:none;font-size:17px}.faq summary::after{content:'+';float:right;color:var(--a1);font-size:22px;line-height:1}.faq details[open] summary::after{content:'−'}.faq p{margin-top:10px;opacity:.75}
footer{padding:40px 7vw;border-top:1px solid color-mix(in srgb,var(--a1) 25%,transparent);display:flex;justify-content:space-between;flex-wrap:wrap;gap:10px;font-size:13px;opacity:.75;background:var(--bg)}
@media(max-width:880px){section{padding:84px 22px}.hero .in,.guia .in{grid-template-columns:1fr}.retrato,.medalla{max-width:380px;margin:0 auto}.modulos{flex-direction:column;min-height:0}.mod .cu{max-height:none;opacity:1}.mod.on{flex:1}.cuenta div{min-width:40px}.cuenta b{font-size:16px}.tope{padding:10px 16px}.ficha>div{padding:32px 20px}}`;
function esmeralda(d, fmt) {
  const { H, P, PI, O, C, G, EV, tes, faq } = partes(d);
  const btn = (txt, ref) => `<a class="boton" href="${e(accion(d, ref || txt))}">${e(txt || 'Quiero mi lugar')}</a>`;
  const pal = String(d.marca || '').trim().split(/\s+/), logo = pal.length > 1 ? `${e(pal.slice(0, -1).join(' '))} <b>${e(pal[pal.length - 1])}</b>` : `<b>${e(d.marca)}</b>`;
  const cuenta = EV.inicio ? `<div class="cuenta solo-cuenta">${[['d', 'Días'], ['h', 'Hrs'], ['m', 'Min'], ['s', 'Seg']].map(x => `<div><b data-cd="${x[0]}">00</b><small>${x[1]}</small></div>`).join('')}</div>` : '';
  const chips = [EV.estado || (EV.fecha ? 'En vivo' : ''), EV.fecha, G.nombre ? 'Con ' + G.nombre : '', O.nota].filter(Boolean);
  const orla = `<svg viewBox="0 0 200 200" aria-hidden="true"><defs><path id="orl" d="M100 100 m-82 0 a82 82 0 1 1 164 0 a82 82 0 1 1 -164 0"/></defs><circle cx="100" cy="100" r="96" fill="none" stroke="currentColor" stroke-opacity=".25" style="color:var(--a1)"/><circle cx="100" cy="100" r="70" fill="none" stroke-dasharray="2 6" style="stroke:var(--a1);stroke-opacity:.5"/><text font-family="Cinzel" font-size="10" letter-spacing="5" style="fill:var(--a1)"><textPath href="#orl">${e(((d.marca || '') + ' · ' + (H.kicker || '') + ' · ').toUpperCase().repeat(2))}</textPath></text></svg>`;
  let s = `<header class="tope"><div class="logo">${logo}</div>${cuenta}</header>`;
  s += `<section class="verde hero" id="inicio"><div class="in"><div>
    ${chips.length ? `<div class="chips sube">${chips.map((c, i) => `<span class="${i === 0 && (EV.estado || EV.fecha) ? 'vivo' : ''}">${e(c)}</span>`).join('')}</div>` : ''}
    <h1 class="piedra sube">${e(O.nombre || d.marca)}</h1>${H.kicker ? `<div class="orla sube">${e(H.kicker)}</div>` : ''}
    <p class="lema sube"><b>${e(H.titulo)}</b> ${e(H.destacado)}</p>
    ${H.bajada ? `<p class="baj sube">${e(H.bajada)}</p>` : ''}
    <div class="sube">${btn(H.cta)}</div>${EV.inicio ? `<p class="local solo-cuenta" data-hora-local hidden></p>` : (EV.hora ? `<p class="local">${e(EV.hora)}</p>` : '')}</div>
    ${d.imagen ? `<div class="retrato sube"><img src="${e(d.imagen)}" alt="${e(G.nombre || d.marca)}"></div>` : `<div class="medalla sube">${orla}<b>${inicial(d)}</b></div>`}</div></section>`;
  if (P.titulo || P.texto) s += `<section class="verde" id="problema"><div class="in"><div class="sobre sube" style="justify-content:flex-start">El punto de partida</div><h2 class="sube">${e(P.titulo)} <em>${e(P.destacado)}</em></h2>
    ${P.texto ? `<p class="texto sube">${e(P.texto)}</p>` : ''}${(P.puntos || []).length ? `<ul class="lista">${P.puntos.map(x => `<li class="sube">${e(x)}</li>`).join('')}</ul>` : ''}</div></section>`;
  if ((PI.items || []).length) s += `<section class="hondo centro" id="como"><div class="in"><div class="sobre sube">Programa</div><h2 class="sube">${e(PI.titulo)} <em>${e(PI.destacado)}</em></h2>
    <div class="modulos sube">${PI.items.map((x, i) => `<button class="mod ${i === 0 ? 'on' : ''}" type="button" style="color:inherit;font:inherit"><div class="num">${romano(i)}</div><div class="et">MÓDULO ${romano(i)}</div><div class="ti">${e(x.titulo)}</div><div class="cu"><b>${e(x.titulo)}</b><p>${e(x.texto)}</p></div></button>`).join('')}</div></div></section>`;
  if (G.nombre) s += `<section class="verde guia" id="guia"><div class="in">${d.imagen ? `<img class="sube" src="${e(d.imagen)}" alt="${e(G.nombre)}">` : `<div class="sinfoto sube">${e(G.nombre.charAt(0))}</div>`}
    <div><div class="sobre sube" style="justify-content:flex-start">Quién te guía</div><h2 class="sube">${e(G.nombre)}</h2>${G.rol ? `<p class="rol sube">${e(G.rol)}</p>` : ''}${G.texto ? `<p class="texto sube">${e(G.texto)}</p>` : ''}</div></div></section>`;
  if (tes.length) s += `<section class="hondo centro" id="voces"><div class="in"><div class="sobre sube">Testimonios</div><h2 class="sube">Historias de quienes <em>ya lo vivieron</em></h2>
    <div class="voces">${tes.map(t => `<figure class="voz sube" style="text-align:left"><blockquote>“${e(t.texto)}”</blockquote><figcaption><b>${e(t.nombre)}</b>${e(t.rol || '')}</figcaption></figure>`).join('')}</div></div></section>`;
  if (O.nombre || O.precio) s += `<section class="verde centro" id="oferta"><div class="in"><div class="sobre sube">Inscripción</div><h2 class="sube">${e(O.titulo)} <em>${e(O.destacado)}</em></h2>
    <div class="ficha sube"><div><div class="nom">${e(O.nombre)}</div><ul>${(O.incluye || []).map(x => `<li>${e(x)}</li>`).join('')}</ul>
    ${O.precio ? `<div class="pr">${O.precioAntes ? `<s>${e(O.precioAntes)}</s>` : ''}${e(O.precio)}</div>` : ''}${btn(O.cta || 'Lo quiero', O.nombre)}${O.nota ? `<p class="nota">${e(O.nota)}</p>` : ''}</div></div></div></section>`;
  s += `<section class="verde centro" id="cierre"><div class="in"><h2 class="sube">${e(C.titulo)} <em>${e(C.destacado)}</em></h2><div class="sube" style="margin-top:36px">${btn(C.cta)}</div>
    ${faq.length ? `<div class="faq sube">${faq.map(x => `<details><summary>${e(x.p)}</summary><p>${e(x.r)}</p></details>`).join('')}</div>` : ''}</div></section>
    <footer><b>${e(d.marca)}</b><span>© ${new Date().getFullYear()} ${e(d.marca)}${d.contacto?.email ? ' · ' + e(d.contacto.email) : ''}</span></footer>`;
  const js = `<script>document.querySelectorAll('.mod').forEach(m=>m.addEventListener('click',()=>document.querySelectorAll('.mod').forEach(x=>x.classList.toggle('on',x===m))))<\/script>`;
  return doc(d, fmt, 'family=Cinzel:wght@500;600;700&family=Manrope:wght@400;500;700;800', E_CSS, s, js);
}

const RENDER = { granate, esmeralda };
window.LANDING_FORMATOS = {
  lista: FORMATOS, figuras: [], ejemplo: EJEMPLO,
  render(id, datos) {
    const fmt = FORMATOS.find(f => f.id === id) || FORMATOS[0], d = Object.assign({}, EJEMPLO, datos || {});
    return RENDER[fmt.id] ? RENDER[fmt.id](d, fmt) : BASE.render('escritorio', d);
  }
};
})();

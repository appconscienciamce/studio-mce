/* la base · TU LANDING — motor de formatos.
   window.LANDING_FORMATOS.render(formatoId, datos) devuelve un HTML completo (una sola página, sin dependencias nuestras).
   El contenido (datos) es el mismo para todos los formatos: se cambia de formato sin reescribir textos. */
(() => {
const e = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const hex = (h, d) => /^#[0-9a-f]{6}$/i.test(h || '') ? h : d;

/* ---------- ejemplo: lo que ve la persona antes de escribir nada ---------- */
const EJEMPLO = {
  marca: 'Luna Studio',
  hero: { kicker: 'Mentoría para fotógrafas', titulo: 'Tu cámara ya sabe.', destacado: 'Falta tu mirada.', bajada: 'En 6 semanas pasás de sacar fotos lindas a tener un estilo que se reconoce y clientas que te buscan por él.', cta: 'Quiero mi lugar' },
  problema: { titulo: 'Fotos lindas,', destacado: 'agenda vacía.', texto: 'Sabés usar la cámara, pero tus fotos se parecen a las de todas. Y cuando todo se parece, la gente elige por precio.', puntos: ['Copiás presets y no te sentís tuya', 'Cobrás poco porque no te diferenciás', 'Publicás sin saber qué te trae clientas'] },
  pilares: { titulo: 'Cómo lo', destacado: 'hacemos.', items: [{ titulo: 'Tu mirada', texto: 'Encontramos qué te hace distinta y lo convertimos en estilo.' }, { titulo: 'Tu portfolio', texto: 'Armamos una galería que vende sola, con tus mejores 20 fotos.' }, { titulo: 'Tus clientas', texto: 'Un sistema simple para que te escriban sin perseguir a nadie.' }] },
  oferta: { titulo: 'Todo lo que', destacado: 'incluye.', nombre: 'Mentoría Mirada', precio: 'USD 297', precioAntes: 'USD 450', incluye: ['6 encuentros en vivo', 'Revisión 1 a 1 de tu portfolio', 'Comunidad privada', 'Plantillas de precios y presupuestos'], cta: 'Reservar mi lugar', nota: 'Cupos limitados por grupo' },
  testimonios: [{ texto: 'Subí mis precios al doble y me siguen escribiendo. Por fin mis fotos se parecen a mí.', nombre: 'Carla M.', rol: 'Fotógrafa de familias' }, { texto: 'Dejé de copiar presets. En un mes cerré tres sesiones nuevas.', nombre: 'Juli R.', rol: 'Fotógrafa de producto' }],
  faq: [{ p: '¿Necesito una cámara profesional?', r: 'No. Con la que tenés alcanza; trabajamos tu mirada, no tu equipo.' }, { p: '¿Y si no puedo ir en vivo?', r: 'Todos los encuentros quedan grabados en tu panel.' }],
  cierre: { titulo: 'Tu estilo', destacado: 'te está esperando.', cta: 'Quiero empezar' },
  contacto: { whatsapp: '', linkPago: '', email: '' },
  figura: 'esfera',
  colores: {}
};

const FORMATOS = [
  { id: 'holograma', nombre: 'Holograma', desc: 'Una figura dorada que flota y gira, con línea de escaneo y aire de templo.', colores: { fondo: '#070604', a1: '#f3c766', a2: '#fff1c4', a3: '#b07a2a' } },
  { id: 'escritorio', nombre: 'Escritorio', desc: 'Tu página es una compu: ventanas que se arrastran, carpetas, notas y un mapa de capítulos.', colores: { fondo: '#141414', a1: '#d9a740', a2: '#efede6', a3: '#8a6b2e' } },
  { id: 'aurora', nombre: 'Aurora', desc: 'Luces de colores que se mueven detrás de tarjetas de vidrio y letras gigantes.', colores: { fondo: '#06070f', a1: '#7cf7d4', a2: '#7a7bff', a3: '#ff6bd6' } },
  { id: 'eclipse', nombre: 'Eclipse', desc: 'Noche con estrellas y luna que sube: portada con tu producto, programa numerado, cuenta regresiva y tarjeta de compra. Ideal para cursos y eventos en vivo.', colores: { fondo: '#05040b', a1: '#b07cff', a2: '#f2c14e', a3: '#6a35e8' } },
  { id: 'impacto', nombre: 'Impacto', desc: 'Negro y mostaza, letras gigantes en mayúscula y tu foto grande: directo, como los carruseles que más se guardan.', colores: { fondo: '#0b0b0c', a1: '#F2C14E', a2: '#ffffff', a3: '#1a1a1d' } },
];
const FIGURAS = [['esfera', 'Esfera'], ['anillo', 'Anillo'], ['corazon', 'Corazón'], ['galaxia', 'Galaxia'], ['diamante', 'Diamante']];

/* ---------- partes comunes ---------- */
function accion(d, texto) {
  const c = d.contacto || {};
  if (c.linkPago) return c.linkPago;
  if (c.whatsapp) return `https://wa.me/${String(c.whatsapp).replace(/\D/g, '')}?text=${encodeURIComponent(`Hola! Vi tu página de ${d.marca || ''} y quiero: ${texto || 'más información'}`)}`;
  if (c.email) return `mailto:${c.email}`;
  return '#oferta';
}
const h2 = (t, dest) => `<h2 class="rev">${e(t)} <span class="dest">${e(dest)}</span></h2>`;
function secciones(d, o) {
  // o: { forma: [n,...] figuras por sección (solo partículas), lados: [...], extraHero: '' }
  const f = o.forma || [], l = o.lados || [];
  const at = i => (f[i] != null ? ` data-forma="${f[i]}"` : '') + (l[i] ? ` data-lado="${l[i]}"` : '');
  const H = d.hero || {}, P = d.problema || {}, PI = d.pilares || {}, O = d.oferta || {}, C = d.cierre || {};
  const tes = (d.testimonios || []).filter(t => t && t.texto), faq = (d.faq || []).filter(x => x && x.p);
  let s = '';
  s += `<section class="sec hero" id="inicio"${at(0)}><div class="txt">
    ${H.kicker ? `<div class="kicker sube"><i></i>${e(H.kicker)}</div>` : ''}
    <h1 class="rev">${e(H.titulo)} <span class="dest">${e(H.destacado)}</span></h1>
    ${H.bajada ? `<p class="bajada sube">${e(H.bajada)}</p>` : ''}
    <div class="acciones sube"><a class="boton" href="${e(accion(d, H.cta))}">${e(H.cta || 'Quiero empezar')} <span>→</span></a></div>${o.extraHero || ''}</div></section>`;
  if (P.titulo || P.texto) s += `<section class="sec" id="problema"${at(1)}><div class="txt"><div class="kicker sube"><i></i>El problema</div>${h2(P.titulo, P.destacado)}
    ${P.texto ? `<p class="bajada sube">${e(P.texto)}</p>` : ''}${(P.puntos || []).length ? `<div class="frags sube">${P.puntos.map((p, i) => `<span class="frag" style="--r:${[-3, 2, -1, 3, -2][i % 5]}deg">${e(p)}</span>`).join('')}</div>` : ''}</div></section>`;
  if ((PI.items || []).length) s += `<section class="sec" id="como"${at(2)}><div class="txt"><div class="kicker sube"><i></i>El método</div>${h2(PI.titulo, PI.destacado)}
    <div class="pilares">${PI.items.map((x, i) => `<div class="pilar sube"><span class="n">0${i + 1}</span><b>${e(x.titulo)}</b><p>${e(x.texto)}</p></div>`).join('')}</div></div></section>`;
  if (O.nombre || O.precio) s += `<section class="sec" id="oferta"${at(3)}><div class="txt"><div class="kicker sube"><i></i>La propuesta</div>${h2(O.titulo, O.destacado)}
    <div class="tarjeta sube"><div class="t-nom">${e(O.nombre)}</div><ul>${(O.incluye || []).map(x => `<li>${e(x)}</li>`).join('')}</ul>
    <div class="t-pie"><div class="precio">${O.precioAntes ? `<s>${e(O.precioAntes)}</s>` : ''}<b>${e(O.precio)}</b></div><a class="boton" href="${e(accion(d, O.nombre))}">${e(O.cta || 'Lo quiero')} <span>→</span></a></div>
    ${O.nota ? `<p class="nota">${e(O.nota)}</p>` : ''}</div></div></section>`;
  if (tes.length) s += `<section class="sec" id="voces"${at(4)}><div class="txt"><div class="kicker sube"><i></i>Lo que dicen</div>
    <div class="voces">${tes.map(t => `<figure class="voz sube"><blockquote>“${e(t.texto)}”</blockquote><figcaption><b>${e(t.nombre)}</b>${t.rol ? ` · ${e(t.rol)}` : ''}</figcaption></figure>`).join('')}</div></div></section>`;
  s += `<section class="sec cierre" id="cierre"${at(5)}><div class="txt">${h2(C.titulo, C.destacado)}
    <div class="acciones sube"><a class="boton grande" href="${e(accion(d, C.cta))}">${e(C.cta || 'Quiero empezar')} <span>→</span></a></div>
    ${faq.length ? `<div class="faq sube">${faq.map(x => `<details><summary>${e(x.p)}</summary><p>${e(x.r)}</p></details>`).join('')}</div>` : ''}</div></section>`;
  return s;
}
const pie = d => `<footer><b>${e(d.marca)}</b><small>© ${new Date().getFullYear()} ${e(d.marca)}${d.contacto?.email ? ' · ' + e(d.contacto.email) : ''}</small></footer>`;
const revelar = `<script>(()=>{const io=new IntersectionObserver(es=>es.forEach(x=>{if(x.isIntersecting){x.target.classList.add('vis');io.unobserve(x.target)}}),{threshold:.15});
document.querySelectorAll('.rev,.sube').forEach(el=>io.observe(el));
document.querySelectorAll('.rev').forEach(h=>{const w=[];h.childNodes.forEach(n=>{if(n.nodeType===3){n.textContent.split(/(\\s+)/).forEach(t=>w.push(t.trim()?'<span class="w"><span>'+t+'</span></span>':t))}else{w.push('<span class="w"><span class="'+n.className+'">'+n.innerHTML+'</span></span>')}});h.innerHTML=w.join('');h.querySelectorAll('.w>span').forEach((s,i)=>s.style.transitionDelay=(i*.06)+'s')});
setTimeout(()=>document.querySelectorAll('.rev,.sube').forEach(el=>{const r=el.getBoundingClientRect();if(r.top<innerHeight)el.classList.add('vis')}),60)})();<\/script>`;
const BASE_CSS = `*{box-sizing:border-box;margin:0;padding:0}html{scroll-behavior:smooth}body{overflow-x:hidden;-webkit-font-smoothing:antialiased;line-height:1.5}
a{color:inherit;text-decoration:none}.sec{position:relative;z-index:2;min-height:100vh;display:flex;align-items:center;padding:120px 7vw}
.rev .w{display:inline-block;overflow:hidden;vertical-align:bottom}.rev .w>span{display:inline-block;transform:translateY(105%);transition:transform .9s cubic-bezier(.2,.8,.2,1)}.rev.vis .w>span{transform:none}
.sube{opacity:0;transform:translateY(26px);transition:opacity .9s,transform .9s cubic-bezier(.2,.8,.2,1)}.sube.vis{opacity:1;transform:none}
.acciones{margin-top:36px;display:flex;gap:16px;flex-wrap:wrap}.boton span{display:inline-block;transition:transform .3s}.boton:hover span{transform:translateX(5px)}
.frags{display:flex;flex-wrap:wrap;gap:12px;margin-top:32px}.frag{transform:rotate(var(--r));display:inline-block}
.pilares{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:16px;margin-top:40px}
.voces{display:grid;grid-template-columns:repeat(auto-fit,minmax(280px,1fr));gap:18px;margin-top:10px}
.faq{margin-top:56px;max-width:720px}.faq details{border-bottom:1px solid var(--linea);padding:18px 0}.faq summary{cursor:pointer;font-weight:600;list-style:none}.faq summary::after{content:'+';float:right;opacity:.6}.faq details[open] summary::after{content:'−'}.faq p{margin-top:10px;opacity:.75}
.tarjeta ul{list-style:none;margin:20px 0;display:grid;gap:10px}.tarjeta li{padding-left:22px;position:relative}.tarjeta li::before{content:'✦';position:absolute;left:0;color:var(--a1)}
.t-pie{display:flex;justify-content:space-between;align-items:center;gap:16px;flex-wrap:wrap;border-top:1px solid var(--linea);padding-top:20px}.precio s{opacity:.45;margin-right:10px;font-size:.6em}.nota{margin-top:14px;font-size:13px;opacity:.6}
footer{position:relative;z-index:2;padding:48px 7vw;display:flex;justify-content:space-between;gap:12px;flex-wrap:wrap;border-top:1px solid var(--linea);opacity:.7;font-size:14px}
@media(max-width:820px){.sec{padding:96px 22px;min-height:auto}.sec.hero{min-height:100vh}}
@media(prefers-reduced-motion:reduce){.rev .w>span,.sube{transition:none!important;transform:none!important;opacity:1!important}}`;
function doc(d, fmt, css, fuentes, cuerpo, scripts) {
  const c = Object.assign({}, fmt.colores, d.colores || {});
  const vars = `:root{--bg:${hex(c.fondo, fmt.colores.fondo)};--a1:${hex(c.a1, fmt.colores.a1)};--a2:${hex(c.a2, fmt.colores.a2)};--a3:${hex(c.a3, fmt.colores.a3)};--linea:rgba(255,255,255,.1)}`;
  const desc = (d.hero?.bajada || '').slice(0, 160);
  return `<!DOCTYPE html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>${e(d.marca)}${d.hero?.titulo ? ' · ' + e(d.hero.titulo) : ''}</title><meta name="description" content="${e(desc)}">
<meta property="og:title" content="${e(d.marca)}"><meta property="og:description" content="${e(desc)}">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link href="https://fonts.googleapis.com/css2?${fuentes}&display=swap" rel="stylesheet">
${d.pixel ? `<script>!function(f,b,e,v,n,t,s){if(f.fbq)return;n=f.fbq=function(){n.callMethod?n.callMethod.apply(n,arguments):n.queue.push(arguments)};if(!f._fbq)f._fbq=n;n.push=n;n.loaded=!0;n.version='2.0';n.queue=[];t=b.createElement(e);t.async=!0;t.src=v;s=b.getElementsByTagName(e)[0];s.parentNode.insertBefore(t,s)}(window,document,'script','https://connect.facebook.net/en_US/fbevents.js');fbq('init','${String(d.pixel).replace(/\D/g, '')}');fbq('track','PageView');<\/script>` : ''}
<style>${vars}${BASE_CSS}${css}</style></head><body>${cuerpo}${pie(d)}${revelar}${scripts}</body></html>`;
}

/* ================= FORMATO 1 · PARTÍCULAS ================= */
const H_CSS = `body{background:var(--bg);color:#f5ecd6;font-family:'Montserrat',system-ui,sans-serif;font-weight:400}
body::before{content:'';position:fixed;inset:0;z-index:0;background:radial-gradient(60% 50% at 50% 30%,color-mix(in srgb,var(--a3) 22%,transparent),transparent 70%),repeating-linear-gradient(0deg,rgba(255,255,255,.025) 0 1px,transparent 1px 4px);pointer-events:none}
#holo{position:fixed;inset:0;width:100%;height:100%;z-index:1;pointer-events:none}
.escaneo{position:fixed;left:0;right:0;height:140px;z-index:1;pointer-events:none;background:linear-gradient(180deg,transparent,color-mix(in srgb,var(--a1) 14%,transparent) 50%,transparent);animation:esc 6s linear infinite}@keyframes esc{from{top:-140px}to{top:100vh}}
.sec .txt{max-width:820px;margin:0 auto;text-align:center}.acciones,.frags{justify-content:center}.sec.hero{align-items:flex-end;padding-bottom:12vh}
.kicker{font-size:11px;letter-spacing:.55em;text-transform:uppercase;color:var(--a1);font-weight:700;margin-bottom:24px;display:flex;justify-content:center;gap:14px;align-items:center}.kicker i{width:38px;height:1px;background:var(--a1)}
h1,h2{font-family:'Cinzel',serif;font-weight:600;letter-spacing:.02em;line-height:1.08;filter:drop-shadow(0 0 24px color-mix(in srgb,var(--a1) 28%,transparent))}h1{font-size:clamp(40px,6.4vw,92px)}h2{font-size:clamp(32px,4.6vw,64px)}
.dest{display:block;font-family:'Cormorant Garamond',serif;font-style:italic;font-weight:500;text-transform:none;letter-spacing:0;background:linear-gradient(180deg,var(--a2),var(--a1) 55%,var(--a3));-webkit-background-clip:text;background-clip:text;color:transparent}
.bajada{margin:26px auto 0;font-size:clamp(16px,1.4vw,19px);color:rgba(245,236,214,.72);max-width:620px;font-weight:300}
.boton{display:inline-flex;gap:12px;align-items:center;padding:18px 34px;border-radius:4px;background:linear-gradient(180deg,var(--a2),var(--a1) 45%,var(--a3));color:#1a1206;font-weight:700;letter-spacing:.18em;text-transform:uppercase;font-size:13px;animation:latido 2.4s ease-in-out infinite;box-shadow:0 0 0 0 color-mix(in srgb,var(--a1) 50%,transparent)}
@keyframes latido{0%,100%{box-shadow:0 0 0 0 color-mix(in srgb,var(--a1) 45%,transparent)}50%{box-shadow:0 0 0 16px transparent}}.boton.grande{padding:22px 42px;font-size:14px}
.frag{font-family:'Cormorant Garamond',serif;font-size:21px;font-style:italic;padding:8px 18px;border-top:1px solid color-mix(in srgb,var(--a1) 40%,transparent);border-bottom:1px solid color-mix(in srgb,var(--a1) 40%,transparent);color:rgba(245,236,214,.85);transform:none!important}
.pilar{padding:34px 26px;border:1px solid color-mix(in srgb,var(--a1) 28%,transparent);background:linear-gradient(180deg,rgba(20,15,6,.82),rgba(8,6,3,.9));position:relative;text-align:center}
.pilar::before,.pilar::after{content:'';position:absolute;width:14px;height:14px;border:1px solid var(--a1)}.pilar::before{top:-1px;left:-1px;border-right:0;border-bottom:0}.pilar::after{bottom:-1px;right:-1px;border-left:0;border-top:0}
.pilar .n{font-family:'Cinzel',serif;color:var(--a1);font-size:28px}.pilar b{display:block;font-family:'Cinzel',serif;font-size:19px;margin:12px 0 10px;letter-spacing:.06em}.pilar p{color:rgba(245,236,214,.66);font-size:14.5px}
.tarjeta{margin:40px auto 0;max-width:560px;padding:40px 34px;border:1px solid color-mix(in srgb,var(--a1) 45%,transparent);background:rgba(12,9,4,.88);text-align:left;box-shadow:0 0 60px color-mix(in srgb,var(--a1) 14%,transparent),inset 0 0 40px color-mix(in srgb,var(--a1) 6%,transparent)}
.t-nom{font-family:'Cinzel',serif;font-size:26px;text-align:center;letter-spacing:.06em}.precio b{font-family:'Cinzel',serif;font-size:42px;color:var(--a1)}
.voz{padding:30px;border-left:2px solid var(--a1);background:rgba(12,9,4,.75);text-align:left}.voz blockquote{font-family:'Cormorant Garamond',serif;font-size:23px;font-style:italic;line-height:1.4}.voz figcaption{margin-top:14px;font-size:12px;letter-spacing:.2em;text-transform:uppercase;color:var(--a1)}
.faq{margin-left:auto;margin-right:auto;text-align:left}.faq details{border-color:color-mix(in srgb,var(--a1) 22%,transparent)}`;
const H_JS = `<script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"><\/script><script>(()=>{if(!window.THREE)return;
const cv=document.createElement('canvas');cv.id='holo';document.body.prepend(cv);const sc=document.createElement('div');sc.className='escaneo';document.body.prepend(sc);
const css=getComputedStyle(document.documentElement),col=v=>new THREE.Color(css.getPropertyValue(v).trim());
const ren=new THREE.WebGLRenderer({canvas:cv,antialias:true,alpha:true});ren.setPixelRatio(Math.min(devicePixelRatio||1,1.6));
const esc=new THREE.Scene(),cam=new THREE.PerspectiveCamera(40,1,.1,50);cam.position.z=7;const g=new THREE.Group();esc.add(g);
const add=(geo,op,c)=>{const m=new THREE.LineSegments(new THREE.EdgesGeometry(geo),new THREE.LineBasicMaterial({color:c||col('--a1'),transparent:true,opacity:op,blending:THREE.AdditiveBlending}));g.add(m);return m};
const a=add(new THREE.IcosahedronGeometry(1.5,1),.9),b=add(new THREE.OctahedronGeometry(2.1,0),.35,col('--a2')),c=add(new THREE.TorusGeometry(2.6,.01,3,90),.5);c.rotation.x=1.35;
const pg=new THREE.BufferGeometry(),P=600,pp=new Float32Array(P*3);for(let i=0;i<P;i++){const r=1.8+Math.random()*1.6,t=Math.random()*6.28,y=(Math.random()-.5)*3.4;pp.set([Math.cos(t)*r,y,Math.sin(t)*r],i*3)}
pg.setAttribute('position',new THREE.BufferAttribute(pp,3));const pts=new THREE.Points(pg,new THREE.PointsMaterial({color:col('--a1'),size:.03,transparent:true,opacity:.8,blending:THREE.AdditiveBlending}));g.add(pts);
function tam(){ren.setSize(innerWidth,innerHeight,false);cam.aspect=innerWidth/innerHeight;cam.updateProjectionMatrix()}tam();addEventListener('resize',tam);
const quieto=matchMedia('(prefers-reduced-motion: reduce)').matches;let mx=0,my=0;addEventListener('pointermove',e=>{mx=e.clientX/innerWidth-.5;my=e.clientY/innerHeight-.5},{passive:true});
(function cu(t){t/=1000;const pr=scrollY/Math.max(1,document.body.scrollHeight-innerHeight);if(!quieto){a.rotation.y=t*.25;a.rotation.x=t*.12;b.rotation.y=-t*.12;pts.rotation.y=t*.05;c.rotation.z=t*.1}
g.position.y=(innerWidth<820?1.6:1.25)-pr*.6+Math.sin(t*.8)*.08;const k=(innerWidth<820?.62:1)*(1-pr*.25);g.scale.setScalar(k);g.rotation.x=my*.3;g.rotation.y=mx*.4;
cv.style.opacity=String(1-Math.min(.55,pr*1.4));ren.render(esc,cam);requestAnimationFrame(cu)})(0)})();<\/script>`;
function holograma(d, fmt) {
  return doc(d, fmt, H_CSS, 'family=Cinzel:wght@500;600;700&family=Cormorant+Garamond:ital,wght@1,500&family=Montserrat:wght@300;400;600;700', `<main>${secciones(d, {})}</main>`, H_JS);
}

/* ================= FORMATO 3 · AURORA ================= */
const A_CSS = `body{background:var(--bg);color:#eef0ff;font-family:'Space Grotesk',system-ui,sans-serif}
.aurora{position:fixed;inset:-20%;z-index:0;filter:blur(80px) saturate(1.3);opacity:.85;pointer-events:none}
.aurora i{position:absolute;border-radius:50%;mix-blend-mode:screen;animation:flota 22s ease-in-out infinite alternate}
.aurora i:nth-child(1){width:55vw;height:55vw;left:5%;top:0;background:var(--a1);opacity:.55}
.aurora i:nth-child(2){width:50vw;height:50vw;right:0;top:20%;background:var(--a2);opacity:.6;animation-duration:28s;animation-delay:-6s}
.aurora i:nth-child(3){width:45vw;height:45vw;left:30%;bottom:-5%;background:var(--a3);opacity:.45;animation-duration:34s;animation-delay:-12s}
@keyframes flota{0%{transform:translate(0,0) scale(1)}50%{transform:translate(8vw,-6vh) scale(1.15)}100%{transform:translate(-6vw,8vh) scale(.92)}}
.grano{position:fixed;inset:0;z-index:1;pointer-events:none;opacity:.12;background-image:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='160' height='160'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='.9' numOctaves='2'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23n)'/%3E%3C/svg%3E")}
.sec .txt{max-width:1180px;width:100%}.sec.hero .txt{max-width:1240px}
.kicker{display:inline-flex;gap:10px;align-items:center;padding:8px 16px;border-radius:999px;border:1px solid rgba(255,255,255,.22);background:rgba(255,255,255,.07);backdrop-filter:blur(12px);font-size:13px;margin-bottom:28px}.kicker i{width:8px;height:8px;border-radius:50%;background:var(--a1);box-shadow:0 0 12px var(--a1)}
h1,h2{font-family:'Syne',sans-serif;font-weight:800;letter-spacing:-.04em;line-height:.92;text-transform:uppercase}h1{font-size:clamp(44px,7.2vw,120px)}h2{font-size:clamp(36px,5.6vw,90px)}
.dest{display:block;-webkit-text-stroke:2px #fff;color:transparent}
.bajada{margin-top:30px;font-size:clamp(17px,1.6vw,22px);max-width:620px;color:rgba(238,240,255,.82)}
.boton{display:inline-flex;gap:12px;align-items:center;padding:18px 32px;border-radius:999px;background:#fff;color:#0a0b16;font-weight:700;font-size:16px;transition:transform .3s}.boton:hover{transform:scale(1.04)}.boton.grande{padding:24px 44px;font-size:19px}
.vidrio,.pilar,.tarjeta,.voz{border:1px solid rgba(255,255,255,.2);background:linear-gradient(140deg,rgba(255,255,255,.14),rgba(255,255,255,.04));backdrop-filter:blur(22px) saturate(1.4);-webkit-backdrop-filter:blur(22px) saturate(1.4);border-radius:28px;box-shadow:0 20px 60px rgba(0,0,0,.25),inset 0 1px 0 rgba(255,255,255,.25);transition:transform .4s}
.frag{padding:12px 20px;border-radius:999px;border:1px solid rgba(255,255,255,.22);background:rgba(255,255,255,.08);backdrop-filter:blur(12px);font-size:15px}
.pilar{padding:30px 26px}.pilar:hover,.voz:hover{transform:translateY(-6px) rotate(-.6deg)}.pilar .n{font-family:'Syne',sans-serif;font-weight:800;font-size:54px;line-height:1;-webkit-text-stroke:1.5px rgba(255,255,255,.85);color:transparent}.pilar b{display:block;font-size:22px;margin:14px 0 8px}.pilar p{color:rgba(238,240,255,.75)}
.tarjeta{margin-top:40px;padding:36px;max-width:640px}.t-nom{font-family:'Syne',sans-serif;font-weight:800;font-size:30px;text-transform:uppercase}.precio b{font-family:'Syne',sans-serif;font-weight:800;font-size:48px}
.voz{padding:30px}.voz blockquote{font-size:20px;line-height:1.45}.voz figcaption{margin-top:16px;font-size:14px;opacity:.7}
.marquesina{position:relative;z-index:2;overflow:hidden;white-space:nowrap;border-top:1px solid rgba(255,255,255,.15);border-bottom:1px solid rgba(255,255,255,.15);padding:18px 0;font-family:'Syne',sans-serif;font-weight:800;font-size:clamp(22px,3vw,40px);text-transform:uppercase}
.marquesina div{display:inline-block;animation:mq 26s linear infinite}.marquesina span{margin:0 28px;opacity:.9}.marquesina span:nth-child(even){-webkit-text-stroke:1px #fff;color:transparent}@keyframes mq{to{transform:translateX(-50%)}}
.faq details{border-color:rgba(255,255,255,.18)}`;
const A_JS = `<script>(()=>{const a=document.createElement('div');a.className='aurora';a.innerHTML='<i></i><i></i><i></i>';document.body.prepend(a);const g=document.createElement('div');g.className='grano';document.body.prepend(g);
if(matchMedia('(hover:hover)').matches)document.querySelectorAll('.pilar,.tarjeta,.voz').forEach(c=>{c.addEventListener('pointermove',e=>{const r=c.getBoundingClientRect(),x=(e.clientX-r.left)/r.width-.5,y=(e.clientY-r.top)/r.height-.5;c.style.transform='perspective(900px) rotateY('+x*8+'deg) rotateX('+(-y*8)+'deg)'});c.addEventListener('pointerleave',()=>c.style.transform='')});
addEventListener('scroll',()=>{a.style.transform='translateY('+(-scrollY*.08)+'px) rotate('+(scrollY*.01)+'deg)'},{passive:true})})();<\/script>`;
function aurora(d, fmt) {
  const pal = [d.hero?.destacado, ...(d.pilares?.items || []).map(x => x.titulo), d.oferta?.nombre].filter(Boolean);
  const mq = pal.length ? `<div class="marquesina" aria-hidden="true"><div>${[...pal, ...pal, ...pal, ...pal].map(p => `<span>${e(p)}</span>`).join('')}</div></div>` : '';
  const html = secciones(d, {}).replace('</section>', '</section>' + mq);
  return doc(d, fmt, A_CSS, 'family=Syne:wght@700;800&family=Space+Grotesk:wght@400;500;700', `<main>${html}</main>`, A_JS);
}


/* ================= FORMATO 4 · ESCRITORIO (la página es una compu: ventanas, carpetas y un mapa de capítulos) ================= */
const E_CSS = `body{background:var(--bg);color:#ece9e1;font-family:'Inter',system-ui,sans-serif}
body::before{content:'';position:fixed;inset:0;z-index:0;pointer-events:none;background-image:linear-gradient(rgba(255,255,255,.045) 1px,transparent 1px),linear-gradient(90deg,rgba(255,255,255,.045) 1px,transparent 1px);background-size:84px 84px}
body::after{content:'';position:fixed;inset:0;z-index:0;pointer-events:none;background:radial-gradient(60% 60% at 50% 40%,transparent,rgba(0,0,0,.55))}
.mono{font-family:'JetBrains Mono',monospace;letter-spacing:.08em;text-transform:uppercase;font-size:11.5px}
.barra-os{position:fixed;top:0;left:0;right:0;z-index:50;height:34px;display:flex;align-items:center;gap:22px;padding:0 18px;background:rgba(18,18,18,.82);backdrop-filter:blur(14px);border-bottom:1px solid rgba(255,255,255,.07);font-size:13.5px;font-weight:500}
.barra-os b{font-weight:700}.barra-os .der{margin-left:auto;display:flex;gap:18px;opacity:.85}.barra-os a{opacity:.85}.barra-os a:hover{opacity:1}
.escritorio{position:relative;z-index:2;min-height:100vh;display:grid;place-items:center;padding:80px 20px 60px}
.ventana{background:#232323;border:1px solid rgba(255,255,255,.1);border-radius:12px;box-shadow:0 30px 80px rgba(0,0,0,.55);overflow:hidden}
.ventana .tit{height:34px;display:flex;align-items:center;gap:8px;padding:0 12px;background:#2b2b2b;font-size:12.5px;color:rgba(255,255,255,.75);position:relative}
.ventana .tit i{width:11px;height:11px;border-radius:50%;background:#5a5a5a}.ventana .tit span{position:absolute;left:0;right:0;text-align:center;pointer-events:none}
.ventana.color .tit i:nth-child(1){background:#ff5f57}.ventana.color .tit i:nth-child(2){background:#febc2e}.ventana.color .tit i:nth-child(3){background:#28c840}
.principal{width:min(820px,100%);position:relative;z-index:5}
.papel{background:#efede6;color:#1b1a17;padding:34px 38px 38px}
.papel .meta{display:flex;flex-wrap:wrap;gap:10px;align-items:center;color:#3c3a35}.papel .chip{background:#1b1a17;color:#efede6;padding:3px 8px;border-radius:4px;font-size:10px}
.papel h1{font-family:'Newsreader',serif;font-weight:500;font-size:clamp(42px,6.4vw,84px);line-height:1;letter-spacing:-.02em;margin:18px 0 22px}
.dest{font-style:italic}
.papel .fila{display:grid;grid-template-columns:1.4fr 1fr;gap:28px;align-items:start}.papel p.baj{font-size:18px;line-height:1.45;color:#2b2a26}
.papel .lado h4{font-family:'Newsreader',serif;font-style:italic;font-weight:500;font-size:24px;border-bottom:2px solid #1b1a17;display:inline-block;margin-bottom:8px}.papel .lado p{font-size:14px;color:#4a4740}
.boton{display:inline-flex;gap:10px;align-items:center;padding:13px 20px;border-radius:9px;background:linear-gradient(180deg,color-mix(in srgb,var(--a1) 75%,#fff),var(--a1) 55%,color-mix(in srgb,var(--a1) 70%,#000));color:#2a1d04;font-weight:600;font-size:15px;box-shadow:0 6px 18px color-mix(in srgb,var(--a1) 35%,transparent),inset 0 1px 0 rgba(255,255,255,.5)}
.boton.sec2{background:#e3e0d8;color:#1b1a17;box-shadow:inset 0 0 0 1px rgba(0,0,0,.12)}.boton.grande{padding:18px 30px;font-size:17px}
.flota{position:absolute;z-index:4;cursor:grab;user-select:none;touch-action:none;transition:box-shadow .2s}.flota:active{cursor:grabbing;box-shadow:0 40px 90px rgba(0,0,0,.7)}
.nota{background:#f1efe8;color:#1b1a17;width:230px;padding:14px 18px 16px;transform:rotate(2deg);box-shadow:0 20px 40px rgba(0,0,0,.5)}.nota .agujeros{display:flex;justify-content:space-between;margin:-4px -8px 10px}.nota .agujeros b{width:7px;height:7px;border-radius:50%;background:#1b1a17}
.nota p{font-family:'Newsreader',serif;font-style:italic;font-size:22px;line-height:1.15}.nota small{display:block;margin-top:8px;font-size:12px;color:#55524a}
.foto{width:180px}.foto .tit span,.ofertaw .tit span{left:64px;right:10px;text-align:left;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}.foto .img{height:210px;background:linear-gradient(160deg,color-mix(in srgb,var(--a1) 40%,#222),#111 70%);display:grid;place-items:center;font-family:'Newsreader',serif;font-style:italic;font-size:30px;color:rgba(255,255,255,.85);text-align:center;padding:14px;filter:grayscale(.2)}
.foto .img img{width:100%;height:100%;object-fit:cover;filter:grayscale(1) contrast(1.1)}
.carpeta{width:92px;text-align:center;font-size:12.5px;font-weight:500;color:#ddd}.carpeta svg{width:84px;height:66px;display:block;margin:0 auto 6px;filter:drop-shadow(0 8px 14px rgba(0,0,0,.5))}
.sello{width:118px;height:118px;border-radius:50%;background:#efede6;color:#1b1a17;display:grid;place-items:center;box-shadow:0 16px 40px rgba(0,0,0,.5)}
.sello svg{position:absolute;inset:0;animation:gira 18s linear infinite}@keyframes gira{to{transform:rotate(360deg)}}.sello b{font-family:'Newsreader',serif;font-size:30px}
.scrollea{position:absolute;bottom:22px;left:0;right:0;text-align:center;opacity:.75;animation:bota 2s ease-in-out infinite}@keyframes bota{50%{transform:translateY(5px)}}
.mapa{position:relative;z-index:2;margin:0 auto 80px;width:min(1320px,94vw)}
.mapa>.ventana{display:block;overflow:visible}.mapa>.ventana>.tit{border-radius:12px 12px 0 0}.mapa .cuerpo{border-radius:0 0 12px 12px;overflow:clip}.mapa .cuerpo{display:grid;grid-template-columns:230px 1fr;min-height:80vh}
.indice{position:sticky;top:40px;align-self:start;padding:18px 12px;border-right:1px solid rgba(255,255,255,.07);height:calc(100vh - 60px);background:#202020}
.indice h5{font-size:12.5px;font-weight:500;color:rgba(255,255,255,.6);padding:0 10px 12px}
.indice a{display:flex;gap:10px;align-items:center;padding:8px 10px;border-radius:8px;font-size:14px;color:rgba(255,255,255,.75);margin-bottom:2px}.indice a small{display:block;font-family:'JetBrains Mono',monospace;font-size:10px;opacity:.6}
.indice a svg{width:22px;opacity:.6;flex:none}.indice a.on{background:#3a3a3a;color:#fff}
.lienzo{position:relative;padding:20px 4vw 120px;background-image:linear-gradient(rgba(255,255,255,.04) 1px,transparent 1px),linear-gradient(90deg,rgba(255,255,255,.04) 1px,transparent 1px);background-size:150px 150px}
.cap{min-height:70vh;padding:60px 0;display:flex;flex-direction:column;justify-content:center;scroll-margin-top:50px}.cap>.mono{opacity:.6;margin-bottom:26px}
.cap h2{font-family:'Newsreader',serif;font-weight:500;font-size:clamp(34px,4.4vw,62px);line-height:1.04;letter-spacing:-.015em;max-width:760px}
.cap .intro{margin-top:18px;font-size:17px;max-width:640px;color:rgba(236,233,225,.78)}
.ramas{display:grid;grid-template-columns:240px 1fr;gap:0;align-items:center;margin-top:30px}.ramas svg{width:100%;height:220px}
.hojas{display:grid;grid-template-columns:repeat(auto-fit,minmax(190px,1fr));gap:14px}
.hoja{background:#efede6;color:#1b1a17;padding:20px 18px 26px;min-height:170px;position:relative;box-shadow:0 14px 30px rgba(0,0,0,.4);transition:transform .3s}.hoja:hover{transform:translateY(-4px) rotate(-.6deg)}
.hoja::after{content:'';position:absolute;right:0;bottom:0;border:9px solid;border-color:transparent #1a1a1a #1a1a1a transparent;opacity:.85}
.hoja .n{font-family:'JetBrains Mono',monospace;font-size:11px;color:#6b675e}.hoja b{display:block;font-family:'Newsreader',serif;font-size:22px;font-weight:600;margin:8px 0 6px}.hoja p{font-size:14.5px;color:#3d3a33}
.lista-papel{background:#262626;border:1px solid rgba(255,255,255,.08);border-radius:10px;padding:8px 28px;max-width:720px;margin-top:30px}
.lista-papel div{padding:16px 0;border-bottom:1px solid rgba(255,255,255,.1);font-size:16.5px}.lista-papel div:last-child{border:0}
.ofertaw{max-width:640px;margin-top:30px}.ofertaw ul{list-style:none;display:grid;gap:10px;margin:18px 0}.ofertaw li{padding-left:24px;position:relative;font-size:16px}.ofertaw li::before{content:'✓';position:absolute;left:0;font-weight:700}
.t-pie{display:flex;justify-content:space-between;align-items:center;gap:14px;flex-wrap:wrap;border-top:1px solid rgba(0,0,0,.15);padding-top:18px}.precio s{opacity:.45;margin-right:8px}.precio b{font-family:'Newsreader',serif;font-size:42px;font-weight:600}
.polas{display:flex;flex-wrap:wrap;gap:22px;margin-top:34px}.pola{background:#efede6;color:#1b1a17;width:300px;padding:22px 20px;box-shadow:0 18px 36px rgba(0,0,0,.45)}.pola:nth-child(odd){transform:rotate(-1.5deg)}.pola:nth-child(even){transform:rotate(1.2deg)}
.pola blockquote{font-family:'Newsreader',serif;font-style:italic;font-size:20px;line-height:1.35}.pola figcaption{margin-top:12px;font-family:'JetBrains Mono',monospace;font-size:11px;text-transform:uppercase;letter-spacing:.06em;color:#55524a}
.faq{margin-top:40px}
.navcap{position:fixed;left:50%;bottom:22px;transform:translateX(-50%) translateY(140%);z-index:40;display:flex;gap:6px;align-items:center;padding:6px;border-radius:12px;background:rgba(36,36,36,.92);backdrop-filter:blur(14px);border:1px solid rgba(255,255,255,.1);font-size:13.5px;transition:transform .5s cubic-bezier(.2,.8,.2,1);white-space:nowrap}
.navcap.vis{transform:translateX(-50%)}.navcap button{background:none;border:0;color:#ddd;font:inherit;padding:7px 12px;border-radius:8px;cursor:pointer}.navcap button:hover{background:#3a3a3a}.navcap .lbl{padding:0 10px;min-width:220px;text-align:center}.navcap .lbl b{font-weight:600}
.navcap .ir{background:#efede6!important;color:#1b1a17!important;font-weight:600}
footer{border-color:rgba(255,255,255,.08)}
@media(max-width:900px){.flota{display:none}.papel{padding:24px 22px 28px}.papel .fila{grid-template-columns:1fr}.mapa .cuerpo{grid-template-columns:1fr}.indice{display:none}.ramas{grid-template-columns:1fr}.ramas svg{display:none}.navcap .lbl{min-width:0}.barra-os .der span:not(.reloj),.barra-os>a{display:none}.ventana .tit span{left:64px;right:10px;text-align:left;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}}`;
const CARPETA = `<svg viewBox="0 0 84 66"><path d="M4 10a6 6 0 0 1 6-6h20l7 7h37a6 6 0 0 1 6 6v6H4z" fill="#5c5c5c"/><rect x="4" y="18" width="76" height="44" rx="6" fill="#7a7a7a"/><rect x="4" y="18" width="76" height="44" rx="6" fill="url(#cg)"/><defs><linearGradient id="cg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#8c8c8c"/><stop offset="1" stop-color="#5a5a5a"/></linearGradient></defs></svg>`;
function escritorio(d, fmt) {
  const H = d.hero || {}, P = d.problema || {}, PI = d.pilares || {}, O = d.oferta || {}, C = d.cierre || {};
  const tes = (d.testimonios || []).filter(t => t && t.texto), faq = (d.faq || []).filter(x => x && x.p);
  const caps = [];
  if (P.titulo || P.texto) caps.push({ id: 'problema', n: 'El problema' });
  if ((PI.items || []).length) caps.push({ id: 'como', n: PI.titulo ? `${PI.titulo} ${PI.destacado || ''}`.trim() : 'El método' });
  if (O.nombre || O.precio) caps.push({ id: 'oferta', n: 'La propuesta' });
  if (tes.length) caps.push({ id: 'voces', n: 'Lo que dicen' });
  caps.push({ id: 'cierre', n: 'Empezar' });
  const n2 = i => String(i).padStart(2, '0');
  const img = d.imagen ? `<img src="${e(d.imagen)}" alt="">` : e(d.marca);
  const ramas = k => `<svg viewBox="0 0 240 220" preserveAspectRatio="none" aria-hidden="true">${[...Array(k)].map((_, i) => { const y = 20 + (180 / Math.max(1, k - 1)) * i; return `<path d="M0 110 C120 110 120 ${y} 240 ${y}" fill="none" stroke="rgba(255,255,255,.35)" stroke-width="1.2"/>`; }).join('')}<circle cx="2" cy="110" r="5" fill="#fff"/></svg>`;
  let mapa = '';
  caps.forEach((c, i) => {
    const cab = `<div class="mono">${n2(i + 1)} — ${e(c.n)}</div>`;
    if (c.id === 'problema') mapa += `<section class="cap" id="problema">${cab}<h2 class="rev">${e(P.titulo)} <span class="dest">${e(P.destacado)}</span></h2>${P.texto ? `<p class="intro sube">${e(P.texto)}</p>` : ''}
      ${(P.puntos || []).length ? `<div class="lista-papel sube">${P.puntos.map(x => `<div>${e(x)}</div>`).join('')}</div>` : ''}</section>`;
    if (c.id === 'como') mapa += `<section class="cap" id="como">${cab}<h2 class="rev">${e(PI.titulo)} <span class="dest">${e(PI.destacado)}</span></h2>
      <div class="ramas">${ramas(PI.items.length)}<div class="hojas">${PI.items.map((x, k) => `<div class="hoja sube"><span class="n">${n2(k + 1)}</span><b>${e(x.titulo)}</b><p>${e(x.texto)}</p></div>`).join('')}</div></div></section>`;
    if (c.id === 'oferta') mapa += `<section class="cap" id="oferta">${cab}<h2 class="rev">${e(O.titulo)} <span class="dest">${e(O.destacado)}</span></h2>
      <div class="ventana ofertaw sube"><div class="tit"><i></i><i></i><i></i><span>${e((O.nombre || 'propuesta').toLowerCase().replace(/\s+/g, '_'))}.pdf</span></div><div class="papel">
      <div class="meta mono"><span class="chip">${e(O.nombre)}</span>${O.nota ? `<span>${e(O.nota)}</span>` : ''}</div><ul>${(O.incluye || []).map(x => `<li>${e(x)}</li>`).join('')}</ul>
      <div class="t-pie"><div class="precio">${O.precioAntes ? `<s>${e(O.precioAntes)}</s>` : ''}<b>${e(O.precio)}</b></div><a class="boton" href="${e(accion(d, O.nombre))}">${e(O.cta || 'Lo quiero')} →</a></div></div></div></section>`;
    if (c.id === 'voces') mapa += `<section class="cap" id="voces">${cab}<h2 class="rev">Lo que <span class="dest">dicen.</span></h2><div class="polas">${tes.map(t => `<figure class="pola sube"><blockquote>“${e(t.texto)}”</blockquote><figcaption>${e(t.nombre)}${t.rol ? ' · ' + e(t.rol) : ''}</figcaption></figure>`).join('')}</div></section>`;
    if (c.id === 'cierre') mapa += `<section class="cap" id="cierre">${cab}<h2 class="rev">${e(C.titulo)} <span class="dest">${e(C.destacado)}</span></h2><div class="acciones sube"><a class="boton grande" href="${e(accion(d, C.cta))}">${e(C.cta || 'Quiero empezar')} →</a></div>
      ${faq.length ? `<div class="faq sube">${faq.map(x => `<details><summary>${e(x.p)}</summary><p>${e(x.r)}</p></details>`).join('')}</div>` : ''}</section>`;
  });
  const carpetas = caps.slice(0, 3).map((c, i) => `<a class="flota carpeta" href="#${c.id}" style="left:3vw;top:${42 + i * 15}%">${CARPETA}${e(c.n)}</a>`).join('');
  const cuerpo = `<div class="barra-os"><b>${e(d.marca)}</b><a href="#inicio">Inicio</a><a href="#mapa">Mapa</a>${O.nombre ? '<a href="#oferta">Propuesta</a>' : ''}<div class="der"><span>${e(H.kicker || '')}</span><span class="reloj"></span></div></div>
  <main><section class="escritorio" id="inicio">
    <div class="ventana flota foto" style="left:9vw;top:13%;transform:rotate(-2deg)"><div class="tit"><i></i><i></i><i></i><span>${e((d.marca || 'foto').toLowerCase().replace(/\s+/g, '_'))}.jpg</span></div><div class="img">${img}</div></div>
    ${P.titulo ? `<div class="flota nota" style="right:5vw;top:15%"><div class="agujeros">${'<b></b>'.repeat(9)}</div><p>${e(P.titulo)} ${e(P.destacado)}</p>${P.texto ? `<small>${e(P.texto.split('.')[0])}.</small>` : ''}</div>` : ''}
    ${carpetas}
    <div class="flota sello" style="right:17vw;bottom:9%"><svg viewBox="0 0 118 118"><defs><path id="cr" d="M59 59 m-46 0 a46 46 0 1 1 92 0 a46 46 0 1 1 -92 0"/></defs><text font-family="JetBrains Mono" font-size="8.5" letter-spacing="2.4" fill="#1b1a17"><textPath href="#cr">${e(((d.marca || '') + ' · ' + (H.kicker || '') + ' · ').toUpperCase().slice(0, 52))}</textPath></text></svg><b>${e((d.marca || '✦').trim()[0])}</b></div>
    <div class="ventana color principal"><div class="tit"><i></i><i></i><i></i><span>${e(d.marca)} / ${e(H.kicker || 'Inicio')}</span></div><div class="papel">
      <div class="meta mono"><span>${e(d.marca)}</span>${H.kicker ? `<span class="chip">${e(H.kicker)}</span>` : ''}</div>
      <h1 class="rev">${e(H.titulo)} <span class="dest">${e(H.destacado)}</span></h1>
      <div class="fila"><div><p class="baj sube">${e(H.bajada)}</p><div class="acciones sube" style="margin-top:24px"><a class="boton" href="${e(accion(d, H.cta))}">${e(H.cta || 'Quiero empezar')} →</a><a class="boton sec2" href="#mapa">Abrir el mapa</a></div></div>
      ${O.nombre ? `<div class="lado sube"><h4>${e(O.nombre)}</h4>${O.nota ? `<p>${e(O.nota)}</p>` : ''}${O.precio ? `<p style="margin-top:8px;font-weight:600;color:#1b1a17">${e(O.precio)}</p>` : ''}</div>` : ''}</div></div></div>
    <div class="scrollea mono">Bajá para entrar al mapa ↓</div></section>
  <section class="mapa" id="mapa"><div class="ventana color"><div class="tit"><i></i><i></i><i></i><span>Mapa / ${e(d.marca)}</span></div><div class="cuerpo">
    <nav class="indice"><h5>Índice</h5>${caps.map((c, i) => `<a href="#${c.id}" data-cap="${c.id}">${CARPETA}<span><small>${n2(i + 1)}</small>${e(c.n)}</span></a>`).join('')}</nav>
    <div class="lienzo">${mapa}</div></div></div></section></main>
  <div class="navcap" aria-label="Capítulos"><button data-dir="-1" aria-label="Anterior">‹</button><span class="lbl"></span><button data-dir="1" aria-label="Siguiente">›</button><a class="boton" style="padding:8px 14px;font-size:13px" href="${e(accion(d, H.cta))}">${e(O.cta || H.cta || 'Empezar')}</a></div>`;
  const js = `<script>(()=>{const $$=s=>[...document.querySelectorAll(s)];
const rl=document.querySelector('.reloj');const tick=()=>{const d=new Date();rl.textContent=d.toLocaleDateString('es',{weekday:'short',day:'numeric',month:'short'})+' '+d.toLocaleTimeString('es',{hour:'2-digit',minute:'2-digit'})};tick();setInterval(tick,30000);
let z=10;$$('.flota').forEach(el=>{let sx,sy,ox,oy,mov=false;el.addEventListener('pointerdown',e=>{if(innerWidth<900)return;el.setPointerCapture(e.pointerId);sx=e.clientX;sy=e.clientY;ox=el.offsetLeft;oy=el.offsetTop;mov=false;el.style.zIndex=++z;el.style.right='auto';el.style.bottom='auto';el.style.left=ox+'px';el.style.top=oy+'px'});
el.addEventListener('pointermove',e=>{if(sx==null)return;const dx=e.clientX-sx,dy=e.clientY-sy;if(Math.abs(dx)+Math.abs(dy)>4)mov=true;el.style.left=ox+dx+'px';el.style.top=oy+dy+'px'});
el.addEventListener('pointerup',()=>{sx=null});el.addEventListener('click',e=>{if(mov){e.preventDefault();mov=false}})});
const caps=$$('.cap'),nav=document.querySelector('.navcap'),lbl=nav.querySelector('.lbl'),links=$$('.indice a');let act=0;
const nombres=links.map(a=>a.textContent.replace(/^\\d+/,'').trim());
function upd(){const m=innerHeight*.45;let i=0;caps.forEach((c,k)=>{if(c.getBoundingClientRect().top<m)i=k});act=i;
const enMapa=document.getElementById('mapa').getBoundingClientRect().top<innerHeight*.5;nav.classList.toggle('vis',enMapa);
lbl.innerHTML='Capítulo '+String(i+1).padStart(2,'0')+' / '+String(caps.length).padStart(2,'0')+' &nbsp;<b>'+(nombres[i]||'')+'</b>';links.forEach((a,k)=>a.classList.toggle('on',k===i))}
addEventListener('scroll',upd,{passive:true});upd();nav.querySelectorAll('[data-dir]').forEach(b=>b.onclick=()=>{const t=caps[Math.min(caps.length-1,Math.max(0,act+ +b.dataset.dir))];t&&t.scrollIntoView({behavior:'smooth'})})})();<\/script>`;
  return doc(d, fmt, E_CSS, 'family=Newsreader:ital,opsz,wght@0,6..72,500;0,6..72,600;1,6..72,500&family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500', cuerpo, js);
}

/* ================= FORMATO 5 · ECLIPSE =================
   Estructura modelada de una landing de curso en vivo (barra de cuenta regresiva, portada partida con tarjeta del producto,
   números, "lo que dejás / lo que viene", manifiesto que se enciende al bajar, programa numerado, bonos, tarjeta de compra
   con tarjetas fantasma, cierre con luna que sube). Diseño, luna y textos propios. */
const X_CSS = `body{background:var(--bg);color:#f3f0fa;font-family:'Jost',system-ui,sans-serif;font-weight:400}
#estrellas{position:fixed;inset:0;width:100%;height:100%;z-index:0;pointer-events:none}
.sec{min-height:auto;padding:110px 7vw;display:block}
.cuenta{position:relative;z-index:5;background:color-mix(in srgb,var(--bg) 70%,#000);border-bottom:1px solid var(--linea);display:flex;align-items:center;justify-content:center;gap:18px;padding:10px 16px;font-size:13px;letter-spacing:.14em;text-transform:uppercase;color:rgba(243,240,250,.7)}
.cuenta .dig{display:flex;gap:8px}.cuenta .dig span{display:grid;place-items:center;min-width:44px;padding:4px 6px;border:1px solid color-mix(in srgb,var(--a1) 40%,transparent);border-radius:8px;background:rgba(255,255,255,.03);font-family:'Montserrat';font-weight:800;font-size:17px;letter-spacing:0;color:#fff;line-height:1.05}.cuenta .dig small{display:block;font-family:'Jost';font-weight:500;font-size:9px;letter-spacing:.18em;color:rgba(243,240,250,.5)}
.cab{position:sticky;top:0;z-index:20;display:flex;align-items:center;justify-content:space-between;gap:20px;padding:14px 7vw;background:color-mix(in srgb,var(--bg) 82%,transparent);backdrop-filter:blur(14px);border-bottom:1px solid var(--linea)}
.cab b{font-family:'Montserrat';font-weight:800;font-size:18px;letter-spacing:-.02em;display:flex;align-items:center;gap:10px}.cab b i{width:22px;height:22px;border-radius:50%;background:radial-gradient(circle at 35% 35%,#fff,var(--a1) 45%,transparent 70%);box-shadow:0 0 18px var(--a1)}
.cab nav{display:flex;gap:28px;align-items:center;font-size:14px;color:rgba(243,240,250,.72)}.cab nav a:not(.boton):hover{color:#fff}
.kicker{font-size:12px;font-weight:600;letter-spacing:.3em;text-transform:uppercase;color:var(--a2);display:flex;align-items:center;gap:10px;margin-bottom:22px}.kicker i{width:6px;height:6px;border-radius:50%;background:var(--a2);box-shadow:0 0 10px var(--a2)}
.centro{text-align:center;max-width:900px;margin:0 auto}.centro .kicker{justify-content:center}
h1,h2{font-family:'Montserrat',sans-serif;font-weight:800;letter-spacing:-.035em;line-height:1.02;color:#fff}h1{font-size:clamp(42px,5.6vw,84px)}h2{font-size:clamp(34px,4.4vw,62px)}
.dest{color:var(--a1);font-weight:500}
.bajada{margin-top:22px;font-size:clamp(17px,1.4vw,20px);font-weight:300;color:rgba(243,240,250,.74);max-width:560px}.centro .bajada{margin-left:auto;margin-right:auto}
.boton{display:inline-flex;gap:10px;align-items:center;padding:15px 30px;border-radius:999px;background:linear-gradient(180deg,color-mix(in srgb,var(--a1) 85%,#fff),var(--a3));color:#fff;font-family:'Montserrat';font-weight:700;font-size:15px;box-shadow:0 10px 40px -8px color-mix(in srgb,var(--a3) 75%,transparent),inset 0 1px 0 rgba(255,255,255,.35);transition:transform .25s,box-shadow .25s}.boton:hover{transform:translateY(-2px);box-shadow:0 16px 50px -8px color-mix(in srgb,var(--a1) 80%,transparent),inset 0 1px 0 rgba(255,255,255,.35)}
.boton.chico{padding:10px 20px;font-size:13px}.boton.grande{padding:19px 40px;font-size:17px}
/* portada */
.hero{min-height:calc(100vh - 120px);display:grid;grid-template-columns:1.05fr .95fr;gap:5vw;align-items:center;padding-top:70px;padding-bottom:90px;overflow:hidden}
.hero .luz{position:absolute;left:-10vw;top:10%;width:46vw;height:46vw;border-radius:50%;background:radial-gradient(circle,color-mix(in srgb,var(--a3) 22%,transparent),transparent 65%);filter:blur(30px);z-index:-1}
.precio-h{margin-top:28px;display:flex;align-items:baseline;gap:10px;flex-wrap:wrap}.precio-h b{font-family:'Montserrat';font-weight:800;font-size:clamp(34px,3.2vw,46px);letter-spacing:-.03em;color:#fff}.precio-h s{color:rgba(243,240,250,.42);font-size:18px}
.nota-h{margin-top:16px;font-size:14px;font-weight:500;color:var(--a1);letter-spacing:.02em}
.escena{position:relative;aspect-ratio:1/1;display:grid;place-items:center}
.orbita{position:absolute;inset:0;border-radius:50%;border:1px solid color-mix(in srgb,var(--a1) 22%,transparent);animation:gira 60s linear infinite}.orbita.o2{inset:9%;border-style:dashed;border-color:color-mix(in srgb,var(--a2) 22%,transparent);animation-duration:90s;animation-direction:reverse}
.orbita::before{content:'';position:absolute;top:-4px;left:50%;width:8px;height:8px;border-radius:50%;background:var(--a1);box-shadow:0 0 14px var(--a1)}.orbita.o2::before{background:var(--a2);box-shadow:0 0 14px var(--a2);top:auto;bottom:-4px}
@keyframes gira{to{transform:rotate(360deg)}}
.prod{position:relative;width:74%;aspect-ratio:4/5;border-radius:22px;overflow:hidden;border:1px solid rgba(255,255,255,.12);background:radial-gradient(120% 80% at 70% 15%,color-mix(in srgb,var(--a1) 45%,transparent),transparent 60%),radial-gradient(90% 70% at 10% 100%,color-mix(in srgb,var(--a3) 55%,transparent),transparent 70%),#0b0816;box-shadow:0 40px 90px -30px color-mix(in srgb,var(--a3) 80%,transparent),0 0 0 1px rgba(255,255,255,.04);transform:perspective(900px) rotateY(-8deg) rotateX(3deg);transition:transform .6s}.prod:hover{transform:perspective(900px) rotateY(0) rotateX(0)}
.prod img{width:100%;height:100%;object-fit:cover;display:block}
.prod .gen{position:absolute;inset:0;padding:9% 9% 10%;display:flex;flex-direction:column}
.prod .gen .mrc{font-size:11px;letter-spacing:.34em;text-transform:uppercase;color:rgba(255,255,255,.75)}.prod .gen .kk{margin-top:auto;font-size:12px;font-weight:600;letter-spacing:.16em;text-transform:uppercase;color:var(--a2)}
.prod .gen .nm{margin-top:8px;font-family:'Montserrat';font-weight:800;font-size:clamp(28px,3vw,44px);line-height:.95;letter-spacing:-.03em;text-transform:uppercase;color:#fff;text-shadow:0 0 30px color-mix(in srgb,var(--a1) 60%,transparent)}
.prod .gen .sello{align-self:flex-start;margin-top:18px;padding:8px 14px;border-radius:10px;background:var(--a2);color:#14101f;font-family:'Montserrat';font-weight:800;font-size:12px;text-transform:uppercase;letter-spacing:.02em;max-width:85%}
.prod .gen .luna{position:absolute;right:-18%;top:12%;width:62%;aspect-ratio:1;opacity:.9}
/* luna propia: círculo con relieve hecho con gradientes */
.luna{border-radius:50%;background:radial-gradient(circle at 30% 34%,rgba(255,255,255,.18) 0 7%,transparent 8%),radial-gradient(circle at 62% 58%,rgba(0,0,0,.18) 0 9%,transparent 10%),radial-gradient(circle at 44% 72%,rgba(0,0,0,.14) 0 6%,transparent 7%),radial-gradient(circle at 70% 30%,rgba(0,0,0,.12) 0 5%,transparent 6%),radial-gradient(circle at 38% 38%,#f4ecff,color-mix(in srgb,var(--a1) 55%,#cfc4e6) 55%,color-mix(in srgb,var(--a3) 70%,#000) 100%);box-shadow:0 0 60px color-mix(in srgb,var(--a1) 55%,transparent),0 0 160px color-mix(in srgb,var(--a3) 45%,transparent),inset -18px -14px 40px rgba(0,0,0,.45)}
/* números */
.nums{display:grid;grid-template-columns:repeat(auto-fit,minmax(160px,1fr));gap:20px;padding:40px 7vw 30px;position:relative;z-index:2;text-align:center}
.num b{display:block;font-family:'Montserrat';font-weight:800;font-size:clamp(38px,4vw,58px);letter-spacing:-.03em;color:#fff;line-height:1}.num span{display:block;margin-top:8px;font-size:12px;letter-spacing:.2em;text-transform:uppercase;color:rgba(243,240,250,.55)}
/* dolor */
.panel{margin:0 4vw;border-radius:34px;background:radial-gradient(70% 50% at 50% 0%,color-mix(in srgb,var(--a3) 16%,transparent),transparent 70%),rgba(255,255,255,.015);border:1px solid var(--linea)}
.duo{display:grid;grid-template-columns:1fr 1fr;gap:5vw;margin-top:60px;text-align:left;align-items:start}
.duo .lbl{font-size:12px;letter-spacing:.24em;text-transform:uppercase;color:rgba(243,240,250,.5);margin-bottom:18px}.duo .lbl.si{color:var(--a1)}
.tach{display:grid;gap:14px}.tach span{position:relative;display:inline-block;justify-self:start;font-family:'Montserrat';font-weight:700;font-size:clamp(20px,2vw,28px);color:rgba(243,240,250,.6)}
.tach span::after{content:'';position:absolute;left:-2%;top:55%;height:3px;width:0;background:var(--a1);border-radius:3px;box-shadow:0 0 12px var(--a1);transition:width .8s cubic-bezier(.2,.8,.2,1)}.tach.vis span::after{width:104%}.tach.vis span:nth-child(2)::after{transition-delay:.25s}.tach.vis span:nth-child(3)::after{transition-delay:.5s}.tach.vis span:nth-child(4)::after{transition-delay:.75s}
.grande-si{font-family:'Montserrat';font-weight:500;font-size:clamp(34px,4vw,60px);line-height:1.02;letter-spacing:-.03em;color:var(--a1);text-shadow:0 0 40px color-mix(in srgb,var(--a1) 40%,transparent)}
/* manifiesto */
.manif{position:relative;padding:150px 7vw;text-align:center;overflow:hidden}
.manif .luna{position:absolute;left:50%;top:50%;width:min(46vw,440px);aspect-ratio:1;transform:translate(-50%,-50%) scale(.85);opacity:.28;transition:opacity .2s linear}
.manif .halo{position:absolute;left:50%;top:50%;width:90vw;height:90vw;max-width:1100px;max-height:1100px;transform:translate(-50%,-50%);border-radius:50%;background:radial-gradient(circle,color-mix(in srgb,var(--a3) 22%,transparent),transparent 60%);pointer-events:none}
.frase{position:relative;max-width:980px;margin:0 auto;font-family:'Montserrat';font-weight:700;font-size:clamp(28px,3.6vw,52px);line-height:1.18;letter-spacing:-.025em}
.frase .p{color:rgba(243,240,250,.16);transition:color .35s}.frase .p.on{color:#fff}.frase .p.on.d{color:var(--a1)}
/* programa */
.mods{max-width:860px;margin:56px auto 0;text-align:left}
.mod{display:grid;grid-template-columns:44px 1fr;gap:6px 14px;padding:22px 0;border-bottom:1px solid var(--linea)}
.mod .n{font-family:'Montserrat';font-weight:800;font-size:18px;color:var(--a2)}.mod b{font-weight:600;font-size:18px;color:#fff;display:flex;align-items:center;gap:12px;flex-wrap:wrap}
.mod b em{font-style:normal;font-size:11px;font-weight:600;letter-spacing:.1em;padding:3px 10px;border-radius:999px;border:1px solid color-mix(in srgb,var(--a2) 55%,transparent);color:var(--a2)}
.mod p{grid-column:2;color:rgba(243,240,250,.66);font-weight:300}
.corte{display:flex;align-items:center;gap:16px;margin:8px 0;font-size:12px;letter-spacing:.24em;text-transform:uppercase;color:var(--a2)}.corte::before,.corte::after{content:'';flex:1;height:1px;background:linear-gradient(90deg,transparent,color-mix(in srgb,var(--a2) 45%,transparent),transparent)}
/* bonos y voces */
.bonos{display:grid;grid-template-columns:repeat(auto-fit,minmax(230px,1fr));gap:18px;margin-top:54px;text-align:left}
.bono{position:relative;padding:28px 24px;border-radius:20px;border:1px solid var(--linea);background:linear-gradient(180deg,rgba(255,255,255,.04),rgba(255,255,255,.01));overflow:hidden;transition:transform .3s,border-color .3s}.bono:hover{transform:translateY(-4px);border-color:color-mix(in srgb,var(--a1) 50%,transparent)}
.bono::before{content:'';position:absolute;right:-40px;top:-40px;width:120px;height:120px;border-radius:50%;background:radial-gradient(circle,color-mix(in srgb,var(--a1) 35%,transparent),transparent 70%)}
.bono .ic{width:42px;height:42px;border-radius:12px;display:grid;place-items:center;background:color-mix(in srgb,var(--a1) 16%,transparent);color:var(--a1);font-size:18px;margin-bottom:18px}.bono b{font-size:18px;font-weight:500;color:#fff;line-height:1.35}
.voz{padding:28px;border-radius:20px;border:1px solid var(--linea);background:rgba(255,255,255,.025);text-align:left}.voz blockquote{font-size:18px;font-weight:300;line-height:1.55;color:rgba(243,240,250,.88)}.voz figcaption{margin-top:16px;font-size:13px;color:rgba(243,240,250,.55)}.voz figcaption b{color:var(--a1);font-weight:600}
.voces{margin-top:50px}
/* compra */
.compra{overflow:hidden}
.checks{list-style:none;display:grid;gap:10px;margin:26px auto 0;max-width:560px;text-align:left}.checks li{padding-left:30px;position:relative;color:rgba(243,240,250,.8)}.checks li::before{content:'✓';position:absolute;left:0;color:var(--a1);font-weight:700}
.cdg{display:flex;gap:10px;justify-content:center;margin-top:26px}.cdg span{min-width:64px;padding:10px 8px;border-radius:12px;border:1px solid var(--linea);background:rgba(255,255,255,.03);font-family:'Montserrat';font-weight:800;font-size:28px;color:#fff;line-height:1}.cdg small{display:block;margin-top:6px;font-family:'Jost';font-size:10px;font-weight:500;letter-spacing:.2em;color:rgba(243,240,250,.5)}
.mesa{position:relative;display:flex;justify-content:center;align-items:center;margin-top:70px;perspective:1200px;min-height:560px}
.fantasma{position:absolute;width:300px;height:470px;border-radius:26px;border:1px solid var(--linea);background:radial-gradient(90% 60% at 50% 0%,color-mix(in srgb,var(--a1) 22%,transparent),transparent 70%),rgba(255,255,255,.02);opacity:.45;filter:blur(1.5px)}
.fantasma.i{transform:translateX(-300px) rotateY(28deg) scale(.86)}.fantasma.d{transform:translateX(300px) rotateY(-28deg) scale(.86)}
.caja{position:relative;z-index:2;width:min(380px,92vw);padding:22px 22px 28px;border-radius:28px;border:1px solid transparent;background:linear-gradient(#0d0a19,#0d0a19) padding-box,linear-gradient(160deg,color-mix(in srgb,var(--a1) 85%,#fff),transparent 40%,transparent 60%,var(--a2)) border-box;box-shadow:0 40px 100px -30px color-mix(in srgb,var(--a3) 85%,transparent);text-align:center}
.caja .mini{aspect-ratio:16/10;border-radius:16px;overflow:hidden;position:relative;background:radial-gradient(120% 90% at 75% 10%,color-mix(in srgb,var(--a1) 50%,transparent),transparent 60%),radial-gradient(90% 80% at 0% 100%,color-mix(in srgb,var(--a3) 60%,transparent),transparent 70%),#0b0816;display:grid;place-items:center;padding:18px}
.caja .mini img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}.caja .mini span{position:relative;font-family:'Montserrat';font-weight:800;font-size:24px;line-height:1;text-transform:uppercase;color:#fff;letter-spacing:-.02em}
.caja .tag{display:inline-block;margin-top:18px;padding:5px 14px;border-radius:999px;border:1px solid var(--linea);font-size:11px;letter-spacing:.18em;text-transform:uppercase;color:rgba(243,240,250,.7)}
.caja .pr{margin-top:14px;font-family:'Montserrat';font-weight:800;font-size:54px;letter-spacing:-.04em;color:#fff;line-height:1}.caja .pr s{display:block;font-family:'Jost';font-weight:400;font-size:16px;letter-spacing:0;color:rgba(243,240,250,.42);margin-bottom:6px}
.caja .boton{width:100%;justify-content:center;margin-top:22px}.caja .nota{margin-top:12px;font-size:12.5px;opacity:.6}
/* preguntas y cierre */
.faq{margin:50px auto 0;text-align:left}.faq summary{font-family:'Montserrat';font-weight:600;color:#fff}.faq p{font-weight:300}
.final{position:relative;text-align:center;padding:150px 7vw 0;overflow:hidden}
.final .luna{width:min(70vw,620px);aspect-ratio:1;margin:70px auto -38%;transform:translateY(var(--sube,30%));transition:transform .1s linear}
.final .bruma{position:absolute;left:0;right:0;bottom:0;height:35%;background:linear-gradient(transparent,var(--bg));z-index:3;pointer-events:none}
footer{text-align:center;justify-content:center;flex-direction:column;align-items:center}
@media(max-width:900px){.cab nav a:not(.boton){display:none}.hero{grid-template-columns:1fr;text-align:left;padding-top:40px}.escena{max-width:420px;margin:0 auto;width:100%}.duo{grid-template-columns:1fr}.fantasma{display:none}.mesa{min-height:0}.panel{margin:0 10px;border-radius:24px}.cuenta{font-size:11px;gap:10px}.cuenta .lb{display:none}.manif,.final{padding-top:100px}}
@media(prefers-reduced-motion:reduce){.orbita{animation:none}.tach span::after{transition:none}}`;
function eclipse(d, fmt) {
  const H = d.hero || {}, P = d.problema || {}, PI = d.pilares || {}, O = d.oferta || {}, C = d.cierre || {};
  const tes = (d.testimonios || []).filter(t => t && t.texto), faq = (d.faq || []).filter(x => x && x.p);
  const incl = (O.incluye || []).filter(Boolean), items = (PI.items || []).filter(x => x && (x.titulo || x.texto));
  const fecha = O.fecha && !isNaN(Date.parse(O.fecha)) ? new Date(O.fecha).toISOString() : '';
  // números: salen de "Incluye" cuando arrancan con un número ("6 encuentros en vivo" → 6 / encuentros en vivo)
  const nums = incl.map(x => String(x).match(/^\s*(\d+[\d.,]*\s*(?:h|hs|horas?|%|x)?)\s+(.{3,40})$/i)).filter(Boolean).slice(0, 4);
  if (items.length && nums.length >= 1 && nums.length < 4) nums.push([0, String(items.length), 'pasos del método']);
  const cta = H.cta || 'Quiero empezar', ctaO = O.cta || cta;
  const genProd = `<div class="gen"><div class="luna"></div><div class="mrc">${e(d.marca)}</div><div class="kk">${e(H.kicker || '')}</div><div class="nm">${e(O.nombre || d.marca)}</div>${incl[0] ? `<div class="sello">${e(incl[0])}</div>` : ''}</div>`;
  const prod = d.imagen ? `<img src="${e(d.imagen)}" alt="${e(O.nombre || d.marca)}">` : genProd;
  const palabras = (txt, dest) => { const w = String(txt || '').split(/\s+/).filter(Boolean); return w.map(x => `<span class="p">${e(x)}</span>`).join(' ') + (dest ? ' ' + String(dest).split(/\s+/).filter(Boolean).map(x => `<span class="p d">${e(x)}</span>`).join(' ') : ''); };
  const mitad = Math.ceil(items.length / 2);
  let s = '';
  if (fecha) s += `<div class="cuenta" data-fecha="${fecha}"><span class="lb">${e(O.nombre || 'Empieza')} empieza en</span><div class="dig"><span><b data-u="d">00</b><small>días</small></span><span><b data-u="h">00</b><small>hs</small></span><span><b data-u="m">00</b><small>min</small></span><span><b data-u="s">00</b><small>seg</small></span></div></div>`;
  s += `<header class="cab"><b><i></i>${e(d.marca)}</b><nav>${items.length ? '<a href="#programa">Programa</a>' : ''}${tes.length ? '<a href="#voces">Opiniones</a>' : ''}${faq.length ? '<a href="#preguntas">Preguntas</a>' : ''}<a class="boton chico" href="${e(accion(d, ctaO))}">${e(ctaO)}</a></nav></header>`;
  s += `<section class="sec hero" id="inicio"><div class="luz"></div><div class="txt">
    ${H.kicker ? `<div class="kicker sube"><i></i>${e(H.kicker)}</div>` : ''}
    <h1 class="rev">${e(H.titulo)} <span class="dest">${e(H.destacado)}</span></h1>
    ${H.bajada ? `<p class="bajada sube">${e(H.bajada)}</p>` : ''}
    ${O.precio ? `<div class="precio-h sube"><b>${e(O.precio)}</b>${O.precioAntes ? `<s>${e(O.precioAntes)}</s>` : ''}</div>` : ''}
    <div class="acciones sube" style="margin-top:26px"><a class="boton" href="${e(accion(d, cta))}">${e(cta)} <span>→</span></a></div>
    ${O.nota ? `<div class="nota-h sube">${e(O.nota)}</div>` : ''}</div>
    <div class="escena sube"><div class="orbita"></div><div class="orbita o2"></div><div class="prod">${prod}</div></div></section>`;
  if (nums.length >= 2) s += `<div class="nums">${nums.map(m => `<div class="num sube"><b data-cont="${e(m[1])}">${e(m[1])}</b><span>${e(m[2])}</span></div>`).join('')}</div>`;
  if (P.titulo || P.texto) s += `<section class="sec panel" id="problema"><div class="centro"><div class="kicker sube"><i></i>${e(O.nombre ? 'Por qué existe ' + O.nombre : 'El problema')}</div>${h2(P.titulo, P.destacado)}
    ${P.texto ? `<p class="bajada sube">${e(P.texto)}</p>` : ''}
    ${(P.puntos || []).length ? `<div class="duo"><div><div class="lbl">Lo que dejás atrás</div><div class="tach sube">${P.puntos.slice(0, 4).map(x => `<span>${e(x)}</span>`).join('')}</div></div><div><div class="lbl si">Lo que viene</div><div class="grande-si sube">${e(H.destacado || C.destacado || '')}</div></div></div>` : ''}</div></section>`;
  if (H.bajada) s += `<section class="manif" id="manifiesto"><div class="halo"></div><div class="luna"></div><p class="frase">${H.bajada ? palabras(H.bajada) : palabras(C.titulo, C.destacado)}</p></section>`;
  if (items.length) s += `<section class="sec panel" id="programa"><div class="centro"><div class="kicker sube"><i></i>El programa</div>${h2(PI.titulo, PI.destacado)}</div>
    <div class="mods">${items.map((x, k) => `${k === mitad && items.length > 3 ? '<div class="corte sube">· pausa para integrar ·</div>' : ''}<div class="mod sube"><span class="n">${k + 1}.</span><b>${e(x.titulo)} <em>PASO ${String(k + 1).padStart(2, '0')}</em></b><p>${e(x.texto)}</p></div>`).join('')}</div></section>`;
  if (incl.length) s += `<section class="sec" id="incluye"><div class="centro"><div class="kicker sube"><i></i>Además recibís</div>${h2(O.titulo || 'Todo lo que', O.destacado || 'incluye.')}</div>
    <div class="bonos">${incl.map((x, k) => `<div class="bono sube"><div class="ic">${['✦', '☾', '✧', '◈', '✺', '❖'][k % 6]}</div><b>${e(x)}</b></div>`).join('')}</div></section>`;
  if (tes.length) s += `<section class="sec" id="voces"><div class="centro"><div class="kicker sube"><i></i>Lo que dicen</div>${h2('Personas que ya', 'lo vivieron.')}</div><div class="voces">${tes.map(t => `<figure class="voz sube"><blockquote>“${e(t.texto)}”</blockquote><figcaption><b>${e(t.nombre)}</b>${t.rol ? ` · ${e(t.rol)}` : ''}</figcaption></figure>`).join('')}</div></section>`;
  if (O.nombre || O.precio) s += `<section class="sec panel compra" id="oferta"><div class="centro"><div class="kicker sube"><i></i>Inscribite</div>${h2(O.titulo || 'Tu lugar', O.destacado || 'te espera.')}
    ${O.nombre ? `<p class="bajada sube">${e(O.nombre)}${d.marca && d.marca !== O.nombre ? ' · ' + e(d.marca) : ''}</p>` : ''}
    ${incl.length ? `<ul class="checks sube">${incl.slice(0, 4).map(x => `<li>${e(x)}</li>`).join('')}</ul>` : ''}
    ${fecha ? `<div class="cdg sube" data-fecha="${fecha}"><span><b data-u="d">00</b><small>DÍAS</small></span><span><b data-u="h">00</b><small>HS</small></span><span><b data-u="m">00</b><small>MIN</small></span><span><b data-u="s">00</b><small>SEG</small></span></div>` : ''}</div>
    <div class="mesa"><div class="fantasma i"></div><div class="fantasma d"></div><div class="caja sube"><div class="mini">${d.imagen ? `<img src="${e(d.imagen)}" alt="">` : `<span>${e(O.nombre || d.marca)}</span>`}</div>
      ${O.nota ? `<div class="tag">${e(O.nota)}</div>` : ''}<div class="pr">${O.precioAntes ? `<s>Antes ${e(O.precioAntes)}</s>` : ''}${e(O.precio || '')}</div>
      <a class="boton" href="${e(accion(d, O.nombre))}">${e(ctaO)} <span>→</span></a>${incl.length > 4 ? `<div class="nota">+ ${incl.length - 4} cosas más incluidas</div>` : ''}</div></div></section>`;
  if (faq.length) s += `<section class="sec" id="preguntas"><div class="centro"><div class="kicker sube"><i></i>Preguntas</div>${h2('Lo que suelen', 'preguntar.')}<div class="faq sube">${faq.map(x => `<details><summary>${e(x.p)}</summary><p>${e(x.r)}</p></details>`).join('')}</div></div></section>`;
  s += `<section class="final" id="cierre"><div class="centro">${h2(C.titulo, C.destacado)}<div class="acciones sube" style="justify-content:center"><a class="boton grande" href="${e(accion(d, C.cta))}">${e(C.cta || cta)} <span>→</span></a></div></div><div class="luna"></div><div class="bruma"></div></section>`;
  const js = `<script>(()=>{const $$=s=>[...document.querySelectorAll(s)],quieto=matchMedia('(prefers-reduced-motion: reduce)').matches;
const cv=document.createElement('canvas');cv.id='estrellas';document.body.prepend(cv);const x=cv.getContext('2d');let W,H,E=[];
function tam(){const r=Math.min(devicePixelRatio||1,2);W=cv.width=innerWidth*r;H=cv.height=innerHeight*r;E=[...Array(Math.round(innerWidth*innerHeight/9000))].map(()=>({x:Math.random()*W,y:Math.random()*H,r:(Math.random()*1.2+.3)*r,f:Math.random()*6.28,v:.4+Math.random()*1.4}))}tam();addEventListener('resize',tam);
(function cu(t){x.clearRect(0,0,W,H);for(const s of E){const a=quieto?.5:.25+.6*Math.abs(Math.sin(t/1000*s.v+s.f));x.globalAlpha=a;x.fillStyle='#fff';x.beginPath();x.arc(s.x,s.y,s.r,0,6.283);x.fill()}if(!quieto)requestAnimationFrame(cu)})(0);
const io=new IntersectionObserver(es=>es.forEach(v=>{if(v.isIntersecting){v.target.classList.add('vis');io.unobserve(v.target)}}),{threshold:.4});$$('.tach').forEach(el=>io.observe(el));
const fr=document.querySelector('.frase'),pal=fr?[...fr.querySelectorAll('.p')]:[],lu=document.querySelector('.manif .luna'),fin=document.querySelector('.final .luna');
function scr(){if(fr){const r=fr.getBoundingClientRect(),p=Math.min(1,Math.max(0,(innerHeight*.85-r.top)/(innerHeight*.6+r.height*.4)));const n=Math.round(p*pal.length);pal.forEach((w,i)=>w.classList.toggle('on',i<n));if(lu)lu.style.opacity=.18+p*.6}
if(fin){const r=fin.parentElement.getBoundingClientRect(),p=Math.min(1,Math.max(0,1-(r.top/innerHeight)));fin.style.setProperty('--sube',(32-p*32)+'%')}}
addEventListener('scroll',scr,{passive:true});scr();
const cds=$$('[data-fecha]');if(cds.length){const tick=()=>{cds.forEach(c=>{let ms=Math.max(0,Date.parse(c.dataset.fecha)-Date.now());const u={d:Math.floor(ms/864e5),h:Math.floor(ms/36e5)%24,m:Math.floor(ms/6e4)%60,s:Math.floor(ms/1e3)%60};c.querySelectorAll('[data-u]').forEach(b=>b.textContent=String(u[b.dataset.u]).padStart(2,'0'))})};tick();setInterval(tick,1000)}
const ion=new IntersectionObserver(es=>es.forEach(v=>{if(!v.isIntersecting)return;ion.unobserve(v.target);const el=v.target,m=el.dataset.cont.match(/^(\\d+)(.*)$/);if(!m||quieto)return;const fin=+m[1],suf=m[2];let t0=null;const step=t=>{t0=t0||t;const k=Math.min(1,(t-t0)/1100);el.textContent=Math.round(fin*(1-Math.pow(1-k,3)))+suf;if(k<1)requestAnimationFrame(step)};requestAnimationFrame(step)}),{threshold:.6});$$('[data-cont]').forEach(el=>ion.observe(el));
})();<\/script>`;
  return doc(d, fmt, X_CSS, 'family=Montserrat:wght@500;600;700;800&family=Jost:wght@300;400;500;600', s, js);
}

/* ================= FORMATO 6 · IMPACTO (negro y mostaza, letras gigantes, foto grande) ================= */
const I_CSS = `body{background:var(--bg);color:#fff;font-family:'Inter',system-ui,sans-serif}
.sec .txt{max-width:1180px;width:100%}
.kicker{display:inline-flex;gap:10px;align-items:center;font-size:13px;font-weight:800;letter-spacing:.22em;text-transform:uppercase;color:var(--a1);margin-bottom:26px}.kicker i{width:26px;height:3px;background:var(--a1)}
h1,h2{font-weight:900;letter-spacing:-.035em;line-height:.95;text-transform:uppercase}h1{font-size:clamp(44px,7.6vw,128px)}h2{font-size:clamp(34px,5.4vw,84px)}
.dest{display:inline-block;background:var(--a1);color:#111;padding:0 .14em;margin-top:.08em;box-decoration-break:clone;-webkit-box-decoration-break:clone}
.bajada{margin-top:28px;font-size:clamp(17px,1.5vw,21px);max-width:640px;color:#cfcfcf}
.boton{display:inline-flex;gap:12px;align-items:center;padding:19px 34px;border-radius:12px;background:var(--a1);color:#111;font-weight:900;font-size:16px;text-transform:uppercase;letter-spacing:.04em;transition:transform .25s,box-shadow .25s}.boton:hover{transform:translateY(-3px);box-shadow:0 14px 40px color-mix(in srgb,var(--a1) 40%,transparent)}.boton.grande{padding:24px 46px;font-size:19px}
.hero{background:radial-gradient(ellipse at 80% 20%,color-mix(in srgb,var(--a1) 14%,transparent),transparent 55%)}
.hero .foto{position:absolute;right:0;top:0;bottom:0;width:44%;background-size:cover;background-position:center;opacity:.9;-webkit-mask-image:linear-gradient(90deg,transparent,#000 40%);mask-image:linear-gradient(90deg,transparent,#000 40%);z-index:-1}
.frag{padding:12px 18px;border-radius:10px;background:var(--a3);border-left:4px solid var(--a1);font-weight:600}
.pilar{padding:30px 26px;border-radius:16px;background:var(--a3);border:1px solid rgba(255,255,255,.07);transition:transform .3s,border-color .3s}.pilar:hover{transform:translateY(-6px);border-color:var(--a1)}
.pilar .n{font-weight:900;font-size:72px;line-height:1;color:var(--a1)}.pilar b{display:block;font-size:21px;text-transform:uppercase;margin:12px 0 8px}.pilar p{color:#b5b5b5}
.tarjeta{margin-top:40px;padding:36px;max-width:660px;border-radius:18px;background:var(--a3);border:2px solid var(--a1)}.t-nom{font-weight:900;font-size:30px;text-transform:uppercase}.precio b{font-weight:900;font-size:52px;color:var(--a1)}
.voz{padding:30px;border-radius:16px;background:var(--a3)}.voz blockquote{font-size:20px;line-height:1.45;font-weight:600}.voz blockquote::before{content:'“';display:block;font-size:64px;line-height:.6;color:var(--a1);font-weight:900}.voz figcaption{margin-top:16px;font-size:14px;color:#9a9a9a}
.cinta{position:relative;z-index:2;overflow:hidden;white-space:nowrap;background:var(--a1);color:#111;padding:16px 0;font-weight:900;font-size:clamp(20px,2.6vw,34px);text-transform:uppercase;transform:rotate(-1.5deg);margin:20px -2vw}
.cinta div{display:inline-block;animation:mq 24s linear infinite}.cinta span{margin:0 26px}@keyframes mq{to{transform:translateX(-50%)}}
.faq details{border-color:rgba(255,255,255,.14)}.faq summary::after{color:var(--a1);opacity:1}`;
function impacto(d, fmt) {
  const pal = [d.hero?.destacado, ...(d.pilares?.items || []).map(x => x.titulo), d.oferta?.nombre].filter(Boolean);
  const cinta = pal.length ? `<div class="cinta" aria-hidden="true"><div>${[...pal, ...pal, ...pal, ...pal].map(p => `<span>${e(p)} ✦</span>`).join('')}</div></div>` : '';
  let html = secciones(d, { extraHero: d.imagen ? `<div class="foto" style="background-image:url('${e(d.imagen)}')"></div>` : '' }).replace('</section>', '</section>' + cinta);
  return doc(d, fmt, I_CSS, 'family=Inter:wght@400;600;800;900', `<main>${html}</main>`, '');
}

const RENDER = { holograma, aurora, escritorio, eclipse, impacto };
window.LANDING_FORMATOS = {
  lista: FORMATOS, figuras: FIGURAS, ejemplo: EJEMPLO,
  render(id, datos) { const fmt = FORMATOS.find(f => f.id === id) || FORMATOS[0]; return RENDER[fmt.id](Object.assign({}, EJEMPLO, datos || {}), fmt); }
};
})();

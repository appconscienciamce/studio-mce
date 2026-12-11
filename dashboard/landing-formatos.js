/* SINAPSIS · TU LANDING — motor de formatos.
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
  { id: 'particulas', nombre: 'Partículas', desc: 'Miles de partículas de luz que cambian de forma mientras bajás.', colores: { fondo: '#05040a', a1: '#ffd36a', a2: '#ff8fb0', a3: '#8a6bff' } },
  { id: 'holograma', nombre: 'Holograma', desc: 'Una figura dorada que flota y gira, con línea de escaneo y aire de templo.', colores: { fondo: '#070604', a1: '#f3c766', a2: '#fff1c4', a3: '#b07a2a' } },
  { id: 'escritorio', nombre: 'Escritorio', desc: 'Tu página es una compu: ventanas que se arrastran, carpetas, notas y un mapa de capítulos.', colores: { fondo: '#141414', a1: '#d9a740', a2: '#efede6', a3: '#8a6b2e' } },
  { id: 'aurora', nombre: 'Aurora', desc: 'Luces de colores que se mueven detrás de tarjetas de vidrio y letras gigantes.', colores: { fondo: '#06070f', a1: '#7cf7d4', a2: '#7a7bff', a3: '#ff6bd6' } }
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
const P_CSS = `body{background:var(--bg);color:#f4f1ff;font-family:'Inter Tight',system-ui,sans-serif}
#escena{position:fixed;inset:0;width:100%;height:100%;z-index:0}.halo{position:fixed;inset:0;z-index:1;pointer-events:none;background:radial-gradient(50% 45% at 70% 50%,color-mix(in srgb,var(--a3) 16%,transparent),transparent 70%)}
.sec .txt{max-width:600px}.sec[data-lado="L"] .txt{margin-left:auto}.sec[data-lado="C"] .txt{margin:0 auto;text-align:center;max-width:860px}.sec[data-lado="C"] .acciones,.sec[data-lado="C"] .frags{justify-content:center}
.kicker{font-family:'JetBrains Mono',monospace;font-size:12px;letter-spacing:.32em;text-transform:uppercase;color:rgba(236,232,255,.55);display:flex;gap:12px;align-items:center;margin-bottom:26px}.sec[data-lado="C"] .kicker{justify-content:center}
.kicker i{width:10px;height:10px;background:linear-gradient(100deg,var(--a1),var(--a2),var(--a3));clip-path:polygon(50% 0,100% 100%,0 100%)}
h1,h2{font-weight:500;letter-spacing:-.045em;line-height:.98}h1{font-size:clamp(46px,7.4vw,112px)}h2{font-size:clamp(38px,5.4vw,82px)}
.dest{font-style:italic;font-weight:300;background:linear-gradient(100deg,var(--a1),var(--a2) 35%,var(--a3) 70%,#5fe3d4);-webkit-background-clip:text;background-clip:text;color:transparent;padding-right:.08em}
.bajada{margin-top:26px;font-size:clamp(17px,1.5vw,20px);color:rgba(236,232,255,.7);max-width:560px}.sec[data-lado="C"] .bajada{margin-left:auto;margin-right:auto}
.boton{display:inline-flex;gap:10px;align-items:center;padding:16px 28px;border-radius:999px;background:linear-gradient(100deg,var(--a3),color-mix(in srgb,var(--a3) 60%,var(--a2)));color:#fff;font-weight:600;box-shadow:0 0 40px color-mix(in srgb,var(--a3) 45%,transparent)}.boton.grande{padding:20px 38px;font-size:18px}
.frag{font-family:'JetBrains Mono',monospace;font-size:13px;padding:10px 16px;border:1px dashed rgba(255,255,255,.18);border-radius:10px;background:rgba(10,8,20,.6);color:rgba(236,232,255,.75)}
.pilar{padding:26px 22px;border-radius:18px;border:1px solid var(--linea);background:rgba(10,8,20,.72);backdrop-filter:blur(14px)}.pilar .n{font-family:'JetBrains Mono',monospace;font-size:12px;color:var(--a1)}.pilar b{display:block;font-size:21px;font-weight:600;margin:10px 0 8px}.pilar p{color:rgba(236,232,255,.68);font-size:15px}
.tarjeta{margin-top:34px;padding:30px;border-radius:22px;border:1px solid transparent;background:linear-gradient(rgba(12,9,24,.86),rgba(12,9,24,.86)) padding-box,linear-gradient(100deg,var(--a1),var(--a2),var(--a3)) border-box;backdrop-filter:blur(16px);text-align:left}
.t-nom{font-size:26px;font-weight:600}.precio b{font-size:40px;font-weight:600;letter-spacing:-.03em}
.voz{padding:26px;border-radius:18px;border:1px solid var(--linea);background:rgba(10,8,20,.72);backdrop-filter:blur(14px);text-align:left}.voz blockquote{font-size:18px;line-height:1.5}.voz figcaption{margin-top:14px;font-size:13px;color:rgba(236,232,255,.55)}
.faq{margin-left:auto;margin-right:auto;text-align:left}`;
const P_JS = (d) => `<script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"><\/script><script>(()=>{
if(!window.THREE)return;const $$=s=>[...document.querySelectorAll(s)],movil=innerWidth<820,N=movil?6000:12000,R=Math.random;
const gd=()=>{let x,y,z,l;do{x=R()*2-1;y=R()*2-1;z=R()*2-1;l=x*x+y*y+z*z}while(l>1||l<1e-4);l=Math.sqrt(l);return[x/l,y/l,z/l]};
const F={
 esfera(n){const o=new Float32Array(n*3);for(let i=0;i<n;i++){const u=gd(),k=1.35*(R()<.85?1-Math.pow(R(),5)*.1:Math.cbrt(R()));o.set([u[0]*k,u[1]*k,u[2]*k],i*3)}return o},
 anillo(n){const o=new Float32Array(n*3);for(let i=0;i<n;i++){const a=R()*6.283,b=R()*6.283,k=.32*(1-Math.pow(R(),3)*.3);let x=(1.25+k*Math.cos(b))*Math.cos(a),y=(1.25+k*Math.cos(b))*Math.sin(a),z=k*Math.sin(b);const c=Math.cos(1.1),s=Math.sin(1.1);[y,z]=[y*c-z*s,y*s+z*c];o.set([x,y,z],i*3)}return o},
 corazon(n){const o=new Float32Array(n*3);for(let i=0;i<n;i++){let x,y,z,q;do{x=R()*3-1.5;y=R()*3-1.5;z=R()*3-1.5;const a=x*x+2.25*z*z+y*y-1;q=a*a*a-x*x*y*y*y-.1125*z*z*y*y*y}while(q>0||(R()<.7&&q<-.02));o.set([x*1.25,y*1.25+.1,z*1.25],i*3)}return o},
 galaxia(n){const o=new Float32Array(n*3);for(let i=0;i<n;i++){const r=Math.pow(R(),.7)*1.9,b=Math.floor(R()*3),a=r*2.4+b*2.094+(R()-.5)*.5/(r+.3);let x=Math.cos(a)*r,z=Math.sin(a)*r,y=(R()-.5)*.18*(2-r);const c=Math.cos(.55),s=Math.sin(.55);[y,z]=[y*c-z*s,y*s+z*c];o.set([x,y,z],i*3)}return o},
 diamante(n){const o=new Float32Array(n*3);for(let i=0;i<n;i++){let x=R()*2-1,y=R()*2-1,z=R()*2-1;const l=Math.abs(x)+Math.abs(y)+Math.abs(z);const k=R()<.8?1:Math.cbrt(R());x=x/l*k;y=y/l*k;z=z/l*k;o.set([x*1.35,y*1.7,z*1.35],i*3)}return o},
 nube(n){const o=new Float32Array(n*3);for(let i=0;i<n;i++){o.set([(R()*2-1)*3.6,(R()*2-1)*2.2,(R()*2-1)*1.5],i*3)}return o}};
const fig=${JSON.stringify(FIGURAS.map(f => f[0]).includes(d.figura) ? d.figura : 'esfera')};
const otras=['esfera','anillo','galaxia','diamante','corazon'].filter(x=>x!==fig);
const orden=a=>{const idx=[...Array(N).keys()].sort((p,q)=>(a[p*3+1]+a[p*3]*.15)-(a[q*3+1]+a[q*3]*.15)),o=new Float32Array(N*3);idx.forEach((j,k)=>o.set([a[j*3],a[j*3+1],a[j*3+2]],k*3));return o};
const FORMAS=[F[fig](N),F.nube(N),F[otras[0]](N),F[otras[2]](N),F[otras[1]](N),F[fig](N)].map((f,i)=>i===1?f:orden(f));
const cv=document.createElement('canvas');cv.id='escena';document.body.prepend(cv);const ha=document.createElement('div');ha.className='halo';document.body.prepend(ha);
const ren=new THREE.WebGLRenderer({canvas:cv,antialias:false}),DPR=Math.min(devicePixelRatio||1,1.6);ren.setPixelRatio(DPR);
const css=getComputedStyle(document.documentElement),col=v=>new THREE.Color(css.getPropertyValue(v).trim());ren.setClearColor(col('--bg'),1);
const esc=new THREE.Scene(),cam=new THREE.PerspectiveCamera(38,1,.1,60);cam.position.z=6.2;const g=new THREE.Group();esc.add(g);
const geo=new THREE.BufferGeometry(),A=new Float32Array(FORMAS[0]),B=new Float32Array(FORMAS[0]),Rn=new Float32Array(N*4),Dr=new Float32Array(N*3);
for(let i=0;i<N;i++){Rn.set([R(),R(),R()<.6?.2:R()<.85?.7:.95,R()],i*4);const u=gd(),m=.6+R()*2.4;Dr.set([u[0]*m,u[1]*m,u[2]*m],i*3)}
geo.setAttribute('position',new THREE.BufferAttribute(A,3));geo.setAttribute('aTo',new THREE.BufferAttribute(B,3));geo.setAttribute('aRnd',new THREE.BufferAttribute(Rn,4));geo.setAttribute('aDir',new THREE.BufferAttribute(Dr,3));
const U={uT:{value:0},uTime:{value:0},uSize:{value:movil?.04:.042},uScale:{value:1},uM:{value:new THREE.Vector3(99,99,0)},c1:{value:col('--a1')},c2:{value:col('--a2')},c3:{value:col('--a3')}};
const mat=new THREE.ShaderMaterial({uniforms:U,transparent:true,depthWrite:false,blending:THREE.AdditiveBlending,
vertexShader:'attribute vec3 aTo;attribute vec4 aRnd;attribute vec3 aDir;uniform float uT,uTime,uSize,uScale;uniform vec3 uM,c1,c2,c3;varying vec3 vC;varying float vA,vK,vW;vec3 pal(float h){h=fract(h)*3.0;if(h<1.0)return mix(c1,c2,h);if(h<2.0)return mix(c2,c3,h-1.0);return mix(c3,c1,h-2.0);}void main(){float t=uT*uT*(3.0-2.0*uT);vec3 p=mix(position,aTo,t);p+=aDir*sin(3.14159*uT)*.55;p+=aDir*.018*sin(uTime*.9+aRnd.w*6.283);vec4 w=modelMatrix*vec4(p,1.0);vec3 dm=w.xyz-uM;float dl=length(dm.xy);w.xyz+=normalize(dm+1e-4)*.35*exp(-dl*dl*3.0);vec4 mv=viewMatrix*w;gl_Position=projectionMatrix*mv;gl_PointSize=uSize*(.45+aRnd.x*1.1)*uScale/-mv.z;vC=pal(aRnd.w*.6+p.y*.16-p.x*.09+uTime*.02);vA=aRnd.y*6.283+uTime*(aRnd.x-.5)*.8;vK=aRnd.z;vW=.55+.45*sin(uTime*(1.0+aRnd.x*2.0)+aRnd.w*40.0);}',
fragmentShader:'varying vec3 vC;varying float vA,vK,vW;void main(){vec2 uv=gl_PointCoord-.5;float c=cos(vA),s=sin(vA);uv=mat2(c,-s,s,c)*uv;vec2 a=abs(uv);float d=(sqrt(a.x)+sqrt(a.y))-.62;float al=vK<.5?1.0-smoothstep(-.02,.03,d):vK<.9?1.0-smoothstep(.0,.06,abs(d+.05)):pow(max(0.0,1.0-length(uv)*2.0),2.2);if(al<.02)discard;gl_FragColor=vec4(vC*(.75+.55*vW),al*(.35+.5*vW));}'});
g.add(new THREE.Points(geo,mat));
const sg=new THREE.BufferGeometry(),SN=movil?400:900,sp=new Float32Array(SN*3);for(let i=0;i<SN;i++)sp.set([(R()*2-1)*14,(R()*2-1)*9,-6-R()*10],i*3);sg.setAttribute('position',new THREE.BufferAttribute(sp,3));
esc.add(new THREE.Points(sg,new THREE.PointsMaterial({color:col('--a3'),size:.03,transparent:true,opacity:.5,depthWrite:false,blending:THREE.AdditiveBlending})));
const secs=$$('[data-forma]');let mids=[],seg=-1;const med=()=>{mids=secs.map(s=>{const r=s.getBoundingClientRect();return r.top+scrollY+r.height/2})};
function tam(){ren.setSize(innerWidth,innerHeight,false);cam.aspect=innerWidth/innerHeight;cam.updateProjectionMatrix();U.uScale.value=innerHeight*DPR/(2*Math.tan(cam.fov*Math.PI/360));med()}
const ss=(a,b,x)=>{x=Math.min(1,Math.max(0,(x-a)/(b-a)));return x*x*(3-2*x)};
function est(){const m=scrollY+innerHeight/2;let i=0;while(i<mids.length-1&&m>mids[i+1])i++;if(i>=mids.length-1)return{i:mids.length-2,t:1};if(m<mids[0])return{i:0,t:0};return{i,t:ss(.22,.78,(m-mids[i])/(mids[i+1]-mids[i]))}}
const ub=s=>{if(innerWidth<820)return{x:0,y:1.1,k:.55};const l=s.dataset.lado;return{x:l==='R'?1.95:l==='L'?-1.95:0,y:0,k:l==='C'?1:.95}};
const ray=new THREE.Raycaster(),pl=new THREE.Plane(new THREE.Vector3(0,0,1),0),hit=new THREE.Vector3();
addEventListener('pointermove',ev=>{ray.setFromCamera({x:ev.clientX/innerWidth*2-1,y:-(ev.clientY/innerHeight*2-1)},cam);if(ray.ray.intersectPlane(pl,hit))U.uM.value.copy(hit)},{passive:true});
tam();addEventListener('resize',tam);addEventListener('load',med);setTimeout(med,700);
let gx=0,gy=0,gk=1,ry=0,t0=performance.now();const quieto=matchMedia('(prefers-reduced-motion: reduce)').matches;
(function cu(now){const tt=(now-t0)/1000;U.uTime.value=quieto?0:tt;const st=est();if(st.i!==seg){A.set(FORMAS[st.i]);B.set(FORMAS[st.i+1]);geo.attributes.position.needsUpdate=geo.attributes.aTo.needsUpdate=true;seg=st.i}
U.uT.value=st.t;const a=ub(secs[st.i]),b=ub(secs[st.i+1]),x=a.x+(b.x-a.x)*st.t,y=a.y+(b.y-a.y)*st.t,k=a.k+(b.k-a.k)*st.t;gx+=(x-gx)*.06;gy+=(y-gy)*.06;gk+=(k-gk)*.06;
ry+=quieto?0:.0016;g.position.set(gx,gy,0);g.scale.setScalar(gk);g.rotation.y=ry;g.rotation.x=Math.sin(tt*.3)*.08;ren.render(esc,cam);requestAnimationFrame(cu)})(t0);
})();<\/script>`;
function particulas(d, fmt) {
  const cuerpo = `<main>${secciones(d, { forma: [0, 1, 2, 3, 4, 5], lados: ['R', 'C', 'L', 'R', 'C', 'L'] })}</main>`;
  return doc(d, fmt, P_CSS, 'family=Inter+Tight:ital,wght@0,300;0,400;0,500;0,600;1,300&family=JetBrains+Mono:wght@400;500', cuerpo, P_JS(d));
}

/* ================= FORMATO 2 · HOLOGRAMA ================= */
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

const RENDER = { particulas, holograma, aurora, escritorio };
window.LANDING_FORMATOS = {
  lista: FORMATOS, figuras: FIGURAS, ejemplo: EJEMPLO,
  render(id, datos) { const fmt = FORMATOS.find(f => f.id === id) || FORMATOS[0]; return RENDER[fmt.id](Object.assign({}, EJEMPLO, datos || {}), fmt); }
};
})();

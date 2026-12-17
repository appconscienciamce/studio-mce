// STUDIO MCE · secciones nuevas para la DEMO: Biblioteca, Mi marca y Textos para publicar.
// Se carga DESPUÉS del script de la app. Datos de ejemplo (video de Presentador). Nada sale de esta compu.
(function(){
const $=s=>document.querySelector(s), $$=s=>[...document.querySelectorAll(s)];
const NOM={basico:'Básico',cine:'Cine','cine-fotos':'Cine con imágenes',explicador:'Explicador','basico-fotos':'Básico con fotos',neon:'Tarjetas de luz',paneles:'Paneles',puntos:'Ilustración'};
const ORDEN=['basico','cine','cine-fotos','basico-fotos','explicador','neon','paneles','puntos'];

/* ---------- datos de ejemplo ---------- */
const VIDEOS=[
 {grupo:'marketing_consciente',fecha:'1 dic',dur:42,versiones:ORDEN.map((f,i)=>({f,hora:`${18+Math.floor(i/3)}:${String(10+i*6).padStart(2,'0')}`}))},
 {grupo:'reel_lunes_intro',fecha:'28 nov',dur:42,versiones:[{f:'basico',hora:'10:12'}]},
 {grupo:'neon_proposito',fecha:'27 nov',dur:38,versiones:[{f:'neon',hora:'17:40'},{f:'puntos',hora:'17:58'}]},
 {grupo:'historia_criterio',fecha:'25 nov',dur:51,versiones:[{f:'cine',hora:'12:05'}]},
];
const BRUTOS=[
 {n:'marketing_consciente.mp4',dur:'0:58',mb:5.5,fecha:'1 dic',usado:8},
 {n:'reel_lunes_intro.mov',dur:'0:49',mb:38,fecha:'28 nov',usado:1},
 {n:'neon_proposito.mp4',dur:'0:44',mb:7.1,fecha:'27 nov',usado:2},
 {n:'historia_criterio.mp4',dur:'1:02',mb:9.8,fecha:'25 nov',usado:1},
];
const TEXTOS={
 instagram:[
  {t:'Tres años y medio haciendo marketing consciente me enseñaron algo: la técnica sin dirección no escala.\n\nPosicionamos marcas desde cero hasta más de USD 100.000 al mes sin humo y sin fórmulas prestadas. Primero el criterio, después la estrategia.\n\n¿Querés que te cuente cómo empezar? Comentá DIRECCIÓN.',h:'#marketingconsciente #marcapersonal #emprendedores #negociosconscientes #contenidoautentico'},
  {t:'Tomé una decisión: dejar de enseñar marketing que no funciona.\n\nLo que sí funciona es crear desde la autenticidad y dejar que los sistemas se encarguen del resto. Así llevamos marcas de cero a más de USD 100.000 al mes.\n\nGuardalo para cuando lo necesites.',h:'#espiritualidadynegocios #marketingdigital #creadores #autenticidad #consciencia'},
 ],
 tiktok:[
  {t:'3 años y medio haciendo marketing consciente → marcas de 0 a +USD 100k/mes. Te cuento la decisión que cambió todo 👇',h:'#marketing #emprendimiento #marcapersonal #negocios'},
  {t:'Unir espíritu y negocios no es humo: es criterio. Esto aprendí posicionando marcas desde cero.',h:'#negociosconscientes #creadores #autenticidad'},
 ],
 youtube:[
  {t:'Cómo posicioné marcas de cero a USD 100.000 al mes con marketing consciente\n\nEn este video te cuento la decisión que tomé después de tres años y medio en el marketing creativo y auténtico, y por qué primero va la dirección y después la estrategia.',h:'marketing consciente, marca personal, emprender, negocios conscientes'},
 ],
};
const TITULOS=[['La decisión que cambió mi forma de hacer marketing','De cero a USD 100.000/mes sin humo','Marketing consciente: primero la dirección'],
 ['Esto nadie te lo dice del marketing auténtico','Unir espíritu y negocios (en serio)','Lo que aprendí en 3 años y medio de marcas']];

/* ---------- estilos ---------- */
const css=document.createElement('style');css.textContent=`
.navx{display:flex;flex-direction:column;gap:2px;margin-top:-6px}
.navx button{display:flex;align-items:center;gap:10px;padding:8px 10px;border-radius:8px;font-size:13.5px;color:var(--text-2);text-align:left;transition:background .12s var(--ease)}
.navx button svg{width:16px;height:16px;flex:none;opacity:.8}
.navx button:hover{background:rgba(255,255,255,.04);color:var(--text)}
.navx button.on{background:var(--raised);color:var(--text);box-shadow:var(--lit)}
.navx button em{margin-left:auto;font-style:normal;font-family:var(--font-mono);font-size:10.5px;color:var(--dim)}
.seg{display:inline-flex;gap:2px;padding:3px;border-radius:12px;background:var(--glass);-webkit-backdrop-filter:blur(24px) saturate(1.5);backdrop-filter:blur(24px) saturate(1.5);box-shadow:inset 0 0 0 .5px var(--glass-line)}
.seg button{padding:7px 14px;border-radius:9px;font-size:13px;color:var(--text-2);transition:background .16s var(--ease)}
.seg button.on{background:var(--text);color:var(--ink);font-weight:600}
.barrax{display:flex;align-items:center;gap:12px;flex-wrap:wrap;margin:0 0 20px}
.chips{display:flex;gap:6px;flex-wrap:wrap}
.chipx{border-radius:999px;padding:5px 11px;font-family:var(--font-mono);font-size:10.5px;letter-spacing:.08em;text-transform:uppercase;color:var(--text-2);box-shadow:inset 0 0 0 1px var(--line-strong)}
.chipx.on{background:var(--text);color:#111;box-shadow:none}
.buscar{margin-left:auto;width:220px;padding:8px 12px!important;font-size:13px}
.grupox{margin:0 0 26px}
.grupox header{display:flex;align-items:baseline;gap:12px;margin-bottom:12px}
.grupox header b{font-family:var(--font-mono);font-weight:500;font-size:14px}
.grupox header small{color:var(--dim);font-size:12px}
.grillav{display:grid;grid-template-columns:repeat(auto-fill,minmax(132px,1fr));gap:12px}
.vcard{position:relative;cursor:pointer;border-radius:10px;overflow:hidden;background:#000;aspect-ratio:9/16;box-shadow:0 0 0 1px var(--glass-line),0 10px 24px rgba(0,0,0,.35);transition:transform .25s var(--ease)}
.vcard:hover{transform:translateY(-3px)}
.vcard img{width:100%;height:100%;object-fit:cover;display:block;filter:grayscale(1) contrast(1.06);transition:filter .35s var(--ease)}
.vcard:hover img{filter:none}
.vcard .pie2{position:absolute;left:0;right:0;bottom:0;padding:26px 9px 8px;background:linear-gradient(transparent,rgba(0,0,0,.85))}
.vcard .pie2 span{display:block;font-family:var(--font-mono);font-size:10px;letter-spacing:.08em;text-transform:uppercase;color:var(--text)}
.vcard .pie2 small{display:block;font-family:var(--font-mono);font-size:10px;color:var(--dim);font-variant-numeric:tabular-nums}
.filas{display:flex;flex-direction:column}
.filax{display:grid;grid-template-columns:28px 1fr 70px 70px 80px auto;gap:14px;align-items:center;padding:11px 12px;border-bottom:1px solid var(--line-soft);font-size:13px}
.filax:hover{background:rgba(255,255,255,.03)}
.filax .n{font-family:var(--font-mono);font-size:12.5px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.filax .m{font-family:var(--font-mono);font-size:11.5px;color:var(--dim);font-variant-numeric:tabular-nums}
.filax svg{width:18px;height:18px;color:var(--text-3)}
.filax.cab{font-family:var(--font-mono);font-size:10.5px;letter-spacing:.1em;text-transform:uppercase;color:var(--dim);border-bottom-color:var(--line)}
.filax.cab:hover{background:none}
.recursos{display:grid;grid-template-columns:repeat(auto-fill,minmax(250px,1fr));gap:14px}
.ventana.rec{padding:calc(var(--title-bar) + 14px) 16px 16px}
.rec h5{font-family:var(--font-display);font-weight:400;font-size:22px;margin-bottom:4px}
.rec p{color:var(--dim);font-size:12.5px;margin-bottom:12px}
.rec .muestrario{display:flex;gap:8px;flex-wrap:wrap}
.rec .pista{display:flex;align-items:center;gap:10px;padding:7px 0;border-top:1px solid var(--line-soft);font-family:var(--font-mono);font-size:12px}
.rec .pista:first-of-type{border-top:0}
.rec .pista i{margin-left:auto;font-style:normal;color:var(--dim)}
.rec .foto{width:62px;height:62px;border-radius:8px;object-fit:cover;filter:grayscale(1)}
.rec .frase{padding:8px 10px;border-radius:8px;background:rgba(255,255,255,.04);font-size:13px;margin-bottom:6px}
.agregar{display:flex;align-items:center;justify-content:center;width:62px;height:62px;border-radius:8px;outline:1px dashed rgba(245,245,243,.25);outline-offset:-1px;color:var(--dim);font-size:20px}
/* mi marca */
.marcax{display:grid;grid-template-columns:1fr 300px;gap:28px;align-items:start}
.ventana.form{padding:calc(var(--title-bar) + 20px) 22px 22px;display:flex;flex-direction:column;gap:20px}
.campo2 label{display:block;font-family:var(--font-mono);font-size:10.5px;letter-spacing:.12em;text-transform:uppercase;color:var(--dim);margin-bottom:7px}
.campo2 small{display:block;color:var(--dim);font-size:12px;margin-top:6px}
.colores{display:flex;gap:10px}
.color{display:flex;align-items:center;gap:8px;padding:6px 10px 6px 6px;border-radius:10px;box-shadow:inset 0 0 0 1px var(--line);font-family:var(--font-mono);font-size:11.5px}
.color input{width:28px;height:28px;border:0;border-radius:6px;box-shadow:0 0 0 1px var(--line-strong);padding:0;background:none;cursor:pointer}
.color input::-webkit-color-swatch-wrapper{padding:0}.color input::-webkit-color-swatch{border:0;border-radius:6px}
select.campo{appearance:none;background-image:linear-gradient(45deg,transparent 50%,var(--dim) 50%),linear-gradient(-45deg,transparent 50%,var(--dim) 50%);background-position:calc(100% - 18px) 50%,calc(100% - 13px) 50%;background-size:5px 5px;background-repeat:no-repeat}
.tonos{display:flex;gap:6px;flex-wrap:wrap}
.tonos button{border-radius:999px;padding:6px 12px;font-size:12.5px;color:var(--text-2);box-shadow:inset 0 0 0 1px var(--line-strong)}
.tonos button.on{background:var(--text);color:#111;box-shadow:none;font-weight:600}
.logo-drop{display:flex;align-items:center;gap:14px}
.logo-drop img{width:56px;height:56px;object-fit:contain;border-radius:10px;background:#0c0c0c;padding:6px;box-shadow:inset 0 0 0 1px var(--line)}
.previa{position:sticky;top:20px}
.cel{position:relative;aspect-ratio:9/16;border-radius:26px;overflow:hidden;background:#000;box-shadow:0 0 0 7px #1b1b1b,0 0 0 8px #2c2c2c,0 30px 60px rgba(0,0,0,.6)}
.cel img.fondo{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}
.cel .tit{position:absolute;left:0;right:0;top:9%;text-align:center;padding:0 14px}
.cel .tit small{display:block;font-family:var(--font-mono);font-size:8px;letter-spacing:.2em;text-transform:uppercase;color:rgba(255,255,255,.75);margin-bottom:5px}
.cel .tit b{display:block;font-size:23px;line-height:1.05;color:#fff;text-shadow:0 2px 10px rgba(0,0,0,.6);font-weight:400}
.cel .tit b em{font-style:italic}
.cel .sub2{position:absolute;left:0;right:0;bottom:22%;text-align:center;font-family:'DM Sans';font-weight:600;font-size:15px;color:#fff;text-shadow:0 2px 8px rgba(0,0,0,.8)}
.cel .sub2 span{padding:1px 5px;border-radius:4px}
.cel .firma{position:absolute;left:12px;right:12px;bottom:12px;display:flex;align-items:center;gap:7px;padding:7px 9px;border-radius:10px;background:rgba(0,0,0,.55);-webkit-backdrop-filter:blur(8px);backdrop-filter:blur(8px);font-size:10.5px;color:#fff}
.cel .firma img{width:20px;height:20px;object-fit:contain}
.previa p{color:var(--dim);font-size:12px;text-align:center;margin-top:16px;font-family:var(--font-mono)}
.toast{position:fixed;left:50%;bottom:28px;transform:translateX(-50%) translateY(20px);opacity:0;padding:10px 16px;border-radius:12px;background:var(--glass);-webkit-backdrop-filter:blur(24px);backdrop-filter:blur(24px);box-shadow:inset 0 0 0 .5px var(--glass-line),0 10px 30px rgba(0,0,0,.5);font-size:13px;transition:all .3s var(--ease-mac);z-index:90;pointer-events:none}
.toast.on{opacity:1;transform:translateX(-50%)}
/* textos para publicar */
.ventana.pub{margin-top:28px;padding:calc(var(--title-bar) + 18px) 20px 20px}
.ventana.pub::before{content:"publicar.txt"}
.pub .cabx{display:flex;align-items:center;gap:12px;margin-bottom:16px;flex-wrap:wrap}
.pub .cabx b{font-family:var(--font-display);font-weight:400;font-size:24px}
.pub .cabx .seg{margin-left:auto}
.bloque{margin-bottom:14px}
.bloque label{display:flex;align-items:center;font-family:var(--font-mono);font-size:10.5px;letter-spacing:.12em;text-transform:uppercase;color:var(--dim);margin-bottom:6px}
.bloque label button{margin-left:auto;text-transform:none;letter-spacing:0;font-family:var(--font-body);font-size:12px;color:var(--text);padding:3px 10px;border-radius:999px;background:rgba(255,255,255,.04);box-shadow:inset 0 0 0 .5px var(--glass-line)}
.bloque label button:hover{background:rgba(255,255,255,.1)}
.bloque .txt{white-space:pre-wrap;padding:12px 14px;border-radius:10px;background:#0c0c0c;box-shadow:inset 0 0 0 1px var(--line);font-size:13.5px;line-height:1.55;color:var(--text-2)}
.bloque .txt.mono{font-family:var(--font-mono);font-size:12px;color:var(--text-3)}
.titulos{display:flex;flex-direction:column;gap:6px}
.titulos button{display:flex;align-items:center;gap:10px;text-align:left;padding:9px 12px;border-radius:10px;background:#0c0c0c;box-shadow:inset 0 0 0 1px var(--line);font-size:13.5px}
.titulos button:hover{box-shadow:inset 0 0 0 1px var(--line-strong)}
.titulos button i{margin-left:auto;font-style:normal;font-size:11px;color:var(--dim)}
.modal .caja.grande{max-width:980px;align-items:flex-start;max-height:92vh;overflow:auto}
.modal .caja.grande .ventana.pub{margin-top:14px;box-shadow:none;background:transparent;padding-left:0;padding-right:0}
.modal .caja.grande .ventana.pub::before{display:none}
.modal .caja.grande .ventana.pub{padding-top:0}
.versiones{display:flex;gap:6px;flex-wrap:wrap;margin:4px 0 6px}
@media(max-width:1000px){.marcax{grid-template-columns:1fr}.previa{position:static;max-width:280px}}
`;document.head.appendChild(css);

/* ---------- utilidades ---------- */
function toast(t){let e=$('.toast');if(!e){e=document.createElement('div');e.className='toast';document.body.appendChild(e)}e.textContent=t;e.classList.add('on');clearTimeout(e._t);e._t=setTimeout(()=>e.classList.remove('on'),2200)}
function copiar(t){(navigator.clipboard?navigator.clipboard.writeText(t):Promise.reject()).catch(()=>{const a=document.createElement('textarea');a.value=t;document.body.appendChild(a);a.select();document.execCommand('copy');a.remove()});toast('Copiado')}
const ICO={
 nuevo:'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"><path d="M12 5v14M5 12h14"/></svg>',
 bib:'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="4" width="7" height="7" rx="1.5"/><rect x="14" y="4" width="7" height="7" rx="1.5"/><rect x="3" y="14" width="7" height="7" rx="1.5"/><rect x="14" y="14" width="7" height="7" rx="1.5"/></svg>',
 marca:'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><path d="M12 3l2.6 5.6 6.1.7-4.5 4.2 1.2 6L12 16.6 6.6 19.5l1.2-6L3.3 9.3l6.1-.7z"/></svg>',
 film:'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="5" width="13" height="14" rx="2"/><path d="M16 10l5-3v10l-5-3"/></svg>',
};

/* ---------- menú lateral ---------- */
const nav=document.createElement('nav');nav.className='navx';
nav.innerHTML=`<button data-v="vNuevo" class="on">${ICO.nuevo}Nuevo video</button><button data-v="vBib">${ICO.bib}Biblioteca<em>${VIDEOS.reduce((a,g)=>a+g.versiones.length,0)}</em></button><button data-v="vMarca">${ICO.marca}Mi marca</button>`;
$('#btnNuevo').style.display='none';
$('#btnNuevo').after(nav);
function ir(v){$$('.navx button').forEach(b=>b.classList.toggle('on',b.dataset.v===v));
  if(v==='vNuevo'){$('#btnNuevo').click();return}
  st.actual=null;clearTimeout(st.timer);pintarLista();mostrar(v);if(v==='vBib')pintarBib();if(v==='vMarca')pintarMarca()}
nav.querySelectorAll('button').forEach(b=>b.onclick=()=>ir(b.dataset.v));
// al abrir un video de la lista, ningún ítem del menú queda marcado
$('#lista').addEventListener('click',()=>$$('.navx button').forEach(b=>b.classList.remove('on')),true);

/* ---------- vistas nuevas ---------- */
const main=$('main');
main.insertAdjacentHTML('beforeend',`
<section class="vista" id="vBib"><span class="eyeb">Biblioteca</span><h2>Todo lo que <em>creaste.</em></h2>
 <p class="sub">Tus videos terminados con todas sus versiones, lo que subiste sin editar y los recursos que usa tu marca.</p>
 <div class="barrax"><div class="seg" id="bibTabs"><button data-t="videos" class="on">Videos</button><button data-t="brutos">Brutos</button><button data-t="recursos">Recursos de marca</button></div>
  <input class="campo buscar" id="bibBuscar" placeholder="Buscar…"></div>
 <div id="bibCuerpo"></div></section>
<section class="vista" id="vMarca"><span class="eyeb">Mi marca</span><h2>Tu identidad, <em>una sola vez.</em></h2>
 <p class="sub">Lo que cargues acá lo usa cada video que edites: colores, letra, firma, música y tono. No hace falta explicarlo cada vez.</p>
 <div id="marcaCuerpo"></div></section>`);

/* ---------- BIBLIOTECA ---------- */
let bibTab='videos', bibFiltro='todos';
$$('#bibTabs button').forEach(b=>b.onclick=()=>{bibTab=b.dataset.t;$$('#bibTabs button').forEach(x=>x.classList.toggle('on',x===b));pintarBib()});
$('#bibBuscar').oninput=()=>pintarBib();
function pintarBib(){
  const q=$('#bibBuscar').value.trim().toLowerCase(), c=$('#bibCuerpo');
  $('#bibBuscar').style.display=bibTab==='recursos'?'none':'';
  if(bibTab==='videos'){
    const usados=['todos',...ORDEN.filter(f=>VIDEOS.some(g=>g.versiones.some(v=>v.f===f)))];
    const gs=VIDEOS.filter(g=>!q||g.grupo.includes(q)).map(g=>({...g,versiones:g.versiones.filter(v=>bibFiltro==='todos'||v.f===bibFiltro)})).filter(g=>g.versiones.length);
    c.innerHTML=`<div class="chips" style="margin:-6px 0 22px">${usados.map(f=>`<button class="chipx ${f===bibFiltro?'on':''}" data-f="${f}">${f==='todos'?'Todos':NOM[f]}</button>`).join('')}</div>`+
     (gs.length?gs.map(g=>`<div class="grupox"><header><b>${g.grupo}.mp4</b><small>${g.versiones.length} ${g.versiones.length>1?'versiones':'versión'} · ${g.dur} s · ${g.fecha}</small></header>
      <div class="grillav">${g.versiones.map(v=>`<div class="vcard" data-g="${g.grupo}" data-f="${v.f}"><img src="muestras/${v.f}.jpg" alt=""><div class="pie2"><span>${NOM[v.f]}</span><small>${g.fecha} · ${v.hora}</small></div></div>`).join('')}</div></div>`).join('')
      :'<div class="vacio">No hay videos con ese filtro.</div>');
    c.querySelectorAll('.chipx').forEach(b=>b.onclick=()=>{bibFiltro=b.dataset.f;pintarBib()});
    c.querySelectorAll('.vcard').forEach(v=>v.onclick=()=>verVersion(v.dataset.g,v.dataset.f));
  } else if(bibTab==='brutos'){
    const bs=BRUTOS.filter(b=>!q||b.n.includes(q));
    c.innerHTML=`<div class="filas"><div class="filax cab"><span></span><span>Archivo</span><span>Duración</span><span>Peso</span><span>Subido</span><span></span></div>`+
     bs.map(b=>`<div class="filax">${ICO.film}<span class="n">${b.n}</span><span class="m">${b.dur}</span><span class="m">${b.mb} MB</span><span class="m">${b.fecha}</span><button class="btn chico" data-n="${b.n}">Editar con otro estilo</button></div>`).join('')+`</div>
     <p style="color:var(--dim);font-size:12.5px;margin-top:14px">Lo que subís queda guardado acá: podés editarlo con otro estilo sin volver a subirlo.</p>`;
    c.querySelectorAll('.filax .btn').forEach(b=>b.onclick=()=>{ir('vNuevo');toast(b.dataset.n+' listo para editar: elegí el estilo')});
  } else {
    const m=marca();
    c.innerHTML=`<div class="recursos">
     <div class="ventana rec" data-archivo="logo/"><h5>Logo</h5><p>Va en la firma de cierre y en las placas.</p><div class="muestrario"><img class="foto" style="filter:none;object-fit:contain;background:#0c0c0c;padding:6px" src="atlas-sticker.webp"><img class="foto" style="filter:none;object-fit:contain;background:#f1f0eb;padding:6px" src="mce-logo.webp"><span class="agregar">＋</span></div></div>
     <div class="ventana rec" data-archivo="musica/"><h5>Música</h5><p>La IA elige según la emoción de cada video.</p>
      ${[['calma_profunda.mp3','2:14'],['impulso_suave.mp3','1:58'],['amanecer_piano.mp3','3:02']].map(([n,d])=>`<div class="pista"><span style="color:${n===m.musica?'var(--ok)':'inherit'}">♪</span> ${n}<i>${d}</i></div>`).join('')}
      <p style="margin:10px 0 0">Por defecto: <span style="color:var(--ok)">♪ ${m.musica}</span></p></div>
     <div class="ventana rec" data-archivo="fotos/"><h5>Fotos propias</h5><p>Las usa en los estilos con imágenes antes que generar.</p><div class="muestrario">${['basico-fotos','cine-fotos','neon'].map(f=>`<img class="foto" src="muestras/${f}.jpg">`).join('')}<span class="agregar">＋</span></div></div>
     <div class="ventana rec" data-archivo="frases.txt"><h5>Frases de cierre</h5><p>Se rotan al final de cada video.</p>
      <div class="frase">${m.firma}</div><div class="frase">Criterio antes que fórmulas.</div><div class="frase">Seguinos para más.</div></div></div>`;
  }
}
function verVersion(g,f){
  const G=VIDEOS.find(x=>x.grupo===g); let m=$('#modalEj');
  if(!m){m=document.createElement('div');m.id='modalEj';m.className='modal';document.body.appendChild(m);m.onclick=e=>{if(e.target===m)cerrarEj()}}
  m.innerHTML=`<div class="caja grande"><button class="x" onclick="cerrarEj()">✕</button>
   <video src="muestras/${f}.mp4" poster="muestras/${f}.jpg" autoplay loop playsinline controls></video>
   <div class="info" style="flex:1;min-width:0"><span class="cod">${G.fecha} · ${G.dur} s</span><b>${g}</b>
    <div class="versiones">${G.versiones.map(v=>`<button class="chipx ${v.f===f?'on':''}" data-f="${v.f}">${NOM[v.f]}</button>`).join('')}</div>
    <a class="btn oro" href="muestras/${f}.mp4" download style="text-align:center;text-decoration:none">⬇ Descargar ${NOM[f]}</a>
    ${cambiosHTML()}${publicarHTML()}</div></div>`;
  m.querySelectorAll('.versiones .chipx').forEach(b=>b.onclick=()=>verVersion(g,b.dataset.f));
  armarCambios(m);armarPublicar(m);m.classList.add('on');
}

/* ---------- MI MARCA ---------- */
const BASE={nombre:'Consciencia MCE',acento:'#c9a04a',fondo:'#080808',texto:'#f5f5f3',letra:'Averia Serif Libre',firma:'Antes de la estrategia, la dirección.',musica:'calma_profunda.mp3',tonos:['Cercano','Inspirador'],siempre:'criterio, autenticidad, dirección',nunca:'humo, fórmula mágica, gurú'};
const marca=()=>({...BASE,...JSON.parse(localStorage.getItem('mce_marca')||'{}')});
const LETRAS=['Averia Serif Libre','Playfair Display','DM Sans','Archivo Black'];
(()=>{const l=document.createElement('link');l.rel='stylesheet';l.href='https://fonts.googleapis.com/css2?family=Playfair+Display:ital@0;1&family=Archivo+Black&display=swap';document.head.appendChild(l)})();
function pintarMarca(){
  const m=marca();
  $('#marcaCuerpo').innerHTML=`<div class="marcax"><div class="ventana form" data-archivo="mi_marca.json">
   <div class="campo2"><label>Nombre de la marca</label><input class="campo" id="mNombre" value="${m.nombre}"></div>
   <div class="campo2"><label>Logo</label><div class="logo-drop"><img src="atlas-sticker.webp" alt=""><button class="btn chico">Cambiar logo</button><small style="margin:0">PNG o SVG con fondo transparente</small></div></div>
   <div class="campo2"><label>Colores</label><div class="colores">
     <span class="color"><input type="color" id="mAcento" value="${m.acento}">Acento</span>
     <span class="color"><input type="color" id="mFondo" value="${m.fondo}">Fondo</span>
     <span class="color"><input type="color" id="mTexto" value="${m.texto}">Texto</span></div>
     <small>El acento destaca una palabra por título. El resto queda sobrio.</small></div>
   <div class="campo2"><label>Letra de los títulos</label><select class="campo" id="mLetra">${LETRAS.map(x=>`<option ${x===m.letra?'selected':''}>${x}</option>`).join('')}</select></div>
   <div class="campo2"><label>Firma de cierre</label><input class="campo" id="mFirma" value="${m.firma}"><small>Sale al final de cada video, junto a tu logo.</small></div>
   <div class="campo2"><label>Música por defecto</label><select class="campo" id="mMusica">${['calma_profunda.mp3','impulso_suave.mp3','amanecer_piano.mp3','Que la elija la IA según la emoción'].map(x=>`<option ${x===m.musica?'selected':''}>${x}</option>`).join('')}</select></div>
   <div class="campo2"><label>Tono de voz</label><div class="tonos" id="mTonos">${['Cercano','Directo','Inspirador','Profesional','Espiritual','Divertido'].map(x=>`<button class="${m.tonos.includes(x)?'on':''}">${x}</button>`).join('')}</div><small>Lo usa la IA para títulos, ganchos y textos para publicar.</small></div>
   <div class="campo2"><label>Palabras que siempre usás</label><input class="campo" id="mSiempre" value="${m.siempre}"></div>
   <div class="campo2"><label>Palabras que nunca usás</label><input class="campo" id="mNunca" value="${m.nunca}"></div>
   <div class="acc" style="margin-top:4px"><button class="btn oro" id="mGuardar">Guardar mi marca</button><small>Se aplica a los próximos videos.</small></div>
  </div>
  <div class="previa"><div class="cel"><img class="fondo" src="muestras/presentador-limpio.jpg" alt="">
    <div class="tit"><small id="pNombre"></small><b id="pTit">Primero la <em>dirección</em></b></div>
    <div class="sub2" id="pSub">haciendo <span>marketing</span> consciente</div>
    <div class="firma"><img src="atlas-sticker.webp" alt=""><span id="pFirma"></span></div></div>
   <p>vista previa · se actualiza en vivo</p></div></div>`;
  const pre=()=>{const ac=$('#mAcento').value;
    $('#pNombre').textContent=$('#mNombre').value;
    $('#pTit').style.fontFamily=`'${$('#mLetra').value}',serif`;$('#pTit').querySelector('em').style.color=ac;
    $('#pSub span').style.background=ac;$('#pSub span').style.color=$('#mFondo').value;
    $('#pFirma').textContent=$('#mFirma').value};
  ['mNombre','mAcento','mFondo','mTexto','mLetra','mFirma'].forEach(i=>$('#'+i).oninput=pre);pre();
  $$('#mTonos button').forEach(b=>b.onclick=()=>b.classList.toggle('on'));
  $('#mGuardar').onclick=()=>{localStorage.setItem('mce_marca',JSON.stringify({nombre:$('#mNombre').value,acento:$('#mAcento').value,fondo:$('#mFondo').value,texto:$('#mTexto').value,
    letra:$('#mLetra').value,firma:$('#mFirma').value,musica:$('#mMusica').value,tonos:$$('#mTonos button.on').map(b=>b.textContent),siempre:$('#mSiempre').value,nunca:$('#mNunca').value}));
    toast('Marca guardada: la usamos en todos tus videos')};
}

/* ---------- TEXTOS PARA PUBLICAR ---------- */
let red='instagram', variante=0;
function publicarHTML(){return `<div class="ventana pub"><div class="cabx"><b>Textos para publicar</b>
  <div class="seg"><button data-r="instagram">Instagram</button><button data-r="tiktok">TikTok</button><button data-r="youtube">YouTube</button></div></div><div class="pubCuerpo"></div></div>`}
function armarPublicar(raiz){
  const pinta=()=>{const L=TEXTOS[red], t=L[variante%L.length], T=TITULOS[variante%TITULOS.length];
    raiz.querySelectorAll('.pub .seg button').forEach(b=>b.classList.toggle('on',b.dataset.r===red));
    raiz.querySelector('.pubCuerpo').innerHTML=`
     <div class="bloque"><label>${red==='youtube'?'Título y descripción':'Descripción'}<button data-c="d">Copiar</button></label><div class="txt">${t.t}</div></div>
     <div class="bloque"><label>${red==='youtube'?'Etiquetas':'Hashtags'}<button data-c="h">Copiar</button></label><div class="txt mono">${t.h}</div></div>
     <div class="bloque"><label>Títulos alternativos para la portada</label><div class="titulos">${T.map(x=>`<button data-t="${x}">${x}<i>copiar</i></button>`).join('')}</div></div>
     <div style="display:flex;gap:10px;align-items:center"><button class="btn chico" data-c="otra">↻ Escribir otra versión</button><small style="color:var(--dim);font-size:12px">Con el tono de Mi marca: ${marca().tonos.join(', ')||'neutral'}.</small></div>`;
    const cu=raiz.querySelector('.pubCuerpo');
    cu.querySelector('[data-c=d]').onclick=()=>copiar(t.t);cu.querySelector('[data-c=h]').onclick=()=>copiar(t.h);
    cu.querySelectorAll('.titulos button').forEach(b=>b.onclick=()=>copiar(b.dataset.t));
    cu.querySelector('[data-c=otra]').onclick=()=>{variante++;pinta();toast('Nueva versión escrita')};};
  raiz.querySelectorAll('.pub .seg button').forEach(b=>b.onclick=()=>{red=b.dataset.r;pinta()});pinta();
}
/* ---------- PEDÍ CAMBIOS (texto o voz) ---------- */
const css2=document.createElement('style');css2.textContent=`
.ventana.cam{margin-top:28px;padding:calc(var(--title-bar) + 18px) 20px 20px}
.ventana.cam::before{content:"cambios.txt"}
.cam .cabx{display:flex;align-items:baseline;gap:12px;margin-bottom:6px}
.cam .cabx b{font-family:var(--font-display);font-weight:400;font-size:24px}
.cam .cabx small{color:var(--dim);font-size:12.5px}
.cam .caja2{position:relative;margin-top:12px}
.cam textarea{width:100%;min-height:92px;resize:vertical;padding:12px 60px 12px 14px;border:0;border-radius:12px;background:#0c0c0c;box-shadow:inset 0 0 0 1px var(--line);outline:none;font:inherit;font-size:14px;line-height:1.5;color:var(--text)}
.cam textarea:focus{box-shadow:inset 0 0 0 1px var(--text)}
.cam textarea::placeholder{color:rgba(245,245,243,.35)}
.mic{position:absolute;right:10px;top:10px;width:40px;height:40px;border-radius:50%;display:flex;align-items:center;justify-content:center;color:var(--text);background:rgba(255,255,255,.06);box-shadow:inset 0 0 0 .5px var(--glass-line),var(--lit);transition:background .2s var(--ease)}
.mic:hover{background:rgba(255,255,255,.12)}
.mic svg{width:19px;height:19px}
.mic.on{background:var(--light-red);color:#fff;box-shadow:0 0 0 0 rgba(255,95,87,.6);animation:latido 1s infinite}
@keyframes latido{0%{box-shadow:0 0 0 0 rgba(255,95,87,.55)}100%{box-shadow:0 0 0 14px rgba(255,95,87,0)}}
.cam .escucha{display:none;align-items:center;gap:8px;margin-top:8px;font-family:var(--font-mono);font-size:11px;letter-spacing:.1em;text-transform:uppercase;color:var(--light-red)}
.cam .escucha.on{display:flex}
.cam .onda{display:flex;gap:2px;align-items:center;height:14px}
.cam .onda i{width:2px;height:100%;background:var(--light-red);border-radius:2px;animation:onda .9s infinite ease-in-out}
.cam .onda i:nth-child(2){animation-delay:.15s}.cam .onda i:nth-child(3){animation-delay:.3s}.cam .onda i:nth-child(4){animation-delay:.45s}
@keyframes onda{0%,100%{transform:scaleY(.3)}50%{transform:scaleY(1)}}
.cam .rapidos{display:flex;gap:6px;flex-wrap:wrap;margin-top:12px}
.cam .rapidos button{border-radius:999px;padding:5px 11px;font-size:12px;color:var(--text-2);box-shadow:inset 0 0 0 1px var(--line-strong)}
.cam .rapidos button:hover{color:var(--text);box-shadow:inset 0 0 0 1px var(--text)}
.cam .acc{margin-top:16px}
.cam .proc{display:none;flex-direction:column;gap:9px;margin-top:16px}
.cam .proc.on{display:flex}
.modal .caja.grande .ventana.cam{margin-top:14px;box-shadow:none;background:transparent;padding:0}
.modal .caja.grande .ventana.cam::before{display:none}
`;document.head.appendChild(css2);
const MIC='<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"><rect x="9" y="3" width="6" height="11" rx="3"/><path d="M5 11a7 7 0 0 0 14 0M12 18v3"/></svg>';
function cambiosHTML(){return `<div class="ventana cam"><div class="cabx"><b>Pedí cambios</b><small>Escribilo o dictalo con tu voz. Sale una versión nueva sin perder esta.</small></div>
 <div class="caja2"><textarea class="pedido" placeholder="Ej.: hacé los subtítulos más grandes, sacá la parte donde dudo al principio y poné una imagen cuando digo «cien mil dólares»."></textarea>
  <button class="mic" title="Dictar con tu voz">${MIC}</button></div>
 <div class="escucha"><span class="onda"><i></i><i></i><i></i><i></i></span>Escuchando… tocá de nuevo para terminar</div>
 <div class="rapidos">${['Subtítulos más grandes','Más cortes, más ritmo','Bajá la música','Cambiá el título','Sacá el principio','Otra imagen acá'].map(x=>`<button>${x}</button>`).join('')}</div>
 <div class="acc"><button class="btn blanco env">Pedir versión 2</button><small class="notaC">Tarda lo mismo que la primera edición.</small></div>
 <div class="proc"></div></div>`}
function armarCambios(raiz){
  const ta=raiz.querySelector('.cam .pedido'), mic=raiz.querySelector('.cam .mic'), esc=raiz.querySelector('.cam .escucha');
  raiz.querySelectorAll('.cam .rapidos button').forEach(b=>b.onclick=()=>{ta.value=(ta.value.trim()?ta.value.trim().replace(/\.?$/,'. '):'')+b.textContent+'.';ta.focus()});
  let rec=null, simul=null;
  const parar=()=>{mic.classList.remove('on');esc.classList.remove('on');if(rec){try{rec.stop()}catch(e){}rec=null}clearInterval(simul);simul=null};
  mic.onclick=()=>{
    if(mic.classList.contains('on'))return parar();
    mic.classList.add('on');esc.classList.add('on');
    const SR=window.SpeechRecognition||window.webkitSpeechRecognition, base=ta.value.trim()?ta.value.trim()+' ':'';
    const simular=()=>{ // sin permiso de micrófono o sin internet: la demo escribe un ejemplo
      const frase='Hacé los subtítulos un poco más grandes y sacá la parte del principio donde dudo.';let i=0;
      simul=setInterval(()=>{ta.value=base+frase.slice(0,i+=2);if(i>=frase.length)parar()},45)};
    if(!SR)return simular();
    try{rec=new SR();rec.lang='es-AR';rec.interimResults=true;rec.continuous=true;
      rec.onresult=e=>{ta.value=base+[...e.results].map(r=>r[0].transcript).join(' ')};
      rec.onerror=()=>{rec=null;if(mic.classList.contains('on')&&!ta.value.trim())simular();else parar()};
      rec.onend=()=>{if(!simul)parar()};rec.start()}catch(e){simular()}};
  if(!raiz.querySelector('.cam .env'))return;
  raiz.querySelector('.cam .env').onclick=()=>{
    if(!ta.value.trim()){toast('Escribí o dictá qué querés cambiar');ta.focus();return}
    parar();const p=raiz.querySelector('.cam .proc'), b=raiz.querySelector('.cam .env');b.disabled=true;p.classList.add('on');
    const pasos=['Entendiendo tu pedido','Aplicando los cambios','Armando la versión 2'];let k=0;
    const pinta=()=>{p.innerHTML=pasos.map((x,j)=>`<div class="ps ${j<k?'ok':j===k?'va':''}"><i>${j<k?'✓':''}</i>${x}</div>`).join('')};pinta();
    const iv=setInterval(()=>{k++;pinta();if(k>=pasos.length){clearInterval(iv);
      p.innerHTML+=`<div class="aviso" style="background:rgba(74,222,128,.08);box-shadow:inset 0 0 0 1px rgba(74,222,128,.4);margin-top:4px">✓ Versión 2 lista. La encontrás en tu Biblioteca junto a la primera.</div>`;
      b.disabled=false;b.textContent='Pedir otra versión';ta.value='';toast('Versión 2 lista')}},1400)};
}
// en "Nuevo video": indicaciones para la edición, escritas o dictadas
(()=>{const ancla=$('#chkRev').closest('label'), w=document.createElement('div');
  w.innerHTML=`<h4 class="paso" style="margin-top:30px">04 · Indicaciones para la edición <small class="opc">(opcional)</small></h4>
  <div class="cam" id="indNuevo"><div class="caja2" style="margin-top:0"><textarea class="pedido" placeholder="Contale a la IA qué querés: «resaltá cuando digo cien mil dólares», «que sea más pausado», «sin música»… o tocá el micrófono y decilo."></textarea>
  <button class="mic" title="Dictar con tu voz">${MIC}</button></div>
  <div class="escucha"><span class="onda"><i></i><i></i><i></i><i></i></span>Escuchando… tocá de nuevo para terminar</div>
  <div class="rapidos">${['Más ritmo','Sin música','Resaltá las cifras','Tono más pausado','Imágenes cálidas'].map(x=>`<button>${x}</button>`).join('')}</div></div>`;
  [...w.children].forEach(n=>ancla.before(n));armarCambios($('#vNuevo'));})();
// se suma a la vista de cada video terminado
const abrirOrig=window.abrir;
window.abrir=async function(id){$$('.navx button').forEach(b=>b.classList.remove('on'));await abrirOrig(id);
  if(st.actual===id&&st.mostrado==='listo'&&!$('#tCuerpo .pub')){
    const otro=$('#tCuerpo .otro');const w=document.createElement('div');w.innerHTML=cambiosHTML()+publicarHTML();
    [...w.children].forEach(n=>otro?otro.before(n):$('#tCuerpo').appendChild(n));armarCambios($('#tCuerpo'));armarPublicar($('#tCuerpo'))}};
// el botón "Nuevo video" también marca el menú
$('#btnNuevo').addEventListener('click',()=>$$('.navx button').forEach(b=>b.classList.toggle('on',b.dataset.v==='vNuevo')));
})();

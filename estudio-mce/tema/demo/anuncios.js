// STUDIO MCE · ANUNCIOS (piloto de campañas) para la DEMO. Módulo APARTE de Órbita: acá se mueve plata.
// Mismas funciones que el piloto real: Inicio (números por regla), Piezas (botón Anunciar), Propuestas (nada mueve
// plata sin tu sí), Actividad (registro + aprendizajes), Reglas y Conectar Meta. Datos de ejemplo.
(function(){
const $=s=>document.querySelector(s), $$=s=>[...document.querySelectorAll(s)];
const NOM={basico:'Básico',cine:'Cine','cine-fotos':'Cine con imágenes',explicador:'Explicador','basico-fotos':'Básico con fotos',neon:'Tarjetas de luz',paneles:'Paneles',puntos:'Ilustración'};
const toast=t=>{let e=$('.toast');if(!e){e=document.createElement('div');e.className='toast';document.body.appendChild(e)}e.textContent=t;e.classList.add('on');clearTimeout(e._t);e._t=setTimeout(()=>e.classList.remove('on'),2400)};
const ICO='<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><path d="M4 10v4a1 1 0 0 0 1 1h3l5 4V5L8 9H5a1 1 0 0 0-1 1z"/><path d="M17 9a4 4 0 0 1 0 6M19.5 6.5a7.5 7.5 0 0 1 0 11"/></svg>';
const usd=v=>'USD '+v.toLocaleString('es-AR',{minimumFractionDigits:v%1?2:0,maximumFractionDigits:2});

/* ---------- datos de ejemplo ---------- */
const REGLA={producto:'Bootcamp Creadores Conscientes',objetivo:'Conseguir aplicaciones',evento:'Aplicación enviada',modelo:'Aplicación + llamada',ticket:1500,cierre:'20 %',costoMax:45,diario:25,conjuntos:5,techo:150,paises:'Argentina, México, Colombia, España',pausa:'Si gasta 2 veces el costo máximo sin aplicaciones'};
let CONJ=[
 {id:'c1',pieza:'marketing_consciente_explicador',f:'explicador',gasto:61.2,ev:4,ctr:2.9,estado:'activo'},
 {id:'c2',pieza:'marketing_consciente_basico',f:'basico',gasto:48.9,ev:3,ctr:2.1,estado:'activo'},
 {id:'c3',pieza:'neon_proposito_neon',f:'neon',gasto:52.4,ev:0,ctr:0.8,estado:'activo'},
 {id:'c4',pieza:'marketing_consciente_paneles',f:'paneles',gasto:23.1,ev:1,ctr:1.7,estado:'aprendiendo'},
 {id:'c5',pieza:'historia_criterio_cine',f:'cine',gasto:12.6,ev:0,ctr:1.2,estado:'aprendiendo'},
];
let PROP=[
 {id:'p1',tipo:'pausar',c:'c3',txt:'Pausar «neon_proposito_neon»',por:'Gastó USD 52,40 sin aplicaciones (más de 2 veces tu costo máximo de USD 45).',plata:false},
 {id:'p2',tipo:'subir',c:'c1',txt:'Subir «marketing_consciente_explicador» de USD 25 a USD 35 por día',por:'4 aplicaciones a USD 15,30 cada una: un tercio de tu costo máximo.',plata:true},
];
const PIEZAS=[['marketing_consciente','explicador',true],['marketing_consciente','basico',true],['marketing_consciente','paneles',true],['marketing_consciente','cine-fotos',false],['marketing_consciente','puntos',false],['marketing_consciente','basico-fotos',false],['neon_proposito','neon',true],['historia_criterio','cine',true]];
let REG=[
 ['hoy 09:00','Revisó 5 conjuntos con tus reglas. 2 propuestas nuevas.'],
 ['ayer 21:14','Cargó «marketing_consciente_paneles» en pausa. Lo prendiste vos a las 21:30.'],
 ['ayer 09:00','Pausó «reel_lunes_intro_basico»: USD 91 sin aplicaciones (pausar es automático).'],
 ['30 nov','Aprendió: los videos con la cara en un celular (Explicador) traen el doble de aplicaciones que los de fondo completo.'],
];
let tab='inicio';

/* ---------- estilos ---------- */
const css=document.createElement('style');css.textContent=`
.anu-cab{display:flex;align-items:flex-end;justify-content:space-between;gap:16px;flex-wrap:wrap}
.prod{display:inline-flex;align-items:center;gap:10px;margin-top:18px;padding:8px 12px;border-radius:10px;background:rgba(255,255,255,.03);box-shadow:inset 0 0 0 1px var(--line);font-size:13px}
.prod b{font-weight:500}.prod small{font-family:var(--font-mono);font-size:10.5px;color:var(--dim);letter-spacing:.08em;text-transform:uppercase}
.tabs{margin:18px 0 22px}
.tabla{width:100%;border-collapse:collapse;font-size:13px}
.tabla th{font-family:var(--font-mono);font-weight:500;font-size:10.5px;letter-spacing:.1em;text-transform:uppercase;color:var(--dim);text-align:left;padding:0 10px 10px;border-bottom:1px solid var(--line)}
.tabla td{padding:10px;border-bottom:1px solid var(--line-soft);font-variant-numeric:tabular-nums}
.tabla td.m{font-family:var(--font-mono);font-size:12px}
.tabla td img{width:30px;height:53px;object-fit:cover;border-radius:5px;vertical-align:middle;margin-right:10px;filter:grayscale(1)}
.tabla tr:hover img{filter:none}
.tabla .n{font-family:var(--font-mono);font-size:12px}
.sem{display:inline-flex;align-items:center;gap:6px;font-family:var(--font-mono);font-size:10.5px;letter-spacing:.06em;text-transform:uppercase}
.sem i{width:7px;height:7px;border-radius:50%}
.sem.bien i{background:var(--ok)}.sem.mal i{background:var(--mal)}.sem.esp i{background:var(--warn)}.sem.off i{background:var(--light-off)}
.prop{display:flex;gap:14px;align-items:flex-start;padding:14px 0;border-top:1px solid var(--line-soft)}
.prop:first-of-type{border-top:0}
.prop .ic{width:34px;height:34px;border-radius:10px;display:flex;align-items:center;justify-content:center;flex:none;font-family:var(--font-mono);font-size:14px;background:var(--raised)}
.prop .tx{flex:1}.prop .tx b{display:block;font-weight:500;font-size:14px}.prop .tx small{display:block;color:var(--text-3);font-size:12.5px;margin-top:3px}
.prop .tx em{display:inline-block;margin-top:6px;font-style:normal;font-family:var(--font-mono);font-size:10.5px;letter-spacing:.08em;text-transform:uppercase;color:var(--warn)}
.prop .bt{display:flex;gap:6px;flex:none}
.piezas{display:grid;grid-template-columns:repeat(auto-fill,minmax(150px,1fr));gap:12px}
.pz{border-radius:10px;overflow:hidden;background:rgba(14,14,14,.58);box-shadow:0 0 0 1px var(--glass-line),var(--lit)}
.pz img{width:100%;aspect-ratio:9/12;object-fit:cover;display:block;filter:grayscale(1);transition:filter .3s var(--ease)}
.pz:hover img{filter:none}
.pz div{padding:10px}
.pz small{display:block;font-family:var(--font-mono);font-size:10px;color:var(--dim);overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.pz b{display:block;font-weight:500;font-size:13px;margin:3px 0 8px}
.pz .btn{width:100%}
.pz .ya{display:block;text-align:center;font-family:var(--font-mono);font-size:10.5px;letter-spacing:.08em;text-transform:uppercase;color:var(--ok);padding:7px 0}
.reglas{display:grid;grid-template-columns:repeat(2,1fr);gap:0 26px}
.rg{display:flex;justify-content:space-between;gap:14px;padding:11px 0;border-bottom:1px solid var(--line-soft);font-size:13.5px}
.rg span{color:var(--text-3)}.rg b{font-weight:500;text-align:right}
.rg b.m{font-family:var(--font-mono);font-size:12.5px}
.reg{display:flex;gap:16px;padding:10px 0;border-bottom:1px solid var(--line-soft);font-size:13.5px}
.reg span{flex:none;width:92px;font-family:var(--font-mono);font-size:11.5px;color:var(--dim);padding-top:2px}
.pasos2{display:flex;flex-direction:column;gap:12px}
.pasos2 .ps2{display:flex;gap:14px;align-items:center;padding:12px 14px;border-radius:10px;background:#0c0c0c;box-shadow:inset 0 0 0 1px var(--line)}
.pasos2 .ps2 i{width:26px;height:26px;border-radius:50%;display:flex;align-items:center;justify-content:center;font-style:normal;font-family:var(--font-mono);font-size:12px;background:var(--text);color:var(--ink);flex:none}
.pasos2 .ps2 div{flex:1}.pasos2 .ps2 small{display:block;color:var(--dim);font-size:12px}
.pasos2 .ps2 .ok2{font-family:var(--font-mono);font-size:10.5px;letter-spacing:.08em;text-transform:uppercase;color:var(--ok)}
.simu{display:flex;flex-direction:column;gap:8px;margin:14px 0;padding:14px;border-radius:10px;background:#0c0c0c;box-shadow:inset 0 0 0 1px var(--line);font-size:13px}
.simu div{display:flex;justify-content:space-between;gap:12px}.simu span{color:var(--text-3)}.simu b{font-weight:500;text-align:right}
`;document.head.appendChild(css);

/* ---------- menú + vista ---------- */
$('.navx').insertAdjacentHTML('beforeend',`<button data-v="vAnuncios">${ICO}Anuncios<em id="anuBadge">${PROP.length}</em></button>`);
const bA=$('.navx').lastElementChild;
bA.onclick=()=>{$$('.navx button').forEach(b=>b.classList.toggle('on',b===bA));st.actual=null;clearTimeout(st.timer);pintarLista();mostrar('vAnuncios');pintar()};
$('main').insertAdjacentHTML('beforeend',`<section class="vista" id="vAnuncios" style="max-width:1180px"><div id="anuRoot"></div></section>`);

const juicio=c=>c.estado==='pausado'?['off','pausado']:c.estado==='aprendiendo'?['esp','aprendiendo']:c.ev&&c.gasto/c.ev<=REGLA.costoMax?['bien','rinde']:c.gasto>REGLA.costoMax*1.5&&!c.ev?['mal','no rinde']:['esp','mirando'];
function pintar(){
  const act=CONJ.filter(c=>c.estado!=='pausado'), g=CONJ.reduce((a,c)=>a+c.gasto,0), ev=CONJ.reduce((a,c)=>a+c.ev,0);
  $('#anuBadge').textContent=PROP.length||'';
  const T={
  inicio:`<div class="kpis">
     <div class="kpi2"><label>Gasto · 7 días</label><b>${usd(+g.toFixed(2))}</b><small>techo diario ${usd(REGLA.techo)}</small></div>
     <div class="kpi2"><label>Aplicaciones</label><b>${ev}</b><small>${REGLA.evento.toLowerCase()}</small></div>
     <div class="kpi2"><label>Costo por aplicación</label><b>${usd(+(g/ev).toFixed(2))}</b><small>tu máximo: ${usd(REGLA.costoMax)}</small></div>
     <div class="kpi2"><label>Conjuntos activos</label><b>${act.length}</b><small>${REGLA.conjuntos} nuevos por día · ${usd(REGLA.diario/REGLA.conjuntos)} c/u</small></div></div>
   <div class="ventana ob" data-archivo="revision.log"><div class="cab2"><b>Cada conjunto, juzgado con tus reglas</b><small>revisión de hoy 09:00</small></div>
    <table class="tabla"><tr><th>Pieza</th><th>Gasto</th><th>Aplicaciones</th><th>Costo c/u</th><th>CTR</th><th>Juicio</th></tr>
    ${CONJ.map(c=>{const j=juicio(c);return `<tr><td class="n"><img src="muestras/${c.f}.jpg" alt="">${c.pieza}</td><td class="m">${usd(c.gasto)}</td><td class="m">${c.ev}</td><td class="m">${c.ev?usd(+(c.gasto/c.ev).toFixed(2)):'—'}</td><td class="m">${c.ctr.toString().replace('.',',')} %</td><td><span class="sem ${j[0]}"><i></i>${j[1]}</span></td></tr>`}).join('')}</table>
    <div class="acc" style="margin-top:16px"><button class="btn oro" id="anuRevisar">Revisar ahora</button><small>Primero hace un simulacro: te muestra qué haría, sin tocar nada.</small></div></div>`,
  piezas:`<p class="sub" style="margin:-6px 0 16px">Tus videos editados en Studio. «Anunciar» los carga en la campaña en pausa, copiando lo que ya funciona; vos los prendés.</p>
   <div class="piezas">${PIEZAS.map(([g,f,ya])=>`<div class="pz"><img src="muestras/${f}.jpg" alt=""><div><small>${g}_${f}</small><b>${NOM[f]}</b>
     ${ya?'<span class="ya">● en la campaña</span>':`<button class="btn chico" data-anun="${g}|${f}">${ICO.replace('<svg','<svg style="width:14px;height:14px;vertical-align:-2px;margin-right:4px"')}Anunciar</button>`}</div></div>`).join('')}</div>`,
  propuestas:`<div class="ventana ob" data-archivo="propuestas/"><div class="cab2"><b>Para tu sí</b><small>pausar es automático · mover plata, nunca</small></div>
    ${PROP.length?PROP.map(p=>`<div class="prop"><span class="ic">${p.tipo==='subir'?'↑':'Ⅱ'}</span><div class="tx"><b>${p.txt}</b><small>${p.por}</small>${p.plata?'<em>Mueve plata · necesita tu aprobación</em>':''}</div>
      <div class="bt"><button class="btn ${p.plata?'oro':'blanco'} chico" data-ok="${p.id}">Aprobar</button><button class="btn chico" data-no="${p.id}">Rechazar</button></div></div>`).join('')
     :'<p class="vacio">No hay nada para aprobar. El piloto vuelve a revisar mañana a las 09:00.</p>'}</div>`,
  actividad:`<div class="orb2"><div class="ventana ob" data-archivo="registro.log"><div class="cab2"><b>Lo que hizo</b></div>${REG.map(r=>`<div class="reg"><span>${r[0]}</span>${r[1]}</div>`).join('')}</div>
    <div class="ventana ob" data-archivo="aprendizajes.md"><div class="cab2"><b>Lo que aprendió</b><small>lo lee Studio antes de editar</small></div>
     <div class="reg"><span style="color:var(--ok)">FUNCIONA</span>Cara dentro de un celular con tarjetas (Explicador): 4 aplicaciones a USD 15.</div>
     <div class="reg"><span style="color:var(--ok)">FUNCIONA</span>Gancho con una cifra concreta en los primeros 2 segundos.</div>
     <div class="reg"><span style="color:var(--mal)">NO FUNCIONÓ</span>Tarjetas de luz para este público: mucho clic, cero aplicaciones.</div>
     <div class="acc" style="margin-top:14px"><button class="btn chico" id="anuVenta">Anotar una venta cerrada por llamada</button></div></div></div>`,
  reglas:`<div class="ventana ob" data-archivo="reglas/bootcamp.md"><div class="cab2"><b>Lo que el piloto respeta</b><small>lo armás una vez, en una entrevista</small></div>
    <div class="reglas">${[['Objetivo',REGLA.objetivo],['Evento que cuenta',REGLA.evento],['Modelo',REGLA.modelo],['Ticket',usd(REGLA.ticket),1],['Cierre en llamada',REGLA.cierre,1],['Costo máximo por aplicación',usd(REGLA.costoMax),1],['Presupuesto diario',usd(REGLA.diario)+' en '+REGLA.conjuntos+' conjuntos',1],['Techo diario',usd(REGLA.techo),1],['Países',REGLA.paises],['Pausa automática',REGLA.pausa]].map(r=>`<div class="rg"><span>${r[0]}</span><b class="${r[2]?'m':''}">${r[1]}</b></div>`).join('')}</div>
    <p style="color:var(--dim);font-size:12.5px;margin-top:14px">El costo máximo sale de tu ticket, tu cierre y tu margen. Subir presupuesto siempre necesita tu sí.</p></div>`,
  meta:`<div class="ventana ob" data-archivo="conectar_meta/"><div class="cab2"><b>Conectar Meta</b><small>una sola vez · el token no sale de tu servidor</small></div>
    <div class="pasos2">${[['Token de tu app de Meta','Usuario del sistema con permiso de anuncios',1],['Cuenta publicitaria','Consciencia MCE · USD',1],['Página e Instagram','Consciencia MCE · @conscienciamce',1],['Píxel','Eventos de aplicación recibidos hoy',1]].map((p,i)=>`<div class="ps2"><i>${i+1}</i><div>${p[0]}<small>${p[1]}</small></div><span class="ok2">● conectado</span></div>`).join('')}</div>
    <div class="acc" style="margin-top:16px"><button class="btn chico" id="anuComprobar">Comprobar conexión</button><small>Revisa cuenta activa, medio de pago, página, píxel e Instagram.</small></div></div>`};
  $('#anuRoot').innerHTML=`<div class="anu-cab"><div><span class="eyeb">Anuncios</span><h2>Tus anuncios se cargan y <em>se cuidan solos.</em></h2>
    <p class="sub" style="margin-bottom:0">El piloto carga tus videos en la campaña, los juzga con tus reglas y te propone qué pausar y qué subir. Nada mueve plata sin tu sí.</p></div></div>
   <div class="prod"><small>Producto</small><b>${REGLA.producto}</b><small>· ${REGLA.objetivo.toLowerCase()}</small></div>
   <div class="seg tabs">${[['inicio','Inicio'],['piezas','Piezas'],['propuestas','Propuestas'+(PROP.length?' · '+PROP.length:'')],['actividad','Actividad'],['reglas','Reglas'],['meta','Conectar Meta']].map(([k,n])=>`<button data-t="${k}" class="${k===tab?'on':''}">${n}</button>`).join('')}</div>
   <div>${T[tab]}</div>`;
  $$('#anuRoot .tabs button').forEach(b=>b.onclick=()=>{tab=b.dataset.t;pintar()});
  const rv=$('#anuRevisar');if(rv)rv.onclick=()=>{toast('Simulacro: pausaría 1 y propondría subir 1. Están en Propuestas.');tab='propuestas';pintar()};
  $$('[data-anun]').forEach(b=>b.onclick=()=>{const[g,f]=b.dataset.anun.split('|');anunciar(g,f)});
  $$('[data-ok]').forEach(b=>b.onclick=()=>{const p=PROP.find(x=>x.id===b.dataset.ok),c=CONJ.find(x=>x.id===p.c);
    if(p.tipo==='pausar')c.estado='pausado';REG.unshift(['ahora',(p.tipo==='pausar'?'Pausó':'Subió el presupuesto de')+' «'+c.pieza+'» con tu aprobación.']);PROP=PROP.filter(x=>x!==p);toast('Aprobado: lo aplica ahora');pintar()});
  $$('[data-no]').forEach(b=>b.onclick=()=>{PROP=PROP.filter(x=>x.id!==b.dataset.no);toast('Rechazado: no toca nada');pintar()});
  const vt=$('#anuVenta');if(vt)vt.onclick=()=>toast('Venta anotada: cuenta para el costo por venta real');
  const cp=$('#anuComprobar');if(cp)cp.onclick=()=>toast('Todo en orden: cuenta activa, pago, página, píxel e Instagram');
}
function anunciar(g,f){
  let m=$('#modalAnu');if(!m){m=document.createElement('div');m.id='modalAnu';m.className='modal';document.body.appendChild(m);m.onclick=e=>{if(e.target===m)m.classList.remove('on')}}
  m.innerHTML=`<div class="caja" style="display:block;max-width:520px;padding:28px"><button class="x" onclick="this.closest('.modal').classList.remove('on')">✕</button>
   <span class="eyeb">Anunciar · simulacro</span><h2 style="font-size:30px;margin:8px 0 6px">${NOM[f]}</h2><p style="color:var(--text-2)">Esto es lo que va a cargar. Todavía no tocó nada.</p>
   <div class="simu">${[['Pieza',g+'_'+f],['Campaña','Bootcamp · Aplicaciones'],['Conjunto nuevo',usd(REGLA.diario/REGLA.conjuntos)+' por día'],['Copia de','el conjunto que mejor rinde'],['Países',REGLA.paises],['Estado','En pausa: lo prendés vos']].map(r=>`<div><span>${r[0]}</span><b>${r[1]}</b></div>`).join('')}</div>
   <div class="acc" style="margin-top:6px"><button class="btn oro" id="anuCargar">Cargar en pausa</button><small>Podés deshacerlo.</small></div></div>`;
  m.classList.add('on');
  m.querySelector('#anuCargar').onclick=()=>{const p=PIEZAS.find(x=>x[0]===g&&x[1]===f);if(p)p[2]=true;else PIEZAS.unshift([g,f,true]);
    CONJ.push({id:'c'+Date.now(),pieza:g+'_'+f,f,gasto:0,ev:0,ctr:0,estado:'aprendiendo'});REG.unshift(['ahora','Cargó «'+g+'_'+f+'» en pausa.']);
    m.classList.remove('on');toast('Cargado en pausa. Prendelo cuando quieras.');if($('#vAnuncios').classList.contains('on'))pintar()};
}
window.anunciarPieza=anunciar;
// botón "Anunciar" junto a "Mandar a Órbita" en cada video terminado y en la Biblioteca
new MutationObserver(()=>{$$('.btnOrb').forEach(o=>{if(o.nextElementSibling&&o.nextElementSibling.classList.contains('btnAnu'))return;
  const enModal=o.closest('#modalEj');let f='basico',g='marketing_consciente';
  if(enModal){const a=enModal.querySelector('a.btn.oro');f=((a&&a.getAttribute('href')||'').match(/muestras\/([\w-]+)\.mp4/)||[])[1]||f;g=(enModal.querySelector('.info b')||{}).textContent||g}
  else{const t=(LISTA||[]).find(x=>x.id===st.actual)||{};f=t.formato||f;g=(t.nombre||g).replace(/\.[^.]+$/,'')}
  o.insertAdjacentHTML('afterend',`<button class="btn blanco btnAnu">${ICO.replace('<svg','<svg style="width:16px;height:16px;vertical-align:-3px;margin-right:6px"')}Anunciar</button>`);
  o.nextElementSibling.onclick=()=>anunciar(g,f)})}).observe(document.body,{childList:true,subtree:true});
})();

// TU EDITOR CONSCIENTE · Biblioteca, Mi marca, Pedí cambios (texto o voz), Textos para publicar e Indicaciones.
// Mismas secciones que la demo de Studio MCE (2026-12-01), pero con datos REALES del servidor. Se carga después del script de la app.
(function(){
const $$=s=>[...document.querySelectorAll(s)];
const NOM=Object.fromEntries(FORMATOS.map(f=>[f.cod,f.nom]));
const nomF=t=>NOM[t.formato]||t.formato_nombre||t.formato;
const fecha=s=>{try{return new Date(s).toLocaleDateString('es',{day:'numeric',month:'short'})}catch(e){return ''}};
const hora=s=>{try{return new Date(s).toLocaleTimeString('es',{hour:'2-digit',minute:'2-digit'})}catch(e){return ''}};
const API=(u,o={})=>fetch(u,{...o,headers:{...H(),'Content-Type':'application/json',...(o.headers||{})}});

/* ---------- estilos (paleta dorada del editor) ---------- */
const css=document.createElement('style');css.textContent=`
.navx{display:flex;flex-direction:column;gap:3px}
.navx button{display:flex;align-items:center;gap:10px;padding:9px 10px;border-radius:10px;font-size:13.5px;color:var(--hueso2);text-align:left;border:1px solid transparent;transition:.15s}
.navx button svg{width:16px;height:16px;flex:none;color:var(--oro)}
.navx button:hover{background:rgba(177,140,255,.06);color:var(--hueso)}
.navx button.on{background:rgba(177,140,255,.1);border-color:var(--linea);color:var(--hueso)}
.navx button em{margin-left:auto;font-style:normal;font-size:11px;color:var(--tenue)}
.navx button.nv{background:linear-gradient(180deg,#D9C8FF,#B18CFF);color:#120b22;font-weight:600;justify-content:center;margin-bottom:6px;border-radius:40px;box-shadow:0 6px 24px rgba(177,140,255,.22)}
.navx button.nv svg{color:#120b22}.navx button.nv.on{box-shadow:0 0 0 2px rgba(217,200,255,.35)}
.seg{display:inline-flex;gap:2px;padding:3px;border-radius:12px;background:var(--panel);border:1px solid var(--linea)}
.seg button{padding:7px 14px;border-radius:9px;font-size:13px;color:var(--hueso2)}
.seg button.on{background:var(--oro);color:#120b22;font-weight:600}
.barrax{display:flex;align-items:center;gap:12px;flex-wrap:wrap;margin:0 0 20px}
.chips{display:flex;gap:6px;flex-wrap:wrap}
.chipx{border-radius:999px;padding:5px 12px;font-size:12px;color:var(--hueso2);border:1px solid var(--linea)}
.chipx:hover{border-color:var(--oroOsc)}.chipx.on{background:var(--oro);color:#120b22;border-color:transparent;font-weight:600}
.buscar{margin-left:auto;width:220px!important;padding:8px 12px!important;font-size:13px}
.grupox{margin:0 0 28px}
.grupox header{display:flex;align-items:baseline;gap:12px;margin-bottom:12px;flex-wrap:wrap}
.grupox header b{font-family:var(--serif);font-size:18px}
.grupox header small{color:var(--tenue);font-size:12px}
.grillav{display:grid;grid-template-columns:repeat(auto-fill,minmax(132px,1fr));gap:12px}
.vcard{position:relative;cursor:pointer;border-radius:12px;overflow:hidden;background:#000;aspect-ratio:9/16;border:1px solid var(--linea);transition:.25s}
.vcard:hover{transform:translateY(-3px);border-color:var(--oroOsc)}
.vcard img{width:100%;height:100%;object-fit:cover;display:block}
.vcard .pie2{position:absolute;left:0;right:0;bottom:0;padding:26px 9px 8px;background:linear-gradient(transparent,rgba(0,0,0,.88))}
.vcard .pie2 span{display:block;font-family:var(--ancha);font-weight:800;font-size:9.5px;letter-spacing:.14em;text-transform:uppercase;color:var(--oro2)}
.vcard .pie2 small{display:block;font-size:10.5px;color:var(--hueso2)}
.vcard .v2{position:absolute;top:7px;left:7px;font-size:10px;font-weight:700;padding:2px 7px;border-radius:99px;background:rgba(0,0,0,.7);color:var(--oro2);border:1px solid var(--oroOsc)}
.vcard.va{display:flex;align-items:center;justify-content:center;flex-direction:column;gap:8px;color:var(--oro2);font-size:12px;background:var(--panel)}
.filas{display:flex;flex-direction:column;border:1px solid var(--linea);border-radius:14px;background:var(--panel);overflow:hidden}
.filax{display:grid;grid-template-columns:1fr 80px 90px auto;gap:14px;align-items:center;padding:12px 14px;border-bottom:1px solid var(--linea);font-size:13px}
.filax:last-child{border-bottom:0}
.filax .n{overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.filax .m{font-size:12px;color:var(--tenue)}
.filax.cab{font-family:var(--ancha);font-weight:800;font-size:9.5px;letter-spacing:.18em;text-transform:uppercase;color:var(--tenue)}
/* mi marca */
.marcax{display:grid;grid-template-columns:1fr 280px;gap:28px;align-items:start}
.formx{border:1px solid var(--linea);border-radius:18px;background:var(--panel);padding:24px;display:flex;flex-direction:column;gap:18px}
.campo2 label{display:block;font-family:var(--ancha);font-weight:800;font-size:10px;letter-spacing:.2em;text-transform:uppercase;color:var(--oro);margin-bottom:7px}
.campo2 small{display:block;color:var(--tenue);font-size:12px;margin-top:6px}
.tonos{display:flex;gap:6px;flex-wrap:wrap}
.tonos button{border-radius:999px;padding:6px 12px;font-size:12.5px;color:var(--hueso2);border:1px solid var(--linea)}
.tonos button.on{background:var(--oro);color:#120b22;border-color:transparent;font-weight:600}
.usox{position:sticky;top:20px;border:1px solid var(--linea);border-radius:18px;padding:20px;background:rgba(177,140,255,.04)}
.usox b{font-family:var(--serif);font-size:18px;display:block;margin-bottom:10px}
.usox li{color:var(--hueso2);font-size:13px;margin:0 0 8px 18px}
textarea.campo{min-height:70px;resize:vertical;line-height:1.5}
.idv{display:grid;gap:16px;padding:18px;border-radius:16px;border:1px solid var(--linea);background:linear-gradient(160deg,rgba(177,140,255,.07),rgba(14,11,26,.4));margin-bottom:6px}
.idvTxt b{display:block;font-size:18px;margin:6px 0 2px}.idvTxt small{color:var(--tenue);font-size:12.5px}
.idv .swx{display:flex;gap:8px;flex-wrap:wrap;align-items:center}.idv .swx button{width:30px;height:30px;border-radius:50%;border:2px solid transparent;box-shadow:inset 0 0 0 1px rgba(255,255,255,.15)}
.idv .swx button.on{border-color:var(--hueso)}.idv .swx input[type=color]{width:32px;height:32px;border:0;background:none;padding:0;cursor:pointer}
.idvPrev{--c:#B18CFF;position:relative;border-radius:14px;padding:18px 18px 14px;background:#0c0a16;border:1px solid var(--linea);overflow:hidden}
.idvPrev i{position:absolute;inset:auto -30% -60% auto;width:220px;height:220px;border-radius:50%;background:radial-gradient(closest-side,var(--c),transparent);opacity:.35}
.idvPrev b{position:relative;display:block;font-size:22px;color:#fff;line-height:1.15}.idvPrev b::after{content:"";display:block;width:44px;height:4px;border-radius:4px;background:var(--c);margin-top:10px}
.idvPrev small{position:relative;display:block;margin-top:10px;color:var(--tenue);font-size:12px}
.toast{position:fixed;left:50%;bottom:28px;transform:translateX(-50%) translateY(20px);opacity:0;padding:10px 16px;border-radius:12px;background:var(--panel2);border:1px solid var(--oroOsc);font-size:13px;transition:.3s;z-index:90;pointer-events:none}
.toast.on{opacity:1;transform:translateX(-50%)}
/* bloques bajo el video */
.cajax{margin-top:28px;border:1px solid var(--linea);border-radius:18px;background:var(--panel);padding:20px}
.cajax .cabx{display:flex;align-items:center;gap:12px;margin-bottom:6px;flex-wrap:wrap}
.cajax .cabx b{font-family:var(--serif);font-size:21px}
.cajax .cabx small{color:var(--tenue);font-size:12.5px}
.cajax .cabx .seg{margin-left:auto}
.bloque{margin-top:14px}
.bloque label{display:flex;align-items:center;font-family:var(--ancha);font-weight:800;font-size:9.5px;letter-spacing:.18em;text-transform:uppercase;color:var(--tenue);margin-bottom:6px}
.bloque label button{margin-left:auto;text-transform:none;letter-spacing:0;font-family:var(--sans);font-weight:500;font-size:12px;color:var(--oro2);padding:3px 10px;border-radius:999px;border:1px solid var(--linea)}
.bloque .txt{white-space:pre-wrap;padding:12px 14px;border-radius:12px;background:#0c0a16;border:1px solid var(--linea);font-size:13.5px;line-height:1.55;color:var(--hueso2)}
.titulos{display:flex;flex-direction:column;gap:6px}
.titulos button{display:flex;align-items:center;gap:10px;text-align:left;padding:9px 12px;border-radius:12px;background:#0c0a16;border:1px solid var(--linea);font-size:13.5px}
.titulos button:hover{border-color:var(--oroOsc)}
.titulos button i{margin-left:auto;font-style:normal;font-size:11px;color:var(--tenue)}
.caja2{position:relative;margin-top:12px}
.caja2 textarea{width:100%;min-height:92px;resize:vertical;padding:12px 60px 12px 14px;border-radius:12px;background:#0c0a16;border:1px solid var(--linea);outline:none;font-size:14px;line-height:1.5}
.caja2 textarea:focus{border-color:var(--oroOsc)}
.mic{position:absolute;right:10px;top:10px;width:40px;height:40px;border-radius:50%;display:flex;align-items:center;justify-content:center;color:var(--oro2);background:rgba(177,140,255,.08);border:1px solid var(--linea)}
.mic:hover{background:rgba(177,140,255,.16)}.mic svg{width:19px;height:19px}
.mic.on{background:#E05A47;color:#fff;border-color:transparent;animation:latido 1s infinite}
@keyframes latido{0%{box-shadow:0 0 0 0 rgba(224,90,71,.55)}100%{box-shadow:0 0 0 14px rgba(224,90,71,0)}}
.escucha{display:none;align-items:center;gap:8px;margin-top:8px;font-family:var(--ancha);font-weight:700;font-size:10px;letter-spacing:.16em;text-transform:uppercase;color:#F08A78}
.escucha.on{display:flex}
.onda{display:flex;gap:2px;align-items:center;height:14px}
.onda i{width:2px;height:100%;background:#F08A78;border-radius:2px;animation:onda .9s infinite ease-in-out}
.onda i:nth-child(2){animation-delay:.15s}.onda i:nth-child(3){animation-delay:.3s}.onda i:nth-child(4){animation-delay:.45s}
@keyframes onda{0%,100%{transform:scaleY(.3)}50%{transform:scaleY(1)}}
.rapidos{display:flex;gap:6px;flex-wrap:wrap;margin-top:12px}
.rapidos button{border-radius:999px;padding:5px 11px;font-size:12px;color:var(--hueso2);border:1px solid var(--linea)}
.rapidos button:hover{color:var(--hueso);border-color:var(--oroOsc)}
.modal .caja.grande{max-width:1000px;align-items:flex-start;max-height:92vh;overflow:auto}
.modal .caja.grande .cajax{margin-top:14px;padding:16px}
.versiones{display:flex;gap:6px;flex-wrap:wrap;margin:4px 0 6px}
.cargando{color:var(--tenue);font-size:13px;padding:8px 0}
@media(max-width:1000px){.marcax{grid-template-columns:1fr}.usox{position:static}}
`;document.head.appendChild(css);

/* ---------- utilidades ---------- */
function toast(t){let e=document.querySelector('.toast');if(!e){e=document.createElement('div');e.className='toast';document.body.appendChild(e)}e.textContent=t;e.classList.add('on');clearTimeout(e._t);e._t=setTimeout(()=>e.classList.remove('on'),2400)}
function copiar(t){(navigator.clipboard?navigator.clipboard.writeText(t):Promise.reject()).catch(()=>{const a=document.createElement('textarea');a.value=t;document.body.appendChild(a);a.select();document.execCommand('copy');a.remove()});toast('Copiado')}
const ICO={
 nuevo:'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"><path d="M12 5v14M5 12h14"/></svg>',
 bib:'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="4" width="7" height="7" rx="1.5"/><rect x="14" y="4" width="7" height="7" rx="1.5"/><rect x="3" y="14" width="7" height="7" rx="1.5"/><rect x="14" y="14" width="7" height="7" rx="1.5"/></svg>',
 marca:'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><path d="M12 3l2.6 5.6 6.1.7-4.5 4.2 1.2 6L12 16.6 6.6 19.5l1.2-6L3.3 9.3l6.1-.7z"/></svg>',
};
const MIC='<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"><rect x="9" y="3" width="6" height="11" rx="3"/><path d="M5 11a7 7 0 0 0 14 0M12 18v3"/></svg>';
const portada=id=>`/api/trabajos/${id}/portada?k=${encodeURIComponent(LL)}`;
const videoUrl=id=>`/api/trabajos/${id}/video?k=${encodeURIComponent(LL)}`;
// el video original de una cadena de versiones
const raizDe=t=>{let r=t,n=0;while(r.origen&&n++<20){const o=LISTA.find(x=>x.id===r.origen);if(!o)return {id:r.origen,nombre:r.nombre,creado:r.creado,fantasma:true};r=o}return r};

/* ---------- menú lateral ---------- */
const nav=document.createElement('nav');nav.className='navx';
nav.innerHTML=`<button data-v="vNuevo" class="nv on">${ICO.nuevo}Nuevo video</button><button data-v="vBib">${ICO.bib}Biblioteca<em id="cuentaBib"></em></button><button data-v="vMarca">${ICO.marca}Mi marca</button>`;
$('#btnNuevo').style.display='none';
$('#btnNuevo').after(nav);
const marcar=v=>$$('.navx button').forEach(b=>b.classList.toggle('on',b.dataset.v===v));
function ir(v){marcar(v);
  if(v==='vNuevo'){$('#btnNuevo').click();return}
  st.actual=null;clearTimeout(st.timer);pintarLista();mostrar(v);if(v==='vBib')pintarBib();if(v==='vMarca')pintarMarca()}
nav.querySelectorAll('button').forEach(b=>b.onclick=()=>ir(b.dataset.v));
$('#lista').addEventListener('click',()=>marcar(null),true);
$('#btnNuevo').addEventListener('click',()=>marcar('vNuevo'));
const pintarListaOrig=window.pintarLista;
window.pintarLista=pintarLista=function(){pintarListaOrig();const c=$('#cuentaBib');if(c)c.textContent=LISTA.filter(t=>t.estado==='listo').length||''};

/* ---------- vistas nuevas ---------- */
$('main').insertAdjacentHTML('beforeend',`
<section class="vista" id="vBib"><span class="eyeb">Biblioteca</span><h2>Todo lo que <em>creaste.</em></h2>
 <p class="sub">Tus videos terminados con todas sus versiones juntas, y lo que subiste sin editar para usarlo de nuevo.</p>
 <div class="barrax"><div class="seg" id="bibTabs"><button data-t="videos" class="on">Videos</button><button data-t="brutos">Brutos</button></div>
  <input class="campo buscar" id="bibBuscar" placeholder="Buscar…"></div>
 <div id="bibCuerpo"></div></section>
<section class="vista" id="vMarca"><span class="eyeb">Mi marca</span><h2>Tu esencia, <em>una sola vez.</em></h2>
 <p class="sub">Contale a la IA quién sos y cómo hablás. Lo usa en cada video que edites y en los textos para publicar, así todo suena a vos.</p>
 <div id="marcaCuerpo"><div class="cargando">Cargando…</div></div></section>`);

/* ---------- BIBLIOTECA ---------- */
let bibTab='videos', bibFiltro='todos';
$$('#bibTabs button').forEach(b=>b.onclick=()=>{bibTab=b.dataset.t;$$('#bibTabs button').forEach(x=>x.classList.toggle('on',x===b));pintarBib()});
$('#bibBuscar').oninput=()=>pintarBib();
function grupos(){
  const G={};
  LISTA.forEach(t=>{const r=raizDe(t);(G[r.id]=G[r.id]||{raiz:r,v:[]}).v.push(t)});
  return Object.values(G).map(g=>({...g,v:g.v.sort((a,b)=>a.creado<b.creado?-1:1)})).sort((a,b)=>a.raiz.creado<b.raiz.creado?1:-1);
}
function pintarBib(){
  const q=$('#bibBuscar').value.trim().toLowerCase(), c=$('#bibCuerpo');
  if(bibTab==='videos'){
    const gs0=grupos().map(g=>({...g,v:g.v.filter(t=>['listo','trabajando','en cola'].includes(t.estado))})).filter(g=>g.v.length);
    const usados=['todos',...FORMATOS.map(f=>f.cod).filter(f=>gs0.some(g=>g.v.some(t=>t.formato===f)))];
    const gs=gs0.filter(g=>!q||g.raiz.nombre.toLowerCase().includes(q)).map(g=>({...g,v:g.v.filter(t=>bibFiltro==='todos'||t.formato===bibFiltro)})).filter(g=>g.v.length);
    c.innerHTML=(gs0.length?`<div class="chips" style="margin:-6px 0 22px">${usados.map(f=>`<button class="chipx ${f===bibFiltro?'on':''}" data-f="${f}">${f==='todos'?'Todos':NOM[f]||f}</button>`).join('')}</div>`:'')+
     (gs.length?gs.map(g=>{const listos=g.v.filter(t=>t.estado==='listo').length;
      return `<div class="grupox"><header><b>${esc(g.raiz.nombre.replace(/\.[^.]+$/,''))}</b><small>${listos} ${listos===1?'versión':'versiones'}${g.v[0].duracion?' · '+g.v[0].duracion+' s':''} · ${fecha(g.raiz.creado)}</small></header>
      <div class="grillav">${g.v.map(t=>t.estado!=='listo'?`<div class="vcard va" data-id="${t.id}"><span class="ps va" style="display:inline-flex"><i></i></span>${esc(nomF(t))}<small style="color:var(--tenue)">${t.estado==='en cola'?'en espera':'editando…'}</small></div>`
        :`<div class="vcard" data-g="${g.raiz.id}" data-id="${t.id}"><img src="${portada(t.id)}" alt="" loading="lazy">${(t.version||1)>1?`<span class="v2">v${t.version}</span>`:''}<div class="pie2"><span>${esc(nomF(t))}</span><small>${fecha(t.creado)} · ${hora(t.creado)}</small></div></div>`).join('')}</div></div>`}).join('')
      :`<div class="vacio">${gs0.length?'No hay videos con ese filtro.':'Todavía no terminaste ningún video. Subí el primero desde «Nuevo video».'}</div>`);
    c.querySelectorAll('.chipx').forEach(b=>b.onclick=()=>{bibFiltro=b.dataset.f;pintarBib()});
    c.querySelectorAll('.vcard').forEach(v=>v.onclick=()=>v.dataset.g?verVersion(v.dataset.g,v.dataset.id):(marcar(null),abrir(v.dataset.id)));
  } else {
    const bs=grupos().filter(g=>!g.raiz.fantasma&&(!q||g.raiz.nombre.toLowerCase().includes(q)));
    c.innerHTML=bs.length?`<div class="filas"><div class="filax cab"><span>Archivo</span><span>Subido</span><span>Ediciones</span><span></span></div>`+
     bs.map(g=>{const base=g.v.find(t=>t.estado==='listo');return `<div class="filax"><span class="n">🎬 ${esc(g.raiz.nombre)}</span><span class="m">${fecha(g.raiz.creado)}</span><span class="m">${g.v.filter(t=>t.estado==='listo').length} lista(s)</span>
       ${base?`<button class="btn chico" data-id="${base.id}">Editar con otro estilo</button>`:`<span class="m">${etiqueta(g.raiz)}</span>`}</div>`}).join('')+`</div>
     <p style="color:var(--tenue);font-size:12.5px;margin-top:14px">Lo que subís queda guardado: podés editarlo con otro estilo sin volver a subirlo (usa el mismo corte que aprobaste).</p>`
     :'<div class="vacio">Todavía no subiste ningún video.</div>';
    c.querySelectorAll('.filax .btn').forEach(b=>b.onclick=async()=>{marcar(null);await abrir(b.dataset.id);const o=document.querySelector('#tCuerpo .otro');if(o)o.scrollIntoView({behavior:'smooth'})});
  }
}
function verVersion(g,id){
  const G=grupos().find(x=>x.raiz.id===g), t=LISTA.find(x=>x.id===id); let m=$('#modalEj');
  if(!m){m=document.createElement('div');m.id='modalEj';m.className='modal';document.body.appendChild(m);m.onclick=e=>{if(e.target===m)cerrarEj()}}
  const vs=G.v.filter(x=>x.estado==='listo');
  m.innerHTML=`<div class="caja grande"><button class="x" onclick="cerrarEj()">✕</button>
   <video src="${videoUrl(id)}" poster="${portada(id)}" autoplay playsinline controls></video>
   <div class="info" style="flex:1;min-width:0"><span class="cod">${fecha(t.creado)}${t.duracion?' · '+t.duracion+' s':''}${(t.version||1)>1?' · versión '+t.version:''}</span><b>${esc(G.raiz.nombre.replace(/\.[^.]+$/,''))}</b>
    <div class="versiones">${vs.map(v=>`<button class="chipx ${v.id===id?'on':''}" data-id="${v.id}">${esc(nomF(v))}${(v.version||1)>1?' v'+v.version:''}</button>`).join('')}</div>
    ${t.indicaciones?`<p style="font-size:12.5px;color:var(--tenue)">Pedido: ${esc(t.indicaciones)}</p>`:''}
    <a class="btn oro" href="${videoUrl(id)}&bajar=1" style="text-align:center;text-decoration:none">⬇ Descargar ${esc(nomF(t))}</a>
    <button class="btn" data-abrir="${id}">Abrir este video</button>
    ${cambiosHTML()}${publicarHTML()}</div></div>`;
  m.querySelectorAll('.versiones .chipx').forEach(b=>b.onclick=()=>verVersion(g,b.dataset.id));
  m.querySelector('[data-abrir]').onclick=()=>{cerrarEj();marcar(null);abrir(id)};
  armarCambios(m.querySelector('.caja'),id);armarPublicar(m.querySelector('.caja'),id);m.classList.add('on');
}

/* ---------- MI MARCA ---------- */
const TONOS=['Cercano','Directo','Inspirador','Profesional','Espiritual','Divertido','Sereno'];
async function pintarMarca(){
  let m={};try{m=await (await API('/api/marca')).json()}catch(e){}
  const tonos=(m.tonos||'').split(',').map(x=>x.trim()).filter(Boolean);
  const COLS=['#B18CFF','#3FCF8E','#E8B04B','#E07A5F','#4FA3E0','#F2A0B8','#F4F1FF','#111111'];
  const col=/^#[0-9a-f]{6}$/i.test(m.color||'')?m.color:'#B18CFF', letra=m.letra||'serif';
  $('#marcaCuerpo').innerHTML=`<div class="marcax"><div class="formx">
   <div class="idv"><div class="idvTxt"><span class="eyeb">Identidad visual</span><b>Tus colores y tu letra</b><small>Carruseles e historias salen así, sin tener que elegirlo cada vez.</small></div>
    <div class="campo2"><label>Color de tu marca</label><div class="swx" id="mCols">${COLS.map(c=>`<button style="background:${c}" data-c="${c}" class="${c.toLowerCase()===col.toLowerCase()?'on':''}" title="${c}"></button>`).join('')}<input type="color" id="mColor" value="${col}" title="Otro color"></div></div>
    <div class="campo2"><label>Letra de títulos</label><div class="tonos" id="mLetra"><button data-l="serif" class="${letra==='serif'?'on':''}" style="font-family:'Playfair Display';font-weight:700">Elegante</button><button data-l="moderna" class="${letra==='moderna'?'on':''}" style="font-family:'Montserrat';font-weight:800">Moderna</button></div></div>
    <div class="campo2"><label>Tu usuario</label><input class="campo" id="mUsuario" maxlength="40" value="${esc(m.usuario||'')}" placeholder="@tuusuario"><small>Va en tus carruseles y en la última historia.</small></div>
    <div class="idvPrev" id="mPrev"><i></i><b>Así se ven tus títulos</b><small>${esc(m.usuario||'@tuusuario')}</small></div>
   </div>
   <div class="campo2"><label>Tu nombre o el de tu marca</label><input class="campo" id="mNombre" maxlength="80" value="${esc(m.nombre||'')}" placeholder="Ej.: Alex Morales · Sinapsis"></div>
   <div class="campo2"><label>A quién le hablás</label><input class="campo" id="mPublico" maxlength="300" value="${esc(m.publico||'')}" placeholder="Ej.: creadores que quieren mostrarse tal como son"></div>
   <div class="campo2"><label>Tono de voz</label><div class="tonos" id="mTonos">${TONOS.map(x=>`<button class="${tonos.includes(x)?'on':''}">${x}</button>`).join('')}</div><small>Lo usa la IA para títulos, ganchos y textos para publicar.</small></div>
   <div class="campo2"><label>Palabras que siempre usás</label><input class="campo" id="mSiempre" maxlength="300" value="${esc(m.siempre||'')}" placeholder="Ej.: autenticidad, propósito, crear"></div>
   <div class="campo2"><label>Palabras que nunca usás</label><input class="campo" id="mNunca" maxlength="300" value="${esc(m.nunca||'')}" placeholder="Ej.: gurú, fórmula mágica, hacete rico"></div>
   <div class="campo2"><label>Tu frase de cierre</label><input class="campo" id="mFirma" maxlength="140" value="${esc(m.firma||'')}" placeholder="Ej.: Creá desde lo que sos."><small>La suma al final de tus textos para publicar.</small></div>
   <div class="campo2"><label>Otras frases tuyas <small style="display:inline;margin:0;text-transform:none;letter-spacing:0;font-family:var(--sans);font-weight:400">(opcional, una por línea)</small></label><textarea class="campo" id="mFrases" maxlength="600" placeholder="Frases que decís siempre y te representan">${esc(m.frases||'')}</textarea></div>
   <div class="acc" style="margin-top:4px"><button class="btn oro" id="mGuardar">Guardar mi marca</button><small>Se aplica a los próximos videos y textos.</small></div>
  </div>
  <div class="usox"><b>Dónde se usa</b><ul>
   <li>En los <b style="display:inline;font-family:var(--sans);font-size:13px">títulos y ganchos</b> que escribe la IA al editar.</li>
   <li>En las <b style="display:inline;font-family:var(--sans);font-size:13px">imágenes y escenas</b> que elige para tus estilos.</li>
   <li>En los <b style="display:inline;font-family:var(--sans);font-size:13px">textos para publicar</b> de cada video terminado.</li></ul>
   <p style="color:var(--tenue);font-size:12px;margin-top:10px">Vos ponés lo auténtico; la IA se encarga de optimizar el proceso.</p></div></div>`;
  $$('#mTonos button').forEach(b=>b.onclick=()=>b.classList.toggle('on'));
  let mCol=col, mLet=letra;
  const prev=()=>{const p=$('#mPrev');p.style.setProperty('--c',mCol);p.querySelector('b').style.fontFamily=mLet==='serif'?"'Playfair Display'":"'Montserrat'";p.querySelector('b').style.fontWeight=mLet==='serif'?700:800;p.querySelector('small').textContent=$('#mUsuario').value||'@tuusuario'};
  $$('#mCols button').forEach(b=>b.onclick=()=>{mCol=b.dataset.c;$('#mColor').value=mCol;$$('#mCols button').forEach(x=>x.classList.toggle('on',x===b));prev()});
  $('#mColor').oninput=e=>{mCol=e.target.value;$$('#mCols button').forEach(x=>x.classList.remove('on'));prev()};
  $$('#mLetra button').forEach(b=>b.onclick=()=>{mLet=b.dataset.l;$$('#mLetra button').forEach(x=>x.classList.toggle('on',x===b));prev()});
  $('#mUsuario').oninput=prev; prev();
  $('#mGuardar').onclick=async()=>{const b=$('#mGuardar');b.disabled=true;
    const r=await API('/api/marca',{method:'POST',body:JSON.stringify({nombre:$('#mNombre').value,publico:$('#mPublico').value,tonos:$$('#mTonos button.on').map(b=>b.textContent).join(', '),
      siempre:$('#mSiempre').value,nunca:$('#mNunca').value,firma:$('#mFirma').value,frases:$('#mFrases').value,color:mCol,letra:mLet,usuario:$('#mUsuario').value})}).catch(()=>null);
    b.disabled=false;if(r&&r.ok)window.dispatchEvent(new Event('marca-guardada'));toast(r&&r.ok?'Marca guardada: la usamos en tus próximos videos, carruseles e historias':'No se pudo guardar. Probá de nuevo.')};
}

/* ---------- TEXTOS PARA PUBLICAR ---------- */
function publicarHTML(){return `<div class="cajax pub"><div class="cabx"><b>Textos para publicar</b>
  <div class="seg"><button data-r="instagram">Instagram</button><button data-r="tiktok">TikTok</button><button data-r="youtube">YouTube</button></div></div>
  <small style="color:var(--tenue);font-size:12.5px">Los escribe la IA con lo que dijiste en el video y tu marca.</small><div class="pubCuerpo"></div></div>`}
function armarPublicar(raiz,id){
  let red='instagram';
  const pinta=async otra=>{
    raiz.querySelectorAll('.pub .seg button').forEach(b=>b.classList.toggle('on',b.dataset.r===red));
    const cu=raiz.querySelector('.pubCuerpo');cu.innerHTML='<div class="cargando">✍ Escribiendo los textos…</div>';
    let t={};try{const r=await API(`/api/trabajos/${id}/textos`,{method:'POST',body:JSON.stringify({red,otra:!!otra})});t=await r.json();if(!r.ok)throw t}
    catch(e){cu.innerHTML=`<div class="aviso error" style="margin-top:12px">${esc((e&&e.error)||'No pude escribirlos ahora.')}</div><button class="btn chico" style="margin-top:10px" data-c="re">Probar de nuevo</button>`;cu.querySelector('[data-c=re]').onclick=()=>pinta();return}
    cu.innerHTML=`
     <div class="bloque"><label>${red==='youtube'?'Título y descripción':'Descripción'}<button data-c="d">Copiar</button></label><div class="txt">${esc(t.descripcion)}</div></div>
     <div class="bloque"><label>${red==='youtube'?'Etiquetas':'Hashtags'}<button data-c="h">Copiar</button></label><div class="txt" style="font-size:12.5px">${esc(t.hashtags)}</div></div>
     <div class="bloque"><label>Títulos alternativos para la portada</label><div class="titulos">${(t.titulos||[]).map(x=>`<button data-t="${esc(x)}">${esc(x)}<i>copiar</i></button>`).join('')}</div></div>
     <div style="margin-top:14px"><button class="btn chico" data-c="otra">↻ Escribir otra versión</button></div>`;
    cu.querySelector('[data-c=d]').onclick=()=>copiar(t.descripcion);cu.querySelector('[data-c=h]').onclick=()=>copiar(t.hashtags);
    cu.querySelectorAll('.titulos button').forEach(b=>b.onclick=()=>copiar(b.dataset.t));
    cu.querySelector('[data-c=otra]').onclick=()=>pinta(true)};
  raiz.querySelectorAll('.pub .seg button').forEach(b=>b.onclick=()=>{red=b.dataset.r;pinta()});pinta();
}

/* ---------- PEDÍ CAMBIOS (texto o voz) ---------- */
function cambiosHTML(){return `<div class="cajax cam"><div class="cabx"><b>Pedí cambios</b><small>Escribilo o dictalo con tu voz. Sale una versión nueva y esta queda guardada.</small></div>
 <div class="caja2"><textarea class="pedido" maxlength="1200" placeholder="Ej.: cambiá el título por algo más cercano, poné una imagen cuando hablo de mi familia y que las escenas sean más cálidas."></textarea>
  <button class="mic" title="Dictar con tu voz">${MIC}</button></div>
 <div class="escucha"><span class="onda"><i></i><i></i><i></i><i></i></span>Escuchando… tocá de nuevo para terminar</div>
 <div class="rapidos">${['Cambiá el título','Otras imágenes','Imágenes más cálidas','Resaltá otras palabras','Título más corto'].map(x=>`<button>${x}</button>`).join('')}</div>
 <div class="acc"><button class="btn oro env">Pedir nueva versión</button><small class="notaC">Tarda lo mismo que la edición de este estilo.</small></div></div>`}
function armarMic(raiz){
  const ta=raiz.querySelector('.pedido'), mic=raiz.querySelector('.mic'), esc2=raiz.querySelector('.escucha');
  raiz.querySelectorAll('.rapidos button').forEach(b=>b.onclick=()=>{ta.value=(ta.value.trim()?ta.value.trim().replace(/\.?$/,'. '):'')+b.textContent+'.';ta.focus()});
  let rec=null;
  const parar=()=>{mic.classList.remove('on');esc2.classList.remove('on');if(rec){try{rec.stop()}catch(e){}rec=null}};
  mic.onclick=()=>{
    if(mic.classList.contains('on'))return parar();
    const SR=window.SpeechRecognition||window.webkitSpeechRecognition;
    if(!SR)return toast('Este navegador no deja dictar. Usá Chrome o escribilo.');
    const base=ta.value.trim()?ta.value.trim()+' ':'';
    try{rec=new SR();rec.lang='es-AR';rec.interimResults=true;rec.continuous=true;
      rec.onresult=e=>{ta.value=base+[...e.results].map(r=>r[0].transcript).join(' ')};
      rec.onerror=e=>{parar();if(e.error==='not-allowed')toast('Dale permiso al micrófono para dictar.')};
      rec.onend=()=>parar();rec.start();mic.classList.add('on');esc2.classList.add('on')}catch(e){parar();toast('No pude usar el micrófono.')}};
  return {ta,parar};
}
function armarCambios(raiz,id){
  const {ta,parar}=armarMic(raiz.querySelector('.cam'));
  raiz.querySelector('.cam .env').onclick=async()=>{
    if(!ta.value.trim()){toast('Escribí o dictá qué querés cambiar');ta.focus();return}
    parar();const b=raiz.querySelector('.cam .env');b.disabled=true;b.textContent='Enviando…';
    const r=await API(`/api/trabajos/${id}/cambios`,{method:'POST',body:JSON.stringify({pedido:ta.value})}).catch(()=>null);
    const j=r?await r.json().catch(()=>({})):{};
    if(!r||!r.ok){b.disabled=false;b.textContent='Pedir nueva versión';toast(j.error||'No se pudo. Probá de nuevo.');return}
    toast('Pedido enviado: armando la versión '+(j.version||2));cerrarEj();marcar(null);await cargar();abrir(j.id)};
}

/* ---------- NUEVO VIDEO: indicaciones escritas o dictadas ---------- */
(()=>{const ancla=$('#chkRev'), w=document.createElement('div');
  w.innerHTML=`<h4 class="paso" style="margin-top:28px">Indicaciones para la edición <small class="opc">(opcional)</small></h4>
  <div class="cam" id="indNuevo"><div class="caja2" style="margin-top:0"><textarea class="pedido" id="fInd" maxlength="1200" placeholder="Contale a la IA qué querés: «resaltá cuando hablo de mi propósito», «imágenes cálidas y naturales», «un título cercano»… o tocá el micrófono y decilo."></textarea>
  <button class="mic" title="Dictar con tu voz">${MIC}</button></div>
  <div class="escucha"><span class="onda"><i></i><i></i><i></i><i></i></span>Escuchando… tocá de nuevo para terminar</div>
  <div class="rapidos">${['Imágenes cálidas','Resaltá las cifras','Título cercano','Escenas naturales, nada exagerado'].map(x=>`<button>${x}</button>`).join('')}</div></div>`;
  ancla.closest('label').before(w);armarMic($('#indNuevo'));
  // el pedido viaja con la subida (parámetro "indicaciones")
  const XO=XMLHttpRequest.prototype.open;
  XMLHttpRequest.prototype.open=function(m,u,...r){if(String(u).startsWith('/api/subir?')){const v=($('#fInd')||{}).value||'';if(v.trim())u+='&indicaciones='+encodeURIComponent(v.trim().slice(0,1200))}return XO.call(this,m,u,...r)};
  const reiniciarOrig=window.reiniciar;window.reiniciar=reiniciar=function(){reiniciarOrig();if($('#fInd'))$('#fInd').value=''};
})();

/* ---------- video terminado: Pedí cambios + Textos para publicar ---------- */
const abrirOrig=window.abrir;
window.abrir=abrir=async function(id){await abrirOrig(id);
  const t=LISTA.find(x=>x.id===id);
  if(st.actual===id&&st.mostrado==='listo'&&!document.querySelector('#tCuerpo .pub')){
    const otro=document.querySelector('#tCuerpo .otro'), w=document.createElement('div');
    w.innerHTML=(t&&t.indicaciones?`<p style="margin-top:18px;font-size:12.5px;color:var(--tenue)">Indicaciones de esta versión: ${esc(t.indicaciones)}</p>`:'')+cambiosHTML()+publicarHTML();
    [...w.children].forEach(n=>otro?otro.before(n):$('#tCuerpo').appendChild(n));
    armarCambios($('#tCuerpo'),id);armarPublicar($('#tCuerpo'),id)}};
})();

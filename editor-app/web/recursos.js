// TU EDITOR CONSCIENTE · Mis fotos y videos (2026-12-10). La persona sube SUS fotos y videos (separados en álbumes),
// la IA mira cada uno una vez y escribe qué se ve, y al editar elige de acá qué va en cada momento.
// Se carga después de carruseles.js.
(function(){
const $$=s=>[...document.querySelectorAll(s)];
const API=(u,o={})=>fetch(u,{...o,headers:{...H(),'Content-Type':'application/json',...(o.headers||{})}});
const toast=t=>{let e=document.querySelector('.toast');if(!e){e=document.createElement('div');e.className='toast';document.body.appendChild(e)}e.textContent=t;e.classList.add('on');clearTimeout(e._t);e._t=setTimeout(()=>e.classList.remove('on'),2800)};
const mini=id=>window.URL_FOTO?window.URL_FOTO(id,1):`/api/recursos/${id}/archivo?mini=1&k=${encodeURIComponent(LL)}`;
const archivo=id=>window.URL_FOTO?window.URL_FOTO(id):`/api/recursos/${id}/archivo?k=${encodeURIComponent(LL)}`;
const FOTO=/\.(jpe?g|png|webp|heic|heif)$/i, VIDEO=/\.(mp4|mov|m4v|webm)$/i;
let R={items:[],albumes:[],estilos:['basico','basico-fotos','cine','cine-fotos'],ocupado:0,tope:1};
let filtroAlbum='*', filtroTipo='todo', subiendo=false, sondeo=null;

const css=document.createElement('style');css.textContent=`
.recSube{display:grid;grid-template-columns:1fr 1fr;gap:12px;margin:0 0 14px}
.recSube .drop{padding:22px}
.recSube .drop b{font-size:16px}
.recAlb{display:flex;gap:10px;align-items:center;flex-wrap:wrap;margin:0 0 22px}
.recAlb label{font-family:var(--ancha);font-size:10px;letter-spacing:.2em;text-transform:uppercase;color:var(--oro)}
.recAlb input{width:220px!important;padding:8px 12px!important;font-size:13px}
.recEstado{font-size:12.5px;color:var(--tenue);margin:-6px 0 18px;min-height:18px}
.recGrid{display:grid;grid-template-columns:repeat(auto-fill,minmax(170px,1fr));gap:14px}
.rc{border:1px solid var(--linea);border-radius:14px;overflow:hidden;background:var(--panel);display:flex;flex-direction:column}
.rc .im{position:relative;aspect-ratio:1;background:#000;cursor:pointer}
.rc .im img{width:100%;height:100%;object-fit:cover;display:block}
.rc .im .tp{position:absolute;left:7px;top:7px;font-size:10.5px;font-weight:600;padding:2px 8px;border-radius:99px;background:rgba(0,0,0,.7);color:var(--oro2)}
.rc .im .x{position:absolute;right:6px;top:6px;width:26px;height:26px;border-radius:50%;background:rgba(0,0,0,.7);color:var(--hueso2);font-size:13px;opacity:0;transition:.2s}
.rc:hover .im .x{opacity:1}
.rc .im .proc{position:absolute;inset:0;display:flex;align-items:center;justify-content:center;flex-direction:column;gap:8px;background:rgba(5,4,10,.7);font-size:12px;color:var(--oro2);text-align:center;padding:10px}
.rc .et{padding:9px 10px 10px;font-size:12px;line-height:1.45;color:var(--hueso2);cursor:text;flex:1}
.rc .et:hover{background:rgba(177,140,255,.05)}
.rc .et.vacia{color:var(--mal)}
.rc .et small{display:block;color:var(--tenue);font-size:10.5px;margin-top:4px}
.rc textarea{width:100%;min-height:80px;border:0;outline:none;background:#0c0a16;padding:9px 10px;font-size:12px;line-height:1.45;resize:vertical}
.recUsa{margin-top:22px;border:1px solid var(--linea);border-radius:16px;padding:16px;background:var(--panel)}
.recUsa .fila{display:flex;align-items:center;gap:10px;flex-wrap:wrap}
.recUsa b{font-family:var(--serif);font-size:17px}
.recUsa small{color:var(--tenue);font-size:12.5px;display:block;margin-top:6px}
.recUsa select{background:#0c0a16;border:1px solid var(--linea);border-radius:10px;padding:8px 10px;color:var(--hueso);margin-left:auto}
.usados{display:flex;gap:8px;flex-wrap:wrap;margin-top:10px}
.usados div{width:74px;text-align:center;font-size:10.5px;color:var(--tenue)}
.usados img{width:74px;height:74px;object-fit:cover;border-radius:10px;border:1px solid var(--linea);display:block;margin-bottom:3px}
.verRec video,.verRec img{max-height:72vh;max-width:min(90vw,900px);border-radius:14px;background:#000}
@media(max-width:700px){.recSube{grid-template-columns:1fr}}
`;document.head.appendChild(css);

/* ---------- menú ---------- */
const ICO='<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="5" width="18" height="14" rx="2"/><circle cx="9" cy="10" r="1.8"/><path d="M21 16l-5-5-8 8"/></svg>';
const nav=document.querySelector('.navx');
const bt=document.createElement('button');bt.dataset.v='vRec';bt.innerHTML=ICO+'Mis fotos y videos<em id="cuentaRec"></em>';
nav.querySelector('[data-v=vBib]').after(bt);
bt.onclick=()=>{$$('.navx button').forEach(b=>b.classList.toggle('on',b===bt));st.actual=null;clearTimeout(st.timer);pintarLista();mostrar('vRec');cargarRec()};

$('main').insertAdjacentHTML('beforeend',`
<section class="vista" id="vRec"><span class="eyeb">Mis fotos y videos</span><h2>Tu vida real, <em>en tus videos.</em></h2>
 <p class="sub">Subí tus fotos y videos (de un viaje, de tu trabajo, de tu día). La IA mira cada uno y anota qué se ve. Cuando editás, elige el que encaja con lo que estás diciendo y lo pone en ese momento.</p>
 <div class="recAlb"><label>Álbum</label><input class="campo" id="recAlbum" list="recAlbumes" maxlength="40" placeholder="Ej.: Egipto"><datalist id="recAlbumes"></datalist>
  <small style="color:var(--tenue);font-size:12px">Lo que subas ahora va a este álbum. Así después elegís usar solo las de Egipto, por ejemplo.</small></div>
 <div class="recSube">
  <div class="drop" data-t="foto"><div style="font-size:26px">📷</div><b>Subir fotos</b><small>Arrastralas o hacé clic · .jpg .png .heic · varias a la vez</small></div>
  <div class="drop" data-t="video"><div style="font-size:26px">🎞</div><b>Subir videos</b><small>Arrastralos o hacé clic · .mp4 .mov · se usan 2-4 s de cada uno</small></div>
 </div>
 <input type="file" id="recFotos" accept="image/*,.heic,.heif" multiple hidden><input type="file" id="recVideos" accept="video/*" multiple hidden>
 <div class="barra" id="recBarra"><i></i></div><div class="recEstado" id="recEstado"></div>
 <div class="barrax"><div class="seg" id="recTipo"><button data-t="todo" class="on">Todo</button><button data-t="foto">Fotos</button><button data-t="video">Videos</button></div>
  <div class="chips" id="recAlbFiltro"></div></div>
 <div id="recCuerpo"></div></section>`);

/* ---------- subir (de a un archivo, en fila) ---------- */
const sube=t=>document.getElementById(t==='foto'?'recFotos':'recVideos');
$$('#vRec .recSube .drop').forEach(d=>{
  d.onclick=()=>sube(d.dataset.t).click();
  d.ondragover=e=>{e.preventDefault();d.classList.add('sobre')};
  d.ondragleave=()=>d.classList.remove('sobre');
  d.ondrop=e=>{e.preventDefault();d.classList.remove('sobre');subir([...e.dataTransfer.files])};
});
$('#recFotos').onchange=e=>{subir([...e.target.files]);e.target.value=''};
$('#recVideos').onchange=e=>{subir([...e.target.files]);e.target.value=''};
function unArchivo(f,album,cb){return new Promise(res=>{
  const x=new XMLHttpRequest();x.open('POST','/api/recursos/subir?'+new URLSearchParams({nombre:f.name,album}));
  x.setRequestHeader('Authorization','Bearer '+LL);
  x.upload.onprogress=e=>{if(e.lengthComputable)cb(e.loaded/e.total)};
  x.onload=()=>{let j={};try{j=JSON.parse(x.responseText)}catch(e){}res(x.status===200?{ok:1}:{error:j.error||'No se pudo subir «'+f.name+'».'})};
  x.onerror=()=>res({error:'Se cortó la conexión con «'+f.name+'».'});x.send(f)})}
async function subir(fs){
  if(subiendo)return toast('Esperá que termine la subida anterior');
  fs=fs.filter(f=>FOTO.test(f.name)||VIDEO.test(f.name));
  if(!fs.length)return toast('Elegí fotos (.jpg, .png, .heic) o videos (.mp4, .mov)');
  const album=$('#recAlbum').value.trim();
  if(!album&&!confirm('No elegiste álbum. ¿Subirlas sin álbum?')){$('#recAlbum').focus();return}
  subiendo=true;$('#recBarra').style.display='block';const errs=[];let total=fs.reduce((a,f)=>a+f.size,0),hecho=0;
  for(let i=0;i<fs.length;i++){const f=fs[i];
    $('#recEstado').textContent=`Subiendo ${i+1} de ${fs.length}: ${f.name}`;
    const r=await unArchivo(f,album,p=>{$('#recBarra i').style.width=((hecho+f.size*p)/total*100)+'%'});
    hecho+=f.size;if(r.error)errs.push(r.error);
    if(i%5===4)cargarRec(true)}
  subiendo=false;$('#recBarra').style.display='none';$('#recBarra i').style.width=0;
  $('#recEstado').textContent=errs.length?`Subidos ${fs.length-errs.length} de ${fs.length}. ${errs.slice(0,3).join(' ')}`:`Listo: ${fs.length} archivo(s) subidos. La IA los está mirando para describirlos.`;
  if(album)filtroAlbum=album;cargarRec();
}

/* ---------- lista ---------- */
async function cargarRec(sinPintar){
  try{const r=await API('/api/recursos');if(!r.ok)return;R=await r.json()}catch(e){return}
  const c=$('#cuentaRec');if(c)c.textContent=R.items.length||'';
  $('#recAlbumes').innerHTML=R.albumes.map(a=>`<option value="${esc(a)}">`).join('');
  if(!sinPintar&&$('#vRec').classList.contains('on'))pintarRec();
  pintarSelector();
  clearTimeout(sondeo);
  if(R.items.some(x=>x.estado==='procesando'||x.estado==='etiquetando'))sondeo=setTimeout(()=>cargarRec(),5000);
}
$$('#recTipo button').forEach(b=>b.onclick=()=>{filtroTipo=b.dataset.t;$$('#recTipo button').forEach(x=>x.classList.toggle('on',x===b));pintarRec()});
function pintarRec(){
  if(filtroAlbum!=='*'&&filtroAlbum!==''&&!R.albumes.includes(filtroAlbum))filtroAlbum='*';
  const sinAlb=R.items.some(x=>!x.album);
  $('#recAlbFiltro').innerHTML=[['*','Todos los álbumes'],...R.albumes.map(a=>[a,a]),...(sinAlb?[['','Sin álbum']]:[])]
    .map(([v,n])=>`<button class="chipx ${filtroAlbum===v?'on':''}" data-a="${esc(v)}">${esc(n)} <span style="opacity:.6">${R.items.filter(x=>v==='*'||(x.album||'')===v).length}</span></button>`).join('');
  $$('#recAlbFiltro .chipx').forEach(b=>b.onclick=()=>{filtroAlbum=b.dataset.a;if(filtroAlbum!=='*'&&filtroAlbum)$('#recAlbum').value=filtroAlbum;pintarRec()});
  const vs=R.items.filter(x=>(filtroAlbum==='*'||(x.album||'')===filtroAlbum)&&(filtroTipo==='todo'||x.tipo===filtroTipo));
  const mb=(R.ocupado/1048576).toFixed(0), tope=(R.tope/1073741824).toFixed(0);
  $('#recCuerpo').innerHTML=vs.length?`<div class="recGrid">${vs.map(tarjeta).join('')}</div>
    <p style="color:var(--tenue);font-size:12px;margin-top:16px">Tocá la descripción para corregirla: la IA elige con lo que dice ahí. Usás ${mb} MB de ${tope} GB.</p>`
    :`<div class="vacio">${R.items.length?'No hay nada con ese filtro.':'Todavía no subiste fotos ni videos. Elegí un álbum y subí los primeros.'}</div>`;
  $$('#recCuerpo .rc').forEach(armar);
}
function tarjeta(x){
  const proc=x.estado==='procesando'?'Preparando…':x.estado==='etiquetando'?'La IA la está mirando…':x.estado==='error'?'No se pudo procesar':'';
  return `<div class="rc" data-id="${x.id}"><div class="im">${x.estado==='procesando'?'':`<img src="${mini(x.id)}" alt="" loading="lazy">`}
    <span class="tp">${x.tipo==='video'?'🎞 '+(x.dur?Math.round(x.dur)+' s':'video'):'📷 foto'}</span><button class="x" title="Borrar">✕</button>
    ${proc?`<div class="proc">${x.estado!=='error'?'<span class="ps va" style="display:inline-flex"><i></i></span>':''}${proc}</div>`:''}</div>
   <div class="et ${x.estado==='listo'&&!x.etiqueta?'vacia':''}">${x.estado==='listo'?(x.etiqueta?esc(x.etiqueta):'Sin descripción: escribila para que la IA la pueda usar'):esc(x.nombre)}
    <small>${esc(x.album||'sin álbum')}</small></div></div>`;
}
function armar(el){
  const id=el.dataset.id, x=R.items.find(i=>i.id===id);
  el.querySelector('.x').onclick=async e=>{e.stopPropagation();if(!confirm('¿Borrar este archivo de tu biblioteca?'))return;
    await API(`/api/recursos/${id}`,{method:'POST',body:JSON.stringify({borrar:1})});cargarRec()};
  el.querySelector('.im').onclick=()=>{if(x.estado!=='procesando')ver(x)};
  const et=el.querySelector('.et');
  et.onclick=()=>{if(x.estado!=='listo'||et.querySelector('textarea'))return;
    et.innerHTML=`<textarea maxlength="300">${esc(x.etiqueta||'')}</textarea><small>Enter para guardar · Esc para salir</small>`;
    const ta=et.querySelector('textarea');ta.focus();ta.select();
    const guardar=async()=>{const v=ta.value.trim();if(v===(x.etiqueta||'')){pintarRec();return}
      await API(`/api/recursos/${id}`,{method:'POST',body:JSON.stringify({etiqueta:v})});x.etiqueta=v;toast('Descripción guardada');pintarRec()};
    ta.onkeydown=e=>{if(e.key==='Enter'&&!e.shiftKey){e.preventDefault();guardar()}if(e.key==='Escape')pintarRec()};
    ta.onblur=guardar};
}
function ver(x){
  let m=$('#modalRec');
  if(!m){m=document.createElement('div');m.id='modalRec';m.className='modal';document.body.appendChild(m);m.onclick=e=>{if(e.target===m){m.classList.remove('on');m.innerHTML=''}}}
  m.innerHTML=`<div class="caja verRec" style="display:block;max-width:none;width:auto;padding:16px"><button class="x" onclick="this.closest('.modal').classList.remove('on')">✕</button>
   ${x.tipo==='video'?`<video src="${archivo(x.id)}" autoplay loop muted playsinline controls></video>`:`<img src="${archivo(x.id)}" alt="">`}
   <p style="max-width:600px;margin-top:10px;color:var(--hueso2);font-size:13px">${esc(x.etiqueta||'')}</p></div>`;
  m.classList.add('on');
}

/* ---------- al editar: qué fotos y videos usar ---------- */
const opciones=sel=>`<option value="">No usar</option>${R.albumes.length?`<option value="*" ${sel==='*'?'selected':''}>Todos mis álbumes</option>`+R.albumes.map(a=>`<option value="${esc(a)}" ${sel===a?'selected':''}>Álbum: ${esc(a)}</option>`).join(''):`<option value="*" ${sel==='*'?'selected':''}>Todas mis fotos y videos</option>`}`;
const NOMBRES={basico:'Básico','basico-fotos':'Básico con fotos',cine:'Cine','cine-fotos':'Cine con imágenes'};
function bloqueUsa(cod,id,sel){
  const listos=R.items.filter(x=>x.estado==='listo'&&x.etiqueta).length;
  if(!R.estilos.includes(cod))return `<div class="recUsa" id="${id}"><div class="fila"><b>Tus fotos y videos</b></div><small>Este estilo no los usa. Entran en: ${R.estilos.map(c=>NOMBRES[c]||c).join(', ')}.</small></div>`;
  if(!listos)return `<div class="recUsa" id="${id}"><div class="fila"><b>Tus fotos y videos</b></div><small>Todavía no subiste ninguno. Subilos en «Mis fotos y videos» y la IA los pone en el momento justo.</small></div>`;
  const extra=cod==='basico-fotos'||cod==='cine-fotos'?'Si ninguno encaja en un momento, ahí pone una imagen de IA.':'Solo pone los tuyos, donde encajan.';
  return `<div class="recUsa" id="${id}"><div class="fila"><b>Tus fotos y videos</b><select>${opciones(sel)}</select></div>
   <small>La IA elige de tus ${listos} archivos los que encajan con lo que decís. ${extra} Si querés uno en un momento puntual, decilo en las indicaciones («cuando digo templo, poné el video de Karnak»).</small></div>`;
}
let elegido='';
function pintarSelector(){
  const ex=$('#extra');if(!ex)return;
  const viejo=$('#recNuevo');if(viejo)elegido=viejo.querySelector('select')?.value??elegido;
  if(viejo)viejo.remove();
  ex.insertAdjacentHTML('afterend',bloqueUsa(st.formato,'recNuevo',elegido));
  const s=$('#recNuevo select');if(s)s.onchange=()=>elegido=s.value;
}
const pfOrig=window.pintarFormatos;window.pintarFormatos=pintarFormatos=function(){pfOrig();pintarSelector()};
// la elección viaja con la subida (parámetro "recursos")
const XO=XMLHttpRequest.prototype.open;
XMLHttpRequest.prototype.open=function(m,u,...r){if(String(u).startsWith('/api/subir?')){const s=$('#recNuevo select');if(s&&s.value)u+='&recursos='+encodeURIComponent(s.value)}return XO.call(this,m,u,...r)};
const reOrig=window.reiniciar;window.reiniciar=reiniciar=function(){reOrig();elegido='';pintarSelector()};

/* ---------- video terminado: qué usó + elegir para "Probar otro estilo" ---------- */
const FO=window.fetch;
window.fetch=function(u,o){
  if(typeof u==='string'&&/\/otro-estilo$/.test(u)&&o&&o.body){const s=$('#recOtro select');
    if(s){try{const b=JSON.parse(o.body);b.recursos=s.value;o={...o,body:JSON.stringify(b)}}catch(e){}}}
  return FO.call(this,u,o)};
const abOrig=window.abrir;
window.abrir=abrir=async function(id){await abOrig(id);
  const t=LISTA.find(x=>x.id===id);
  if(!t||st.actual!==id||st.mostrado!=='listo'||$('#recUsados'))return;
  if(!R.items.length)await cargarRec(true);
  const datos=document.querySelector('#tCuerpo .datos');
  if(datos&&t.usados&&t.usados.length){
    datos.insertAdjacentHTML('beforeend',`<div id="recUsados"><small>Tus fotos y videos que usó</small><div class="usados">${t.usados.map(u=>
      `<div><img src="${mini(u.id)}" alt="" onerror="this.style.opacity=.2">${typeof u.de==='number'?u.de.toFixed(1)+' s':esc(String(u.de||''))}</div>`).join('')}</div></div>`)}
  else if(datos&&t.recursos)datos.insertAdjacentHTML('beforeend',`<div id="recUsados"><small>Tus fotos y videos</small><span style="font-size:12.5px;color:var(--tenue)">Ninguno encajaba con lo que dijiste en este video.</span></div>`);
  // selector en "Probar otro estilo"
  const ox=$('#otroExtra');
  if(ox){const pinta=()=>{const v=$('#recOtro select')?.value??(t.recursos||'');$('#recOtro')?.remove();if(st.otro){ox.insertAdjacentHTML('afterend',bloqueUsa(st.otro,'recOtro',v))}};
    $$('#otroFmt .fmt').forEach(b=>b.addEventListener('click',()=>setTimeout(pinta,0)))}
};

// al entrar (o si la llave se pegó recién) trae la biblioteca una vez
let traida=false;const caOrig=window.cargar;
window.cargar=cargar=async function(){const r=await caOrig();if(!traida&&LL){traida=true;cargarRec(true)}return r};
if(LL){traida=true;cargarRec(true)}   // la entrada automática pudo terminar antes de que cargue este archivo
pintarSelector();
})();

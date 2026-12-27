// TU EDITOR CONSCIENTE · Mi música (Creador 2026-12-11). La música de fondo es SOLO la que elige la persona:
// la trae desde un link (YouTube, Instagram, TikTok: misma base que la app de descargas) o la sube, la escucha acá,
// y al editar la elige de esta lista. Se carga después de recursos.js.
(function(){
const $$=s=>[...document.querySelectorAll(s)];
const API=(u,o={})=>fetch(u,{...o,headers:{...H(),'Content-Type':'application/json',...(o.headers||{})}});
const esc=s=>String(s??'').replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const audio=id=>`/api/musica/${id}/archivo?k=${encodeURIComponent(LL)}`;
let M=[];

const css=document.createElement('style');css.textContent=`
.musTrae{display:grid;grid-template-columns:1.4fr 1fr;gap:12px;margin:0 0 22px}
.musCaja{border:1px solid var(--linea);border-radius:16px;padding:16px;background:var(--panel)}
.musCaja b{display:block;font-size:15px;margin-bottom:4px}
.musCaja small{display:block;color:var(--tenue);font-size:12.5px;margin-top:8px;min-height:18px}
.musCaja .fila{display:flex;gap:8px;align-items:center;margin-top:10px}
.musCaja .fila .campo{flex:1;margin:0}
.musCaja .redes{display:flex;gap:6px;flex-wrap:wrap;margin-top:2px}
.musCaja .redes span{font-family:var(--ancha);font-size:10px;letter-spacing:.08em;color:var(--tenue);border:1px solid var(--linea);border-radius:99px;padding:2px 8px}
.musLista{display:grid;gap:10px}
.musItem{display:grid;grid-template-columns:38px 1fr minmax(220px,320px) auto;gap:12px;align-items:center;border:1px solid var(--linea);border-radius:14px;padding:10px 12px;background:var(--panel)}
.musItem .nota{width:38px;height:38px;border-radius:10px;display:grid;place-items:center;background:rgba(255,255,255,.05);font-size:17px}
.musItem .nom{min-width:0}
.musItem .nom b{display:block;font-size:13.5px;font-weight:600;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.musItem .nom small{color:var(--tenue);font-size:11.5px}
.musItem audio{width:100%;height:34px}
.musItem .acc{display:flex;gap:6px}
.musVacia{color:var(--tenue);font-size:13.5px;text-align:center;padding:26px 0;border:1px dashed var(--linea);border-radius:14px}
@media(max-width:800px){.musTrae{grid-template-columns:1fr}.musItem{grid-template-columns:38px 1fr}.musItem audio,.musItem .acc{grid-column:1/-1}}
`;document.head.appendChild(css);

/* ---------- menú ---------- */
const ICO='<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><path d="M9 18V5l11-2v13"/><circle cx="6" cy="18" r="3"/><circle cx="17" cy="16" r="3"/></svg>';
const nav=document.querySelector('.navx');
const bt=document.createElement('button');bt.dataset.v='vMus';bt.innerHTML=ICO+'Mi música<em id="cuentaMus"></em>';
(nav.querySelector('[data-v=vRec]')||nav.querySelector('[data-v=vBib]')).after(bt);
bt.onclick=()=>{$$('.navx button').forEach(b=>b.classList.toggle('on',b===bt));st.actual=null;clearTimeout(st.timer);pintarLista();mostrar('vMus');cargar()};

$('main').insertAdjacentHTML('beforeend',`
<section class="vista" id="vMus"><span class="eyeb">Mi música</span><h2>La música de tus videos, <em>elegida por vos.</em></h2>
 <p class="sub">Traé canciones desde un link o subilas desde tu compu. Quedan guardadas acá y, cuando editás un video, elegís cuál va de fondo. Baja sola cuando hablás.</p>
 <div class="musTrae">
  <div class="musCaja"><b>Traer desde un link</b>
   <div class="redes"><span>YouTube</span><span>Instagram</span><span>TikTok</span></div>
   <div class="fila"><input class="campo" id="musUrl" type="url" placeholder="Pegá el link de la canción o del video"><button class="btn oro" id="musTraer">Traer</button></div>
   <small id="musEst">Bajamos solo el audio en mp3 (hasta 20 minutos).</small></div>
  <div class="musCaja"><b>Subir desde tu compu</b>
   <div class="fila"><input type="file" id="musArch" accept=".mp3,.m4a,.wav,.aac,.ogg,.flac,audio/*" style="font-size:13px;color:var(--tenue)"></div>
   <small id="musEstA">mp3, m4a, wav, aac, ogg o flac · hasta 60 MB.</small></div>
 </div>
 <span class="eyeb">Tus canciones</span>
 <div class="musLista" id="musCanciones" style="margin-top:12px"></div>
</section>`);

function pintar(){
  const L=$('#musCanciones'); $('#cuentaMus').textContent=M.length||'';
  if(!M.length){L.innerHTML='<div class="musVacia">Todavía no guardaste música. Traela desde un link o subila desde tu compu.</div>';return}
  L.innerHTML=M.map(m=>`<div class="musItem" data-id="${m.id}"><div class="nota">♪</div>
    <div class="nom"><b title="${esc(m.nombre)}">${esc(m.nombre.replace(/\.(mp3|m4a|wav|aac|ogg|flac)$/i,''))}</b><small>${m.mb} MB</small></div>
    <audio controls preload="none" src="${audio(m.id)}"></audio>
    <div class="acc"><button class="btn chico" data-usar="${m.id}">Usar en un video</button><button class="btn chico" data-borrar="${m.id}" title="Borrar">✕</button></div></div>`).join('');
}
function llenarSelect(){
  const s=document.querySelector('#selMusica'); if(!s)return; const v=s.value;
  s.innerHTML=M.length?M.map(m=>`<option value="${m.id}">${esc(m.nombre)}</option>`).join(''):'<option value="">(todavía no hay canciones)</option>';
  if(M.some(m=>m.id===v))s.value=v;
}
async function cargar(){
  try{const r=await API('/api/musica');if(!r.ok)return;M=(await r.json()).items||[]}catch(e){return}
  pintar();llenarSelect();
}
window.recargarMusica=cargar;

$('#musTraer').onclick=async()=>{
  const url=$('#musUrl').value.trim(),est=$('#musEst'),b=$('#musTraer');
  if(!/^https?:\/\//.test(url)){est.textContent='Pegá un link completo (que empiece con https://).';return}
  b.disabled=true;est.textContent='Bajando la música… puede tardar un minuto.';
  try{const r=await API('/api/musica/link',{method:'POST',body:JSON.stringify({url})});const j=await r.json();
    if(!r.ok)est.textContent=j.error||'No pude bajar la música de ese link.';
    else{est.textContent='✓ Guardada: '+j.nombre;$('#musUrl').value='';await cargar()}
  }catch(e){est.textContent='Se cortó la conexión. Probá de nuevo.'}
  b.disabled=false;
};
$('#musArch').onchange=async()=>{
  const f=$('#musArch').files[0],est=$('#musEstA');if(!f)return;
  est.textContent='Subiendo '+f.name+'…';
  try{const r=await fetch('/api/musica/subir?'+new URLSearchParams({nombre:f.name}),{method:'POST',headers:{'Authorization':'Bearer '+LL},body:f});
    const j=await r.json();est.textContent=r.ok?'✓ Guardada: '+j.nombre:(j.error||'No se pudo subir.');if(r.ok)await cargar();
  }catch(e){est.textContent='Se cortó la conexión. Probá de nuevo.'}
  $('#musArch').value='';
};
$('#musCanciones').addEventListener('click',async e=>{
  const u=e.target.closest('[data-usar]'),x=e.target.closest('[data-borrar]');
  if(u){ // abre «Nuevo video» con esta canción ya elegida
    document.querySelector('#btnNuevo').click();
    const c=document.querySelector('#chkMusica');c.checked=true;c.onchange({target:c});
    const r=document.querySelector('input[name=musOrigen][value=lista]');r.checked=true;r.onchange();
    llenarSelect();document.querySelector('#selMusica').value=u.dataset.usar;
  }
  if(x){
    const m=M.find(m=>m.id===x.dataset.borrar);if(!m||!confirm('¿Borrar «'+m.nombre+'» de Mi música?'))return;
    const r=await API('/api/musica/'+m.id,{method:'DELETE'});if(r.ok)await cargar();
  }
});
cargar();
})();

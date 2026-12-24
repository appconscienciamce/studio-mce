// TU EDITOR CONSCIENTE · Clips de un video largo (2026-12-20, pedido de MCE al estilo de Opus, llevado a la base).
// Subís una clase, un vivo o una charla; la IA encuentra los mejores momentos; elegís cuáles; cada uno sale como un reel
// vertical con tu cara centrada y entra a la lista con el estilo que elijas. Se carga después de estudio.js.
(function(){
const nav=document.querySelector('.navx'); if(!nav)return;
const escH=s=>String(s==null?'':s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const aviso=t=>{let e=document.querySelector('.toast');if(!e){e=document.createElement('div');e.className='toast';document.body.appendChild(e)}e.textContent=t;e.classList.add('on');clearTimeout(e._t);e._t=setTimeout(()=>e.classList.remove('on'),2800)};
const mmss=s=>{s=Math.max(0,Math.round(s));return Math.floor(s/60)+':'+String(s%60).padStart(2,'0')};
const C={cuantos:5,largo:'medios',file:null};

const css=document.createElement('style');css.textContent=`
#vClips .chips{display:flex;flex-wrap:wrap;gap:6px}
#vClips .chips button,.clx .chips button{border:1px solid var(--linea);border-radius:99px;padding:7px 14px;font-size:13px;color:var(--hueso2);background:#0A0A0D}
#vClips .chips button.on,.clx .chips button.on{border-color:var(--oro);color:var(--hueso);box-shadow:0 0 0 1px var(--oro)}
#vClips .chips button small{color:var(--tenue);margin-left:4px}
.clx .mom{display:grid;grid-template-columns:22px minmax(0,1fr) auto;gap:12px;align-items:start;border:1px solid var(--linea);border-radius:14px;padding:13px 14px;margin-bottom:10px;background:rgba(14,11,26,.6)}
.clx .mom.on{border-color:var(--oroOsc);background:rgba(91,63,184,.12)}
.clx .mom input[type=text]{width:100%;background:transparent;border:0;border-bottom:1px solid transparent;font-weight:600;font-size:15px;padding:0 0 2px;outline:none}
.clx .mom input[type=text]:focus{border-bottom-color:var(--oroOsc)}
.clx .mom .g{color:var(--hueso2);font-size:13px;margin-top:4px;font-style:italic}
.clx .mom .p{color:var(--tenue);font-size:12px;margin-top:4px}
.clx .mom .lado{display:flex;flex-direction:column;align-items:flex-end;gap:6px;font-size:12px;color:var(--tenue);white-space:nowrap}
.clx .mom .pts{font-family:var(--ancha);font-weight:800;color:var(--oro2);font-size:12px;letter-spacing:.06em}
.clx .mom .oir{border:1px solid var(--linea);border-radius:99px;padding:3px 10px;font-size:12px;color:var(--oro2);background:none}
.clx .prev{width:100%;max-width:520px;border-radius:12px;border:1px solid var(--linea);background:#000;margin:0 0 14px;display:none}
.clx .hij{display:flex;align-items:center;gap:10px;border:1px solid var(--linea);border-radius:12px;padding:10px 12px;margin-bottom:8px;cursor:pointer}
.clx .hij:hover{border-color:var(--oroOsc)}.clx .hij small{margin-left:auto;color:var(--tenue)}
`;document.head.appendChild(css);

/* ---------- menú y vista ---------- */
const ICO='<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><rect x="2.5" y="5" width="12" height="14" rx="2"/><rect x="16" y="8" width="5.5" height="10" rx="1.2"/><path d="M7 10l3 2-3 2z"/></svg>';
const bt=document.createElement('button');bt.dataset.v='vClips';bt.innerHTML=ICO+'Clips de un video largo';
const hist=nav.querySelector('[data-v=vHist]'); if(hist)hist.after(bt); else nav.appendChild(bt);
bt.onclick=()=>{document.querySelectorAll('.navx button').forEach(b=>b.classList.toggle('on',b===bt));st.actual=null;clearTimeout(st.timer);pintarLista();mostrar('vClips')};

document.querySelector('main').insertAdjacentHTML('beforeend',`
<section class="vista" id="vClips"><span class="eyeb">Clips</span><h2>De un video largo, <em>varios reels.</em></h2>
 <p class="sub">Subí una clase, un vivo o una charla. La IA encuentra los momentos que funcionan solos, vos elegís cuáles, y cada uno sale vertical, con tu cara centrada y el estilo que quieras.</p>
 <h4 class="paso">1 · Tu video largo</h4>
 <div class="drop" id="clDrop"><div style="font-size:30px">🎞️</div><b>Arrastrá tu video largo acá</b><small>o hacé clic para elegirlo · .mp4 o .mov · horizontal o vertical · hasta 3 horas</small></div>
 <input type="file" id="clArch" accept="video/*" hidden>
 <h4 class="paso">2 · Qué clips querés</h4>
 <p class="preg" style="font-size:14px;color:var(--hueso2);margin:0 0 8px">Cuántos momentos buscamos</p>
 <div class="chips" id="clCuantos">${[3,4,5,6].map(n=>`<button type="button" data-v="${n}">${n}</button>`).join('')}</div>
 <p class="preg" style="font-size:14px;color:var(--hueso2);margin:16px 0 8px">Duración de cada clip</p>
 <div class="chips" id="clLargo">${[['cortos','Cortos','15 a 30 s'],['medios','Medios','30 a 60 s'],['largos','Largos','60 a 90 s']].map(x=>`<button type="button" data-v="${x[0]}">${x[1]}<small>${x[2]}</small></button>`).join('')}</div>
 <p class="preg" style="font-size:14px;color:var(--hueso2);margin:16px 0 8px">Buscá momentos sobre <small class="opc">(opcional)</small></p>
 <input class="campo" id="clTema" maxlength="200" placeholder="Ej.: casos de alumnos, el precio, mi historia" style="max-width:520px">
 <div class="acc"><button class="btn oro" id="clBtn" disabled>Buscar los mejores momentos</button><small id="clNota">Primero elegí tu video.</small></div>
 <div class="barra" id="clBarra"><i></i></div>
</section>`);

const drop=document.getElementById('clDrop'), arch=document.getElementById('clArch');
const pintaChips=()=>{document.querySelectorAll('#clCuantos button').forEach(b=>b.classList.toggle('on',+b.dataset.v===C.cuantos));
  document.querySelectorAll('#clLargo button').forEach(b=>b.classList.toggle('on',b.dataset.v===C.largo))};
document.querySelectorAll('#clCuantos button').forEach(b=>b.onclick=()=>{C.cuantos=+b.dataset.v;pintaChips()});
document.querySelectorAll('#clLargo button').forEach(b=>b.onclick=()=>{C.largo=b.dataset.v;pintaChips()});pintaChips();
drop.onclick=()=>arch.click();
drop.ondragover=e=>{e.preventDefault();drop.classList.add('sobre')};drop.ondragleave=()=>drop.classList.remove('sobre');
drop.ondrop=e=>{e.preventDefault();drop.classList.remove('sobre');if(e.dataTransfer.files[0])elegirArch(e.dataTransfer.files[0])};
arch.onchange=e=>e.target.files[0]&&elegirArch(e.target.files[0]);
function elegirArch(f){
  if(!/\.(mp4|mov|m4v|webm|mkv)$/i.test(f.name)){aviso('Elegí un video .mp4 o .mov');return}
  C.file=f;drop.className='drop lleno';drop.innerHTML=`<video src="${URL.createObjectURL(f)}" muted></video><div><b>${escH(f.name)}</b><small>${(f.size/1048576).toFixed(0)} MB · clic para cambiarlo</small></div>`;
  document.getElementById('clBtn').disabled=false;document.getElementById('clNota').textContent='Escucharlo tarda unos minutos por cada 10 minutos de video. Podés cerrar la app.';
}
document.getElementById('clBtn').onclick=()=>{
  if(!C.file)return;const b=document.getElementById('clBtn'),nota=document.getElementById('clNota'),barra=document.getElementById('clBarra');
  const q=new URLSearchParams({nombre:C.file.name,cuantos:C.cuantos,largo:C.largo,tema:document.getElementById('clTema').value.trim()});
  const x=new XMLHttpRequest();x.open('POST','/api/clips/subir?'+q);x.setRequestHeader('Authorization','Bearer '+LL);
  barra.style.display='block';b.disabled=true;
  x.upload.onprogress=e=>{if(e.lengthComputable){const p=e.loaded/e.total*100;barra.querySelector('i').style.width=p+'%';nota.textContent='Subiendo… '+p.toFixed(0)+'%'}};
  x.onload=()=>{barra.style.display='none';barra.querySelector('i').style.width=0;let j={};try{j=JSON.parse(x.responseText)}catch(e){}
    if(x.status!==200){b.disabled=false;nota.textContent=j.error||'No se pudo subir. Probá de nuevo.';return}
    C.file=null;drop.className='drop';drop.innerHTML='<div style="font-size:30px">🎞️</div><b>Arrastrá tu video largo acá</b><small>o hacé clic para elegirlo</small>';arch.value='';
    nota.textContent='Primero elegí tu video.';cargar().then(()=>abrir(j.id))};
  x.onerror=()=>{b.disabled=false;nota.textContent='Se cortó la conexión. Probá de nuevo.'};
  x.send(C.file);
};

/* ---------- el trabajo de clips ---------- */
async function abrirClips(t){
  const id=t.id;st.actual=id;clearTimeout(st.timer);mostrar('vTrabajo');st.mostrado=t.estado;
  const i=LISTA.findIndex(x=>x.id===id);if(i>=0)LISTA[i]=t;pintarLista();
  $('#tTit').innerHTML=escH(t.nombre.replace(/\.[^.]+$/,''));const cuerpo=$('#tCuerpo');
  if(t.estado==='error'||t.estado==='cancelado'){
    $('#tEyeb').textContent=t.estado==='error'?'Hubo un problema':'Cancelado';$('#tSub').textContent='';
    cuerpo.innerHTML=`${t.error?`<div class="aviso error">${escH(t.error)}</div>`:''}<button class="btn" id="clBorrar" style="margin-top:14px">Borrar de la lista</button>`;
    $('#clBorrar').onclick=async()=>{await fetch(`/api/trabajos/${id}/borrar`,{method:'POST',headers:H()});st.actual=null;await cargar();mostrar('vClips')};return}
  if(t.estado==='elegir'||t.estado==='listo'){
    const r=await fetch('/api/clips/'+id,{headers:H()});const j=await r.json().catch(()=>({}));
    if(st.actual!==id)return;
    if(t.estado==='listo'){
      $('#tEyeb').textContent='Clips listos para editar';$('#tSub').textContent='Cada clip es un reel más de tu lista: se editan solos, uno detrás del otro. Tocalo para verlo.';
      cuerpo.innerHTML=`<div class="clx">${(j.hijos||[]).map(h=>`<div class="hij" data-id="${h.id}"><i class="pt ${String(h.estado).replace(' ','')}" style="width:9px;height:9px;border-radius:50%;display:inline-block"></i><b>${escH(h.nombre)}</b><small>${escH(h.estado==='listo'?'Listo':h.estado==='en cola'?'En espera':h.estado==='error'?'Con problema':'Editando')} · ${escH(h.formato_nombre)}</small></div>`).join('')}</div>`;
      cuerpo.querySelectorAll('.hij').forEach(e=>e.onclick=()=>abrir(e.dataset.id));
      if((j.hijos||[]).some(h=>h.estado!=='listo'&&h.estado!=='error'))st.timer=setTimeout(()=>abrir(id),8000);
      return}
    $('#tEyeb').textContent='Elegí tus clips';
    $('#tSub').textContent=`Encontramos ${j.momentos.length} momentos en tu video. Tildá los que querés, cambiales el título si querés y elegí el estilo.`;
    const vis=visibles(), sel=new Set(j.momentos.slice(0,3).map(m=>m.i));let fmt=vis[0]?vis[0].cod:'basico',silencios=true;
    cuerpo.innerHTML=`<div class="clx"><video class="prev" id="clPrev" data-alazy="/api/trabajos/${id}/crudo" preload="metadata" controls playsinline></video>
     ${j.momentos.map(m=>`<div class="mom" data-i="${m.i}"><input type="checkbox" ${sel.has(m.i)?'checked':''}>
      <div><input type="text" value="${escH(m.titulo)}" maxlength="90"><div class="g">«${escH(m.gancho)}»</div><div class="p">${escH(m.por_que)}</div></div>
      <div class="lado"><span class="pts">${m.puntaje||'—'} / 100</span><span>${mmss(m.a)} → ${mmss(m.b)} · ${Math.round(m.b-m.a)} s</span><button class="oir" type="button" data-a="${m.a}" data-b="${m.b}">▶ Escuchar</button></div></div>`).join('')}
     <h4 class="paso">Estilo de los reels</h4><div class="chips" id="clFmt">${vis.map(f=>`<button type="button" data-v="${f.cod}">${escH(f.nom)}</button>`).join('')}</div>
     <label class="chk" style="margin-top:14px"><input type="checkbox" id="clSil" checked> Sacar silencios y retomas de cada clip <small style="color:var(--tenue)">(si no, cada clip va tal cual se dijo)</small></label>
     <div class="acc"><button class="btn oro" id="clCrear">Crear los reels</button><small id="clNota2"></small></div></div>`;
    const prev=$('#clPrev');let fin=null;prev.ontimeupdate=()=>{if(fin&&prev.currentTime>=fin){prev.pause();fin=null}};
    const cuenta=()=>{const n=cuerpo.querySelectorAll('.mom input[type=checkbox]:checked').length;$('#clCrear').textContent=n===1?'Crear 1 reel':`Crear ${n} reels`;$('#clCrear').disabled=!n;
      cuerpo.querySelectorAll('.mom').forEach(m=>m.classList.toggle('on',m.querySelector('input[type=checkbox]').checked))};
    cuerpo.querySelectorAll('.mom input[type=checkbox]').forEach(c=>c.onchange=cuenta);cuenta();
    cuerpo.querySelectorAll('.oir').forEach(b=>b.onclick=async()=>{prev.style.display='block';await listoMedia(prev);prev.currentTime=+b.dataset.a;fin=+b.dataset.b;prev.play().catch(()=>{});prev.scrollIntoView({behavior:'smooth',block:'nearest'})});
    const pintaF=()=>cuerpo.querySelectorAll('#clFmt button').forEach(b=>b.classList.toggle('on',b.dataset.v===fmt));pintaF();
    cuerpo.querySelectorAll('#clFmt button').forEach(b=>b.onclick=()=>{fmt=b.dataset.v;pintaF()});
    $('#clCrear').onclick=async()=>{
      const marcados=[...cuerpo.querySelectorAll('.mom')].filter(m=>m.querySelector('input[type=checkbox]').checked);
      if(!marcados.length)return;
      const titulos={};marcados.forEach(m=>titulos[m.dataset.i]=m.querySelector('input[type=text]').value.trim());
      $('#clCrear').disabled=true;$('#clNota2').textContent='Enviando…';
      const body={clips:marcados.map(m=>+m.dataset.i),formato:fmt,silencios:$('#clSil').checked,titulos,subs:window.subsElegidos?window.subsElegidos():null};
      const r=await fetch(`/api/clips/${id}/elegir`,{method:'POST',headers:{...H(),'Content-Type':'application/json'},body:JSON.stringify(body)}).catch(()=>null);
      const k=r?await r.json().catch(()=>({})):{};
      if(!r||!r.ok){$('#clCrear').disabled=false;$('#clNota2').textContent=k.error||'No se pudo. Probá de nuevo.';return}
      aviso('Cortando tus clips: en unos minutos aparecen en la lista');await cargar();abrir(id)};
    return}
  // buscando / cortando
  $('#tEyeb').textContent=t.estado==='en cola'?'En espera':'Trabajando · Clips de un video largo';
  $('#tSub').textContent=t.paso>=4?'Estamos cortando tus clips y pasándolos a vertical. Después se editan solos.':'Estamos escuchando tu video y buscando los mejores momentos. Podés cerrar la app.';
  cuerpo.innerHTML='<div class="pasos">'+t.pasos.map((p,k)=>`<div class="ps ${k<t.paso?'ok':k===t.paso&&t.estado==='trabajando'?'va':''}"><i>${k<t.paso?'✓':''}</i>${p}</div>`).join('')+
    '</div><button class="btn" id="btnCancelar">Cancelar</button>';
  $('#btnCancelar').onclick=()=>cancelar(id);
  st.timer=setTimeout(()=>abrir(id),5000);
}

const prevAbrir=window.abrir;
window.abrir=abrir=async function(id){
  let t=LISTA.find(x=>x.id===id);
  if(t&&t.tipo==='clips'){try{const r=await fetch('/api/trabajos/'+id,{headers:H()});if(r.ok)t=await r.json()}catch(e){}
    return abrirClips(t)}
  return prevAbrir(id)};
})();

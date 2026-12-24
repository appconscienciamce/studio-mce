// TU EDITOR CONSCIENTE · Pedí cambios CON REVISIÓN (2026-12-20, pedido de MCE llevado a la base).
// Lo que escribís, dictás o mandás en un audio se convierte primero en una lista de cambios concretos: los tildás,
// destildás o corregís, y recién ahí se arma la versión nueva (la anterior queda guardada). Se carga después de extras.js.
(function(){
const $1=(r,s)=>r.querySelector(s);
const escH=s=>String(s==null?'':s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const aviso=t=>{let e=document.querySelector('.toast');if(!e){e=document.createElement('div');e.className='toast';document.body.appendChild(e)}e.textContent=t;e.classList.add('on');clearTimeout(e._t);e._t=setTimeout(()=>e.classList.remove('on'),2800)};
const QUE=['Título','Imágenes','Palabras resaltadas','Textos','Música','Otro'];

const css=document.createElement('style');css.textContent=`
.revx{margin-top:14px;border:1px solid var(--oroOsc);background:rgba(91,63,184,.12);border-radius:14px;padding:14px 16px}
.revx .rh{font-weight:600;margin-bottom:4px}.revx .rs{color:var(--hueso2);font-size:12.5px;margin-bottom:10px}
.revx .ci{display:grid;grid-template-columns:22px 150px minmax(0,1fr) 26px;gap:8px;align-items:center;margin-bottom:8px}
.revx .ci.fuera{opacity:.45}
.revx .ci select,.revx .ci input[type=text]{background:#0A0A0D;border:1px solid var(--linea);border-radius:9px;padding:7px 9px;font-size:13px;color:var(--hueso);outline:none;width:100%}
.revx .ci input[type=text]:focus{border-color:var(--oroOsc)}
.revx .ci .x{border:0;background:none;color:var(--tenue);font-size:15px}
.revx .ci .x:hover{color:var(--mal)}
.revx .mas{border:1px dashed var(--linea);border-radius:9px;padding:6px 12px;font-size:12.5px;color:var(--oro2);background:none;margin:2px 0 10px}
.revx .nose{font-size:12.5px;color:var(--oro2);margin:2px 0 10px}.revx .nose div{margin-top:3px}
.revx .bts{display:flex;gap:8px;justify-content:flex-end;flex-wrap:wrap}
.cam .aud{font-size:12px;color:var(--oro2);border:1px solid var(--linea);border-radius:99px;padding:4px 11px;background:none;margin-left:8px}
@media(max-width:640px){.revx .ci{grid-template-columns:22px minmax(0,1fr) 26px}.revx .ci select{display:none}}
`;document.head.appendChild(css);

function fila(c){
  return `<div class="ci"><input type="checkbox" checked title="Aplicar este cambio">
   <select>${QUE.map(q=>`<option ${q===c.que?'selected':''}>${q}</option>`).join('')}${QUE.includes(c.que)?'':`<option selected>${escH(c.que)}</option>`}</select>
   <input type="text" value="${escH(c.detalle)}" maxlength="300"><button class="x" title="Sacar">✕</button></div>`;
}
function armarFila(el){
  const ck=$1(el,'input[type=checkbox]');ck.onchange=()=>el.classList.toggle('fuera',!ck.checked);
  $1(el,'.x').onclick=()=>el.remove();
}

function mejorar(id){
  const cam=document.querySelector('#tCuerpo .cam'); if(!cam||cam.dataset.rev)return;
  cam.dataset.rev='1';
  const ta=$1(cam,'.pedido'), env=$1(cam,'.env'), nota=$1(cam,'.notaC');
  $1(cam,'.cabx small').textContent='Escribilo, dictalo o subí un audio. Antes de armar la versión nueva te mostramos los cambios que entendimos.';
  env.textContent='Ver los cambios';
  if(nota)nota.textContent='Primero revisás la lista; la versión nueva tarda lo mismo que la edición de este estilo.';
  // audio de WhatsApp o grabado aparte
  const fi=document.createElement('input');fi.type='file';fi.accept='audio/*,.ogg,.opus,.m4a,.mp3,.wav';fi.hidden=true;
  const ba=document.createElement('button');ba.className='aud';ba.type='button';ba.textContent='Subir un audio';
  env.after(ba);ba.after(fi);
  ba.onclick=()=>fi.click();
  fi.onchange=async()=>{const f=fi.files[0];if(!f)return;ba.disabled=true;ba.textContent='Escuchando el audio…';
    try{const r=await fetch(`/api/trabajos/${id}/cambios/audio`,{method:'POST',headers:H(),body:f});const j=await r.json();
      if(!r.ok)aviso(j.error||'No pude escuchar el audio.');else{ta.value=(ta.value.trim()?ta.value.trim()+' ':'')+j.texto;aviso('Listo: revisá lo que entendí y tocá «Ver los cambios»')}}
    catch(e){aviso('Se cortó la conexión. Probá de nuevo.')}
    ba.disabled=false;ba.textContent='Subir un audio';fi.value=''};

  env.onclick=async()=>{
    if(!ta.value.trim()){aviso('Escribí, dictá o subí un audio con lo que querés cambiar');ta.focus();return}
    const mic=$1(cam,'.mic.on');if(mic)mic.click();
    env.disabled=true;env.textContent='Entendiendo tu pedido…';
    let j={};try{const r=await fetch(`/api/trabajos/${id}/cambios/borrador`,{method:'POST',headers:{...H(),'Content-Type':'application/json'},body:JSON.stringify({pedido:ta.value})});
      j=await r.json();if(!r.ok)throw new Error(j.error||'')}
    catch(e){env.disabled=false;env.textContent='Ver los cambios';aviso(e.message||'No se pudo. Probá de nuevo.');return}
    env.disabled=false;env.textContent='Ver los cambios';
    let rev=$1(cam,'.revx');if(rev)rev.remove();
    rev=document.createElement('div');rev.className='revx';
    rev.innerHTML=`<div class="rh">Cambios que entendí</div><div class="rs">${escH(j.resumen||'Revisalos: podés destildar, corregir o sumar.')}</div>
     <div class="lst">${j.cambios.map(fila).join('')}</div>
     <button class="mas" type="button">+ Sumar otro cambio</button>
     ${(j.no_se_puede||[]).length?`<div class="nose">Esto no lo puede hacer este estilo:${j.no_se_puede.map(x=>`<div>· ${escH(x)}</div>`).join('')}</div>`:''}
     <div class="bts"><button class="btn" data-a="volver" type="button">Volver a escribir</button><button class="btn oro" data-a="aplicar" type="button">Aplicar los cambios tildados</button></div>`;
    $1(cam,'.acc').after(rev);
    rev.querySelectorAll('.ci').forEach(armarFila);
    $1(rev,'.mas').onclick=()=>{const d=document.createElement('div');d.innerHTML=fila({que:'Otro',detalle:''});const el=d.firstElementChild;$1(rev,'.lst').appendChild(el);armarFila(el);$1(el,'input[type=text]').focus()};
    $1(rev,'[data-a=volver]').onclick=()=>{rev.remove();ta.focus()};
    $1(rev,'[data-a=aplicar]').onclick=async()=>{
      const sel=[...rev.querySelectorAll('.ci')].filter(el=>$1(el,'input[type=checkbox]').checked).map(el=>({que:$1(el,'select').value,d:$1(el,'input[type=text]').value.trim()})).filter(x=>x.d);
      if(!sel.length){aviso('Tildá al menos un cambio');return}
      const b=$1(rev,'[data-a=aplicar]');b.disabled=true;b.textContent='Enviando…';
      const pedido=sel.map(x=>`- ${x.que}: ${x.d}`).join('\n').slice(0,1200);
      let r=null,k={};try{r=await fetch(`/api/trabajos/${id}/cambios`,{method:'POST',headers:{...H(),'Content-Type':'application/json'},body:JSON.stringify({pedido})});k=await r.json()}catch(e){}
      if(!r||!r.ok){b.disabled=false;b.textContent='Aplicar los cambios tildados';aviso(k.error||'No se pudo. Probá de nuevo.');return}
      aviso('Pedido enviado: armando la versión '+(k.version||2));await cargar();abrir(k.id)};
  };
}

const prev=window.abrir;
window.abrir=abrir=async function(id){await prev(id);try{mejorar(id)}catch(e){console.warn('cambios con revisión',e)}};
})();

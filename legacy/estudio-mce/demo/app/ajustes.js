/* AJUSTES (Socia 2026-12-11): cargar o cambiar la llave de ApiMart desde la app.
   Solo aparece en la versión instalada en la compu de la persona (el servidor responde local:true). */
(async()=>{
// (12-11) API y $$ propios: los de extras.js/carruseles.js quedan adentro de sus módulos (sin esto Ajustes no aparecía nunca)
const $$=s=>[...document.querySelectorAll(s)];
const API=(u,o={})=>fetch(u,{...o,headers:{...H(),'Content-Type':'application/json',...(o.headers||{})}});
let a={};try{a=await (await API('/api/ajustes')).json()}catch(e){return}
if(!a.local)return;
if(a.capcut&&window.habilitarCapcut)habilitarCapcut(true);   // (Creador 2026-12-11) modos de transcripcion: CapCut solo con CapCut instalado

const ICO='<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="3"/><path d="M19.4 15a1.7 1.7 0 0 0 .3 1.8l.1.1a2 2 0 1 1-2.8 2.8l-.1-.1a1.7 1.7 0 0 0-1.8-.3 1.7 1.7 0 0 0-1 1.5V21a2 2 0 1 1-4 0v-.1a1.7 1.7 0 0 0-1.1-1.5 1.7 1.7 0 0 0-1.8.3l-.1.1a2 2 0 1 1-2.8-2.8l.1-.1a1.7 1.7 0 0 0 .3-1.8 1.7 1.7 0 0 0-1.5-1H3a2 2 0 1 1 0-4h.1a1.7 1.7 0 0 0 1.5-1.1 1.7 1.7 0 0 0-.3-1.8l-.1-.1a2 2 0 1 1 2.8-2.8l.1.1a1.7 1.7 0 0 0 1.8.3H9a1.7 1.7 0 0 0 1-1.5V3a2 2 0 1 1 4 0v.1a1.7 1.7 0 0 0 1 1.5 1.7 1.7 0 0 0 1.8-.3l.1-.1a2 2 0 1 1 2.8 2.8l-.1.1a1.7 1.7 0 0 0-.3 1.8V9a1.7 1.7 0 0 0 1.5 1H21a2 2 0 1 1 0 4h-.1a1.7 1.7 0 0 0-1.5 1z"/></svg>';
const nav=document.querySelector('.navx');if(!nav)return;
const bt=document.createElement('button');bt.dataset.v='vAjustes';bt.innerHTML=ICO+'Ajustes';
nav.appendChild(bt);
bt.onclick=()=>{$$('.navx button').forEach(b=>b.classList.toggle('on',b===bt));st.actual=null;clearTimeout(st.timer);pintarLista();mostrar('vAjustes');refrescar()};
async function refrescar(){try{const r=await API('/api/ajustes');const j=await r.json();if(r.ok)a=j}catch(e){}pintar()}

const bl=$('#bandaLic');if(bl){bl.style.cursor='pointer';bl.onclick=()=>bt.click()}
$('main').insertAdjacentHTML('beforeend',`
<section class="vista" id="vAjustes"><span class="eyeb">Ajustes</span><h2>Tu editor, <em>a tu manera.</em></h2>
 <p class="sub">Lo que se guarda acá queda solo en esta compu.</p>
 <div id="ajCuerpo"></div></section>`);

function pintar(){
  const tiene=a.apimart;
  $('#ajCuerpo').innerHTML=`<div class="marcax"><div class="formx">
   <div class="campo2"><label>Licencia de esta compu</label>
    ${a.licencia?`<small style="color:var(--ok,#7fd9a8);font-size:13px">✓ Activada${a.licencia_cliente?' para '+esc(a.licencia_cliente):''}.</small>`
     :`<input class="campo" id="ajCodigo" autocomplete="off" spellcheck="false" placeholder="SNP-XXXX-XXXX-XXXX-XXXX" style="text-transform:uppercase">
       <small>${esc(a.licencia_motivo||'')} El código te llegó con tu compra. Si cambiaste de compu, escribinos por WhatsApp para liberar la anterior.</small>
       <div class="acc" style="margin-top:6px"><button class="btn oro" id="ajActivar">Activar</button></div>`}</div>
   <div class="campo2"><label>Tu llave de ApiMart</label>
    <input class="campo" id="ajApimart" type="password" autocomplete="off" spellcheck="false" placeholder="${tiene?'Cargada (termina en …'+esc(a.apimart_fin)+'). Pegá otra para cambiarla':'Pegá acá tu llave (empieza con sk-)'}">
    <small>${tiene?'✓ Hay una llave cargada.':'Todavía no cargaste ninguna llave.'} La usan los estilos con IA (imágenes, ilustraciones, tarjetas) y los textos para publicar. El gasto va a tu cuenta de ApiMart.</small></div>
   <div class="acc" style="margin-top:4px"><button class="btn oro" id="ajGuardar">Guardar llave</button>${tiene?'<button class="btn" id="ajBorrar" style="margin-left:8px">Quitar llave</button>':''}<small>Se usa desde el próximo video, sin reiniciar.</small></div>
  </div>
  <div class="usox"><b>Dónde la consigo</b><ul>
   <li>Entrá a tu cuenta de <b style="display:inline;font-family:var(--sans);font-size:13px">ApiMart</b> y abrí la sección de llaves (API Keys).</li>
   <li>Creá una llave nueva, copiala entera y pegala acá.</li>
   <li>Sin llave, los estilos sin IA (Corte limpio, Charla limpia, Cine) funcionan igual.</li></ul>
   <p style="color:var(--tenue);font-size:12px;margin-top:10px">Tu llave no se muestra ni sale de esta compu.</p></div></div>`;
  const guardar=async v=>{
    const r=await API('/api/ajustes',{method:'POST',body:JSON.stringify({apimart:v})}).catch(()=>null);
    let j={};try{j=await r.json()}catch(e){}
    if(r&&r.ok&&j.ok){a=j;pintar();toast(v?'Llave guardada: la usamos desde el próximo video':'Llave quitada')}
    else toast(j.error||'No se pudo guardar. Probá de nuevo.')};
  $('#ajGuardar').onclick=()=>{const v=$('#ajApimart').value.trim();if(!v){toast('Pegá la llave primero');return}guardar(v)};
  const b=$('#ajBorrar');if(b)b.onclick=()=>guardar('');
  const ac=$('#ajActivar');if(ac)ac.onclick=async()=>{const c=$('#ajCodigo').value.trim();if(!c){toast('Pegá tu código de licencia');return}
    ac.disabled=true;ac.textContent='Activando…';
    const r=await API('/api/ajustes',{method:'POST',body:JSON.stringify({codigo:c})}).catch(()=>null);
    let j={};try{j=await r.json()}catch(e){}
    if(r&&r.ok&&j.ok){a=j;pintar();toast(j.mensaje||'Editor activado');const bl=$('#bandaLic');if(bl)bl.style.display='none'}
    else{ac.disabled=false;ac.textContent='Activar';toast(j.error||'No se pudo activar. Probá de nuevo.')}};
}
})();

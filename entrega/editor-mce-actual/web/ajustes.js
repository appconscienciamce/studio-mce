/* AJUSTES: estado de esta instalación. Solo lectura: el emparejado con MCE Business lo hace el plugin desde Claude. */
(async()=>{
const $$=s=>[...document.querySelectorAll(s)];
const API=(u,o={})=>fetch(u,{...o,headers:{...H(),'Content-Type':'application/json',...(o.headers||{})}});
let a={};try{a=await (await API('/api/ajustes')).json()}catch(e){return}
if(!a.local)return;
if(a.capcut&&window.habilitarCapcut)habilitarCapcut(true);

const ICO='<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="3"/><path d="M19.4 15a1.7 1.7 0 0 0 .3 1.8l.1.1a2 2 0 1 1-2.8 2.8l-.1-.1a1.7 1.7 0 0 0-1.8-.3 1.7 1.7 0 0 0-1 1.5V21a2 2 0 1 1-4 0v-.1a1.7 1.7 0 0 0-1.1-1.5 1.7 1.7 0 0 0-1.8.3l-.1.1a2 2 0 1 1-2.8-2.8l.1-.1a1.7 1.7 0 0 0 .3-1.8 1.7 1.7 0 0 0-1.5-1H3a2 2 0 1 1 0-4h.1a1.7 1.7 0 0 0 1.5-1.1 1.7 1.7 0 0 0-.3-1.8l-.1-.1a2 2 0 1 1 2.8-2.8l.1.1a1.7 1.7 0 0 0 1.8.3H9a1.7 1.7 0 0 0 1-1.5V3a2 2 0 1 1 4 0v.1a1.7 1.7 0 0 0 1 1.5 1.7 1.7 0 0 0 1.8-.3l.1-.1a2 2 0 1 1 2.8 2.8l-.1.1a1.7 1.7 0 0 0-.3 1.8V9a1.7 1.7 0 0 0 1.5 1H21a2 2 0 1 1 0 4h-.1a1.7 1.7 0 0 0-1.5 1z"/></svg>';
const nav=document.querySelector('.navx');if(!nav)return;
const bt=document.createElement('button');bt.dataset.v='vAjustes';bt.innerHTML=ICO+'Ajustes';
nav.appendChild(bt);
bt.onclick=()=>{$$('.navx button').forEach(b=>b.classList.toggle('on',b===bt));st.actual=null;clearTimeout(st.timer);pintarLista();mostrar('vAjustes');refrescar()};
async function refrescar(){try{const r=await API('/api/ajustes');const j=await r.json();if(r.ok)a=j}catch(e){}pintar()}

$('main').insertAdjacentHTML('beforeend',`
<section class="vista" id="vAjustes"><span class="eyeb">Ajustes</span><h2>Tu editor, <em>en tu compu.</em></h2>
 <p class="sub">Todo corre en esta computadora. Tus videos no salen de acá.</p>
 <div id="ajCuerpo"></div></section>`);

function pintar(){
  $('#ajCuerpo').innerHTML=`<div class="marcax"><div class="formx">
   <div class="campo2"><label>Conexión con MCE Business</label>
    ${a.emparejado?`<small style="color:var(--ok,#7fd9a8);font-size:13px">✓ Emparejado${a.business_url?' con '+esc(a.business_url):''}.</small>`
     :`<small>Todavía no está conectado. Pedile a Claude: «Conectá Studio con Business». Sin esto funcionan los estilos sin IA (Corte limpio, Charla limpia, Cine).</small>`}</div>
   <div class="campo2"><label>Carpeta de Studio MCE</label><small>${esc(a.home||'')}</small></div>
   <div class="campo2"><label>Estilos del equipo</label><small>${a.equipo?'Activados.':'Desactivados.'}</small></div>
   <div class="campo2"><label>Música desde un link</label><small>${a.musica_link?'Activada.':'Desactivada: subí la música como archivo.'}</small></div>
  </div></div>`;
}
})();

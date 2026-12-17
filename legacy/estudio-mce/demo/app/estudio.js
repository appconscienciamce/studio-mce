// ESTUDIO · orden general de la interfaz (2026-12-12, pedido de Presentador para la versión de equipo y la nuestra).
// Se carga ÚLTIMO: reordena el menú en grupos, junta «fotos y videos» + «música» en un solo apartado «Recursos»
// y suma la capa de estética. No cambia ninguna función: solo ordena y viste lo que ya existe.
(function(){
const $$=s=>[...document.querySelectorAll(s)];
const nav=document.querySelector('.navx'); if(!nav)return;
const B=v=>nav.querySelector(`[data-v=${v}]`);

/* ---------- menú en grupos ---------- */
const rot=(txt)=>{const d=document.createElement('div');d.className='navg';d.textContent=txt;return d};
const nuevo=B('vNuevo'), carr=B('vCarr'), hist=B('vHist'), bib=B('vBib'), rec=B('vRec'), mus=B('vMus'), marca=B('vMarca'), aj=B('vAjustes');
const pon=(el,txt)=>{if(!el)return;const s=el.querySelector('svg');el.innerHTML='';if(s)el.appendChild(s);el.append(txt);const em=document.createElement('em');el.appendChild(em);return em};
if(nuevo){const s=nuevo.querySelector('svg');nuevo.innerHTML='';if(s)nuevo.appendChild(s);nuevo.append('Nuevo reel')}
pon(carr,'Carrusel');pon(hist,'Historias');
const cb=bib&&bib.querySelector('#cuentaBib'); if(bib){const s=bib.querySelector('svg');bib.innerHTML='';if(s)bib.appendChild(s);bib.append('Biblioteca');if(cb)bib.appendChild(cb)}
const cr=rec&&rec.querySelector('#cuentaRec'); if(rec){const s=rec.querySelector('svg');rec.innerHTML='';if(s)rec.appendChild(s);rec.append('Recursos');if(cr)rec.appendChild(cr)}
if(marca){const s=marca.querySelector('svg');marca.innerHTML='';if(s)marca.appendChild(s);marca.append('Mi marca')}
const orden=[nuevo,rot('Crear'),carr,hist,rot('Contenido'),bib,rec,rot('Identidad'),marca];
orden.filter(Boolean).forEach(n=>nav.appendChild(n));
if(mus){mus.style.display='none';nav.appendChild(mus)}
if(aj){aj.classList.add('abajo');nav.appendChild(aj)}
const h6=document.querySelector('.bib h6'); if(h6)h6.textContent='Recientes';

/* ---------- Recursos = fotos y videos + música ---------- */
const vRec=document.getElementById('vRec'), vMus=document.getElementById('vMus');
if(vRec&&vMus){
  vRec.querySelector('.eyeb').textContent='Recursos';
  vRec.querySelector('h2').innerHTML='Tu material, <em>en un solo lugar.</em>';
  vRec.querySelector('.sub').textContent='Fotos, videos y música para tus contenidos. La IA mira cada foto y video y lo pone en el momento justo; la música la elegís vos al editar.';
  const tabs=document.createElement('div');tabs.className='seg recTabs';
  tabs.innerHTML='<button data-t="media" class="on">Fotos y videos</button><button data-t="musica">Música</button>';
  vRec.querySelector('.sub').after(tabs);
  const media=document.createElement('div');media.className='recPanel';media.dataset.p='media';
  [...vRec.children].filter(n=>!n.matches('.eyeb,h2,.sub,.recTabs')).forEach(n=>media.appendChild(n));
  const musica=document.createElement('div');musica.className='recPanel';musica.dataset.p='musica';musica.hidden=true;
  [...vMus.children].filter(n=>!n.matches('.eyeb,h2,.sub')).forEach(n=>musica.appendChild(n));
  vRec.append(media,musica);
  const ver=t=>{tabs.querySelectorAll('button').forEach(b=>b.classList.toggle('on',b.dataset.t===t));media.hidden=t!=='media';musica.hidden=t!=='musica';
    if(t==='musica'&&window.recargarMusica)window.recargarMusica()};
  tabs.querySelectorAll('button').forEach(b=>b.onclick=()=>ver(b.dataset.t));
  window.verRecursos=ver;
  // los avisos que mandan a «Mi música» ahora abren Recursos → Música
  if(mus)mus.addEventListener('click',e=>{e.stopImmediatePropagation();rec.click();ver('musica')},true);
  $$('#filaMusica small b').forEach(b=>{if(b.textContent==='Mi música')b.textContent='Recursos → Música'});
}

/* ---------- estética ---------- */
const css=document.createElement('style');css.id='estudioCss';css.textContent=`
.navx{gap:2px}
.navg{font-family:var(--ancha);font-size:9.5px;letter-spacing:.26em;text-transform:uppercase;color:var(--tenue);margin:16px 10px 6px;opacity:.8}
.navx button{padding:9px 12px;border-radius:12px;font-size:13.5px}
.navx button.nv{margin-bottom:4px;padding:12px}
.navx button.abajo{margin-top:16px;border-top:1px solid var(--linea);border-radius:0 0 12px 12px;padding-top:14px}
.bib{display:none!important}   /* «Mis videos» repetía la Biblioteca: ahí están todos, también los que se están editando */
aside .navx{flex:1;min-height:0;overflow-y:auto}
main{padding:44px 56px}
.vista{max-width:980px}
h2{font-size:clamp(30px,3.2vw,40px)!important;margin:10px 0 8px!important}
.sub{max-width:640px;font-size:15px;line-height:1.6;margin-bottom:30px}
h4.paso{margin:40px 0 14px;font-size:11px;display:flex;align-items:center;gap:12px}
h4.paso::after{content:"";flex:1;height:1px;background:linear-gradient(90deg,var(--linea),transparent)}
.formatos.seis{grid-template-columns:repeat(4,1fr);gap:12px}
@media(max-width:1250px){.formatos.seis{grid-template-columns:repeat(3,1fr)}}
@media(max-width:820px){.formatos.seis{grid-template-columns:repeat(2,1fr)}}
.fmt{border-radius:16px;padding:10px 10px 12px;background:rgba(14,11,26,.72)!important;backdrop-filter:blur(8px)}
.fmt .mini{max-height:none;aspect-ratio:16/10;margin:0 0 10px}.fmt .mini i{font-size:10.5px;padding:4px 8px}.fmt .mini img{object-position:50% 30%}
.formatos.seis .fmt .ideal{display:none}
.avzNota{color:var(--tenue);font-size:12.5px;margin:-4px 0 14px}
.avz .chk{margin-top:10px}
.fmt b{font-size:15px!important}.fmt small{font-size:12px;line-height:1.4}
.cortes{margin-top:22px}.cortes .preg{font-size:15px;color:var(--hueso2)}
.cortes .op{border-radius:14px;padding:13px 15px;background:rgba(14,11,26,.6)}
.avz{margin-top:22px;border:1px solid var(--linea);border-radius:16px;padding:0 16px;background:rgba(14,11,26,.45)}
.avz summary{cursor:pointer;padding:14px 0;font-size:13.5px;color:var(--hueso2);list-style:none;display:flex;align-items:center;gap:8px}
.avz summary::-webkit-details-marker{display:none}
.avz summary::before{content:"›";display:inline-block;transition:.2s;color:var(--oro);font-size:18px;line-height:1}
.avz[open] summary::before{transform:rotate(90deg)}
.avz summary span{color:var(--tenue);font-size:12.5px}
.avz .cortes{margin:0 0 16px}
#indNuevo{margin-bottom:6px}
#vNuevo h4.paso + .cam, #vNuevo .chk{margin-top:12px}
.acc{margin-top:34px;padding-top:24px;border-top:1px solid var(--linea)}
.acc .btn.oro{padding:14px 28px;font-size:15px}
.recTabs{margin:0 0 24px}
.recPanel[hidden]{display:none!important}
*{scrollbar-width:thin;scrollbar-color:rgba(77,131,255,.35) transparent}
::-webkit-scrollbar{height:8px;width:8px}::-webkit-scrollbar-track{background:transparent}::-webkit-scrollbar-thumb{background:rgba(77,131,255,.3);border-radius:8px}::-webkit-scrollbar-thumb:hover{background:rgba(77,131,255,.5)}
`;document.head.appendChild(css);
// el título de indicaciones queda como subtítulo dentro de «Terminaciones»
const ind=document.getElementById('indNuevo'); const hi=ind&&ind.previousElementSibling;
if(hi&&hi.matches('h4.paso')){hi.outerHTML='<p class="preg" style="font-size:15px;color:var(--hueso2);margin:18px 0 10px">Indicaciones para la IA <small class="opc">(opcional)</small></p>'}
})();

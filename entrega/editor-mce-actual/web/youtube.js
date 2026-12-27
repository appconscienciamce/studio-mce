// TU EDITOR CONSCIENTE · Subir a YouTube (2026-12-20, mismo pedido que Studio MCE del 19/12).
// En cada video terminado: 3 títulos sugeridos, descripción con capítulos, etiquetas y 3 miniaturas 1280x720
// dibujadas acá (foto del video + gancho), para comparar y bajar. La subida directa llega cuando se conecte el canal.
// Se carga después de extras.js (envuelve abrir() igual que ella).
(function(){
const API=(u,o={})=>fetch(u,{...o,headers:{...H(),'Content-Type':'application/json',...(o.headers||{})}});
const toast=t=>{let e=document.querySelector('.toast');if(!e){e=document.createElement('div');e.className='toast';document.body.appendChild(e)}e.textContent=t;e.classList.add('on');clearTimeout(e._t);e._t=setTimeout(()=>e.classList.remove('on'),2600)};
const copiar=t=>{(navigator.clipboard?navigator.clipboard.writeText(t):Promise.reject()).catch(()=>{const a=document.createElement('textarea');a.value=t;document.body.appendChild(a);a.select();document.execCommand('copy');a.remove()});toast('Copiado')};
const css=document.createElement('style');css.textContent=`
.ytx .yTit{display:flex;gap:6px;flex-wrap:wrap;margin-top:8px}
.ytx .yTit button{font-size:12px;text-align:left;border:1px solid var(--linea);border-radius:10px;padding:6px 10px;background:#0A0A0D;color:var(--hueso2)}
.ytx .yTit button:hover{border-color:var(--oroOsc);color:var(--hueso)}
.ytx input.campo,.ytx textarea.campo{width:100%}
.ytx .minis{display:grid;grid-template-columns:repeat(auto-fill,minmax(200px,1fr));gap:12px;margin-top:8px}
.ytx .mini{display:flex;flex-direction:column;gap:6px;font-size:12px;color:var(--hueso2)}
.ytx .mini canvas{width:100%;border-radius:10px;border:1px solid var(--linea);display:block;background:#000}
.ytx .mini .fila{display:flex;gap:6px;align-items:center}.ytx .mini .fila button{margin-left:auto;font-size:11.5px;color:var(--oro2);border:1px solid var(--linea);border-radius:99px;padding:2px 9px}
.ytx .nota{font-size:12px;color:var(--tenue);margin-top:10px}`;document.head.appendChild(css);

const MINI={w:1280,h:720};
const tk=t=>{const out=[];let on=false;String(t||'').split(/(\*)/).forEach(p=>{if(p==='*'){on=!on;return}p.split(/\s+/).filter(Boolean).forEach(w=>out.push({w:w.toUpperCase(),hl:on}))});return out};
function renglones(x,T,ancho){const L=[];let c=[],w=0;T.forEach(t=>{const tw=x.measureText(t.w+' ').width;if(c.length&&w+tw>ancho){L.push(c);c=[];w=0}c.push(t);w+=tw});if(c.length)L.push(c);return L}
const luz=h=>{const n=parseInt(h.slice(1),16),r=n>>16&255,g=n>>8&255,b=n&255;return (.299*r+.587*g+.114*b)/255};
function cubrir(x,im,X,Y,W,H,foco){if(!im)return;const k=Math.max(W/im.naturalWidth,H/im.naturalHeight),w=im.naturalWidth*k,h=im.naturalHeight*k;
  x.save();x.beginPath();x.rect(X,Y,W,H);x.clip();x.drawImage(im,X+(W-w)/2,Y+(H-h)*(foco==null?.3:foco),w,h);x.restore()}
function gancho(x,texto,X,Y,ancho,alto,col,ac,al){const T=tk(texto);let sz=150,L;
  for(;sz>=60;sz-=6){x.font=`900 ${sz}px 'Montserrat', Impact, sans-serif`;L=renglones(x,T,ancho);if(L.length*sz*1.02<=alto&&L.length<=3)break}
  let y=Y+(alto-L.length*sz*1.02)/2+sz*.86;x.textBaseline='alphabetic';x.lineJoin='round';
  L.forEach(l=>{const tot=l.reduce((a,t)=>a+x.measureText(t.w+' ').width,0)-x.measureText(' ').width;let cx=al==='center'?X+(ancho-tot)/2:X;
    l.forEach(t=>{const w=x.measureText(t.w).width;
      if(t.hl){x.fillStyle=ac;x.fillRect(cx-sz*.1,y-sz*.86,w+sz*.2,sz*1.04);x.fillStyle=luz(ac)>.55?'#111':'#fff';x.fillText(t.w,cx,y)}
      else{x.strokeStyle='rgba(0,0,0,.85)';x.lineWidth=sz*.12;x.strokeText(t.w,cx,y);x.fillStyle=col;x.fillText(t.w,cx,y)}
      cx+=x.measureText(t.w+' ').width});y+=sz*1.02})}
// 3 diseños distintos para comparar: foto a la derecha, foto de fondo, y bloque de color
function miniatura(cv,v,im,texto,ac){cv.width=MINI.w;cv.height=MINI.h;const x=cv.getContext('2d'),W=MINI.w,H=MINI.h;
  if(v===0){x.fillStyle='#0b0b0e';x.fillRect(0,0,W,H);if(im){x.globalAlpha=.35;x.filter='blur(18px)';cubrir(x,im,-40,-40,W+80,H+80,.4);x.filter='none';x.globalAlpha=1}
    cubrir(x,im,W*.52,0,W*.48,H,.25);const g=x.createLinearGradient(W*.5,0,W*.62,0);g.addColorStop(0,'rgba(11,11,14,1)');g.addColorStop(1,'rgba(11,11,14,0)');x.fillStyle=g;x.fillRect(W*.5,0,W*.12,H);
    gancho(x,texto,60,40,W*.5,H-80,'#FFFFFF',ac,'left')}
  else if(v===1){x.fillStyle='#111';x.fillRect(0,0,W,H);cubrir(x,im,0,0,W,H,.25);const g=x.createLinearGradient(0,0,W*.75,0);g.addColorStop(0,'rgba(0,0,0,.85)');g.addColorStop(1,'rgba(0,0,0,0)');x.fillStyle=g;x.fillRect(0,0,W,H);
    gancho(x,texto,64,H*.36,W*.62,H*.6,'#FFFFFF','#FFD23F','left')}
  else{x.fillStyle=ac;x.fillRect(0,0,W,H);cubrir(x,im,W*.56,0,W*.44,H,.25);x.fillStyle=ac;x.beginPath();x.moveTo(W*.5,0);x.lineTo(W*.62,0);x.lineTo(W*.54,H);x.lineTo(W*.5,H);x.fill();
    const osc=luz(ac)>.55;x.save();gancho(x,texto,56,40,W*.5,H-80,osc?'#111111':'#FFFFFF',osc?'#111111':'#FFFFFF','left');x.restore()}}

function cajaHTML(){return `<div class="cajax ytx"><div class="cabx"><b>Subir a YouTube</b><small>Título, descripción con capítulos y 3 miniaturas para comparar, con lo que dijiste en el video y tu marca.</small></div>
  <div class="yCuerpo"><div class="acc" style="margin-top:12px"><button class="btn" data-y="ir">Preparar para YouTube</button><small>Tarda unos 20 segundos.</small></div></div></div>`}
function armar(raiz,id){
  const cu=raiz.querySelector('.ytx .yCuerpo');
  const pinta=async otra=>{cu.innerHTML='<div class="cargando">✍ Preparando título, descripción y miniaturas…</div>';
    let y={};try{const r=await API(`/api/trabajos/${id}/youtube`,{method:'POST',body:JSON.stringify({otra:!!otra})});y=await r.json();if(!r.ok)throw y}
    catch(e){cu.innerHTML=`<div class="aviso error" style="margin-top:12px">${esc((e&&e.error)||'No pude prepararlo ahora.')}</div><button class="btn chico" style="margin-top:10px" data-y="re">Probar de nuevo</button>`;cu.querySelector('[data-y=re]').onclick=()=>pinta();return}
    const desc=(y.descripcion||'')+(y.capitulos&&y.capitulos.length?'\n\n'+y.capitulos.map(c=>c.txt).join('\n'):'');
    cu.innerHTML=`
     <div class="bloque"><label>Título<button data-c="t">Copiar</button></label><input class="campo" id="yT${id}" maxlength="100" value="${esc((y.titulos||[])[0]||'')}">
      <div class="yTit">${(y.titulos||[]).map(t=>`<button data-t="${esc(t)}">${esc(t)}</button>`).join('')}</div></div>
     <div class="bloque"><label>Descripción${y.capitulos&&y.capitulos.length?' con capítulos':''}<button data-c="d">Copiar</button></label><textarea class="campo" style="min-height:150px">${esc(desc)}</textarea>
      ${y.corto?'<small style="color:var(--tenue);font-size:12px">Es un video corto: YouTube lo publica como Short y no muestra capítulos.</small>':''}</div>
     <div class="bloque"><label>Etiquetas<button data-c="e">Copiar</button></label><input class="campo" value="${esc(y.etiquetas||'')}"></div>
     <div class="bloque"><label>Miniaturas</label><div class="minis">${[0,1,2].map(v=>`<div class="mini" data-v="${v}"><canvas></canvas><span class="fila"><span contenteditable="true" spellcheck="true" data-g style="outline:none;border-bottom:1px dashed var(--linea)">${esc((y.ganchos||[])[v]||(y.titulos||[])[v]||'')}</span><button data-b>⬇ Bajar</button></span></div>`).join('')}</div>
      <small style="color:var(--tenue);font-size:12px">Tocá el texto de una miniatura para cambiarlo (*entre asteriscos* va resaltado). Con 2 o 3 subidas, en YouTube Studio usá «Probar y comparar» y queda la que más clics tiene.</small></div>
     <div class="acc" style="margin-top:12px"><button class="btn chico" data-y="otra">↻ Otra versión</button></div>
     <p class="nota">La subida directa se activa cuando conectes tu canal de YouTube. Mientras tanto, copiá los textos y bajá las miniaturas.</p>`;
    const tit=cu.querySelector('input.campo');
    cu.querySelectorAll('.yTit button').forEach(b=>b.onclick=()=>{tit.value=b.dataset.t});
    cu.querySelector('[data-c=t]').onclick=()=>copiar(tit.value);
    cu.querySelector('[data-c=d]').onclick=()=>copiar(cu.querySelector('textarea').value);
    cu.querySelector('[data-c=e]').onclick=()=>copiar(cu.querySelectorAll('input.campo')[1].value);
    cu.querySelector('[data-y=otra]').onclick=()=>pinta(true);
    // miniaturas: foto del video + gancho, con el color de Mi marca
    let ac='#F2C14E';try{const m=await (await API('/api/marca')).json();if(/^#[0-9a-f]{6}$/i.test(m.color||''))ac=m.color}catch(e){}
    try{await document.fonts.load("900 120px 'Montserrat'")}catch(e){}
    const im=await new Promise(ok=>{const i=new Image();i.onload=()=>ok(i);i.onerror=()=>ok(null);mediaURL(`/api/trabajos/${id}/portada`).then(u=>{i.src=u},()=>ok(null))});
    cu.querySelectorAll('.mini').forEach(m=>{const v=+m.dataset.v,cv=m.querySelector('canvas'),g=m.querySelector('[data-g]');
      const dib=()=>miniatura(cv,v,im,g.textContent.trim(),ac);dib();
      g.oninput=dib;g.onkeydown=e=>{if(e.key==='Enter'){e.preventDefault();g.blur()}};
      m.querySelector('[data-b]').onclick=()=>cv.toBlob(b=>{const u=URL.createObjectURL(b),a=document.createElement('a');a.href=u;a.download=`miniatura-${v+1}.png`;document.body.appendChild(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(u),4000)},'image/png')})};
  cu.querySelector('[data-y=ir]').onclick=()=>pinta();
}

const abrirAntes=window.abrir;
window.abrir=abrir=async function(id){await abrirAntes(id);
  if(st.actual===id&&st.mostrado==='listo'&&!document.querySelector('#tCuerpo .ytx')){
    const pub=document.querySelector('#tCuerpo .pub'),otro=document.querySelector('#tCuerpo .otro'),w=document.createElement('div');w.innerHTML=cajaHTML();
    const n=w.firstElementChild;if(pub)pub.after(n);else if(otro)otro.before(n);else $('#tCuerpo').appendChild(n);
    armar($('#tCuerpo'),id)}};
})();

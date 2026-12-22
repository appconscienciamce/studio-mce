// TU EDITOR CONSCIENTE · Subtítulos a tu gusto (2026-12-20, pedido de MCE llevado a la base).
// En «Opciones avanzadas»: letra, palabras por renglón, tamaño, color y cómo se resalta la palabra que estás diciendo.
// Viaja con la subida (parámetro "subs"). Sin tocar nada, los subtítulos salen como siempre.
(function(){
const avz=document.getElementById('avz'); if(!avz)return;
if(!document.getElementById('subFuentes')){const l=document.createElement('link');l.id='subFuentes';l.rel='stylesheet';
  l.href='https://fonts.googleapis.com/css2?family=Anton&family=Bebas+Neue&family=Montserrat:wght@800&family=Playfair+Display:wght@700&family=Poppins:wght@600&family=TikTok+Sans:wght@800&display=swap';document.head.appendChild(l)}
const CON=['basico','basico-fotos','basica','E8'];          // estilos donde valen (los demás traen los suyos)
const FUENTES=[['poppins','Clásica',"'Poppins'",600,false],['montserrat','Fuerte',"'Montserrat'",800,true],['anton','Impacto',"'Anton'",400,true],
  ['bebas','Titular',"'Bebas Neue'",400,true],['tiktok','Redes',"'TikTok Sans','Poppins'",800,false],['playfair','Elegante',"'Playfair Display'",700,false]];
const COLORES=['#F2C94C','#FFD23F','#FF9F1C','#E07A5F','#FF3B5C','#F2B8C6','#4D83FF','#7C6CF2','#3FA7D6','#3FCF8E','#8EF0B5','#FFFFFF'];
const RES=[['color','Color de letra'],['subrayado','Subrayado'],['fondo','Fondo detrás'],['ninguno','Sin resaltar']];
const TAM={chica:.8,media:1,grande:1.22};
const S={on:false,fuente:'poppins',palabras:3,tam:'media',color:'#F2C94C',resalte:'color'};
const MUESTRA='Esto cambia todo cuando lo entendés de verdad'.split(' ');

const css=document.createElement('style');css.textContent=`
.subx{margin:4px 0 16px;border-top:1px solid var(--linea);padding-top:14px}
.subx .preg{font-size:15px;color:var(--hueso2);margin:0 0 8px}
.subx .grid{display:grid;grid-template-columns:minmax(0,1fr) 150px;gap:18px;align-items:start;margin-top:12px}
.subx[data-on="0"] .grid,.subx[data-on="0"] .subNo{display:none}
.subx .fila{margin-bottom:12px}.subx .fila>small{display:block;color:var(--tenue);font-size:11.5px;letter-spacing:.04em;margin-bottom:6px}
.subx .chips{display:flex;flex-wrap:wrap;gap:6px}
.subx .chips button{border:1px solid var(--linea);border-radius:99px;padding:5px 11px;font-size:12.5px;color:var(--hueso2);background:#0A0A0D}
.subx .chips button.on{border-color:var(--oro);color:var(--hueso);box-shadow:0 0 0 1px var(--oro)}
.subx .cols{display:flex;flex-wrap:wrap;gap:7px}
.subx .cols button{width:24px;height:24px;border-radius:50%;border:2px solid transparent;box-shadow:inset 0 0 0 1px rgba(255,255,255,.2)}
.subx .cols button.on{border-color:var(--hueso)}
.subx .tel{aspect-ratio:9/16;border-radius:14px;overflow:hidden;position:relative;border:1px solid var(--linea);
 background:radial-gradient(120% 70% at 50% 28%,#4a3f63,#17121f 60%,#0b0912)}
.subx .tel::before{content:'';position:absolute;left:50%;top:20%;width:46%;aspect-ratio:1;transform:translateX(-50%);border-radius:50%;background:radial-gradient(#b9a6cf,#6b5a85);opacity:.55}
.subx .tel .lin{position:absolute;left:6%;right:6%;top:66%;transform:translateY(-50%);text-align:center;color:#fff;line-height:1.15;
 text-shadow:0 0 3px #000,0 2px 6px #000a;white-space:nowrap}
.subx .tel .lin span{display:inline-block;padding:0 .08em;border-radius:.12em}
.subx .subNo{font-size:12.5px;color:var(--oro2);margin:8px 0 0}
@media(max-width:700px){.subx .grid{grid-template-columns:1fr}.subx .tel{max-width:150px}}
`;document.head.appendChild(css);

const w=document.createElement('div');w.className='subx';w.dataset.on='0';
w.innerHTML=`<p class="preg">Subtítulos</p>
 <label class="chk"><input type="checkbox" id="chkSubs"> Quiero elegir cómo se ven mis subtítulos <small style="color:var(--tenue)">(si no, salen como en el ejemplo del estilo)</small></label>
 <p class="subNo" id="subNo"></p>
 <div class="grid"><div>
  <div class="fila"><small>LETRA</small><div class="chips" id="subF">${FUENTES.map(f=>`<button type="button" data-v="${f[0]}" style="font-family:${f[2]};font-weight:${f[3]}">${f[1]}</button>`).join('')}</div></div>
  <div class="fila"><small>PALABRAS POR RENGLÓN</small><div class="chips" id="subP">${[1,2,3,4,5].map(n=>`<button type="button" data-v="${n}">${n}${n===3?' · recomendado':''}</button>`).join('')}</div></div>
  <div class="fila"><small>TAMAÑO</small><div class="chips" id="subT">${[['chica','Chico'],['media','Mediano'],['grande','Grande']].map(t=>`<button type="button" data-v="${t[0]}">${t[1]}</button>`).join('')}</div></div>
  <div class="fila"><small>CÓMO SE RESALTA LA PALABRA QUE DECÍS</small><div class="chips" id="subR">${RES.map(r=>`<button type="button" data-v="${r[0]}">${r[1]}</button>`).join('')}</div></div>
  <div class="fila" id="filaCol"><small>COLOR DEL RESALTADO</small><div class="cols" id="subC">${COLORES.map(c=>`<button type="button" data-v="${c}" style="background:${c}" title="${c}"></button>`).join('')}</div></div>
 </div><div class="tel"><div class="lin" id="subLin"></div></div></div>`;
avz.querySelector('#filaRev').before(w);

const tinta=h=>{const n=parseInt(h.slice(1),16),r=n>>16,g=n>>8&255,b=n&255;return (.299*r+.587*g+.114*b)>150?'#111':'#fff'};
function pintar(){
  [['#subF','fuente'],['#subP','palabras'],['#subT','tam'],['#subR','resalte'],['#subC','color']].forEach(([s,k])=>
    w.querySelectorAll(s+' button').forEach(b=>b.classList.toggle('on',String(S[k])===b.dataset.v)));
  w.querySelector('#filaCol').style.display=S.resalte==='ninguno'?'none':'';
  w.dataset.on=S.on?'1':'0';
  const fmt=(typeof st!=='undefined'?st:{}).formato, ok=CON.includes(fmt);
  const nom=((typeof FORMATOS!=='undefined'?FORMATOS:[]).find(f=>f.cod===fmt)||{}).nom||'este estilo';
  w.querySelector('#subNo').textContent=ok?'':`«${nom}» trae sus propios subtítulos de diseño: esto se aplica en Básico y Básico con fotos.`;
  const r=$('#avzRes'); if(r&&S.on&&!r.textContent.includes('subtítulos'))r.textContent=(r.textContent?r.textContent+' ':'· ')+'· subtítulos a tu gusto';
}
let paso=0,timer=null;
function animar(){
  const f=FUENTES.find(x=>x[0]===S.fuente), n=S.palabras, g=Math.floor(paso/n)%Math.ceil(MUESTRA.length/n), ws=MUESTRA.slice(g*n,g*n+n), act=paso%n;
  const lin=w.querySelector('#subLin');
  lin.style.fontFamily=f[2];lin.style.fontWeight=f[3];lin.style.fontSize=(11.5*TAM[S.tam]*(n>3?3/n+.15:1))+'px';
  lin.innerHTML=ws.map((x,i)=>{let t=f[4]?x.toUpperCase():x;if(i!==act||S.resalte==='ninguno')return `<span>${t}</span>`;
    if(S.resalte==='color')return `<span style="color:${S.color}">${t}</span>`;
    if(S.resalte==='fondo')return `<span style="background:${S.color};color:${tinta(S.color)};text-shadow:none">${t}</span>`;
    return `<span style="text-decoration:underline;text-decoration-color:${S.color};text-decoration-thickness:.14em;text-underline-offset:.16em">${t}</span>`}).join(' ');
  paso=(paso+1)%(Math.ceil(MUESTRA.length/n)*n);
}
const set=(sel,k,num)=>w.querySelectorAll(sel+' button').forEach(b=>b.onclick=()=>{S[k]=num?+b.dataset.v:b.dataset.v;paso=0;pintar();animar()});
set('#subF','fuente');set('#subP','palabras',1);set('#subT','tam');set('#subR','resalte');set('#subC','color');
w.querySelector('#chkSubs').onchange=e=>{S.on=e.target.checked;pintar();clearInterval(timer);if(S.on){animar();timer=setInterval(animar,420)}};
document.getElementById('formatos').addEventListener('click',()=>setTimeout(pintar,0));
pintar();
window.subsElegidos=()=>S.on?{fuente:S.fuente,palabras:S.palabras,tam:S.tam,color:S.color,resalte:S.resalte}:null;

// viaja con la subida (como las indicaciones)
const XO=XMLHttpRequest.prototype.open;
XMLHttpRequest.prototype.open=function(m,u,...r){const o=window.subsElegidos();
  if(o&&String(u).startsWith('/api/subir?')&&CON.includes((typeof st!=='undefined'?st:{}).formato))u+='&subs='+encodeURIComponent(JSON.stringify(o));
  return XO.call(this,m,u,...r)};
})();

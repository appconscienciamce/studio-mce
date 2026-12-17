// STUDIO MCE · ÓRBITA para la DEMO: multicuentas + viralización + publicación automática.
// Mismas funciones que el panel real de Órbita (cuentas, cola, calendario, publicados con números, ajustes),
// con la identidad de Consciencia MCE y datos de ejemplo. Se carga después de extras.js.
(function(){
const $=s=>document.querySelector(s), $$=s=>[...document.querySelectorAll(s)];
const NOM={basico:'Básico',cine:'Cine','cine-fotos':'Cine con imágenes',explicador:'Explicador','basico-fotos':'Básico con fotos',neon:'Tarjetas de luz',paneles:'Paneles',puntos:'Ilustración'};
const toast=t=>{let e=$('.toast');if(!e){e=document.createElement('div');e.className='toast';document.body.appendChild(e)}e.textContent=t;e.classList.add('on');clearTimeout(e._t);e._t=setTimeout(()=>e.classList.remove('on'),2200)};
const RED={ig:'Instagram',tt:'TikTok',yt:'YouTube',fb:'Facebook'};
const ICR={
 ig:'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6"><rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4"/><circle cx="17.5" cy="6.5" r=".8" fill="currentColor"/></svg>',
 tt:'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"><path d="M14 3v11.5a3.5 3.5 0 1 1-3.5-3.5"/><path d="M14 3c.4 2.6 2.2 4.4 5 4.6"/></svg>',
 yt:'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6"><rect x="2.5" y="5.5" width="19" height="13" rx="4"/><path d="M10 9.5v5l4.5-2.5z" fill="currentColor"/></svg>',
 fb:'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"><path d="M15 3h-2.5A3.5 3.5 0 0 0 9 6.5V21M6 11h8"/></svg>',
 orb:'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5"><circle cx="12" cy="12" r="2.5"/><ellipse cx="12" cy="12" rx="10" ry="4.5" transform="rotate(-25 12 12)"/></svg>',
};

/* ---------- datos de ejemplo ---------- */
let CUENTAS=[
 {k:'mce',u:'conscienciamce',red:'ig',tipo:'Marca · todos los nichos',seg:'48,2 mil',activa:true,horas:['09:00','13:00','19:00'],fb:true},
 {k:'presentador',u:'cuenta.ejemplo',red:'ig',tipo:'Personal · con cara',seg:'492 mil',activa:true,horas:['08:30','18:30'],fb:false},
 {k:'esp',u:'espiritu.y.negocios',red:'ig',tipo:'Nicho · espiritualidad y negocios',seg:'12,8 mil',activa:true,horas:['08:00','20:00'],fb:false},
 {k:'clips',u:'marketing.consciente',red:'ig',tipo:'Nicho · marketing consciente',seg:'6,1 mil',activa:true,horas:['07:00','11:00','15:00','21:00'],fb:false},
 {k:'tt',u:'emprender.consciente',red:'tt',tipo:'Nicho · emprendedores',seg:'21,7 mil',activa:true,horas:['12:00','20:00'],fb:false},
 {k:'yt',u:'ConscienciaMCE',red:'yt',tipo:'Shorts · todos los nichos',seg:'9,4 mil',activa:false,horas:['17:00'],fb:false},
];
const F=['basico','cine','cine-fotos','basico-fotos','explicador','neon','paneles','puntos'];
const TIT=['La decisión que cambió mi forma de hacer marketing','De cero a USD 100.000/mes sin humo','Marketing consciente: primero la dirección','Unir espíritu y negocios (en serio)','Lo que aprendí en 3 años y medio de marcas','El marketing tradicional ya no funciona','Tu marca necesita dirección, no más técnicas','Crear desde la autenticidad'];
const hoy=new Date();hoy.setHours(0,0,0,0);
const dia=(d,h)=>{const x=new Date(hoy);x.setDate(x.getDate()+d);const[a,b]=h.split(':');x.setHours(+a,+b);return x};
let n=0;
let COLA=[ // esperando aprobación (vienen del Studio)
 {id:'q1',f:'explicador',t:TIT[0],cuentas:['mce','presentador','tt']},
 {id:'q2',f:'paneles',t:TIT[1],cuentas:['mce','clips']},
 {id:'q3',f:'puntos',t:TIT[3],cuentas:['esp','clips','yt']},
];
const PROG=[];
CUENTAS.forEach((c,ci)=>{for(let d=0;d<7;d++)c.horas.forEach((h,hi)=>{if((d+hi+ci)%3===0||!c.activa)return;
  const x=dia(d,h);if(x<new Date())return;PROG.push({id:'p'+(n++),cuenta:c.k,f:F[(d*3+hi+ci)%8],t:TIT[(d+hi+ci)%8],cuando:x})})});
PROG.sort((a,b)=>a.cuando-b.cuando);
const PUB=[
 {id:'u1',cuenta:'presentador',f:'basico',t:TIT[5],hace:'ayer 18:30',num:{v:214300,l:18900,c:1240,s:3120,g:5480},viral:true},
 {id:'u2',cuenta:'clips',f:'neon',t:TIT[2],hace:'ayer 15:00',num:{v:38700,l:2100,c:96,s:410,g:780}},
 {id:'u3',cuenta:'mce',f:'cine',t:TIT[6],hace:'ayer 13:00',num:{v:12400,l:960,c:58,s:120,g:310}},
 {id:'u4',cuenta:'tt',f:'basico-fotos',t:TIT[7],hace:'hace 2 días',num:{v:67100,l:5400,c:210,s:890,g:1100}},
 {id:'u5',cuenta:'mce',f:'cine-fotos',t:TIT[4],hace:'hace 2 días',num:{v:9800,l:640,c:31,s:77,g:190}},
];
let filtro='todas';
const cta=k=>CUENTAS.find(c=>c.k===k);
const arroba=c=>(c.red==='yt'?'':'@')+c.u;
const num=v=>v>=1000?(v/1000).toFixed(v>=10000?0:1).replace('.',',')+' mil':String(v);
const fHora=d=>String(d.getHours()).padStart(2,'0')+':'+String(d.getMinutes()).padStart(2,'0');
const fDia=d=>{const k=Math.round((new Date(d).setHours(0,0,0,0)-hoy)/864e5);return k===0?'Hoy':k===1?'Mañana':d.toLocaleDateString('es-AR',{weekday:'long',day:'numeric'})};

/* ---------- estilos ---------- */
const css=document.createElement('style');css.textContent=`
.orb-cab{display:flex;align-items:flex-end;justify-content:space-between;gap:16px;flex-wrap:wrap}
.orb-cab .acc{margin:0}#orbAprobarTodo{white-space:nowrap}.semana .vacia{font-family:var(--font-mono);font-size:10.5px;color:var(--dim)}
.cuentasx{display:grid;grid-template-columns:repeat(auto-fill,minmax(160px,1fr));gap:12px;margin:22px 0 10px}
.cta{position:relative;cursor:pointer;border-radius:12px;padding:14px;background:rgba(14,14,14,.58);box-shadow:0 0 0 1px var(--glass-line),var(--lit);transition:transform .25s var(--ease),box-shadow .25s var(--ease)}
.cta:hover{transform:translateY(-2px)}
.cta.on{box-shadow:0 0 0 2px var(--text),var(--lit)}
.cta.off{opacity:.55}
.cta .r{display:flex;align-items:center;gap:8px}
.cta .r svg{width:18px;height:18px;color:var(--text-2);flex:none}
.cta .r b{font-family:var(--font-mono);font-weight:500;font-size:12px;word-break:break-all;line-height:1.3}
.cta .r .pt{width:7px;height:7px;border-radius:50%;background:var(--ok);margin-left:auto;flex:none}
.cta.off .r .pt{background:var(--light-off)}
.cta small{display:block;color:var(--dim);font-size:11.5px;margin-top:6px}
.cta .seg2{display:flex;justify-content:space-between;gap:6px;white-space:nowrap;margin-top:10px;font-family:var(--font-mono);font-size:10.5px;color:var(--text-3);font-variant-numeric:tabular-nums}
.cta.nueva{display:flex;align-items:center;justify-content:center;gap:8px;color:var(--dim);font-size:13px;outline:1px dashed rgba(245,245,243,.22);outline-offset:-1px;box-shadow:none;background:transparent;min-height:96px}
.cta.nueva:hover{color:var(--text);outline-color:rgba(245,245,243,.5)}
.kpis{display:grid;grid-template-columns:repeat(4,1fr);gap:12px;margin:18px 0 26px}
.kpi2{border-radius:12px;padding:16px;background:var(--ink);box-shadow:0 0 0 1px var(--glass-line),var(--lit)}
.kpi2 label{display:block;font-family:var(--font-mono);font-size:10.5px;letter-spacing:.12em;text-transform:uppercase;color:var(--dim)}
.kpi2 b{display:block;font-family:var(--font-mono);font-weight:500;font-size:30px;margin:6px 0 2px;font-variant-numeric:tabular-nums;letter-spacing:-.02em}
.kpi2 small{color:var(--text-3);font-size:12px}
.kpi2 b i{font-style:normal;color:var(--ok);font-size:13px;margin-left:6px;letter-spacing:0}
.orb2{display:grid;grid-template-columns:1fr 1fr;gap:18px;align-items:start}
.ventana.ob{padding:calc(var(--title-bar) + 16px) 16px 16px}
.ob .cab2{display:flex;align-items:baseline;gap:10px;margin-bottom:12px}
.ob .cab2 b{font-family:var(--font-display);font-weight:400;font-size:24px}
.ob .cab2 small{color:var(--dim);font-size:12px;margin-left:auto;font-family:var(--font-mono)}
.pieza{display:flex;gap:12px;align-items:center;padding:9px 0;border-top:1px solid var(--line-soft)}
.pieza:first-of-type{border-top:0}
.pieza img{width:44px;height:78px;object-fit:cover;border-radius:6px;flex:none;filter:grayscale(1) contrast(1.06);transition:filter .3s var(--ease)}
.pieza:hover img{filter:none}
.pieza .tx{flex:1;min-width:0}
.pieza .tx small{display:block;font-family:var(--font-mono);font-size:10.5px;letter-spacing:.08em;text-transform:uppercase;color:var(--dim)}
.pieza .tx span{display:block;font-size:13.5px;margin:2px 0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.pieza .tx em{font-style:normal;font-size:12px;color:var(--text-3)}
.pieza .bt{display:flex;gap:6px;flex:none}
.redes{display:flex;gap:4px;margin-top:5px;flex-wrap:wrap}
.redes span{display:inline-flex;align-items:center;gap:4px;padding:2px 7px;border-radius:999px;font-family:var(--font-mono);font-size:10px;color:var(--text-2);box-shadow:inset 0 0 0 1px var(--line-strong)}
.redes span svg{width:11px;height:11px}
.nums{display:flex;gap:12px;margin-top:5px;font-family:var(--font-mono);font-size:11px;color:var(--text-3);font-variant-numeric:tabular-nums;flex-wrap:wrap}
.nums b{font-weight:500;color:var(--text)}
.viral{display:inline-block;margin-left:6px;padding:1px 7px;border-radius:999px;background:var(--light-red);color:#fff;font-family:var(--font-mono);font-size:9.5px;letter-spacing:.08em;vertical-align:1px;animation:lat 1s infinite}
.semana{display:grid;grid-template-columns:repeat(7,minmax(0,1fr));gap:8px}
.semana .d{min-height:210px;border-radius:10px;padding:8px;background:rgba(255,255,255,.02);box-shadow:inset 0 0 0 1px var(--line-soft)}
.semana .d.hoy{box-shadow:inset 0 0 0 1px var(--line-strong);background:rgba(255,255,255,.04)}
.semana .d h6{font-family:var(--font-mono);font-weight:500;font-size:10.5px;letter-spacing:.1em;text-transform:uppercase;color:var(--dim);margin-bottom:8px}
.semana .d.hoy h6{color:var(--text)}
.slot{display:flex;align-items:center;gap:6px;padding:5px 6px;border-radius:6px;margin-bottom:4px;background:var(--raised);font-family:var(--font-mono);font-size:10.5px;font-variant-numeric:tabular-nums}
.slot svg{width:11px;height:11px;color:var(--text-3);flex:none}
.slot span{overflow:hidden;text-overflow:ellipsis;white-space:nowrap;color:var(--text-2)}
.slot.k-presentador{background:#2c2c2c}.slot.k-clips{background:#1c1c1c;box-shadow:inset 0 0 0 1px var(--line)}.slot.k-tt{background:#262626}
.mas{font-family:var(--font-mono);font-size:10px;color:var(--dim);padding:2px 6px}
.ajx{display:grid;grid-template-columns:1fr 1fr;gap:16px;margin-top:6px}
.horas{display:flex;gap:6px;flex-wrap:wrap}
.horas span{display:inline-flex;align-items:center;gap:6px;padding:5px 10px;border-radius:999px;background:var(--raised);font-family:var(--font-mono);font-size:12px}
.horas span button{color:var(--dim);font-size:13px;line-height:1}
.selcuentas{display:flex;flex-direction:column;gap:6px;margin:10px 0}
.selcuentas label{display:flex;align-items:center;gap:10px;padding:9px 12px;border-radius:10px;background:#0c0c0c;box-shadow:inset 0 0 0 1px var(--line);font-size:13px;cursor:pointer}
.selcuentas label svg{width:16px;height:16px;color:var(--text-3)}
.selcuentas label small{margin-left:auto;color:var(--dim);font-size:11.5px}
.selcuentas input{accent-color:#f5f5f3;width:16px;height:16px}
@media(max-width:1100px){.orb2{grid-template-columns:1fr}.kpis{grid-template-columns:repeat(2,1fr)}.semana{grid-template-columns:repeat(4,1fr)}}
`;document.head.appendChild(css);

/* ---------- menú + vista ---------- */
const nav=$('.navx');
nav.insertAdjacentHTML('beforeend',`<button data-v="vOrbita">${ICR.orb}Publicar<em id="orbBadge">${COLA.length}</em></button>`);
const bO=nav.lastElementChild;
bO.onclick=()=>{$$('.navx button').forEach(b=>b.classList.toggle('on',b===bO));st.actual=null;clearTimeout(st.timer);pintarLista();mostrar('vOrbita');pintar()};
$('main').insertAdjacentHTML('beforeend',`<section class="vista" id="vOrbita" style="max-width:1180px"><div id="orbRoot"></div></section>`);

function pintar(){
  const ps=PROG.filter(p=>filtro==='todas'||p.cuenta===filtro), pub=PUB.filter(p=>filtro==='todas'||p.cuenta===filtro);
  const cola=COLA.filter(p=>filtro==='todas'||p.cuentas.includes(filtro));
  const v7=pub.reduce((a,p)=>a+p.num.v,0);
  const sel=filtro!=='todas'?cta(filtro):null;
  $('#orbBadge').textContent=COLA.length||'';
  // semana
  const dias=[...Array(7)].map((_,i)=>{const d=new Date(hoy);d.setDate(d.getDate()+i);return d});
  const semana=dias.map((d,i)=>{const its=ps.filter(p=>p.cuando.toDateString()===d.toDateString());
    return `<div class="d ${i===0?'hoy':''}"><h6>${i===0?'Hoy':d.toLocaleDateString('es-AR',{weekday:'short',day:'numeric'})}</h6>${its.slice(0,6).map(p=>{const c=cta(p.cuenta);
      return `<div class="slot k-${p.cuenta}" title="${arroba(c)} · ${p.t}">${ICR[c.red]}${fHora(p.cuando)}<span>${c.u}</span></div>`}).join('')||(i===0?'<div class="vacia">Lo de hoy ya salió</div>':'')}${its.length>6?`<div class="mas">+${its.length-6} más</div>`:''}</div>`}).join('');
  $('#orbRoot').innerHTML=`
  <div class="orb-cab"><div><span class="eyeb">Publicar</span><h2>Tus cuentas publican <em>solas.</em></h2>
    <p class="sub" style="margin-bottom:0">Multicuentas con contenido de nicho: cada cuenta le habla a su público, con su tono, y publica todos los días. Lo que funciona en un nicho se adapta a los demás.</p></div>
    <div class="acc"><button class="btn chico" id="orbConectar">＋ Conectar cuenta</button></div></div>
  <div class="cuentasx">${CUENTAS.map(c=>`<div class="cta ${filtro===c.k?'on':''} ${c.activa?'':'off'}" data-k="${c.k}"><div class="r">${ICR[c.red]}<b>${arroba(c)}</b><i class="pt"></i></div>
     <small>${RED[c.red]} · ${c.tipo}${c.activa?'':' · en pausa'}</small><div class="seg2"><span>${c.seg} seg.</span><span>${c.horas.length} por día</span></div></div>`).join('')}
    <div class="cta nueva" id="orbConectar2">＋ Sumar cuenta</div></div>
  <div class="chips" style="margin-bottom:4px"><button class="chipx ${filtro==='todas'?'on':''}" data-k="todas">Todas las cuentas</button>${sel?`<button class="chipx" id="orbAjustes">Ajustes de ${arroba(sel)}</button>`:''}</div>
  <div class="kpis">
    <div class="kpi2"><label>Cuentas activas</label><b>${CUENTAS.filter(c=>c.activa).length}</b><small>${CUENTAS.length} conectadas · ${new Set(CUENTAS.filter(c=>c.tipo.startsWith('Nicho')).map(c=>c.tipo)).size} nichos</small></div>
    <div class="kpi2"><label>Programados</label><b>${ps.length}</b><small>${ps.length?'hasta el '+ps[ps.length-1].cuando.toLocaleDateString('es-AR',{weekday:'long',day:'numeric'}):'nada en la cola'}</small></div>
    <div class="kpi2"><label>Publicados · 7 días</label><b>${pub.length*7}</b><small>sin tocar nada</small></div>
    <div class="kpi2"><label>Vistas · 7 días</label><b>${num(v7)}<i>▲ 38%</i></b><small>leídas de cada red</small></div></div>
  <div class="orb2">
   <div class="ventana ob" data-archivo="para_aprobar/"><div class="cab2"><b>Para aprobar</b><small>${cola.length} desde Studio</small></div>
     ${cola.length?cola.map(p=>`<div class="pieza"><img src="muestras/${p.f}.jpg" alt=""><div class="tx"><small>${NOM[p.f]}</small><span>${p.t}</span>
       <div class="redes">${p.cuentas.map(k=>{const c=cta(k);return `<span>${ICR[c.red]}${c.u}</span>`}).join('')}</div></div>
       <div class="bt"><button class="btn chico" data-ap="${p.id}">Aprobar</button></div></div>`).join('')+
       `<div class="acc" style="margin-top:14px"><button class="btn oro" id="orbAprobarTodo">Aprobar y programar todo</button><small>Cada video toma el próximo horario libre de cada cuenta.</small></div>`
      :'<p class="vacio" style="padding:6px 0">Nada para aprobar. Mandá videos desde Studio con «Programar publicación».</p>'}</div>
   <div class="ventana ob" data-archivo="publicados.log"><div class="cab2"><b>Ya publicados</b><small>números de cada red</small></div>
     ${pub.map(p=>{const c=cta(p.cuenta);return `<div class="pieza"><img src="muestras/${p.f}.jpg" alt=""><div class="tx"><small>${arroba(c)} · ${p.hace}${p.viral?'<i class="viral">VIRAL</i>':''}</small><span>${p.t}</span>
       <div class="nums"><span><b>${num(p.num.v)}</b> vistas</span><span>${num(p.num.l)} me gusta</span><span>${num(p.num.c)} coment.</span><span>${num(p.num.s)} compart.</span><span>${num(p.num.g)} guard.</span></div></div>
       <div class="bt">${p.viral?`<button class="btn chico" data-var="${p.id}">Llevar a otros nichos</button>`:''}</div></div>`}).join('')||'<p class="vacio">Todavía no salió nada.</p>'}</div>
  </div>
  <div class="ventana ob" data-archivo="calendario.ics" style="margin-top:18px"><div class="cab2"><b>Esta semana</b><small>${ps.length} publicaciones programadas</small></div><div class="semana">${semana}</div></div>`;
  // eventos
  $$('#orbRoot .cta[data-k]').forEach(e=>e.onclick=()=>{filtro=filtro===e.dataset.k?'todas':e.dataset.k;pintar()});
  $$('#orbRoot .chipx[data-k]').forEach(e=>e.onclick=()=>{filtro='todas';pintar()});
  [$('#orbConectar'),$('#orbConectar2')].forEach(b=>b.onclick=conectar);
  const aj=$('#orbAjustes');if(aj)aj.onclick=()=>ajustes(sel);
  $$('[data-ap]').forEach(b=>b.onclick=()=>aprobar([b.dataset.ap]));
  const at=$('#orbAprobarTodo');if(at)at.onclick=()=>aprobar(COLA.map(p=>p.id));
  $$('[data-var]').forEach(b=>b.onclick=()=>{const p=PUB.find(x=>x.id===b.dataset.var);
    ['esp','clips','tt'].forEach((k,i)=>COLA.push({id:'v'+(n++),f:F[(F.indexOf(p.f)+i+1)%8],t:p.t+' · versión para '+cta(k).tipo.replace('Nicho · ',''),cuentas:[k]}));
    p.viral=false;toast('Adaptado a 3 nichos: listo para aprobar');pintar()});
}
function aprobar(ids){
  ids.forEach(id=>{const p=COLA.find(x=>x.id===id);if(!p)return;
    p.cuentas.forEach(k=>{const c=cta(k);let d=0,h=0;let cuando;
      do{cuando=dia(d,c.horas[h]);h++;if(h>=c.horas.length){h=0;d++}}while(cuando<new Date()||PROG.some(x=>x.cuenta===k&&+x.cuando===+cuando));
      PROG.push({id:'p'+(n++),cuenta:k,f:p.f,t:p.t,cuando})});
    COLA=COLA.filter(x=>x!==p)});
  PROG.sort((a,b)=>a.cuando-b.cuando);toast(ids.length>1?'Todo aprobado y programado':'Aprobado: entra en el próximo horario libre');pintar();
}
function modalOrb(html){let m=$('#modalOrb');if(!m){m=document.createElement('div');m.id='modalOrb';m.className='modal';document.body.appendChild(m);m.onclick=e=>{if(e.target===m)m.classList.remove('on')}}
  m.innerHTML=`<div class="caja" style="display:block;max-width:520px;padding:28px"><button class="x" onclick="this.closest('.modal').classList.remove('on')">✕</button>${html}</div>`;m.classList.add('on');return m}
function conectar(){
  const m=modalOrb(`<span class="eyeb">Conectar cuenta</span><h2 style="font-size:30px;margin:8px 0 10px">¿Qué red <em>sumás?</em></h2>
   <p style="color:var(--text-2);margin-bottom:16px">Entrás con tu usuario de cada red y das permiso para publicar. Tus claves no pasan por nosotros.</p>
   <div class="selcuentas">${['ig','tt','yt','fb'].map(r=>`<label data-r="${r}">${ICR[r]}${RED[r]}<small>${r==='ig'?'reels':r==='tt'?'videos':r==='yt'?'shorts':'página'}</small></label>`).join('')}</div>`);
  m.querySelectorAll('[data-r]').forEach(l=>l.onclick=()=>{m.classList.remove('on');toast('En la app real se abre el permiso de '+RED[l.dataset.r])});
}
function ajustes(c){
  const m=modalOrb(`<span class="eyeb">Ajustes · ${RED[c.red]}</span><h2 style="font-size:30px;margin:8px 0 14px">${arroba(c)}</h2>
   <label style="font-family:var(--font-mono);font-size:10.5px;letter-spacing:.12em;text-transform:uppercase;color:var(--dim)">Horarios de publicación</label>
   <div class="horas" style="margin:8px 0 6px">${c.horas.map(h=>`<span>${h}<button data-h="${h}">✕</button></span>`).join('')}</div>
   <div style="display:flex;gap:8px;margin-bottom:16px"><input class="campo" id="orbHoraN" placeholder="Ej.: 21:30" style="max-width:140px"><button class="btn chico" id="orbHoraA">Sumar horario</button></div>
   ${c.red==='ig'?`<label class="chk" style="margin-top:0"><input type="checkbox" id="orbFb" ${c.fb?'checked':''}> Publicar también en la página de Facebook</label>`:''}
   <label class="chk"><input type="checkbox" id="orbAprob" checked> Pedir mi aprobación antes de publicar</label>
   <div class="acc" style="margin-top:20px"><button class="btn blanco" id="orbGuardar">Guardar</button><button class="btn chico" id="orbPausa">${c.activa?'Pausar la cuenta':'Reanudar la cuenta'}</button></div>`);
  m.querySelectorAll('[data-h]').forEach(b=>b.onclick=()=>{c.horas=c.horas.filter(h=>h!==b.dataset.h);ajustes(c)});
  m.querySelector('#orbHoraA').onclick=()=>{const v=m.querySelector('#orbHoraN').value.trim().replace(/^(\d)$/,'0$1').replace(/^(\d\d)$/,'$1:00');
    if(!/^([01]\d|2[0-3]):[0-5]\d$/.test(v))return toast('Escribilo como 09:00 o 21:30');c.horas=[...new Set([...c.horas,v])].sort();ajustes(c)};
  m.querySelector('#orbGuardar').onclick=()=>{const fb=m.querySelector('#orbFb');if(fb)c.fb=fb.checked;m.classList.remove('on');toast('Ajustes guardados');pintar()};
  m.querySelector('#orbPausa').onclick=()=>{c.activa=!c.activa;m.classList.remove('on');toast(c.activa?'Cuenta reanudada':'Cuenta en pausa: no publica nada');pintar()};
}

/* ---------- "Mandar a Órbita" desde cada video terminado ---------- */
window.mandarAOrbita=function(f,t){
  const m=modalOrb(`<span class="eyeb">Publicar</span><h2 style="font-size:30px;margin:8px 0 6px">¿En qué cuentas <em>sale?</em></h2>
   <p style="color:var(--text-2)">Elegí las cuentas. Queda para aprobar y toma el próximo horario libre de cada una.</p>
   <div class="selcuentas">${CUENTAS.map(c=>`<label>${ICR[c.red]}<input type="checkbox" value="${c.k}" ${c.activa&&c.k!=='yt'?'checked':''}> ${arroba(c)}<small>${c.tipo}</small></label>`).join('')}</div>
   <div class="acc" style="margin-top:16px"><button class="btn oro" id="orbMandar">Programar publicación</button><small>Podés cambiarlo antes de aprobar.</small></div>`);
  m.querySelector('#orbMandar').onclick=()=>{const ks=[...m.querySelectorAll('input:checked')].map(i=>i.value);if(!ks.length)return toast('Elegí al menos una cuenta');
    COLA.unshift({id:'q'+(n++),f,t:t||TIT[0],cuentas:ks});m.classList.remove('on');$('#orbBadge').textContent=COLA.length;
    if($('#vOrbita').classList.contains('on'))pintar();toast('Programado: '+ks.length+' cuenta'+(ks.length>1?'s':'')+', esperando tu aprobación')};
};
// botón en la vista de video terminado y en la Biblioteca
const ab=window.abrir;
window.abrir=async function(id){await ab(id);
  if(st.mostrado==='listo'&&!$('#tCuerpo .btnOrb')){const d=$('#tCuerpo .datos');if(d){const t=LISTA.find(x=>x.id===id)||{};
    d.querySelector('#btnBorrar').insertAdjacentHTML('beforebegin',`<button class="btn blanco btnOrb">${ICR.orb.replace('<svg','<svg style="width:16px;height:16px;vertical-align:-3px;margin-right:6px"')}Publicar</button>`);
    d.querySelector('.btnOrb').onclick=()=>mandarAOrbita(t.formato||'basico')}}};
new MutationObserver(()=>{const m=$('#modalEj .caja.grande');if(m&&!m.querySelector('.btnOrb')){const a=m.querySelector('a.btn.oro');if(!a)return;
  const f=(a.getAttribute('href').match(/muestras\/([\w-]+)\.mp4/)||[])[1]||'basico';
  a.insertAdjacentHTML('afterend',`<button class="btn blanco btnOrb">Publicar</button>`);m.querySelector('.btnOrb').onclick=()=>mandarAOrbita(f)}})
  .observe(document.body,{childList:true,subtree:true});
})();

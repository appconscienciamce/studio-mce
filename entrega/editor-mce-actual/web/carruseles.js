// TU EDITOR CONSCIENTE · Carruseles (2026-12-02). De una idea, un guion o un video terminado a un carrusel para Instagram.
// La IA escribe las placas con la marca de la persona (POST /api/carrusel); el diseño se dibuja acá, en el navegador:
// sin costo de imágenes, se edita al instante y baja en PNG listo para subir. Se carga después de extras.js.
(function(){
if(!document.getElementById('carFuentes')){const l=document.createElement('link');l.id='carFuentes';l.rel='stylesheet';
  l.href='https://fonts.googleapis.com/css2?family=Montserrat:wght@500;600;700;800;900&family=Poppins:wght@300;400;500;600;700&family=Playfair+Display:ital,wght@0,700;0,800;1,700&family=DM+Mono:wght@500&display=swap';document.head.appendChild(l)}
const $$=s=>[...document.querySelectorAll(s)];
const API=(u,o={})=>fetch(u,{...o,headers:{...H(),'Content-Type':'application/json',...(o.headers||{})}});
const toast=t=>{let e=document.querySelector('.toast');if(!e){e=document.createElement('div');e.className='toast';document.body.appendChild(e)}e.textContent=t;e.classList.add('on');clearTimeout(e._t);e._t=setTimeout(()=>e.classList.remove('on'),2600)};
const copiar=t=>{(navigator.clipboard?navigator.clipboard.writeText(t):Promise.reject()).catch(()=>{const a=document.createElement('textarea');a.value=t;document.body.appendChild(a);a.select();document.execCommand('copy');a.remove()});toast('Copiado')};
const fecha=s=>{try{return new Date(s).toLocaleDateString('es',{day:'numeric',month:'short'})}catch(e){return ''}};

/* ---------- diseños ---------- */
const PLANTILLAS=[
 {id:'noche',nom:'Noche',fondo:['#0E1411','#070908'],tit:'#F2EEE6',txt:'#B9C2BC',sut:'#6C7A72'},
 {id:'papel',nom:'Papel',fondo:['#F4EFE6','#EAE3D6'],tit:'#1B1A17',txt:'#4A463F',sut:'#8C857A'},
 {id:'color',nom:'Tu color',fondo:null,tit:null,txt:null,sut:null},
 {id:'impacto',nom:'Impacto · tu foto',foto:true},
 {id:'suave',nom:'Suave · tu foto',foto:true},
];
const esFoto=()=>!!(PLANTILLAS.find(p=>p.id===dis.plantilla)||{}).foto;
// (2026-12-12, Alex) COMBINACIONES DE COLOR para historias, como las de las cuentas de referencia (REFERENCIAS.md):
// caja = fondo del rótulo, fg = su letra, hl/hlFg = la palabra resaltada (*así*), fondo/tit/txt = versión sin foto.
// Se elige una para toda la secuencia, se puede alternar claro/oscuro entre historias y cambiar el color de una sola.
const COMBOS=[
 {id:'marca',nom:'Tu marca'},
 {id:'mostaza',nom:'Negro, blanco y mostaza',caja:'#111111',fg:'#FFFFFF',caja2:'#FFFFFF',fg2:'#111111',hl:'#F2B632',hlFg:'#111111',fondo:['#1C1913','#0A0907'],tit:'#F5EFE3',txt:'rgba(245,239,227,.84)'},
 {id:'rojo',nom:'Negro, blanco y rojo',caja:'#111111',fg:'#FFFFFF',caja2:'#FFFFFF',fg2:'#111111',hl:'#FF3B5C',hlFg:'#FFFFFF',fondo:['#161616','#050505'],tit:'#FFFFFF',txt:'rgba(255,255,255,.86)'},
 {id:'blanco',nom:'Blanco, negro y rojo',caja:'#FFFFFF',fg:'#111111',caja2:'#111111',fg2:'#FFFFFF',hl:'#E5484D',hlFg:'#FFFFFF',fondo:['#F6F4F0','#E9E5DE'],tit:'#111111',txt:'rgba(17,17,17,.8)'},
 {id:'crema',nom:'Café, crema y terracota',caja:'#2A211B',fg:'#F5EEE3',caja2:'#F5EEE3',fg2:'#2A211B',hl:'#E07A5F',hlFg:'#FFFFFF',fondo:['#F4EDE2','#E7DCCB'],tit:'#2A211B',txt:'rgba(42,33,27,.8)'},
 {id:'rosa',nom:'Blanco, ciruela y rosa',caja:'#FFFFFF',fg:'#2B1B22',caja2:'#2B1B22',fg2:'#FFFFFF',hl:'#F2B8C6',hlFg:'#2B1B22',fondo:['#F8EEF0','#EED9DF'],tit:'#2B1B22',txt:'rgba(43,27,34,.8)'},
 {id:'bosque',nom:'Bosque, crema y oro',caja:'#1F3A2E',fg:'#F5EEE3',caja2:'#F5EEE3',fg2:'#1F3A2E',hl:'#E9C46A',hlFg:'#1F3A2E',fondo:['#1F3A2E','#11231B'],tit:'#F5EEE3',txt:'rgba(245,238,227,.84)'},
 {id:'azul',nom:'Azul, blanco y amarillo',caja:'#14213D',fg:'#FFFFFF',caja2:'#FFFFFF',fg2:'#14213D',hl:'#FFD23F',hlFg:'#14213D',fondo:['#14213D','#0A1222'],tit:'#FFFFFF',txt:'rgba(255,255,255,.85)'},
];
// combinación de la historia i (la propia de esa historia, o la de la secuencia; con «alternar», en las pares se dan vuelta las cajas)
function comboDe(i){const s=(actual&&actual.slides[i])||{};let K=COMBOS.find(c=>c.id===(s.combo||dis.combo))||COMBOS[0];
  if(K.id==='marca'){const a=dis.acento||'#E5484D';K={...K,caja:'#111111',fg:'#FFFFFF',caja2:'#FFFFFF',fg2:'#111111',hl:a,hlFg:tinta(a),fondo:null}}
  if(!s.combo&&String(dis.alternar)==='1'&&i%2===1)K={...K,caja:K.caja2,fg:K.fg2,caja2:K.caja,fg2:K.fg,...(K.fondo?{fondo:[K.tit,mezcla(K.tit,'#000000',.08)],tit:K.fondo[0],txt:K.fondo[0]}:{})};
  return K}
// la palabra resaltada: en caja oscura va en letra de color (como «grupo de entrenamiento» en mostaza); en caja clara, en caja de color
const resalte=(K,caja)=>luz(caja)<.45?{hlFg:K.hl}:{hlBg:K.hl,hlFg:K.hlFg};
const ACENTOS=['#3FCF8E','#C9A96E','#E07A5F','#7C6CF2','#3FA7D6','#E8B4BC','#F2C94C'];
const LETRAS={serif:{nom:'Elegante',tit:"'Playfair Display'",peso:'700'},moderna:{nom:'Moderna',tit:"'Montserrat'",peso:'800'}};
const MEDIDAS={'45':{nom:'4:5 vertical',w:1080,h:1350},'11':{nom:'1:1 cuadrado',w:1080,h:1080}};
const HIST={w:1080,h:1920};
// textos de la pantalla según el tipo: carrusel (feed) o historias (9:16)
const TIPOS={carrusel:{eyeb:'Carruseles',h2:'Tus ideas, <em>en carrusel.</em>',sub:'Escribí una idea o un guion, o elegí uno de tus videos. La IA arma las placas con tu marca; vos las retocás y las bajás listas para Instagram.',cant:[5,7,10],def:7,lbl:'Cantidad de placas',btn:'Crear carrusel',una:'placa',varias:'placas',ph:'Ej.: que cierre invitando a comentar «QUIERO»'},
 historias:{eyeb:'Historias',h2:'Tus historias, <em>en 3 pasos.</em>',sub:'Contá de qué querés hablar, elegí qué querés lograr y la IA te arma las historias listas para subir: imágenes verticales con tu marca y un sticker sugerido para cada una.',cant:[3,5,7],def:5,lbl:'Cantidad de historias',btn:'Crear mis historias',una:'historia',varias:'historias',ph:'Ej.: que la última invite a responder «QUIERO» por mensaje'}};
// (2026-12-12, pedido de Santi) ESTUDIO DE HISTORIAS: se elige el objetivo y sale la secuencia (etapas en orden).
// La cantidad de historias = la cantidad de etapas. Cada etapa se puede renombrar, sacar, sumar o mover antes de crear.
// (2026-12-12 v2, Alex: "no termino de entenderlo") 3 pasos guiados: 4 objetivos grandes (principal:1) y el resto en «Más objetivos».
const OBJETIVOS=[
 {id:'conectar',principal:1,nom:'Conectar',sub:'Que te conozcan y confíen en vos',et:[['Gancho','un momento real que despierte curiosidad'],['Tu momento','qué estás viviendo o haciendo, como si lo vieran en vivo'],['Detrás de escena','algo que nadie ve de tu trabajo o tu vida'],['Lo que pensás','tu mirada sobre eso, en una idea'],['Pregunta','cerrá con una pregunta para que te respondan']]},
 {id:'vender',principal:1,nom:'Vender',sub:'Llevar a la acción con una oferta clara',et:[['Gancho','nombrá el dolor de quien mira en una pregunta'],['Problema','por qué le pasa, sin culparlo'],['Lo que cambia','cómo se ve la vida resuelta'],['Prueba','un caso, un resultado real o tu experiencia'],['Oferta','qué ofrecés, en simple'],['Acción','qué tiene que hacer ahora (link o palabra clave)']]},
 {id:'ensenar',principal:1,nom:'Enseñar',sub:'Dar valor y posicionarte como referente',et:[['Gancho','el error o mito que vas a desarmar'],['Por qué importa','qué se pierde por no saberlo'],['Paso 1','primer paso, concreto'],['Paso 2','segundo paso, concreto'],['Paso 3','tercer paso, concreto'],['Guardalo','invitá a guardar o compartir']]},
 {id:'comunidad',principal:1,nom:'Que te respondan',sub:'Preguntas, encuestas y mensajes',et:[['Pregunta','una pregunta fácil de responder'],['Encuesta','dos opciones claras para votar'],['Tu opinión','qué pensás vos y por qué'],['Debate','una idea que invite a opinar'],['Invitación','que te escriban por mensaje']]},
 {id:'trayectoria',nom:'Contar mi historia',sub:'Tu historia: de dónde venís y por qué te pueden creer',et:[['Gancho','una frase que despierte curiosidad por tu historia'],['De dónde vengo','el punto de partida, concreto y humano'],['El quiebre','el momento que lo cambió todo'],['Lo que aprendí','la lección, sin sermón'],['Hoy','dónde estás ahora y qué hacés'],['Cierre','invitá a responder o a seguirte']]},
 {id:'lifestyle',nom:'Mostrar mi día',sub:'Tu día real para que te conozcan y conecten',et:[['Gancho','abrí con un momento del día que genere intriga'],['Momento','qué estás haciendo, como si lo vieran en vivo'],['Detrás de escena','algo que nadie ve de tu trabajo o tu vida'],['Reflexión','lo que pensás de eso, en una idea'],['Pregunta','cerrá con una pregunta para que respondan']]},
 {id:'lanzamiento',nom:'Lanzamiento',sub:'Generar expectativa antes de abrir algo nuevo',et:[['Intriga','algo se viene, sin decir qué'],['Problema','el problema que resuelve'],['Revelación','qué es'],['Beneficios','2 o 3 cosas que gana quien entra'],['Urgencia','por qué ahora (fecha, cupos)'],['Acción','anotate, respondé o tocá el link']]},
 {id:'otro',nom:'Otro objetivo',sub:'Una secuencia simple que adaptás a lo que quieras',et:[['Gancho','frená el scroll'],['Contexto','de qué se trata'],['Desarrollo','la idea central'],['Cierre','qué tiene que hacer quien mira']]},
];
const DIS0={plantilla:'noche',acento:'#3FCF8E',letra:'serif',medida:'45',usuario:''};

/* ---------- estilos ---------- */
const css=document.createElement('style');css.textContent=`
.carrx{display:grid;grid-template-columns:minmax(0,1fr) 300px;gap:28px;align-items:start}
.carrx .formx{gap:16px}
.objs{display:grid;grid-template-columns:repeat(auto-fill,minmax(150px,1fr));gap:10px}
.obj{text-align:left;border:1px solid var(--linea);border-radius:14px;padding:12px 13px;background:#0A0A0D;transition:.15s}
.obj:hover{border-color:var(--oroOsc)}.obj.on{border-color:var(--oro);box-shadow:0 0 0 1px var(--oro)}
.obj b{display:block;font-size:14px}.obj small{display:block;color:var(--tenue);font-size:11.5px;line-height:1.35;margin-top:3px}
.obj i{display:flex;gap:3px;margin-top:9px}.obj i s{flex:1;height:14px;border-radius:3px;background:rgba(255,255,255,.1)}.obj.on i s{background:rgba(77,131,255,.35)}
.carrx.solo{grid-template-columns:minmax(0,1fr)}.carrx.solo .formx{max-width:860px}
.pasoH{font-family:var(--ancha);font-size:11px;letter-spacing:.2em;text-transform:uppercase;color:var(--oro2);margin:14px 0 -4px;font-weight:700}
.pasoH:first-child{margin-top:0}
.objs:not(.chicos){grid-template-columns:repeat(4,minmax(0,1fr))}
.objs:not(.chicos) .obj{padding:16px 15px}.objs:not(.chicos) .obj b{font-size:15.5px}
.objs.chicos{margin-top:10px}.objs[hidden]{display:none!important}
.masObj{margin-top:10px;font-size:12.5px;color:var(--oro2);border:0;background:none;padding:2px 0}
.masObj:hover{color:var(--hueso)}
.tels{display:grid;grid-template-columns:repeat(auto-fill,minmax(112px,1fr));gap:12px}
.tel{aspect-ratio:9/16;border-radius:16px;padding:12px 11px;display:flex;flex-direction:column;gap:7px;position:relative;overflow:hidden;
 background:linear-gradient(170deg,color-mix(in srgb,var(--ac) 22%,#0d0b17),#0b0a12 70%);border:1px solid rgba(255,255,255,.09);box-shadow:0 10px 26px rgba(0,0,0,.35)}
.tel::before{content:'';position:absolute;top:7px;left:10px;right:10px;height:2px;border-radius:2px;background:rgba(255,255,255,.18)}
.tel .tn{font-family:var(--ancha);font-size:9.5px;letter-spacing:.14em;color:rgba(255,255,255,.55);margin-top:6px}
.tel i{width:22px;height:3px;border-radius:2px;background:var(--ac);margin-top:auto}
.tel b{font-size:14.5px;line-height:1.2}
.tel small{font-size:11px;line-height:1.35;color:rgba(255,255,255,.62);margin-bottom:auto}
.ajus{margin-top:14px;border:1px solid var(--linea);border-radius:14px;padding:0 14px}
.ajus summary{cursor:pointer;padding:12px 0;font-size:13px;color:var(--hueso2);list-style:none}
.ajus summary::before{content:'▸ ';color:var(--oro2)}.ajus[open] summary::before{content:'▾ '}
.ajus[open]{padding-bottom:14px}.ajusNota{font-size:12px;color:var(--tenue);margin:0 0 8px}
@media(max-width:820px){.objs:not(.chicos){grid-template-columns:repeat(2,minmax(0,1fr))}}
.secu{display:flex;gap:10px;overflow-x:auto;padding:4px 2px 10px}
.eta{flex:none;width:118px;aspect-ratio:9/14;border:1px solid var(--linea);border-radius:12px;background:#0A0A0D;padding:9px;display:flex;flex-direction:column;gap:6px;position:relative}
.eta .nro{font-family:var(--ancha);font-size:9px;letter-spacing:.16em;color:var(--tenue)}
.eta input{background:none;border:0;border-bottom:1px solid transparent;font-weight:600;font-size:13px;padding:0;outline:none;width:100%}
.eta input:focus{border-bottom-color:var(--oroOsc)}
.eta small{color:var(--tenue);font-size:10.5px;line-height:1.3;flex:1;overflow:hidden}
.eta .ctl{display:flex;gap:2px}.eta .ctl button{flex:1;font-size:12px;color:var(--hueso2);border:1px solid var(--linea);border-radius:7px;padding:1px 0}
.eta .ctl button:hover{border-color:var(--oroOsc);color:var(--hueso)}
.eta.mas{align-items:center;justify-content:center;color:var(--oro2);font-size:13px;border-style:dashed;cursor:pointer}
.placas.tira{display:flex;overflow-x:auto;gap:14px;padding-bottom:12px}
.placas.tira .placa{flex:none;width:200px}
.placa .etq{font-family:var(--ancha);font-size:9.5px;letter-spacing:.18em;text-transform:uppercase;color:var(--oro)}
.placa .ctl2{display:flex;gap:4px}.placa .ctl2 button{font-size:11.5px;color:var(--oro2);border:1px solid var(--linea);border-radius:99px;padding:2px 9px}
.placa .ctl2 button:hover{border-color:var(--oroOsc)}.placa .ctl2 button:disabled{opacity:.4}
.placas{display:grid;grid-template-columns:repeat(auto-fill,minmax(190px,1fr));align-items:start;gap:16px;margin-top:6px}
.placa{display:flex;flex-direction:column;gap:8px}
.placa canvas{width:100%;height:auto;border-radius:12px;border:1px solid var(--linea);display:block;background:#000;cursor:zoom-in}
.placa input,.placa textarea{width:100%;background:#0A0A0D;border:1px solid var(--linea);border-radius:10px;padding:8px 10px;font-size:12.5px;outline:none;line-height:1.45}
.placa input{font-weight:600}.placa textarea{min-height:84px;resize:vertical}
.placa input:focus,.placa textarea:focus{border-color:var(--oroOsc)}
.placa .np{display:flex;align-items:center;font-family:var(--ancha);font-weight:800;font-size:9.5px;letter-spacing:.18em;text-transform:uppercase;color:var(--tenue)}
.placa .np button{margin-left:auto;font-family:var(--sans);font-weight:500;letter-spacing:0;text-transform:none;font-size:11.5px;color:var(--oro2);padding:2px 8px;border-radius:99px;border:1px solid var(--linea)}
.swx{display:flex;gap:8px;flex-wrap:wrap;align-items:center}
.swx button{width:28px;height:28px;border-radius:50%;border:2px solid transparent;box-shadow:inset 0 0 0 1px rgba(255,255,255,.15)}
.swx button.on{border-color:var(--hueso)}
.swx input[type=color]{width:32px;height:32px;border:0;background:none;padding:0;cursor:pointer}
.combos{display:grid;grid-template-columns:minmax(0,1fr);gap:5px}
.combo{display:flex;align-items:center;gap:4px;padding:6px 7px;border-radius:10px;border:1px solid var(--linea);background:#0A0A0D;text-align:left}
.combo:hover{border-color:var(--oroOsc)}.combo.on{border-color:var(--oro);box-shadow:0 0 0 1px var(--oro)}
.combo span{white-space:nowrap;font:700 11px/1 var(--sans);padding:5px 5px;border-radius:5px;box-shadow:inset 0 0 0 1px rgba(255,255,255,.12)}
.combo i{width:9px;height:9px;border-radius:50%;flex:none}
.combo span b{font:inherit}
.combo small{font-size:10.5px;color:var(--hueso2);margin:0 0 0 3px!important;line-height:1.2}
.alt{display:flex!important;align-items:center;gap:7px;margin:10px 0 4px!important;text-transform:none!important;letter-spacing:0!important;font:400 12.5px var(--sans)!important;color:var(--hueso2)!important;cursor:pointer}
.tuMarca{display:flex;align-items:center;gap:10px;padding:10px 12px;border-radius:12px;border:1px solid var(--linea);background:#0A0A0D}
.tuMarca span{width:22px;height:22px;border-radius:50%;flex:none;box-shadow:inset 0 0 0 1px rgba(255,255,255,.2)}
.tuMarca b{font-size:14px}.tuMarca small{color:var(--tenue);font-size:12px;margin:0!important;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.tuMarca button{margin-left:auto;font-size:12px;color:var(--oro2);border:1px solid var(--linea);border-radius:99px;padding:3px 10px}
.histo{display:flex;gap:10px;overflow-x:auto;padding-bottom:6px;margin:0 0 22px}
.histo button{flex:none;max-width:220px;text-align:left;padding:10px 12px;border-radius:12px;border:1px solid var(--linea);background:var(--panel);font-size:12.5px}
.histo button:hover,.histo button.on{border-color:var(--oroOsc)}
.histo button small{display:block;color:var(--tenue);font-size:11px;margin-top:2px}
.selv{width:100%}
.lupa{position:fixed;inset:0;z-index:95;background:rgba(0,0,0,.82);display:flex;align-items:center;justify-content:center;padding:24px;cursor:zoom-out}
.placa .bf{display:none}#carRes.confoto .placa .bf{display:inline-block;margin-left:6px}
#carRes.confoto .placa .np button[data-b]{margin-left:auto}
.fotx{display:grid;grid-template-columns:repeat(auto-fill,minmax(96px,1fr));gap:8px;margin-top:12px}
.fotx button{aspect-ratio:4/5;border-radius:10px;overflow:hidden;border:2px solid transparent;padding:0;background:#111}
.fotx button:hover,.fotx button.on{border-color:var(--oro2)}
.fotx img{width:100%;height:100%;object-fit:cover;display:block}
.lupa img{max-width:100%;max-height:100%;border-radius:14px;box-shadow:0 30px 80px rgba(0,0,0,.6)}
@media(max-width:1000px){.carrx{grid-template-columns:1fr}}
.placa{position:relative}.placa canvas{cursor:pointer}
.edPl{align-items:flex-start;overflow:auto}
.edCaja{display:grid;grid-template-columns:minmax(0,1fr) 380px;gap:22px;width:min(1120px,100%);margin:auto;cursor:default}
.edVista canvas{width:100%;max-height:84vh;object-fit:contain;border-radius:14px;box-shadow:0 30px 80px rgba(0,0,0,.6);display:block}
.edPanel{background:var(--panel);border:1px solid var(--linea);border-radius:18px;padding:18px;max-height:88vh;overflow:auto}
.edBarra{display:flex;flex-wrap:wrap;gap:6px;margin:12px 0 4px}
.edBarra button{font-size:12.5px;color:var(--hueso);border:1px solid var(--linea);border-radius:9px;padding:6px 10px;background:#0A0A0D}
.edBarra button:hover{border-color:var(--oroOsc)}
.edBarra .bgm{background:var(--oro);color:#08142E;padding:0 5px;border-radius:4px;font-weight:700}
.edTam{display:inline-flex;align-items:center;gap:4px;margin-left:auto}.edTam em{font-style:normal;font-size:12px;color:var(--tenue);min-width:44px;text-align:center}
.edL{display:block;font-family:var(--ancha);font-size:10.5px;letter-spacing:.16em;text-transform:uppercase;color:var(--oro2);margin:14px 0 6px}
.edF{white-space:pre-wrap;background:#0A0A0D;border:1px solid var(--linea);border-radius:10px;padding:10px 12px;font-size:15px;line-height:1.5;outline:none;min-height:44px}
.edF.largo{min-height:90px}.edF:focus{border-color:var(--oro)}
.edF .hl{color:var(--oro2);font-weight:700}.edF .ul{text-decoration:underline;text-underline-offset:3px}
.edF .bg{background:var(--oro);color:#08142E;border-radius:4px;padding:0 3px}
.sw12{display:flex;flex-wrap:wrap;gap:6px}
.sw12 button{width:24px;height:24px;border-radius:50%;border:2px solid transparent;box-shadow:inset 0 0 0 1px rgba(255,255,255,.25)}
.sw12 button.on{border-color:var(--hueso)}.sw12 .auto{background:#0A0A0D!important;color:var(--hueso2);font-size:11px;font-weight:700}
@media(max-width:860px){.edCaja{grid-template-columns:1fr}.edVista canvas{max-height:52vh}}
.chips.galx{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px}
.galx button{display:flex;flex-direction:column;gap:5px;padding:6px;border-radius:12px;border:1px solid var(--linea);background:#0A0A0D;font-size:11.5px;color:var(--hueso2);text-align:left}
.galx button:hover{border-color:var(--oroOsc)}.galx button.on{border-color:var(--oro);box-shadow:0 0 0 1px var(--oro);color:var(--hueso)}
.galx canvas{width:100%;height:auto;border-radius:7px;display:block;background:#000}
.fprs{display:flex;gap:10px;overflow-x:auto;padding:2px 2px 8px}
.fpr{flex:none;width:118px;position:relative;display:flex;flex-direction:column;gap:5px;padding:6px;border-radius:12px;border:1px solid var(--linea);background:#0A0A0D;text-align:left;font-size:12px}
.fpr img,.fpr i{width:100%;aspect-ratio:4/5;object-fit:cover;border-radius:8px;display:flex;align-items:center;justify-content:center;font-style:normal;font-size:26px;color:var(--oro2);background:rgba(255,255,255,.04)}
.fpr b{font-weight:600;line-height:1.25}.fpr:hover{border-color:var(--oroOsc)}.fpr.on{border-color:var(--oro);box-shadow:0 0 0 1px var(--oro)}
.fpr .tuyo{position:absolute;top:10px;left:10px;font-size:9.5px;font-weight:700;letter-spacing:.08em;text-transform:uppercase;background:var(--oro);color:#08142E;border-radius:99px;padding:2px 7px}
.fpr s{position:absolute;top:8px;right:8px;text-decoration:none;font-size:11px;width:20px;height:20px;border-radius:50%;background:rgba(0,0,0,.6);color:#fff;display:none;align-items:center;justify-content:center}
.fpr:hover s{display:flex}.fpr.nuevo{border-style:dashed;color:var(--oro2)}
`;document.head.appendChild(css);

/* ---------- menú y vista ---------- */
const ICO='<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><rect x="7" y="4" width="10" height="16" rx="1.5"/><path d="M3 6v12M21 6v12"/></svg>';
const nav=document.querySelector('.navx');
const marca=nav.querySelector('[data-v=vMarca]');
const ICOH='<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><rect x="6" y="2.5" width="12" height="19" rx="2.5"/><path d="M9 5.5h6"/><circle cx="12" cy="13" r="3"/></svg>';
const bt=document.createElement('button');bt.dataset.v='vCarr';bt.dataset.tipo='carrusel';bt.innerHTML=ICO+'Carruseles';
const bh=document.createElement('button');bh.dataset.v='vHist';bh.dataset.tipo='historias';bh.innerHTML=ICOH+'Historias';
marca.before(bt);marca.before(bh);
[bt,bh].forEach(x=>x.onclick=()=>{$$('.navx button').forEach(b=>b.classList.toggle('on',b===x));st.actual=null;clearTimeout(st.timer);pintarLista();mostrar('vCarr');ponerTipo(x.dataset.tipo);pintarInicio()});

$('main').insertAdjacentHTML('beforeend',`
<section class="vista" id="vCarr"><span class="eyeb" id="carEyeb">Carruseles</span><h2 id="carH2">Tus ideas, <em>en carrusel.</em></h2>
 <p class="sub" id="carSub"></p>
 <div class="histo" id="carHisto"></div>
 <div class="carrx"><div class="formx" id="carForm">
  <h4 class="pasoH hiS">01 · ¿De qué querés hablar?</h4>
  <div class="campo2"><label id="carFuenteLbl">¿De dónde sale?</label>
   <div class="seg" id="carFuente"><button data-f="texto" class="on">Una idea o guion</button><button data-f="video">Uno de mis videos</button></div></div>
  <div class="campo2" id="carTexto"><div class="cam caja2" style="margin-top:0"><textarea class="pedido" id="carIdea" maxlength="6000" placeholder="Ej.: 5 señales de que estás creando desde el miedo y no desde lo que sos… Podés pegar un guion entero."></textarea></div></div>
  <div class="campo2" id="carVideo" style="display:none"><select class="campo selv" id="carSel"></select><small>Usa lo que dijiste en ese video.</small></div>
  <h4 class="pasoH hiS">02 · ¿Qué querés lograr?</h4>
  <div class="campo2 hiS" id="histObj"><div class="objs" id="histObjs"></div>
   <button type="button" class="masObj" id="histMasObj">Más objetivos ▾</button><div class="objs chicos" id="histObjs2" hidden></div></div>
  <h4 class="pasoH hiS" id="histP3">03 · Así van a quedar</h4>
  <div class="campo2 hiS" id="histSec"><div class="tels" id="histTels"></div>
   <details class="ajus" id="histAjus"><summary>Ajustar etapas e indicaciones</summary>
    <p class="ajusNota">Renombrá, mové, sacá o sumá historias (de 3 a 9).</p><div class="secu" id="histSecu"></div><div id="histIndVa"></div></details></div>
  <div class="campo2" id="carCantCampo"><label id="carCantLbl">Cantidad de placas</label><div class="chips" id="carCant"></div></div>
  <div class="campo2" id="carIndCampo"><label>Indicaciones <small style="display:inline;margin:0;text-transform:none;letter-spacing:0;font-family:var(--sans);font-weight:400">(opcional)</small></label>
   <input class="campo" id="carInd" maxlength="600" placeholder="Ej.: que cierre invitando a comentar «QUIERO»"></div>
  <div class="campo2" id="carFmtCampo"><label>Tu formato <small style="display:inline;margin:0;text-transform:none;letter-spacing:0;font-family:var(--sans);font-weight:400">(opcional)</small></label>
   <div class="fprs" id="carFmts"></div><small id="carFmtAyuda"></small></div>
  <div class="acc"><button class="btn oro" id="carCrear">Crear carrusel</button><small id="carNota">Tarda unos 20 a 40 segundos.</small></div>
 </div>
 <div class="usox" id="carDis"></div></div>
 <div id="carRes"></div></section>`);

/* ---------- estado ---------- */
let fuente='texto', cant=7, tipo='carrusel', actual=null, dis={...DIS0}, guardarT=null;
let FORMS=[],selF='';   // formatos propios (2026-12-20)
let obj='conectar', etapas=OBJETIVOS[0].et.map(([nombre,guia])=>({nombre,guia}));
function pintarObjs(){
  const bot=o=>`<button type="button" class="obj ${o.id===obj?'on':''}" data-o="${o.id}"><b>${o.nom}</b><small>${o.sub}</small></button>`;
  $('#histObjs').innerHTML=OBJETIVOS.filter(o=>o.principal).map(bot).join('');
  $('#histObjs2').innerHTML=OBJETIVOS.filter(o=>!o.principal).map(bot).join('');
  if(!(OBJETIVOS.find(o=>o.id===obj)||{}).principal)$('#histObjs2').hidden=false;
  $('#histMasObj').textContent=$('#histObjs2').hidden?'Más objetivos ▾':'Menos objetivos ▴';
  $$('#histObj .obj').forEach(b=>b.onclick=()=>{obj=b.dataset.o;etapas=OBJETIVOS.find(o=>o.id===obj).et.map(([nombre,guia])=>({nombre,guia}));pintarObjs();pintarSecu()});
}
$('#histMasObj').onclick=()=>{$('#histObjs2').hidden=!$('#histObjs2').hidden;pintarObjs()};
// vista previa: cada historia como una pantalla de celular (solo mirar); para cambiarlas, «Ajustar etapas»
function pintarTels(){
  const n=etapas.length;$('#histP3').textContent=`03 · Así van a quedar: ${n} historias`;
  $('#histTels').style.setProperty('--ac',dis.acento||'#4D83FF');
  $('#histTels').innerHTML=etapas.map((e,i)=>`<div class="tel"><span class="tn">${i+1}/${n}</span><i></i><b>${esc(e.nombre||'Historia '+(i+1))}</b><small>${esc(e.guia||'')}</small></div>`).join('');
}
// en historias el diseño sale de «Mi marca»: el panel de Diseño aparece recién con el resultado, para cambiar el look
function ajustarDis(){const ocultar=tipo==='historias'&&!actual;
  $('#carDis').style.display=ocultar?'none':'';$('.carrx').classList.toggle('solo',ocultar);
  $('#carNota').textContent=tipo==='historias'?`Tarda unos 30 segundos. Recibís ${etapas.length} imágenes verticales para subir, con un sticker sugerido en cada una.`:'Tarda unos 20 a 40 segundos.'}
function pintarSecu(){pintarTels();if(tipo==='historias')ajustarDis();
  $('#histSecu').innerHTML=etapas.map((e,i)=>`<div class="eta" data-i="${i}"><span class="nro">${String(i+1).padStart(2,'0')}</span><input value="${esc(e.nombre)}" maxlength="40"><small>${esc(e.guia||'')}</small>
    <span class="ctl"><button type="button" data-m="-1" title="Mover antes" ${i?'':'disabled'}>‹</button><button type="button" data-m="1" title="Mover después" ${i<etapas.length-1?'':'disabled'}>›</button><button type="button" data-x title="Sacar" ${etapas.length>3?'':'disabled'}>✕</button></span></div>`).join('')
    +(etapas.length<9?'<div class="eta mas" id="histMas">＋ Etapa</div>':'');
  $$('#histSecu .eta[data-i]').forEach(d=>{const i=+d.dataset.i;
    d.querySelector('input').oninput=e=>{etapas[i].nombre=e.target.value;pintarTels()};
    d.querySelectorAll('[data-m]').forEach(b=>b.onclick=()=>{const j=i+ +b.dataset.m;[etapas[i],etapas[j]]=[etapas[j],etapas[i]];pintarSecu()});
    d.querySelector('[data-x]').onclick=()=>{etapas.splice(i,1);pintarSecu()}});
  const m=$('#histMas');if(m)m.onclick=()=>{etapas.splice(etapas.length-1,0,{nombre:'Nueva etapa',guia:''});pintarSecu()};
}
try{dis={...DIS0,...JSON.parse(localStorage.getItem('carDis')||'{}')}}catch(e){}
$$('#carFuente button').forEach(b=>b.onclick=()=>{fuente=b.dataset.f;$$('#carFuente button').forEach(x=>x.classList.toggle('on',x===b));
  $('#carTexto').style.display=fuente==='texto'?'':'none';$('#carVideo').style.display=fuente==='video'?'':'none'});
function ponerTipo(tp){if(tp!==tipo){actual=null;$('#carRes').innerHTML=''}tipo=tp;const T=TIPOS[tp];
  $('#carEyeb').textContent=T.eyeb;$('#carH2').innerHTML=T.h2;$('#carSub').textContent=T.sub;$('#carCantLbl').textContent=T.lbl;
  $('#carCrear').textContent=T.btn;$('#carInd').placeholder=T.ph;cant=T.def;
  $('#carIdea').placeholder=tp==='historias'?'Ej.: el día que dejé mi trabajo para dedicarme a esto, qué sentí y qué aprendí… Podés pegar un guion entero.':'Ej.: 5 señales de que estás creando desde el miedo y no desde lo que sos… Podés pegar un guion entero.';
  const hi=tp==='historias';$$('#carForm .hiS').forEach(e=>e.style.display=hi?'':'none');$('#carCantCampo').style.display=hi?'none':'';
  $('#carFuenteLbl').style.display=hi?'none':'';
  // en historias las indicaciones van dentro de «Ajustar»; en carruseles, a la vista
  if(hi)$('#histIndVa').appendChild($('#carIndCampo'));else $('#carCantCampo').after($('#carIndCampo'));
  if(hi){pintarObjs();pintarSecu()}
  ajustarDis();pintarFmts();
  $('#carCant').innerHTML=T.cant.map(n=>`<button class="chipx ${n===cant?'on':''}" data-n="${n}">${n}</button>`).join('');
  $$('#carCant button').forEach(b=>b.onclick=()=>{cant=+b.dataset.n;$$('#carCant button').forEach(x=>x.classList.toggle('on',x===b))});}
ponerTipo('carrusel');

async function pintarInicio(){
  const vs=LISTA.filter(t=>t.estado==='listo');
  $('#carSel').innerHTML=vs.length?vs.map(t=>`<option value="${t.id}">${esc(t.nombre.replace(/\.[^.]+$/,''))} · ${fecha(t.creado)}</option>`).join(''):'<option value="">Todavía no tenés videos terminados</option>';
  await tomarMarca();
  await cargarFotos();pintarDis();pintarHisto();cargarFormatos();if(tipo==='historias')pintarTels();
}
async function pintarHisto(){
  let cs=[];try{cs=await (await API('/api/carruseles')).json()}catch(e){}
  cs=cs.filter(c=>(c.tipo||'carrusel')===tipo);
  $('#carHisto').innerHTML=cs.length?cs.map(c=>`<button data-id="${c.id}" class="${actual&&actual.id===c.id?'on':''}">${esc(c.tema)}<small>${c.slides.length} ${TIPOS[tipo].varias} · ${fecha(c.creado)}</small></button>`).join(''):'';
  $$('#carHisto button').forEach(b=>b.onclick=()=>{const c=cs.find(x=>x.id===b.dataset.id);if(c){abrirCar(c)}});
}

/* ---------- la identidad visual sale de «Mi marca» (2026-12-12): color, letra y usuario no se eligen acá ---------- */
let MARCA={};
async function tomarMarca(){try{MARCA=await (await API('/api/marca')).json()}catch(e){MARCA={}}
  if(/^#[0-9a-f]{6}$/i.test(MARCA.color||''))dis.acento=MARCA.color;
  if(MARCA.letra)dis.letra=MARCA.letra;
  dis.usuario=MARCA.usuario||MARCA.nombre||dis.usuario||'';
  if(actual){actual.diseno={...(actual.diseno||{}),acento:dis.acento,letra:dis.letra,usuario:dis.usuario}}}
addEventListener('marca-guardada',()=>tomarMarca().then(()=>{if(document.getElementById('carDis'))pintarDis();if(actual)dibujarTodas()}));
/* ---------- panel de diseño ---------- */
function pintarDis(){
  const d=dis;
  $('#carDis').innerHTML=`<b>Diseño</b>
   <div class="campo2" style="margin-top:6px"><label>Estilo</label><div class="chips galx" data-k="plantilla">${PLANTILLAS.map(p=>`<button type="button" class="${d.plantilla===p.id?'on':''}" data-v="${p.id}"><canvas></canvas>${p.nom}</button>`).join('')}</div>${esFoto()?`<small>${FOTOS.length?'Usa tus fotos de «Recursos». Cambiá la de cada '+TIPOS[tipo].una+' con 🖼 Foto.':'Subí tus fotos en «Recursos» y aparecen de fondo.'}</small>`:''}</div>
   ${tipo==='historias'?`<div class="campo2" style="margin-top:14px"><label>Colores</label><div class="combos">${COMBOS.map(k=>{const K=k.id==='marca'?{caja:'#111111',fg:'#FFFFFF',caja2:'#FFFFFF',fg2:'#111111',hl:d.acento}:k;return `<button type="button" class="combo ${(d.combo||'marca')===k.id?'on':''}" data-c="${k.id}" title="${k.nom}"><span style="background:${K.caja};color:${K.fg}">A<b style="color:${K.hl}">a</b></span><span style="background:${K.caja2};color:${K.fg2}">Aa</span><i style="background:${K.hl}"></i><small>${k.nom}</small></button>`}).join('')}</div><label class="alt"><input type="checkbox" id="carAlt" ${String(d.alternar)==='1'?'checked':''}> Alternar claro y oscuro entre historias</label><small>Para cambiar el color de una sola historia, tocá 🎨 debajo de ella.</small></div>`:''}
   <div class="campo2" style="margin-top:14px"><label>Tu marca</label><div class="tuMarca"><span style="background:${d.acento}"></span><b style="font-family:${LETRAS[d.letra]?LETRAS[d.letra].tit:'inherit'}">${LETRAS[d.letra]?LETRAS[d.letra].nom:''}</b><small>${esc(d.usuario||'sin usuario')}</small><button type="button" id="carIrMarca">Cambiar</button></div><small>Color, letra y usuario salen de «Mi marca».</small></div>
   <div class="campo2" style="margin-top:14px;${tipo==='historias'?'display:none':''}"><label>Medida</label><div class="chips" data-k="medida">${Object.entries(MEDIDAS).map(([k,v])=>`<button class="chipx ${d.medida===k?'on':''}" data-v="${k}">${v.nom}</button>`).join('')}</div></div>`;
  $$('#carDis .chips').forEach(g=>g.querySelectorAll('button').forEach(b=>b.onclick=()=>cambiarDis(g.dataset.k,b.dataset.v)));
  $$('#carDis .combo').forEach(b=>b.onclick=()=>{if(actual)actual.slides.forEach(x=>delete x.combo);cambiarDis('combo',b.dataset.c)});
  const al=$('#carAlt');if(al)al.onchange=()=>cambiarDis('alternar',al.checked?'1':'');
  $('#carIrMarca').onclick=()=>{const b=document.querySelector('.navx [data-v=vMarca]');if(b)b.click()};
  pintarGaleria();
}
function cambiarDis(k,v,sinRepintar){dis[k]=v;localStorage.setItem('carDis',JSON.stringify(dis));if(!sinRepintar)pintarDis();
  $('#carRes').classList.toggle('confoto',esFoto());
  if(actual){actual.diseno={...dis};dibujarTodas();guardarLuego()}}

/* ---------- crear ---------- */
$('#carCrear').onclick=async()=>{
  const cuerpo={tipo,placas:cant,indicaciones:$('#carInd').value.trim(),diseno:dis,...(selF?{formato:selF}:{})};
  if(tipo==='historias'){const et=etapas.map(e=>({nombre:(e.nombre||'').trim(),guia:e.guia})).filter(e=>e.nombre);
    if(et.length<3){toast('La secuencia necesita al menos 3 etapas');return}
    cuerpo.etapas=et;cuerpo.placas=et.length;cuerpo.objetivo=(OBJETIVOS.find(o=>o.id===obj)||{}).nom||''}
  if(fuente==='texto'){cuerpo.texto=$('#carIdea').value.trim();if(cuerpo.texto.length<12){toast('Contame la idea con un poco más de detalle');$('#carIdea').focus();return}}
  else{cuerpo.tid=$('#carSel').value;if(!cuerpo.tid){toast('Primero terminá un video, o escribí una idea');return}}
  const b=$('#carCrear');b.disabled=true;b.textContent='Escribiendo las '+TIPOS[tipo].varias+'…';
  const r=await API('/api/carrusel',{method:'POST',body:JSON.stringify(cuerpo)}).catch(()=>null);
  const j=r?await r.json().catch(()=>({})):{};
  b.disabled=false;b.textContent=TIPOS[tipo].btn;
  if(!r||!r.ok){toast(j.error||'No se pudo. Probá de nuevo.');return}
  abrirCar(j);pintarHisto();
};

/* ---------- editor de placas ---------- */
function abrirCar(c,quieto){
  if((c.tipo||'carrusel')!==tipo)ponerTipo(c.tipo||'carrusel');
  actual=c;ajustarDis();if(c.diseno&&c.diseno.plantilla){const u=dis.usuario;dis={...DIS0,...c.diseno};if(!dis.usuario)dis.usuario=u;pintarDis()}
  $$('#carHisto button').forEach(b=>b.classList.toggle('on',b.dataset.id===c.id));
  const n=c.slides.length, T=TIPOS[tipo], hi=tipo==='historias';
  $('#carRes').innerHTML=`<div class="cajax"><div class="cabx"><b>${esc(c.tema)}</b><small>${n} ${T.varias}${c.origen?' · del video '+esc(c.origen.replace(/\.[^.]+$/,'')):''}. <b style="display:inline;font-size:inherit;color:var(--oro2)">Doble clic en ${hi?'una historia':'una placa'}</b> para escribir ahí mismo y darle formato (resaltar, subrayar, fondo, tamaño y color).</small></div>
   <div class="acc" style="margin:12px 0 6px;flex-wrap:wrap;gap:8px"><button class="btn oro" id="carBajar">⬇ Descargar las ${n} ${T.varias}</button>
    ${navigator.canShare?'<button class="btn" id="carCompartir">Compartir / guardar en el celu</button>':''}
    <button class="btn chico" id="carComoFmt" style="margin-left:auto" title="Guardá este estilo y estructura para usarlo siempre">★ Guardar como formato</button>
    <button class="btn chico" id="carBorrar">Borrar</button></div>
   <div class="placas ${hi?'tira':''}">${c.slides.map((s,i)=>`<div class="placa" data-i="${i}">${hi?`<span class="etq">${String(i+1).padStart(2,'0')} · ${esc(s.etapa||('Historia '+(i+1)))}</span>`:''}<span class="np">${hi?'':i===0?'Portada':i===n-1?'Cierre':'Placa '+(i+1)}<button class="bf" data-f="${i}">🖼 Foto</button><button data-b="${i}">⬇ PNG</button></span>
     <canvas></canvas><input value="${esc(s.titulo)}" data-k="titulo"><textarea data-k="texto">${esc(s.texto)}</textarea>${hi?`<small style="color:var(--tenue);font-size:11px;margin-top:-2px">Sticker sugerido (lo ponés en Instagram):</small><input data-k="sticker" value="${esc(s.sticker||'')}" placeholder="Ej.: Encuesta: ¿Te pasa? Sí / Todo el tiempo" style="font-weight:400">`:''}
     <span class="ctl2"><button type="button" data-ed="${i}">✎ Escribir</button><button type="button" data-r="${i}">↻ Rehacer</button>${hi?`<button type="button" data-co title="Cambiar el color de esta historia">🎨</button><button type="button" data-mv="-1" ${i?'':'disabled'}>‹</button><button type="button" data-mv="1" ${i<n-1?'':'disabled'}>›</button><button type="button" data-del ${n>3?'':'disabled'}>✕</button>`:''}</span></div>`).join('')}</div>
   <div class="bloque" style="margin-top:22px;${hi?'display:none':''}"><label>Texto para publicar<button id="carCopiar">Copiar</button></label>
    <textarea class="campo" id="carCaption" style="min-height:120px">${esc(c.caption||'')}</textarea></div></div>`;
  $$('#carRes .placa').forEach(p=>{const i=+p.dataset.i;
    p.querySelectorAll('input,textarea').forEach(e=>e.oninput=()=>{actual.slides[i][e.dataset.k]=e.value;if(e.dataset.k!=='sticker')dibujar(i);guardarLuego()});
    {const cv=p.querySelector('canvas');let tc=null;cv.title='Clic: ver grande · Doble clic: escribir';
     cv.onclick=()=>{clearTimeout(tc);tc=setTimeout(()=>lupa(i),260)};cv.ondblclick=e=>{e.preventDefault();clearTimeout(tc);editarPlaca(i)};
     p.querySelector('[data-ed]').onclick=()=>editarPlaca(i)}
    p.querySelector('[data-b]').onclick=()=>bajarUna(i);
    p.querySelector('[data-f]').onclick=()=>elegirFoto(i);
    p.querySelector('[data-r]').onclick=()=>rehacer(i);
    const co=p.querySelector('[data-co]');if(co)co.onclick=()=>{const S=actual.slides[i],act=comboDe(i).id,j=COMBOS.findIndex(k=>k.id===(S.combo||act));S.combo=COMBOS[(j+1)%COMBOS.length].id;dibujar(i);guardarLuego()};
    p.querySelectorAll('[data-mv]').forEach(b=>b.onclick=()=>{const j=i+ +b.dataset.mv,S=actual.slides;[S[i],S[j]]=[S[j],S[i]];guardarLuego();abrirCar(actual,true)});
    const del=p.querySelector('[data-del]');if(del)del.onclick=()=>{actual.slides.splice(i,1);guardarLuego();abrirCar(actual,true)}});
  $('#carRes').classList.toggle('confoto',esFoto());
  $('#carCaption').oninput=e=>{actual.caption=e.target.value;guardarLuego()};
  $('#carCopiar').onclick=()=>copiar($('#carCaption').value);
  $('#carBajar').onclick=bajarTodas;$('#carComoFmt').onclick=()=>dialogoFormato(true);
  if($('#carCompartir'))$('#carCompartir').onclick=compartir;
  $('#carBorrar').onclick=async()=>{if(!confirm('¿Borrar '+(hi?'estas historias':'este carrusel')+'? No se puede deshacer.'))return;
    await API('/api/carruseles',{method:'POST',body:JSON.stringify({id:actual.id,borrar:true})}).catch(()=>null);actual=null;$('#carRes').innerHTML='';ajustarDis();pintarHisto();toast('Borrado')};
  dibujarTodas();if(!quieto)$('#carRes').scrollIntoView({behavior:'smooth',block:'start'});
}
async function rehacer(i){
  const b=document.querySelector(`#carRes [data-r="${i}"]`);if(b){b.disabled=true;b.textContent='Escribiendo…'}
  const r=await API('/api/carrusel/una',{method:'POST',body:JSON.stringify({tipo:actual.tipo,i,slides:actual.slides,indicaciones:$('#carInd').value.trim(),formato:actual.formato||selF||undefined})}).catch(()=>null);
  const j=r?await r.json().catch(()=>({})):{};
  if(!r||!r.ok){toast(j.error||'No se pudo. Probá de nuevo.');if(b){b.disabled=false;b.textContent='↻ Rehacer'}return}
  actual.slides[i]={...actual.slides[i],...j};guardarLuego();abrirCar(actual,true);toast('Listo: '+(actual.tipo==='historias'?'historia':'placa')+' '+(i+1)+' nueva')}
function guardarLuego(){clearTimeout(guardarT);guardarT=setTimeout(()=>{if(actual)API('/api/carruseles',{method:'POST',body:JSON.stringify({id:actual.id,slides:actual.slides,caption:actual.caption,diseno:dis})}).catch(()=>{})},900)}

/* ---------- dibujo ---------- */
const hex=h=>{h=h.replace('#','');if(h.length===3)h=h.split('').map(x=>x+x).join('');const n=parseInt(h,16);return [n>>16&255,n>>8&255,n&255]};
const luz=h=>{const [r,g,b]=hex(h).map(v=>{v/=255;return v<=.03928?v/12.92:Math.pow((v+.055)/1.055,2.4)});return .2126*r+.7152*g+.0722*b};
const mezcla=(a,b,t)=>{const A=hex(a),B=hex(b);return 'rgb('+A.map((v,i)=>Math.round(v+(B[i]-v)*t)).join(',')+')'};
function paleta(){
  const a=dis.acento||'#3FCF8E';
  if(dis.plantilla==='color'){const osc=luz(a)>.4;
    return {fondo:[a,mezcla(a,'#000000',.18)],tit:osc?'#111111':'#FFFFFF',txt:osc?'rgba(17,17,17,.82)':'rgba(255,255,255,.88)',sut:osc?'rgba(17,17,17,.55)':'rgba(255,255,255,.6)',acento:osc?'#111111':'#FFFFFF'}}
  const p=PLANTILLAS.find(x=>x.id===dis.plantilla)||PLANTILLAS[0];
  return {...p,acento:a};
}
function lineas(ctx,t,ancho){const out=[];String(t||'').split('\n').forEach(par=>{let l='';par.split(/\s+/).filter(Boolean).forEach(w=>{const p=l?l+' '+w:w;if(ctx.measureText(p).width>ancho&&l){out.push(l);l=w}else l=p});if(l)out.push(l)});return out}
// achica la letra hasta que el texto entra en el alto disponible
function encajar(ctx,t,fuente,max,min,ancho,alto,inter,may){const q=OV.fs||1;max=Math.round(max*q/2)*2;min=Math.round(min*q/2)*2;if(may)t=String(t||'').toUpperCase();let s=max,ls;for(;s>=min;s-=2){ctx.font=fuente(s);ls=lineas(ctx,t,ancho);if(ls.length*s*inter<=alto)break}return {s,ls}}
// (2026-12-20) lo propio de cada placa, desde el editor de doble clic: fs = tamaño, col = color del título, hlc = color del resaltado y del fondo
let OV={};
function conOV(e){if(!OV.hlc)return e;return e.hlBg?{...e,hlBg:OV.hlc,hlFg:tinta(OV.hlc)}:{...e,hlFg:OV.hlc}}
const titC=(def)=>OV.col||def;
function pintar(cv,i){const S=(actual.slides[i]||{});OV={fs:+S.fs||1,col:/^#[0-9a-f]{6}$/i.test(S.col||'')?S.col:'',hlc:/^#[0-9a-f]{6}$/i.test(S.hlc||'')?S.hlc:''};
  if(actual.tipo==='historias')return pintarHistoria(cv,i);
  if(esFoto())return actual.tipo==='historias'?pintarHistFoto(cv,i):dis.plantilla==='impacto'?pintarImpacto(cv,i):pintarSuave(cv,i);
  const c=actual, n=c.slides.length, s0=c.slides[i], s=sinAst(s0), M=MEDIDAS[dis.medida]||MEDIDAS['45'], W=M.w, Hh=M.h, P=paleta(), L=LETRAS[dis.letra]||LETRAS.serif;
  cv.width=W;cv.height=Hh;const x=cv.getContext('2d');
  const g=x.createLinearGradient(0,0,W*.4,Hh);g.addColorStop(0,P.fondo[0]);g.addColorStop(1,P.fondo[1]);x.fillStyle=g;x.fillRect(0,0,W,Hh);
  if(dis.plantilla!=='color'){const r=x.createRadialGradient(W*.9,Hh*.05,0,W*.9,Hh*.05,W*.9);const [ar,ag,ab]=hex(P.acento);
    r.addColorStop(0,`rgba(${ar},${ag},${ab},${dis.plantilla==='papel'?.14:.18})`);r.addColorStop(1,`rgba(${ar},${ag},${ab},0)`);x.fillStyle=r;x.fillRect(0,0,W,Hh)}
  const m=96, an=W-m*2, tit=sz=>`${L.peso} ${sz}px ${L.tit}, Georgia, serif`, cue=sz=>`400 ${sz}px 'Poppins', system-ui, sans-serif`;
  // pie: usuario y número
  x.textBaseline='alphabetic';x.font="600 26px 'Poppins', sans-serif";x.fillStyle=P.sut;
  if(dis.usuario){x.textAlign='left';x.fillText(dis.usuario,m,Hh-70)}
  x.textAlign='right';x.fillText(`${i+1}/${n}`,W-m,Hh-70);x.textAlign='left';
  x.fillStyle=P.acento;x.fillRect(m,Hh-120,64,4);
  const alto=Hh-m-200;
  if(i===0){ // portada
    const may=dis.letra==='moderna', raw=String(s0.titulo||''), T=medir(x,may?raw.toUpperCase():raw,tit,may?96:116,52,an,alto*.62,1.08);
    const B=s0.texto?medir(x,s0.texto,cue,40,30,an*.92,alto*.3,1.4):null;
    const total=T.h+(B?50+B.h:0);let top=Math.max(m+40,(Hh-140-total)/2);
    x.fillStyle=P.acento;x.fillRect(m,top-48,90,6);
    const eT={fg:titC(P.tit),hlFg:P.acento},eC={fg:P.txt,hlFg:P.acento};
    let y=escribir(x,T,m,top,'left',eT);
    if(B)escribir(x,B,m,y+50,'left',eC);
    x.font="700 26px 'Montserrat', sans-serif";x.fillStyle=P.acento;x.textAlign='right';x.fillText('DESLIZÁ  →',W-m,m+10);x.textAlign='left';
  }else{
    const ult=i===n-1;
    x.font="800 30px 'Montserrat', sans-serif";x.fillStyle=P.acento;x.fillText(ult?'✦':String(i).padStart(2,'0'),m,m+40);
    const may=dis.letra==='moderna', raw=String(s0.titulo||''), T=medir(x,may?raw.toUpperCase():raw,tit,may?74:86,44,an,alto*.4,1.12);
    const C=medir(x,s0.texto,cue,46,30,an,alto-T.h-70,1.45);
    const total=T.h+60+C.h;
    let top=Math.max(m+120,m+80+(alto-total)/2);
    const y=escribir(x,T,m,top,'left',{fg:titC(P.tit),hlFg:P.acento});
    escribir(x,C,m,y+60,'left',{fg:P.txt,hlFg:P.acento});
  }
}
// HISTORIAS 1080x1920: zona segura (Instagram tapa ~250 px arriba y ~340 abajo), texto centrado,
// lugar libre abajo para el sticker; la última lleva el llamado a la acción en una pastilla.
function pintarHistoria(cv,i){
  if(esFoto())return pintarHistFoto(cv,i);
  const c=actual, n=c.slides.length, s=sinAst(c.slides[i]), W=HIST.w, Hh=HIST.h, K=comboDe(i), pro=!!K.fondo, P=pro?{fondo:K.fondo,tit:K.tit,txt:K.txt,sut:K.txt,acento:K.hl}:paleta(), L=LETRAS[dis.letra]||LETRAS.serif, ult=i===n-1;
  cv.width=W;cv.height=Hh;const x=cv.getContext('2d');
  const g=x.createLinearGradient(0,0,W*.3,Hh);g.addColorStop(0,P.fondo[0]);g.addColorStop(1,P.fondo[1]);x.fillStyle=g;x.fillRect(0,0,W,Hh);
  if(!pro&&dis.plantilla!=='color'){const [ar,ag,ab]=hex(P.acento),k=dis.plantilla==='papel'?.14:.2;
    [[W*.85,Hh*.12],[W*.1,Hh*.9]].forEach(([cx,cy],j)=>{const r=x.createRadialGradient(cx,cy,0,cx,cy,W*.85);r.addColorStop(0,`rgba(${ar},${ag},${ab},${j?k*.6:k})`);r.addColorStop(1,`rgba(${ar},${ag},${ab},0)`);x.fillStyle=r;x.fillRect(0,0,W,Hh)})}
  const m=110, an=W-m*2, may=dis.letra==='moderna', tit=sz=>`${L.peso} ${sz}px ${L.tit}, Georgia, serif`, cue=sz=>`400 ${sz}px 'Poppins', system-ui, sans-serif`;
  const arriba=300, abajo=Hh-(s.sticker&&!ult?760:520), alto=abajo-arriba;
  x.textAlign='center';x.textBaseline='alphabetic';
  const raw=String((c.slides[i]||{}).titulo||''),TB=medir(x,may?raw.toUpperCase():raw,tit,may?104:124,54,an,alto*.55,1.1);  // con *resaltado*
  let C={s:0,ls:[]}, pill=null;
  if(ult){x.font="700 44px 'Montserrat', sans-serif";const tx=String(s.texto||'').toUpperCase();const ls=lineas(x,tx,an-80);pill={ls,h:ls.length*58+70}}
  let CB=null;if(!ult&&s.texto){CB=medir(x,(c.slides[i]||{}).texto,cue,50,32,an,alto-TB.h-80,1.45);C={s:CB.sz,ls:CB.L}}
  const total=TB.h+(ult?90+pill.h:(C.ls.length?70+C.ls.length*C.s*1.45:0));
  const top=arriba+Math.max(0,(alto-total)/2);
  x.fillStyle=P.acento;x.fillRect(W/2-45,top-60,90,6);
  let y=escribir(x,TB,W/2,top,'center',{fg:titC(P.tit),hlBg:P.acento,hlFg:pro?K.hlFg:tinta(P.acento),rad:8})+TB.sz*.85;x.textAlign='center';const T={s:TB.sz};
  if(ult){y+=90-T.s*1.1+T.s*.25;const pw=Math.min(an,Math.max(...pill.ls.map(l=>{x.font="700 44px 'Montserrat', sans-serif";return x.measureText(l).width}))+120);
    const px=(W-pw)/2;x.fillStyle=P.acento;x.beginPath();x.roundRect?x.roundRect(px,y,pw,pill.h,pill.h<140?pill.h/2:40):x.rect(px,y,pw,pill.h);x.fill();
    x.fillStyle=pro?K.hlFg:dis.plantilla==='color'?(luz(dis.acento)>.4?'#FFFFFF':'#111111'):(luz(P.acento)>.4?'#0B0F0D':'#FFFFFF');x.font="700 44px 'Montserrat', sans-serif";
    pill.ls.forEach((l,j)=>x.fillText(l,W/2,y+35+44+j*58-4));
    if(dis.usuario){x.font="600 34px 'Poppins', sans-serif";x.fillStyle=P.sut;x.fillText(dis.usuario,W/2,y+pill.h+90)}}
  else if(CB){escribir(x,CB,W/2,y-T.s*.85+70,'center',{fg:P.txt,hlFg:P.acento})}
  x.textAlign='left';
}
let fuentesListas=null;
const fuentesBase=()=>fuentesListas||(fuentesListas=Promise.all(["700 80px 'Playfair Display'","800 80px 'Playfair Display'","800 80px 'Montserrat'","900 80px 'Montserrat'","500 40px 'Montserrat'","700 26px 'Montserrat'","400 40px 'Poppins'","500 40px 'Poppins'","600 26px 'Poppins'","700 80px 'Poppins'","500 24px 'DM Mono'"].map(f=>document.fonts.load(f).catch(()=>{}))));
const fuentes=async()=>{await fuentesBase();if(esFoto())await prepararFotos()};
async function dibujar(i){await fuentes();const cv=$$('#carRes .placa canvas')[i];if(cv&&actual)pintar(cv,i)}
async function dibujarTodas(){await fuentes();$$('#carRes .placa canvas').forEach((cv,i)=>actual&&actual.slides[i]&&pintar(cv,i))}

/* ---------- estilos con foto (Alex 2026-12-11) ----------
   Referencias: carruseles e historias de Consciencia MCE. IMPACTO = foto oscura, título gigante con la palabra clave
   en un recuadro de color, esquinas de visor y contador 02 / 08. SUAVE = foto luminosa, letra redonda centrada y
   resaltado crema. En historias, el texto va en rótulos (cajas blancas, como el texto con fondo de Instagram). */
const limpio=t=>String(t||'').replace(/\*|__|==/g,'');
const sinAst=o=>({...o,titulo:limpio(o.titulo),texto:limpio(o.texto)});
let FOTOS=[];const IMGS={};
async function cargarFotos(){try{const r=await API('/api/recursos');if(!r.ok)return;const j=await r.json();
  FOTOS=(j.items||[]).filter(x=>x.tipo!=='video'&&x.estado!=='error'&&x.estado!=='procesando').map(x=>x.id)}catch(e){}}
const urlFoto=(id,mini)=>window.URL_FOTO?window.URL_FOTO(id,mini):`/api/recursos/${id}/archivo?${mini?'mini=1&':''}k=${encodeURIComponent(typeof LL!=='undefined'?LL:'')}`;
const fotoDe=i=>{const s=actual&&actual.slides[i];if(s&&s.foto==='-')return null;return (s&&s.foto)||(FOTOS.length?FOTOS[i%FOTOS.length]:null)};
function cargarImg(id){if(!IMGS[id])IMGS[id]=new Promise(ok=>{const im=new Image();im.onload=()=>ok(im);im.onerror=()=>ok(null);im.src=urlFoto(id)});return IMGS[id]}
const LISTAS={};
async function prepararFotos(){if(!actual)return;for(let i=0;i<actual.slides.length;i++){const id=fotoDe(i);if(id&&!LISTAS[id])LISTAS[id]=await cargarImg(id)}}
function elegirFoto(i){
  const d=document.createElement('div');d.className='lupa';d.style.cursor='default';const act=fotoDe(i);
  d.innerHTML=`<div class="cajax" style="max-width:760px;width:100%;max-height:82vh;overflow:auto"><div class="cabx"><b>Foto de fondo</b><small>Elegí una de tus fotos para esta ${TIPOS[tipo].una}.</small></div>
   <div class="fotx">${FOTOS.map(id=>`<button data-id="${id}" class="${id===act?'on':''}"><img src="${urlFoto(id,1)}" loading="lazy" alt=""></button>`).join('')}<button data-id="-" style="aspect-ratio:4/5;color:var(--tenue);font-size:12px">Sin foto</button></div>
   ${FOTOS.length?'':'<p style="color:var(--tenue);font-size:13px;margin-top:10px">Todavía no subiste fotos. Subilas en «Recursos».</p>'}</div>`;
  d.onclick=e=>{if(e.target===d)d.remove()};document.body.appendChild(d);
  d.querySelectorAll('[data-id]').forEach(b=>b.onclick=async()=>{actual.slides[i].foto=b.dataset.id;d.remove();await fuentes();dibujar(i);guardarLuego()})}
function fondoFoto(x,W,H,i,oscuro){const id=fotoDe(i),im=id&&LISTAS[id];
  if(im&&im.naturalWidth){const k=Math.max(W/im.naturalWidth,H/im.naturalHeight),w=im.naturalWidth*k,h=im.naturalHeight*k;x.drawImage(im,(W-w)/2,(H-h)*.3,w,h);return true}
  const g=x.createLinearGradient(0,0,W*.4,H);g.addColorStop(0,oscuro?'#232325':'#6b5d50');g.addColorStop(1,oscuro?'#0a0a0b':'#2b241f');x.fillStyle=g;x.fillRect(0,0,W,H);return false}
function velo(x,W,y0,y1,a0,a1){const g=x.createLinearGradient(0,y0,0,y1);g.addColorStop(0,`rgba(0,0,0,${a0})`);g.addColorStop(1,`rgba(0,0,0,${a1})`);x.fillStyle=g;x.fillRect(0,Math.min(y0,y1),W,Math.abs(y1-y0))}
const rr=(x,a,b,w,h,r)=>{x.beginPath();x.roundRect?x.roundRect(a,b,w,h,r):x.rect(a,b,w,h)};
// texto con *resaltados*: palabras con marca, renglones que respetan el ancho
// (2026-12-20, pedido MCE) marcas: *resaltado*  __subrayado__  ==fondo de color== (se pueden combinar)
function tokens(t){const out=[];const f={hl:false,ul:false,bg:false};String(t||'').split('\n').forEach((par,pi)=>{if(pi)out.push({br:1});let marca=false,ini=out.length,blanco=true;par.split(/(\*|__|==)/).forEach(p=>{if(p==='*'){f.hl=!f.hl;marca=true;return}if(p==='__'){f.ul=!f.ul;marca=true;return}if(p==='=='){f.bg=!f.bg;marca=true;return}
    // pg = pegada a la anterior (ej.: «*esto*?» -> el signo va sin espacio)
    const pg0=marca&&p&&!blanco&&!/^\s/.test(p)&&out.length>ini;marca=false;if(p)blanco=/\s$/.test(p);p.split(/\s+/).filter(Boolean).forEach((w,j)=>out.push({w,hl:f.hl,ul:f.ul,bg:f.bg,pg:!j&&pg0}))})});return out}
// espacio entre palabras: más aire donde empieza o termina un resaltado, para que el recuadro no pise la palabra de al lado
const hueco=(x,a,b,sz,sinCaja)=>b&&b.pg?(!sinCaja&&a&&a.hl!==b.hl?sz*.2:0):x.measureText(' ').width+(!sinCaja&&a&&b&&a.hl!==b.hl?sz*.26:0);  // el aire extra es solo para la caja de color
function envolver(x,tk,ancho,sz){const L=[];let cur=[],w=0;
  tk.forEach(t=>{if(t.br){if(cur.length)L.push(cur);cur=[];w=0;return}const tw=x.measureText(t.w).width,g=cur.length?hueco(x,cur[cur.length-1],t,sz):0;
    if(cur.length&&w+g+tw>ancho&&!t.pg){L.push(cur);cur=[];w=0;w=tw}else w+=g+tw;cur.push({...t,tw})});
  if(cur.length)L.push(cur);return L}
const anchoL=(x,l,sz,sinCaja)=>l.reduce((a,t,j)=>a+t.tw+(j?hueco(x,l[j-1],t,sz,sinCaja):0),0);
function renglon(x,l,X,Y,sz,al,e){e=conOV(e);const sc=!e.hlBg,tot=anchoL(x,l,sz,sc),x0=al==='center'?X-tot/2:X;x.textAlign='left';
  const pos=[];let cx=x0;l.forEach((t,j)=>{if(j)cx+=hueco(x,l[j-1],t,sz,sc);pos.push(cx);cx+=t.tw});
  if(e.hlBg){let j=0;while(j<l.length){if(!l[j].hl){j++;continue}const a=j;while(j<l.length&&l[j].hl)j++;
    const gx=pos[a],gw=pos[j-1]+l[j-1].tw-gx,p=sz*.16;x.fillStyle=e.hlBg;rr(x,gx-p,Y-sz*.86,gw+p*2,sz*1.12,e.rad==null?sz*.1:e.rad);x.fill()}}
  {const bc=OV.hlc||e.bgC||dis.acento||'#E9C46A';let j=0;while(j<l.length){if(!l[j].bg){j++;continue}const a=j;while(j<l.length&&l[j].bg)j++;
    const gx=pos[a],gw=pos[j-1]+l[j-1].tw-gx,p=sz*.18;x.fillStyle=bc;rr(x,gx-p,Y-sz*.88,gw+p*2,sz*1.16,sz*.14);x.fill()}
  l.forEach((t,j)=>{x.fillStyle=t.bg?tinta(bc):t.hl?(e.hlFg||e.fg):e.fg;x.fillText(t.w,pos[j],Y)});
  let k=0;while(k<l.length){if(!l[k].ul){k++;continue}const a=k;while(k<l.length&&l[k].ul)k++;
    const gx=pos[a],gw=pos[k-1]+l[k-1].tw-gx;x.fillStyle=l[a].bg?tinta(bc):l[a].hl?(e.hlFg||e.fg):e.fg;x.fillRect(gx,Y+sz*.12,gw,Math.max(3,sz*.07))}}}
function medir(x,t,fn,max,min,ancho,altoMax,inter){const tk=tokens(t),q=OV.fs||1;max=Math.round(max*q/2)*2;min=Math.round(min*q/2)*2;altoMax*=Math.max(1,q);let sz=max,L=[];for(;sz>=min;sz-=2){x.font=fn(sz);L=envolver(x,tk,ancho,sz);if(L.length*sz*inter<=altoMax)break}return {sz,L,h:L.length*sz*inter,inter,fn}}
function escribir(x,B,X,top,al,e){x.font=B.fn(B.sz);let y=top+B.sz*.86;B.L.forEach(l=>{renglon(x,l,X,y,B.sz,al,e);y+=B.sz*B.inter});return top+B.h}
const tinta=A=>luz(A)>.42?'#111111':'#FFFFFF';
function pintarImpacto(cv,i){
  const c=actual,n=c.slides.length,s=c.slides[i],M=MEDIDAS[dis.medida]||MEDIDAS['45'],W=M.w,H=M.h,A=dis.acento||'#E9C46A',ult=i===n-1;
  cv.width=W;cv.height=H;const x=cv.getContext('2d');x.textBaseline='alphabetic';
  fondoFoto(x,W,H,i,true);x.fillStyle='rgba(0,0,0,.22)';x.fillRect(0,0,W,H);
  const m=86,an=W-m*2,T=z=>`900 ${z}px 'Montserrat', sans-serif`,C=z=>`500 ${z}px 'Montserrat', sans-serif`;
  const eT={fg:titC('#FFFFFF'),hlBg:A,hlFg:tinta(A),rad:6},eC={fg:'rgba(255,255,255,.92)',hlFg:A};
  const Tb=medir(x,s.titulo,T,i===0?126:92,46,an,H*(i===0?.4:.32),1.04),Cb=medir(x,s.texto,C,i===0?40:38,26,an,H*.24,1.38);
  const gap=36,tot=Tb.h+(s.texto?gap+Cb.h:0);
  if(i===0||ult){velo(x,W,H*.3,H,0,.92);let y=Math.max(m+90,H-m-70-tot);y=escribir(x,Tb,m,y,'left',eT);if(s.texto)escribir(x,Cb,m,y+gap,'left',eC)}
  else{velo(x,W,H*.72,0,0,.9);let y=m+76;y=escribir(x,Tb,m,y,'left',eT);if(s.texto)escribir(x,Cb,m,y+gap,'left',eC)}
  // visor: esquinas, contador y usuario
  x.strokeStyle='rgba(255,255,255,.6)';x.lineWidth=3;const e=36,q=42;
  [[q,q,1,1],[W-q,q,-1,1],[q,H-q,1,-1],[W-q,H-q,-1,-1]].forEach(([a,b,sx,sy])=>{x.beginPath();x.moveTo(a,b+e*sy);x.lineTo(a,b);x.lineTo(a+e*sx,b);x.stroke()});
  x.font="500 24px 'DM Mono', monospace";x.fillStyle='rgba(255,255,255,.72)';x.textAlign='right';x.fillText(`${String(i+1).padStart(2,'0')} / ${String(n).padStart(2,'0')}`,W-m,m+16);
  if(i===0){x.font="800 22px 'Montserrat', sans-serif";x.fillStyle=A;x.fillText('DESLIZÁ  →',W-m,H-m+12)}
  x.textAlign='left';if(dis.usuario){x.font="600 23px 'Montserrat', sans-serif";x.fillStyle='rgba(255,255,255,.75)';x.fillText(dis.usuario,m,H-m+12)}
}
function pintarSuave(cv,i){
  const c=actual,n=c.slides.length,s=c.slides[i],M=MEDIDAS[dis.medida]||MEDIDAS['45'],W=M.w,H=M.h,A=dis.acento||'#E8435A',ult=i===n-1;
  cv.width=W;cv.height=H;const x=cv.getContext('2d');x.textBaseline='alphabetic';
  fondoFoto(x,W,H,i,false);
  const m=78,an=W-m*2,T=z=>`700 ${z}px 'Poppins', sans-serif`,C=z=>`400 ${z}px 'Poppins', sans-serif`,crema='#F5EEE3';
  const eT=ult?{fg:titC('#FFFFFF'),hlFg:A}:{fg:titC('#FFFFFF'),hlBg:crema,hlFg:'#1F1B17',rad:12},eC={fg:'rgba(255,255,255,.96)',hlBg:crema,hlFg:'#1F1B17',rad:8};
  const Tb=medir(x,s.titulo,T,i===0?100:84,42,an,H*.32,1.1),Cb=medir(x,s.texto,C,36,25,an*.94,H*.22,1.42);
  const gap=26,tot=Tb.h+(s.texto?gap+Cb.h:0);
  if(i===0){velo(x,W,H*.55,0,0,.62);let y=m+30;y=escribir(x,Tb,W/2,y,'center',eT);if(s.texto)escribir(x,Cb,W/2,y+gap,'center',eC)}
  else{velo(x,W,H*.38,H,0,.8);let y=H-m-56-tot;y=escribir(x,Tb,W/2,y,'center',eT);if(s.texto)escribir(x,Cb,W/2,y+gap,'center',eC)}
  // puntitos de avance y usuario
  const pw=14*n;for(let j=0;j<n;j++){x.fillStyle=j===i?'#FFFFFF':'rgba(255,255,255,.4)';x.beginPath();x.arc(W/2-pw/2+j*14+7,H-34,3.6,0,7);x.fill()}
  if(dis.usuario){x.font="500 21px 'Poppins', sans-serif";x.fillStyle='rgba(255,255,255,.8)';x.textAlign='center';x.fillText(dis.usuario,W/2,H-54);x.textAlign='left'}
}
// HISTORIAS con foto: rótulos (cada renglón en su caja, como el texto con fondo de Instagram)
function rotulos(x,B,X,top,e){x.font=B.fn(B.sz);const lh=B.sz*B.inter,p=B.sz*.36;let y=top;
  B.L.forEach(l=>{const w=anchoL(x,l,B.sz,!e.hlBg);x.fillStyle=e.caja;rr(x,X-w/2-p,y,w+p*2,lh+2,B.sz*.24);x.fill();
    renglon(x,l,X,y+lh*.5+B.sz*.33,B.sz,'center',{fg:e.fg,hlBg:e.hlBg,hlFg:e.hlFg,rad:6});y+=lh});return y}
function pintarHistFoto(cv,i){
  const c=actual,n=c.slides.length,s=c.slides[i],W=HIST.w,H=HIST.h,ult=i===n-1,imp=dis.plantilla==='impacto',A=dis.acento||'#E5484D';
  cv.width=W;cv.height=H;const x=cv.getContext('2d');x.textBaseline='alphabetic';
  fondoFoto(x,W,H,i,imp);velo(x,W,H*.45,0,0,.35);
  const T=z=>imp?`800 ${z}px 'Playfair Display', Georgia, serif`:`600 ${z}px 'Poppins', sans-serif`,C=z=>imp?`700 ${z}px 'Playfair Display', Georgia, serif`:`500 ${z}px 'Poppins', sans-serif`;
  const an=W-260,K=comboDe(i);
  const Tb=medir(x,s.titulo,T,imp?92:76,44,an,600,1.3),Cb=(s.texto&&!ult)?medir(x,s.texto,C,imp?50:44,32,an,460,1.34):null;
  let y=300;y=rotulos(x,Tb,W/2,y,{caja:K.caja,fg:titC(K.fg),...resalte(K,K.caja)});
  if(Cb)rotulos(x,Cb,W/2,y+18,{caja:K.caja2,fg:K.fg2,...resalte(K,K.caja2)});
  if(ult&&s.texto){x.font="700 42px 'Poppins', sans-serif";const t=String(s.texto).replace(/\*|__|==/g,'').toUpperCase(),w=x.measureText(t).width+150,px=(W-w)/2,py=H-620;
    x.fillStyle=K.hl;rr(x,px,py,w,104,52);x.fill();const pf=K.hlFg;
    x.strokeStyle=pf;x.lineWidth=5;x.beginPath();x.arc(px+58,py+52,11,0,7);x.stroke();x.beginPath();x.moveTo(px+66,py+44);x.lineTo(px+80,py+30);x.stroke();
    x.fillStyle=pf;x.textAlign='center';x.fillText(t,W/2+22,py+67);
    if(dis.usuario){x.font="600 32px 'Poppins', sans-serif";x.fillStyle='rgba(255,255,255,.9)';x.fillText(dis.usuario,W/2,py+180)}x.textAlign='left'}
}

/* ---------- (2026-12-20, pedido MCE) EDITOR DE DOBLE CLIC ----------
   Doble clic en la placa: se abre grande, se escribe ahí y se ve al instante. Barra de formato: resaltar, subrayar o
   fondo en las palabras elegidas, tamaño A-/A+ y 12 colores (texto del título y resaltado). Marcas: *x* __x__ ==x== */
const COLORES12=['#FFFFFF','#111111','#F2C14E','#E9C46A','#E07A5F','#E5484D','#FF3B5C','#F2B8C6','#B07CFF','#7C6CF2','#3FA7D6','#3FCF8E'];
const FL=['hl','ul','bg'], MK={hl:'*',ul:'__',bg:'=='};
function aHTML(t){let h='',prim=true;tokens(t).forEach(k=>{if(k.br){h+='\n';prim=true;return}
  const c=FL.filter(f=>k[f]).join(' ');h+=(prim||k.pg?'':' ')+(c?`<span class="${c}">${esc(k.w)}</span>`:esc(k.w));prim=false});return h}
// lee el campo editable: cada letra con sus marcas (según el span donde está)
function letras(el){const out=[];(function rec(n,f){n.childNodes.forEach(c=>{if(c.nodeType===3){for(const ch of c.nodeValue)out.push({ch,f})}
  else if(c.nodeName==='BR')out.push({ch:'\n',f:{}});else{const g={...f};FL.forEach(x=>{if(c.classList&&c.classList.contains(x))g[x]=true});rec(c,g)}})})(el,{});return out}
function palabras(el){const L=letras(el),W=[];let cur=null;L.forEach((l,i)=>{if(/\s/.test(l.ch)){if(cur){W.push(cur);cur=null}if(l.ch==='\n')W.push({br:1,a:i,b:i+1});return}
  if(cur&&FL.some(x=>!!cur.f[x]!==!!l.f[x])){W.push(cur);cur={w:'',a:i,f:{...l.f},pg:true}}
  if(!cur)cur={w:'',a:i,f:{...l.f}};cur.w+=l.ch;cur.b=i+1});if(cur)W.push(cur);return W}
function aMarcas(W){let s='',on={hl:false,ul:false,bg:false},prim=true;
  const cerrar=()=>{FL.slice().reverse().forEach(f=>{if(on[f]){s+=MK[f];on[f]=false}})};
  W.forEach(w=>{if(w.br){cerrar();s+='\n';prim=true;return}
    FL.slice().reverse().forEach(f=>{if(on[f]&&!w.f[f]){s+=MK[f];on[f]=false}});
    if(!prim&&!w.pg)s+=' ';FL.forEach(f=>{if(!on[f]&&w.f[f]){s+=MK[f];on[f]=true}});s+=w.w;prim=false});
  cerrar();return s}
function offsets(el){const sel=getSelection();if(!sel.rangeCount)return null;const r=sel.getRangeAt(0);if(!el.contains(r.startContainer))return null;
  const pos=(n,o)=>{const q=document.createRange();q.selectNodeContents(el);q.setEnd(n,o);return q.toString().length};return [pos(r.startContainer,r.startOffset),pos(r.endContainer,r.endOffset)]}
function ponerCursor(el,a,b){const ns=[];(function rec(n){n.childNodes.forEach(c=>c.nodeType===3?ns.push(c):rec(c))})(el);
  const busca=o=>{let acc=0;for(const n of ns){if(o<=acc+n.nodeValue.length)return [n,o-acc];acc+=n.nodeValue.length}const u=ns[ns.length-1];return u?[u,u.nodeValue.length]:[el,0]};
  try{const r=document.createRange(),[n1,o1]=busca(a),[n2,o2]=busca(b);r.setStart(n1,o1);r.setEnd(n2,o2);const s=getSelection();s.removeAllRanges();s.addRange(r)}catch(e){}}
let edActivo=null;
function editarPlaca(i){
  const S=actual.slides[i],hi=actual.tipo==='historias';edActivo=null;
  const d=document.createElement('div');d.className='lupa edPl';d.style.cursor='default';
  const sw=(k)=>`<div class="sw12" data-k="${k}">${COLORES12.map(c=>`<button type="button" data-c="${c}" style="background:${c}" class="${S[k]===c?'on':''}" title="${c}"></button>`).join('')}<button type="button" data-c="" class="auto ${S[k]?'':'on'}" title="Automático">A</button></div>`;
  d.innerHTML=`<div class="edCaja"><div class="edVista"><canvas></canvas></div>
   <div class="edPanel"><div class="cabx"><b>Editá ${hi?'la historia':'la placa'} ${i+1}</b><small style="display:block;margin-top:4px">Escribí directo y mirá cómo queda al lado. Elegí palabras y dales formato.</small></div>
    <div class="edBarra"><button type="button" data-f="hl" title="Resaltar"><b style="background:var(--oro);color:#08142E;padding:0 4px;border-radius:3px">A</b> Resaltar</button>
     <button type="button" data-f="ul" title="Subrayar"><u>A</u> Subrayar</button><button type="button" data-f="bg" title="Fondo de color"><span class="bgm">A</span> Fondo</button>
     <span class="edTam"><button type="button" data-t="-1" title="Más chico">A−</button><em id="edFs">${Math.round((+S.fs||1)*100)} %</em><button type="button" data-t="1" title="Más grande">A+</button></span></div>
    <label class="edL">Título</label><div class="edF" contenteditable="true" spellcheck="true" data-k="titulo">${aHTML(S.titulo)}</div>
    <label class="edL">${hi&&i===actual.slides.length-1?'Texto del botón':'Texto'}</label><div class="edF largo" contenteditable="true" spellcheck="true" data-k="texto">${aHTML(S.texto)}</div>
    <label class="edL">Color del título</label>${sw('col')}
    <label class="edL">Color del resaltado y del fondo</label>${sw('hlc')}
    <div class="acc" style="margin-top:16px"><button class="btn oro" id="edListo">Listo</button><small>Se guarda solo.</small></div></div></div>`;
  document.body.appendChild(d);
  const cv=d.querySelector('canvas');const repintar=()=>{pintar(cv,i);dibujar(i)};
  const campos=[...d.querySelectorAll('.edF')];
  const leer=el=>{S[el.dataset.k]=aMarcas(palabras(el));const p=document.querySelector(`#carRes .placa[data-i="${i}"] [data-k="${el.dataset.k}"]`);if(p)p.value=S[el.dataset.k];repintar();guardarLuego()};
  campos.forEach(el=>{el.onfocus=()=>edActivo=el;
    el.oninput=()=>leer(el);
    el.onkeydown=e=>{if(e.key==='Enter'){e.preventDefault();if(el.dataset.k==='texto')document.execCommand('insertText',false,'\n')}};
    el.onpaste=e=>{e.preventDefault();const t=(e.clipboardData||window.clipboardData).getData('text');document.execCommand('insertText',false,el.dataset.k==='titulo'?t.replace(/\s+/g,' '):t)}});
  // formato en la selección (o en la palabra donde está el cursor)
  d.querySelectorAll('.edBarra [data-f]').forEach(b=>{b.onmousedown=e=>e.preventDefault();b.onclick=()=>{
    const el=edActivo||campos[0],o=offsets(el)||[0,0],W=palabras(el).filter(w=>!w.br),f=b.dataset.f;
    let sel=W.filter(w=>w.a<o[1]&&w.b>o[0]);if(!sel.length)sel=W.filter(w=>w.a<=o[0]&&w.b>=o[0]);
    if(!sel.length){toast('Elegí una o varias palabras primero');return}
    const todas=sel.every(w=>w.f[f]);sel.forEach(w=>w.f[f]=!todas);
    const todo=palabras(el).map(w=>{const m=sel.find(x=>x.a===w.a);return m||w});
    el.innerHTML=aHTML(aMarcas(todo));el.focus();ponerCursor(el,o[0],o[1]);leer(el)}});
  d.querySelectorAll('[data-t]').forEach(b=>{b.onmousedown=e=>e.preventDefault();b.onclick=()=>{
    S.fs=Math.round(Math.min(1.6,Math.max(.6,(+S.fs||1)+ +b.dataset.t*.1))*10)/10;if(S.fs===1)delete S.fs;
    d.querySelector('#edFs').textContent=Math.round((+S.fs||1)*100)+' %';repintar();guardarLuego()}});
  d.querySelectorAll('.sw12').forEach(g=>g.querySelectorAll('button').forEach(b=>{b.onmousedown=e=>e.preventDefault();b.onclick=()=>{
    const k=g.dataset.k;if(b.dataset.c)S[k]=b.dataset.c;else delete S[k];g.querySelectorAll('button').forEach(x=>x.classList.toggle('on',x===b));repintar();guardarLuego()}}));
  const cerrar=()=>{d.remove();edActivo=null;dibujar(i);guardarLuego()};
  d.querySelector('#edListo').onclick=cerrar;d.onclick=e=>{if(e.target===d)cerrar()};
  const esc_=e=>{if(e.key==='Escape'&&document.body.contains(d)){cerrar();removeEventListener('keydown',esc_)}};addEventListener('keydown',esc_);
  fuentes().then(()=>{pintar(cv,i);const t=campos[0];t.focus();ponerCursor(t,t.textContent.length,t.textContent.length)});
}

/* ---------- (2026-12-20, pedido MCE) GALERÍA DE DISEÑOS: cada estilo se ve dibujado, no en una lista ---------- */
const MUESTRA={carrusel:[{titulo:'Lo que nadie te cuenta de *crear contenido*',texto:'Tres ideas para empezar hoy'},{titulo:'Primero, *tu voz*',texto:'Lo que te hace distinto es cómo lo contás, no lo que sabés.'},{titulo:'Guardalo para después',texto:''}],
 historias:[{titulo:'¿Te pasa *esto* cuando grabás?',texto:'Te cuento qué me funcionó'},{titulo:'Lo que cambió',texto:''},{titulo:'Respondé QUIERO',texto:'Respondé QUIERO'}]};
async function muestra(cv,cambios,tp,slides){await fuentes();if(FOTOS[0]&&!LISTAS[FOTOS[0]])LISTAS[FOTOS[0]]=await cargarImg(FOTOS[0]);
  const A=actual,D=dis;actual={tipo:tp||tipo,slides:(slides||MUESTRA[tp||tipo]).map(x=>({...x}))};dis={...dis,...cambios};
  try{pintar(cv,0)}finally{actual=A;dis=D}}
function pintarGaleria(){$$('#carDis .galx button[data-v]').forEach(b=>muestra(b.querySelector('canvas'),{plantilla:b.dataset.v}))}

/* ---------- (2026-12-20, pedido MCE) FORMATOS PROPIOS: nombre, portada y brief; la IA los sigue ---------- */
async function cargarFormatos(){try{const r=await API('/api/formatos');FORMS=r.ok?await r.json():[]}catch(e){FORMS=[]}pintarFmts()}
function pintarFmts(){const box=$('#carFmts');if(!box)return;const fs=FORMS.filter(f=>(f.tipo||'carrusel')===tipo);
  if(selF&&!fs.some(f=>f.id===selF))selF='';
  box.innerHTML=fs.map(f=>`<button type="button" class="fpr ${f.id===selF?'on':''}" data-id="${f.id}" title="${esc(f.brief.slice(0,200))}">${f.portada?`<img src="${f.portada}" alt="">`:'<i></i>'}<b>${esc(f.nombre)}</b><span class="tuyo">Tuyo</span><s data-x title="Borrar">✕</s></button>`).join('')
   +`<button type="button" class="fpr nuevo" id="carFmtNuevo"><i>＋</i><b>Crear formato propio</b></button>`;
  $('#carFmtAyuda').textContent=selF?'La IA sigue el brief de «'+(fs.find(f=>f.id===selF)||{}).nombre+'». Tocalo de nuevo para no usarlo.':'Elegí uno de tus formatos y la IA lo sigue al pie de la letra.';
  box.querySelectorAll('.fpr[data-id]').forEach(b=>b.onclick=async e=>{const f=FORMS.find(x=>x.id===b.dataset.id);
    if(e.target.closest('[data-x]')){if(!confirm('¿Borrar el formato «'+f.nombre+'»?'))return;await API('/api/formatos',{method:'POST',body:JSON.stringify({id:f.id,borrar:true})}).catch(()=>null);FORMS=FORMS.filter(x=>x.id!==f.id);pintarFmts();return}
    selF=selF===f.id?'':f.id;if(selF&&f.diseno){Object.entries(f.diseno).forEach(([k,v])=>dis[k]=v);localStorage.setItem('carDis',JSON.stringify(dis));pintarDis()}pintarFmts()});
  $('#carFmtNuevo').onclick=()=>dialogoFormato(false)}
async function dialogoFormato(desdeActual){
  const d=document.createElement('div');d.className='lupa';d.style.cursor='default';const una=TIPOS[tipo].una;
  d.innerHTML=`<div class="cajax" style="max-width:620px;width:100%;max-height:88vh;overflow:auto"><div class="cabx"><b>${desdeActual?'Guardar como formato':'Crear formato propio'}</b>
   <small>Guardá un formato con tu estilo para usarlo siempre. La IA lo sigue cada vez que crees ${tipo==='historias'?'historias':'un carrusel'} con él.</small></div>
   <div class="campo2" style="margin-top:12px"><label>Nombre del formato</label><input class="campo" id="fpN" maxlength="60" placeholder="${tipo==='historias'?'Ej.: Historias de lanzamiento':'Ej.: Carrusel caso de alumno'}"></div>
   <div class="campo2" style="margin-top:12px"><label>Portada</label><div style="display:flex;gap:12px;align-items:center"><canvas id="fpC" style="width:${tipo==='historias'?72:104}px;border-radius:8px;border:1px solid var(--linea)"></canvas>
    <small style="margin:0">${desdeActual?'Se usa la primera '+una+' de «'+esc(actual.tema)+'» con su diseño.':'Se arma sola con el diseño que tenés elegido.'}</small></div></div>
   <div class="campo2" style="margin-top:12px"><label>Brief: cómo es este formato</label><textarea class="campo" id="fpB" maxlength="2500" style="min-height:140px" placeholder="Para qué sirve, cuántas ${TIPOS[tipo].varias}, qué va en cada una, el tono, palabras que usás, qué NO hacer…"></textarea>
    <small>Cuanto más claro el brief, más parecido sale lo que arma la IA.</small></div>
   <div class="acc" style="margin-top:14px"><button class="btn oro" id="fpG">Guardar formato</button><button class="btn chico" id="fpX">Cancelar</button></div></div>`;
  document.body.appendChild(d);d.onclick=e=>{if(e.target===d)d.remove()};d.querySelector('#fpX').onclick=()=>d.remove();
  const cv=d.querySelector('#fpC');
  if(desdeActual){await fuentes();pintar(cv,0);const S=actual.slides;
    d.querySelector('#fpB').value=`${S.length} ${TIPOS[tipo].varias}. `+S.map((s,j)=>`${hiN(j,S.length)}: ${limpio(s.titulo)}`).join('. ')+'.'}
  else await muestra(cv,{},tipo);
  d.querySelector('#fpN').focus();
  d.querySelector('#fpG').onclick=async()=>{const b=d.querySelector('#fpG');
    const sm=document.createElement('canvas'),k=360/cv.width;sm.width=360;sm.height=Math.round(cv.height*k);sm.getContext('2d').drawImage(cv,0,0,sm.width,sm.height);
    const cuerpo={nombre:d.querySelector('#fpN').value.trim(),brief:d.querySelector('#fpB').value.trim(),tipo,portada:sm.toDataURL('image/jpeg',.82),
      diseno:{plantilla:dis.plantilla,combo:dis.combo||'',medida:dis.medida,alternar:dis.alternar||''},
      ejemplo:desdeActual?actual.slides.map(s=>({titulo:limpio(s.titulo),texto:limpio(s.texto)})):[]};
    if(!cuerpo.nombre){toast('Ponele un nombre al formato');return}
    b.disabled=true;const r=await API('/api/formatos',{method:'POST',body:JSON.stringify(cuerpo)}).catch(()=>null);const j=r?await r.json().catch(()=>({})):{};b.disabled=false;
    if(!r||!r.ok){toast(j.error||'No se pudo guardar. Probá de nuevo.');return}
    FORMS=[j,...FORMS];selF=j.id;pintarFmts();d.remove();toast('Formato «'+j.nombre+'» guardado. Lo ves al crear.')}}
const hiN=(j,n)=>j===0?'Portada':j===n-1?'Cierre':(tipo==='historias'?'Historia ':'Placa ')+(j+1);


/* ---------- bajar y compartir ---------- */
const nombreArch=i=>`${actual.tipo==='historias'?'historia':'carrusel'}-${(actual.tema||'base').toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g,'').replace(/[^a-z0-9]+/g,'-').replace(/^-|-$/g,'').slice(0,40)}-${String(i+1).padStart(2,'0')}.png`;
const blobDe=i=>new Promise(ok=>{const cv=document.createElement('canvas');pintar(cv,i);cv.toBlob(ok,'image/png')});
async function bajarUna(i){await fuentes();const b=await blobDe(i),u=URL.createObjectURL(b),a=document.createElement('a');a.href=u;a.download=nombreArch(i);document.body.appendChild(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(u),4000)}
async function bajarTodas(){toast('Bajando las '+TIPOS[tipo].varias+'… si el navegador pregunta, aceptá descargar varios archivos');for(let i=0;i<actual.slides.length;i++){await bajarUna(i);await new Promise(r=>setTimeout(r,350))}}
async function compartir(){await fuentes();const fs=[];for(let i=0;i<actual.slides.length;i++)fs.push(new File([await blobDe(i)],nombreArch(i),{type:'image/png'}));
  if(navigator.canShare&&navigator.canShare({files:fs})){try{await navigator.share({files:fs,title:actual.tema})}catch(e){}}else bajarTodas()}
async function lupa(i){await fuentes();const b=await blobDe(i),u=URL.createObjectURL(b),d=document.createElement('div');d.className='lupa';d.innerHTML=`<img src="${u}" alt="">`;d.onclick=()=>{d.remove();URL.revokeObjectURL(u)};document.body.appendChild(d)}
})();

// STUDIO MCE · Landing (2026-12-14, pedido de Alex). La persona arma su página de venta o de evento:
// cuenta su negocio, elige el formato (Escritorio = el del bootcamp, Granate, Esmeralda), su Claude escribe los textos
// y ella ajusta, ve la vista previa en compu y celular y baja un solo archivo .html.
// Todo queda en ESTE navegador (localStorage): no toca el servidor. La llave de Claude es de la persona y no sale de acá.
// Usa window.LANDING_FORMATOS (landing-formatos.js + landing-formatos-mce.js). Se carga DESPUÉS de estudio.js.
(function(){
const F=()=>window.LANDING_FORMATOS; if(!F())return;
const $=s=>document.querySelector(s),$$=s=>[...document.querySelectorAll(s)];
const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const toast=t=>{let e=document.querySelector('.toast');if(!e){e=document.createElement('div');e.className='toast';document.body.appendChild(e)}e.textContent=t;e.classList.add('on');clearTimeout(e._t);e._t=setTimeout(()=>e.classList.remove('on'),3200)};
const LLAVE='mce_claude_llave',MODELO='mce_claude_modelo',MODO='mce_claude_modo',GUARDA='mce_landings';
const MODELOS=[['claude-sonnet-5-5','Sonnet 5.5 · rápido y barato (recomendado)'],['claude-opus-5-5','Opus 5.5 · el más potente']];
const L={paso:'lista',actual:null,tab:'ia',vista:'compu',ocupado:false,chat:[]};

/* ---------- estilos (con las variables del tema de MCE) ---------- */
const st=document.createElement('style');st.textContent=`
#vLand{max-width:none}#vLand .ld-cab{display:flex;justify-content:space-between;align-items:flex-end;gap:14px;flex-wrap:wrap;margin-bottom:22px}#vLand .ld-cab .fila{display:flex;gap:8px;flex-wrap:wrap}
.ld-gal{display:grid;grid-template-columns:repeat(auto-fill,minmax(280px,1fr));gap:16px}
.ld-fmt{border:1px solid var(--linea);border-radius:18px;overflow:hidden;background:var(--os-2,#141418);cursor:pointer;text-align:left;transition:.25s;padding:0;color:inherit;font:inherit}
.ld-fmt:hover{transform:translateY(-3px);border-color:var(--acc-borde,rgba(77,131,255,.28))}.ld-fmt.on{border-color:var(--acc,#2563EB);box-shadow:0 0 0 1px var(--acc,#2563EB)}
.ld-mini{height:200px;overflow:hidden;position:relative;background:#000;pointer-events:none}.ld-mini iframe{border:0;width:1280px;height:880px;transform:scale(.25);transform-origin:0 0;position:absolute;left:0;top:0}
@media(min-width:1400px){.ld-mini iframe{transform:scale(.27)}}
.ld-fmt .tx{padding:14px 16px}.ld-fmt b{display:block;font-size:15px;margin-bottom:3px}.ld-fmt small{color:var(--dim);font-size:12.5px;line-height:1.45;display:block}
.ld-mias{display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:12px;margin-bottom:30px}
.ld-card{display:flex;gap:14px;align-items:center;padding:14px;border:1px solid var(--linea);border-radius:16px;cursor:pointer;text-align:left;width:100%;color:inherit;background:var(--os-2,#141418);font:inherit}.ld-card:hover{border-color:var(--acc-borde)}
.ld-card .ic{width:48px;height:48px;border-radius:12px;display:grid;place-items:center;font-size:18px;background:var(--acc-sub,rgba(77,131,255,.1));color:var(--acc-text,#4D83FF);flex:none}.ld-card small{color:var(--dim);font-size:12.5px}
.ld-card .x{margin-left:auto;opacity:.4;padding:6px 8px;border-radius:8px}.ld-card .x:hover{opacity:1;background:rgba(255,255,255,.06)}
.ld-brief{display:grid;grid-template-columns:1fr 1fr;gap:16px}@media(max-width:1000px){.ld-brief{grid-template-columns:1fr}}
.ld-box{border:1px solid var(--linea);border-radius:18px;padding:18px;background:var(--os-2,#141418)}
.ld-c{margin-bottom:13px}.ld-c label{display:block;font-size:11px;letter-spacing:.14em;text-transform:uppercase;color:var(--text-2);font-weight:600;margin-bottom:6px}.ld-c .ay{font-size:12.5px;color:var(--dim);margin:-2px 0 7px;line-height:1.45}
.ld-c input,.ld-c textarea,.ld-c select{width:100%;padding:10px 12px;border-radius:10px;border:1px solid var(--linea);background:rgba(0,0,0,.25);color:var(--text);font:inherit;font-size:14px}
.ld-c textarea{min-height:72px;resize:vertical}.ld-c input:focus,.ld-c textarea:focus{outline:none;border-color:var(--acc-borde)}.ld-g2{display:grid;grid-template-columns:1fr 1fr;gap:10px}
.ld-ed{display:grid;grid-template-columns:390px 1fr;gap:16px;align-items:start}@media(max-width:1150px){.ld-ed{grid-template-columns:1fr}}
.ld-panel{position:sticky;top:12px;max-height:calc(100vh - 40px);overflow:auto}
.ld-tabs{display:flex;gap:4px;margin-bottom:16px;flex-wrap:wrap}.ld-tabs button{padding:7px 13px;border-radius:9px;border:1px solid var(--linea);font-size:13px;color:var(--text-2);background:none}.ld-tabs button.on{border-color:var(--acc-borde);color:#fff;background:var(--acc-sub)}
.ld-grupo{border:1px solid var(--linea);border-radius:14px;padding:14px;margin-bottom:12px}.ld-grupo>b{display:block;font-size:12px;letter-spacing:.12em;text-transform:uppercase;color:var(--acc-text);margin-bottom:12px}
.ld-prev{border:1px solid var(--linea);border-radius:18px;overflow:hidden;background:#000}
.ld-prev .bar{display:flex;justify-content:space-between;align-items:center;gap:8px;padding:9px 12px;border-bottom:1px solid var(--linea);background:var(--os,#0D0D10);flex-wrap:wrap;font-size:12.5px;color:var(--dim)}
.ld-prev .bar button{padding:5px 11px;border-radius:8px;font-size:12.5px;border:1px solid transparent;color:var(--text-2);background:none}.ld-prev .bar button.on{border-color:var(--linea);background:rgba(255,255,255,.06);color:#fff}
.ld-marco{display:flex;justify-content:center;background:#050505;height:calc(100vh - 150px);min-height:560px}.ld-marco iframe{border:0;width:100%;height:100%;background:#000}.ld-marco.movil iframe{width:390px;border-left:1px solid var(--linea);border-right:1px solid var(--linea)}
.ld-chat{display:flex;flex-direction:column;gap:8px;max-height:230px;overflow:auto;margin-bottom:10px}
.ld-msg{padding:9px 12px;border-radius:12px;font-size:13px;line-height:1.5;white-space:pre-wrap}.ld-msg.yo{background:var(--acc-sub);align-self:flex-end;max-width:90%}.ld-msg.ia{background:rgba(255,255,255,.04);border:1px solid var(--linea);max-width:95%}
.ld-aviso{font-size:12.5px;color:var(--dim);line-height:1.55;background:rgba(255,255,255,.03);border:1px solid var(--linea);border-radius:12px;padding:10px 12px;margin:10px 0}.ld-aviso b{color:var(--text-2)}
.ld-ancho{width:100%;justify-content:center}.ld-girando{display:inline-block;width:14px;height:14px;border:2px solid currentColor;border-right-color:transparent;border-radius:50%;animation:ldg .8s linear infinite;vertical-align:-2px;margin-right:6px}@keyframes ldg{to{transform:rotate(360deg)}}
.ld-h3{font-size:15px;font-weight:600;margin:28px 0 14px;color:var(--text-2)}`;
document.head.appendChild(st);

/* ---------- datos: este navegador ---------- */
const leer=()=>{try{return JSON.parse(localStorage.getItem(GUARDA)||'[]')}catch(e){return []}};
function guardar(){const a=L.actual;if(!a)return;const ls=leer();a.cambio=Date.now();if(!a.id)a.id='l'+Date.now().toString(36);
  const i=ls.findIndex(x=>x.id===a.id),r={id:a.id,nombre:a.nombre||a.datos?.marca||'Mi landing',formato:a.formato,datos:a.datos,brief:a.brief||{},cambio:a.cambio};
  if(i>=0)ls[i]=r;else ls.unshift(r);try{localStorage.setItem(GUARDA,JSON.stringify(ls));const g=$('#ld-guardado');if(g)g.textContent='Guardado en este navegador ✓'}catch(e){toast('No pude guardar: '+e.message)}}
let tG;const guardarLuego=()=>{clearTimeout(tG);tG=setTimeout(guardar,800)};

/* ---------- IA ---------- */
const MOLDE=`{
  "marca": "nombre de la marca o la persona",
  "hero": { "kicker": "3-5 palabras: para quién es", "titulo": "frase corta de 2-5 palabras", "destacado": "continuación de 2-5 palabras que se pinta distinta", "bajada": "1-2 oraciones: qué resultado concreto logra y en cuánto tiempo, sin exagerar", "cta": "2-4 palabras" },
  "problema": { "titulo": "2-4 palabras", "destacado": "2-4 palabras", "texto": "1-2 oraciones con el dolor real", "puntos": ["3 frases cortas que el cliente diría"] },
  "pilares": { "titulo": "2-3 palabras", "destacado": "1-3 palabras", "items": [{ "titulo": "2-3 palabras", "texto": "1 oración" }] },
  "oferta": { "titulo": "2-4 palabras", "destacado": "1-3 palabras", "nombre": "nombre del producto, servicio o evento", "precio": "como lo escribió la persona, o vacío", "precioAntes": "solo si la persona dio un precio anterior real, si no vacío", "incluye": ["4-6 cosas concretas que recibe"], "cta": "2-4 palabras", "nota": "garantía, cupos o condición real, o vacío" },
  "evento": { "estado": "En vivo / Presencial / vacío si no es un evento", "fecha": "como la dio la persona, o vacío", "hora": "hora y zona como la dio la persona, o vacío", "modalidad": "Online por Zoom, presencial en..., o vacío", "horarios": [{ "pais": "", "hora": "" }] },
  "guia": { "nombre": "quien da el servicio o el evento, o vacío", "rol": "3-6 palabras", "texto": "2-3 oraciones con su historia real, sin inventar" },
  "testimonios": [{ "texto": "", "nombre": "", "rol": "" }],
  "faq": [{ "p": "pregunta real que frena la compra", "r": "respuesta corta" }],
  "cierre": { "titulo": "2-4 palabras", "destacado": "2-4 palabras", "cta": "2-4 palabras" }
}`;
const SISTEMA=`Sos un redactor de páginas de venta de primer nivel. Escribís landings cortas, claras y que venden sin exagerar.
Devolvé SOLO un objeto JSON válido (sin texto antes ni después, sin bloques de código) con esta forma exacta:
${MOLDE}
Reglas:
- Escribí en el idioma y con el trato que indique la persona; si no dice nada, español neutro con "tú".
- Frases cortas, concretas, en el idioma del cliente. Nada de jerga de marketing ni palabras vacías ("transformá tu vida", "desbloqueá tu potencial").
- Nunca inventes números, resultados, premios, testimonios, fechas ni precios. Si la persona no dio testimonios reales, devolvé "testimonios": []. Si no dio precio, "precio": "".
- Si no es un evento con fecha, dejá "evento" con todos sus campos vacíos y "horarios": []. Si dio la fecha y la hora de un país, podés sumar en "horarios" la hora equivalente de 3 o 4 países de habla hispana.
- Si no dijo quién guía, dejá "guia" vacía. No inventes biografías.
- Nada de promesas médicas, de dinero garantizado ni afirmaciones que no se puedan sostener.
- 3 a 4 pilares, 2 a 4 preguntas frecuentes.
- "titulo" + "destacado" se leen como una sola frase partida en dos.`;
const pedidoCrear=b=>`Armá la landing con esta información de la persona:
- Marca o nombre: ${b.marca||'(no dijo)'}
- Qué vende: ${b.que||'(no dijo)'}
- Para quién: ${b.quien||'(no dijo)'}
- Qué resultado logra el cliente: ${b.resultado||'(no dijo)'}
- Precio: ${b.precio||'(no dijo)'}
- Qué incluye: ${b.incluye||'(no dijo)'}
- ¿Es un evento en vivo? Fecha, hora y modalidad: ${b.evento||'(no es un evento)'}
- Quién guía y su historia: ${b.guia||'(no dijo)'}
- Testimonios reales: ${b.testimonios||'(ninguno)'}
- Idioma y trato: ${b.idioma||'español neutro con tú'}
- Más contexto: ${b.extra||'(nada)'}`;
function pedidoCambio(datos,orden){const l={...datos};['contacto','colores','figura','pixel','imagen','__ejemplo'].forEach(k=>delete l[k]);
  return `Esta es la landing actual en JSON:\n${JSON.stringify(l)}\n\nLa persona pide este cambio: "${orden}"\n\nAplicá SOLO lo que pide y devolvé el JSON completo actualizado, con la misma forma.`}
function leerJSON(txt){const t=String(txt||'').replace(/```(json)?/g,''),i=t.indexOf('{'),j=t.lastIndexOf('}');
  if(i<0||j<i)throw new Error('La respuesta no trae la landing (falta el JSON). Probá de nuevo.');const o=JSON.parse(t.slice(i,j+1));
  if(!o.hero)throw new Error('La respuesta no tiene la forma esperada. Probá de nuevo.');return o}
let SDK=null;
async function claude(texto){const llave=localStorage.getItem(LLAVE);if(!llave)throw new Error('Primero pegá tu llave de Claude.');
  if(!SDK)SDK=(await import('https://esm.sh/@anthropic-ai/sdk')).default;
  const cli=new SDK({apiKey:llave,dangerouslyAllowBrowser:true}),modelo=localStorage.getItem(MODELO)||MODELOS[0][0];let msg;
  try{msg=await cli.beta.messages.stream({model:modelo,max_tokens:16000,output_config:{effort:'medium'},betas:['server-side-fallback-2026-07-01'],fallbacks:'default',
    system:SISTEMA,messages:[{role:'user',content:texto}]}).finalMessage()}
  catch(e){const s=e?.status;
    if(s===401)throw new Error('Tu llave de Claude no es válida. Revisala en console.anthropic.com.');
    if(s===402||/credit|balance/i.test(e?.message||''))throw new Error('Tu cuenta de Claude no tiene crédito. Cargá saldo en console.anthropic.com.');
    if(s===429)throw new Error('Claude está saturado para tu cuenta. Esperá un minuto y probá de nuevo.');
    throw new Error('Claude no respondió: '+(e?.message||e))}
  if(msg.stop_reason==='refusal')throw new Error('Claude no quiso escribir esto. Revisá que el pedido no tenga promesas o temas sensibles.');
  return msg.content.filter(b=>b.type==='text').map(b=>b.text).join('')}

/* ---------- vistas ---------- */
const cab=(t,sub,der='')=>`<div class="ld-cab"><div><span class="eyeb">Landing</span><h2>${t}</h2><p class="sub">${sub}</p></div><div class="fila">${der}</div></div>`;
const mini=(f,sel)=>`<button class="ld-fmt ${sel?'on':''}" data-fmt="${f.id}"><div class="ld-mini"><iframe data-mini="${f.id}" tabindex="-1" loading="lazy" title="${esc(f.nombre)}"></iframe></div><div class="tx"><b>${esc(f.nombre)}</b><small>${esc(f.desc)}</small></div></button>`;
function vLista(){const ls=leer();
  return cab('Creá tu página <em>desde tu autenticidad.</em>','Elegís el formato, tu Claude escribe los textos y vos ajustás. Bajás un solo archivo y lo subís a tu dominio.','<button class="btn oro" id="ld-nueva">+ Crear una landing</button>')+
  (ls.length?`<div class="ld-h3" style="margin-top:0">Tus landings</div><div class="ld-mias">${ls.map(r=>`<div class="ld-card" data-abrir="${r.id}" role="button" tabindex="0"><div class="ic">✦</div><div><b>${esc(r.nombre||'Mi landing')}</b><br><small>${esc((F().lista.find(f=>f.id===r.formato)||{}).nombre||'')} · ${new Date(r.cambio||Date.now()).toLocaleDateString('es')}</small></div><span class="x" data-borrar="${r.id}" title="Borrar">✕</span></div>`).join('')}</div>`:'')+
  `<div class="ld-h3">Formatos</div><div class="ld-gal">${F().lista.map(f=>mini(f)).join('')}</div>`}
function vBrief(){const b=L.actual.brief||{};
  const c=(k,lab,ay,area)=>`<div class="ld-c"><label>${lab}</label>${ay?`<div class="ay">${ay}</div>`:''}${area?`<textarea data-b="${k}">${esc(b[k]||'')}</textarea>`:`<input data-b="${k}" value="${esc(b[k]||'')}">`}</div>`;
  return cab('Contanos tu <em>propuesta.</em>','Con esto tu Claude escribe la página. Lo que no sepas, dejalo vacío.','<button class="btn" data-ld="lista">← Volver</button>')+
  `<div class="ld-brief"><div class="ld-box">${c('marca','Tu marca o tu nombre','')}${c('que','Qué vendés','Ej.: un taller en vivo de 2 días, una mentoría de 6 semanas…',1)}${c('quien','Para quién es','Ej.: terapeutas que quieren llenar su agenda sin depender del boca en boca',1)}${c('resultado','Qué logra la persona','El cambio concreto, sin exagerar',1)}</div>
  <div class="ld-box"><div class="ld-g2">${c('precio','Precio','Ej.: USD 27')}${c('idioma','Idioma y trato','Ej.: español con vos')}</div>
  ${c('evento','¿Es un evento en vivo?','Fecha, hora (con el país) y si es por Zoom o presencial. Si no es un evento, dejalo vacío.',1)}
  <div class="ld-c"><label>Inicio exacto (opcional)</label><div class="ay">Para la cuenta regresiva y para que cada uno vea la hora de su país.</div><input type="datetime-local" id="ld-inicio" value="${esc(b.inicio||'')}"></div>
  ${c('guia','Quién guía','Nombre y su historia en 2-3 líneas',1)}${c('incluye','Qué incluye','Una cosa por renglón',1)}${c('testimonios','Testimonios reales (opcional)','Copialos tal cual, con nombre. No inventamos ninguno.',1)}${c('extra','Algo más (opcional)','Garantía, cupos, tu estilo…',1)}</div></div>
  <div class="ld-h3">Elegí el formato</div><div class="ld-gal">${F().lista.map(f=>mini(f,L.actual.formato===f.id)).join('')}</div>
  <div style="display:flex;justify-content:flex-end;margin-top:20px"><button class="btn oro" id="ld-seguir">Seguir → escribir con IA</button></div>`}
function panelIA(){const llave=localStorage.getItem(LLAVE),modo=localStorage.getItem(MODO)||'llave',mod=localStorage.getItem(MODELO)||MODELOS[0][0],vacio=!L.actual.datos?.hero||L.actual.datos.__ejemplo;
  return `<div class="ld-c"><label>Tu Claude</label><div class="ld-tabs" style="margin:0"><button data-modo="llave" class="${modo==='llave'?'on':''}">Con mi llave</button><button data-modo="pegar" class="${modo==='pegar'?'on':''}">Copiar y pegar</button></div></div>
  ${modo==='llave'?(llave?`<div class="ld-aviso">Llave conectada ✓ <b>…${esc(llave.slice(-4))}</b> · queda solo en este navegador. <button class="btn chico" id="ld-sacar" style="margin-left:6px">Quitar</button></div>
    <div class="ld-c"><label>Modelo</label><select id="ld-modelo">${MODELOS.map(m=>`<option value="${m[0]}" ${m[0]===mod?'selected':''}>${m[1]}</option>`).join('')}</select></div>`
   :`<div class="ld-aviso">Sacá tu llave en <b>console.anthropic.com</b> → API Keys, cargá crédito (con USD 5 armás decenas de landings) y pegala acá. Se guarda <b>solo en este navegador</b>.</div>
    <div class="ld-c"><input id="ld-llave" type="password" placeholder="sk-ant-..." autocomplete="off"></div><button class="btn" id="ld-guardar-llave">Conectar mi llave</button>`)
  :`<div class="ld-aviso">Para usar tu suscripción de Claude (Pro o Max): copiá el pedido, pegalo en claude.ai y pegá acá abajo lo que te responda.</div>`}
  <div style="margin-top:14px">${vacio?`<button class="btn oro ld-ancho" id="ld-escribir">✦ Escribir mi landing con IA</button>`
   :`<div class="ld-chat" id="ld-chat">${L.chat.map(m=>`<div class="ld-msg ${m.yo?'yo':'ia'}">${esc(m.t)}</div>`).join('')||'<div class="ld-msg ia">Pedime cambios: "hacé el título más corto", "sumá una pregunta sobre la grabación", "más cálido"…</div>'}</div>
    <div class="ld-c"><textarea id="ld-orden" placeholder="¿Qué querés cambiar?" style="min-height:60px"></textarea></div><div style="display:flex;gap:8px"><button class="btn oro" id="ld-cambiar">Aplicar cambio</button><button class="btn chico" id="ld-reescribir">Reescribir todo</button></div>`}</div>
  ${modo==='pegar'?`<div class="ld-c" style="margin-top:14px"><button class="btn chico" id="ld-copiar">1 · Copiar el pedido</button></div><div class="ld-c"><label>2 · Pegá la respuesta de Claude</label><textarea id="ld-pegado" placeholder="{ ... }"></textarea></div><button class="btn oro" id="ld-usar">3 · Usar esta respuesta</button>`:''}`}
function panelTextos(){const d=L.actual.datos||{},H=d.hero||{},P=d.problema||{},PI=d.pilares||{},O=d.oferta||{},C=d.cierre||{},EV=d.evento||{},G=d.guia||{};
  const i=(r,lab,v,area)=>`<div class="ld-c"><label>${lab}</label>${area?`<textarea data-t="${r}">${esc(v||'')}</textarea>`:`<input data-t="${r}" value="${esc(v||'')}">`}</div>`;
  return `<div class="ld-grupo"><b>Portada</b>${i('marca','Marca',d.marca)}${i('hero.kicker','Arriba del título',H.kicker)}<div class="ld-g2">${i('hero.titulo','Título',H.titulo)}${i('hero.destacado','Destacado',H.destacado)}</div>${i('hero.bajada','Bajada',H.bajada,1)}${i('hero.cta','Botón',H.cta)}</div>
  <div class="ld-grupo"><b>Evento</b><div class="ld-g2">${i('evento.estado','Etiqueta',EV.estado)}${i('evento.fecha','Fecha',EV.fecha)}</div><div class="ld-g2">${i('evento.hora','Hora',EV.hora)}${i('evento.modalidad','Modalidad',EV.modalidad)}</div>
   <div class="ld-c"><label>Horarios por país</label><div class="ay">Uno por renglón: País | hora</div><textarea data-t="evento.horarios">${esc((EV.horarios||[]).map(x=>`${x.pais} | ${x.hora}`).join('\n'))}</textarea></div>
   <div class="ld-c"><label>Inicio exacto</label><div class="ay">Prende la cuenta regresiva y la hora local.</div><input type="datetime-local" id="ld-inicio2" value="${esc(L.actual.brief?.inicio||'')}"></div></div>
  <div class="ld-grupo"><b>Problema</b><div class="ld-g2">${i('problema.titulo','Título',P.titulo)}${i('problema.destacado','Destacado',P.destacado)}</div>${i('problema.texto','Texto',P.texto,1)}${i('problema.puntos','Puntos (uno por renglón)',(P.puntos||[]).join('\n'),1)}</div>
  <div class="ld-grupo"><b>Método o temario</b><div class="ld-g2">${i('pilares.titulo','Título',PI.titulo)}${i('pilares.destacado','Destacado',PI.destacado)}</div>${(PI.items||[]).map((x,k)=>`<div class="ld-g2">${i(`pilares.items.${k}.titulo`,'Paso '+(k+1),x.titulo)}${i(`pilares.items.${k}.texto`,'Texto',x.texto)}</div>`).join('')}</div>
  <div class="ld-grupo"><b>Quién guía</b><div class="ld-g2">${i('guia.nombre','Nombre',G.nombre)}${i('guia.rol','Rol',G.rol)}</div>${i('guia.texto','Su historia',G.texto,1)}</div>
  <div class="ld-grupo"><b>Oferta</b><div class="ld-g2">${i('oferta.titulo','Título',O.titulo)}${i('oferta.destacado','Destacado',O.destacado)}</div>${i('oferta.nombre','Nombre',O.nombre)}<div class="ld-g2">${i('oferta.precio','Precio',O.precio)}${i('oferta.precioAntes','Precio anterior',O.precioAntes)}</div>${i('oferta.incluye','Incluye (uno por renglón)',(O.incluye||[]).join('\n'),1)}<div class="ld-g2">${i('oferta.cta','Botón',O.cta)}${i('oferta.nota','Nota',O.nota)}</div></div>
  <div class="ld-grupo"><b>Cierre</b><div class="ld-g2">${i('cierre.titulo','Título',C.titulo)}${i('cierre.destacado','Destacado',C.destacado)}</div>${i('cierre.cta','Botón',C.cta)}</div>
  <div class="ld-aviso">Testimonios y preguntas frecuentes: pediselos a la IA en la pestaña IA ("sumá este testimonio: …").</div>`}
function panelDiseno(){const d=L.actual.datos||{},f=F().lista.find(x=>x.id===L.actual.formato)||F().lista[0],c=Object.assign({},f.colores,d.colores||{}),k=d.contacto||{};
  return `<div class="ld-c"><label>Formato</label><select id="ld-formato">${F().lista.map(x=>`<option value="${x.id}" ${x.id===f.id?'selected':''}>${esc(x.nombre)}</option>`).join('')}</select><div class="ay" style="margin-top:7px">${esc(f.desc)}</div></div>
  <div class="ld-c"><label>Colores</label><div style="display:flex;gap:12px">${[['fondo','Fondo'],['a1','Color 1'],['a2','Color 2'],['a3','Color 3']].map(x=>`<div style="text-align:center"><input type="color" data-color="${x[0]}" value="${c[x[0]]}" style="width:48px;height:38px;padding:2px;border-radius:9px"><div style="font-size:11px;color:var(--dim)">${x[1]}</div></div>`).join('')}</div><button class="btn chico" id="ld-colores-orig" style="margin-top:10px">Volver a los del formato</button></div>
  <div class="ld-grupo"><b>Botones: a dónde llevan</b>
   <div class="ld-c"><label>Link de pago</label><div class="ay">Si lo ponés, todos los botones llevan ahí.</div><input data-k="linkPago" value="${esc(k.linkPago||'')}" placeholder="https://"></div>
   <div class="ld-c"><label>WhatsApp</label><div class="ay">Con código de país. Si no hay link de pago, los botones abren tu WhatsApp.</div><input data-k="whatsapp" value="${esc(k.whatsapp||'')}" placeholder="5491100000000"></div>
   <div class="ld-c"><label>Email (pie de página)</label><input data-k="email" value="${esc(k.email||'')}"></div></div>
  <div class="ld-c"><label>Foto de quien guía (link)</label><div class="ay">Una foto vertical se ve mejor. Sin foto, el formato dibuja un emblema con tu inicial.</div><input id="ld-imagen" value="${esc(d.imagen||'')}" placeholder="https://…jpg"></div>
  <div class="ld-c"><label>Píxel de Meta (opcional)</label><input id="ld-pixel" value="${esc(d.pixel||'')}" placeholder="Número del píxel"></div>`}
function panelPublicar(){return `<div class="ld-aviso"><b>1 · Descargá tu página.</b> Es un solo archivo, liviano, que funciona en cualquier lado.</div>
  <button class="btn oro ld-ancho" id="ld-bajar">Descargar mi landing (.html)</button>
  <div class="ld-aviso" style="margin-top:16px"><b>2 · Ponela en tu dominio.</b> Subí el archivo a un hosting gratis como Cloudflare Pages o Netlify y conectá tu dominio. Tu Claude te guía paso a paso: copiá este pedido y pegalo en Claude.</div>
  <button class="btn ld-ancho" id="ld-guia">Copiar el pedido para que Claude me guíe</button>`}
const PANELES={ia:panelIA,textos:panelTextos,diseno:panelDiseno,publicar:panelPublicar};
function vEditor(){const a=L.actual;
  return cab(esc(a.nombre||a.datos?.marca||'Mi landing'),`<span id="ld-guardado">${a.id?'Guardado en este navegador ✓':'Sin guardar'}</span>`,'<button class="btn" data-ld="lista">← Mis landings</button><button class="btn" data-ld="brief">Editar la info</button>')+
  `<div class="ld-ed"><div class="ld-box ld-panel"><div class="ld-tabs">${[['ia','✦ IA'],['textos','Textos'],['diseno','Diseño'],['publicar','Publicar']].map(t=>`<button data-tab="${t[0]}" class="${L.tab===t[0]?'on':''}">${t[1]}</button>`).join('')}</div><div id="ld-tab">${PANELES[L.tab]()}</div></div>
  <div class="ld-prev"><div class="bar"><span>Vista previa · ${esc((F().lista.find(x=>x.id===a.formato)||{}).nombre||'')}</span><div><button data-vista="compu" class="${L.vista==='compu'?'on':''}">Compu</button><button data-vista="movil" class="${L.vista==='movil'?'on':''}">Celular</button><button id="ld-abrir">Abrir grande ↗</button></div></div>
  <div class="ld-marco ${L.vista==='movil'?'movil':''}"><iframe id="ld-frame" title="Vista previa"></iframe></div></div></div>`}

/* ---------- comportamiento ---------- */
const conInicio=d=>{const b=L.actual?.brief||{};const x=Object.assign({},d);if(b.inicio){const t=new Date(b.inicio);if(!isNaN(t))x.evento=Object.assign({},x.evento,{inicio:t.toISOString()})}else if(x.evento){x.evento=Object.assign({},x.evento,{inicio:''})}return x};
const html=()=>F().render(L.actual.formato,conInicio(L.actual.datos));
let tP;function refrescar(ya){clearTimeout(tP);tP=setTimeout(()=>{const fr=$('#ld-frame');if(!fr)return;const y=(()=>{try{return fr.contentWindow.scrollY}catch(e){return 0}})();fr.srcdoc=html();fr.onload=()=>{try{fr.contentWindow.scrollTo(0,y)}catch(e){}}},ya?0:450)}
function setRuta(o,r,v){if(r==='evento.horarios'){o.evento=Object.assign({},o.evento,{horarios:v.split('\n').map(l=>l.split('|')).filter(p=>p[0].trim()).map(p=>({pais:p[0].trim(),hora:(p[1]||'').trim()}))});return}
  const p=r.split('.');for(let i=0;i<p.length-1;i++){const k=/^\d+$/.test(p[i])?+p[i]:p[i];if(o[k]==null)o[k]=/^\d+$/.test(p[i+1])?[]:{};o=o[k]}
  o[p[p.length-1]]=/puntos$|incluye$/.test(r)?v.split('\n').map(x=>x.trim()).filter(Boolean):v}
function minis(){const ej=F().ejemplo;$$('[data-mini]').forEach(fr=>{fr.srcdoc=F().render(fr.dataset.mini,ej)})}
function aplicar(n){const a=L.actual,v=a.datos||{};a.datos=Object.assign({},n,{contacto:v.contacto||{},colores:v.colores||{},pixel:v.pixel,imagen:v.imagen});delete a.datos.__ejemplo;if(!a.nombre)a.nombre=a.datos.marca;refrescar(true);guardar()}
async function correrIA(texto,esCambio){if(L.ocupado)return;L.ocupado=true;const b=$('#ld-escribir')||$('#ld-cambiar'),orig=b?b.innerHTML:'';
  if(b){b.disabled=true;b.innerHTML='<span class="ld-girando"></span>Tu Claude está escribiendo…'}
  try{aplicar(leerJSON(await claude(texto)));if(esCambio)L.chat.push({t:'Listo, ya está en la vista previa.'})}
  catch(e){toast(e.message);if(esCambio)L.chat.push({t:'⚠ '+e.message});if(b){b.disabled=false;b.innerHTML=orig}}
  finally{L.ocupado=false;pintarTab()}}
function pintarTab(){const t=$('#ld-tab');if(!t)return;t.innerHTML=PANELES[L.tab]();enlazarTab();const ch=$('#ld-chat');if(ch)ch.scrollTop=ch.scrollHeight}
function enlazarTab(){const a=L.actual,modo=localStorage.getItem(MODO)||'llave';
  $$('[data-modo]').forEach(b=>b.onclick=()=>{localStorage.setItem(MODO,b.dataset.modo);pintarTab()});
  const gl=$('#ld-guardar-llave');if(gl)gl.onclick=()=>{const v=$('#ld-llave').value.trim();if(!/^sk-ant-/.test(v))return toast('Eso no parece una llave de Claude (empieza con sk-ant-).');localStorage.setItem(LLAVE,v);toast('Llave conectada. Queda solo en este navegador.');pintarTab()};
  const sc=$('#ld-sacar');if(sc)sc.onclick=()=>{localStorage.removeItem(LLAVE);pintarTab()};
  const mo=$('#ld-modelo');if(mo)mo.onchange=()=>localStorage.setItem(MODELO,mo.value);
  const pedido=()=>{const o=$('#ld-orden')?.value.trim();return o&&a.datos?.hero&&!a.datos.__ejemplo?pedidoCambio(a.datos,o):pedidoCrear(a.brief||{})};
  const es=$('#ld-escribir');if(es)es.onclick=()=>{if(modo==='pegar')return toast('Usá los pasos 1, 2 y 3 de abajo.');correrIA(pedidoCrear(a.brief||{}))};
  const rw=$('#ld-reescribir');if(rw)rw.onclick=()=>{if(!confirm('¿Reescribir todos los textos desde cero con tu información?'))return;if(modo==='pegar'){$('#ld-orden').value='';return toast('Copiá el pedido (paso 1): ahora reescribe todo.')}correrIA(pedidoCrear(a.brief||{}))};
  const cm=$('#ld-cambiar');if(cm)cm.onclick=()=>{const o=$('#ld-orden').value.trim();if(!o)return toast('Escribí qué querés cambiar.');if(modo==='pegar')return toast('Copiá el pedido (paso 1): ya incluye tu cambio.');L.chat.push({yo:1,t:o});correrIA(pedidoCambio(a.datos,o),true)};
  const cp=$('#ld-copiar');if(cp)cp.onclick=async()=>{try{await navigator.clipboard.writeText(SISTEMA+'\n\n'+pedido());toast('Pedido copiado. Pegalo en claude.ai.')}catch(e){toast('No pude copiar: '+e.message)}};
  const us=$('#ld-usar');if(us)us.onclick=()=>{try{const o=$('#ld-orden')?.value.trim();if(o)L.chat.push({yo:1,t:o});aplicar(leerJSON($('#ld-pegado').value));if(o)L.chat.push({t:'Listo, ya está en la vista previa.'});pintarTab()}catch(e){toast(e.message)}};
  $$('[data-t]').forEach(el=>el.oninput=()=>{delete a.datos.__ejemplo;setRuta(a.datos,el.dataset.t,el.value);refrescar();guardarLuego()});
  const i2=$('#ld-inicio2');if(i2)i2.onchange=()=>{a.brief=Object.assign({},a.brief,{inicio:i2.value});refrescar(true);guardarLuego()};
  const fo=$('#ld-formato');if(fo)fo.onchange=()=>{a.formato=fo.value;a.datos.colores={};pintar();guardarLuego()};
  $$('[data-color]').forEach(el=>el.oninput=()=>{a.datos.colores=Object.assign({},a.datos.colores,{[el.dataset.color]:el.value});refrescar();guardarLuego()});
  const co=$('#ld-colores-orig');if(co)co.onclick=()=>{a.datos.colores={};pintarTab();refrescar(true);guardarLuego()};
  $$('[data-k]').forEach(el=>el.oninput=()=>{a.datos.contacto=Object.assign({},a.datos.contacto,{[el.dataset.k]:el.value.trim()});refrescar();guardarLuego()});
  const im=$('#ld-imagen');if(im)im.oninput=()=>{a.datos.imagen=im.value.trim();refrescar();guardarLuego()};
  const px=$('#ld-pixel');if(px)px.oninput=()=>{a.datos.pixel=px.value.replace(/\D/g,'');guardarLuego()};
  const bj=$('#ld-bajar');if(bj)bj.onclick=()=>{const u=URL.createObjectURL(new Blob([html()],{type:'text/html'})),l=document.createElement('a');l.href=u;l.download='index.html';l.click();setTimeout(()=>URL.revokeObjectURL(u),4000)};
  const gu=$('#ld-guia');if(gu)gu.onclick=async()=>{try{await navigator.clipboard.writeText('Tengo una landing en un solo archivo index.html y quiero publicarla gratis en mi propio dominio. No sé de tecnología: guiame paso a paso, de a un paso por vez, esperando que te confirme antes de seguir. 1) Ayudame a elegir y comprar un dominio barato. 2) Subí mi index.html a Cloudflare Pages (plan gratis). 3) Conectá mi dominio a esa página con HTTPS. Preguntame primero dónde compré o voy a comprar el dominio.');toast('Copiado. Pegalo en tu Claude.')}catch(e){toast('No pude copiar: '+e.message)}}}
function pintar(){const v=$('#vLand');if(!v)return;v.innerHTML={lista:vLista,brief:vBrief,editor:vEditor}[L.paso]();
  $$('#vLand [data-ld]').forEach(b=>b.onclick=()=>{L.paso=b.dataset.ld;if(L.paso==='lista')L.actual=null;pintar()});
  if(L.paso==='lista'){minis();
    $('#ld-nueva').onclick=()=>{const ej=JSON.parse(JSON.stringify(F().ejemplo));ej.__ejemplo=true;L.actual={formato:'escritorio',datos:ej,brief:{}};L.chat=[];L.tab='ia';L.paso='brief';pintar()};
    $$('#vLand [data-fmt]').forEach(b=>b.onclick=()=>{const ej=JSON.parse(JSON.stringify(F().ejemplo));ej.__ejemplo=true;L.actual={formato:b.dataset.fmt,datos:ej,brief:{}};L.chat=[];L.paso='brief';pintar()});
    $$('#vLand [data-abrir]').forEach(c=>c.onclick=ev=>{const id=c.dataset.abrir;
      if(ev.target.dataset.borrar){if(!confirm('¿Borrar esta landing de este navegador?'))return;localStorage.setItem(GUARDA,JSON.stringify(leer().filter(x=>x.id!==id)));return pintar()}
      const r=leer().find(x=>x.id===id);if(!r)return;L.actual={id:r.id,nombre:r.nombre,formato:r.formato,datos:r.datos||{},brief:r.brief||{}};L.chat=[];L.paso='editor';L.tab='ia';pintar()})}
  if(L.paso==='brief'){minis();
    $$('#vLand [data-b]').forEach(el=>el.oninput=()=>{L.actual.brief=Object.assign({},L.actual.brief,{[el.dataset.b]:el.value})});
    $('#ld-inicio').onchange=e=>{L.actual.brief=Object.assign({},L.actual.brief,{inicio:e.target.value})};
    $$('#vLand [data-fmt]').forEach(b=>b.onclick=()=>{L.actual.formato=b.dataset.fmt;$$('#vLand [data-fmt]').forEach(x=>x.classList.toggle('on',x===b))});
    $('#ld-seguir').onclick=()=>{const b=L.actual.brief||{};if(!b.que)return toast('Contanos al menos qué vendés.');L.actual.nombre=L.actual.nombre||b.marca;if(L.actual.datos?.__ejemplo&&b.marca)L.actual.datos.marca=b.marca;L.paso='editor';L.tab='ia';guardar();pintar()}}
  if(L.paso==='editor'){
    $$('#vLand [data-tab]').forEach(b=>b.onclick=()=>{L.tab=b.dataset.tab;$$('#vLand [data-tab]').forEach(x=>x.classList.toggle('on',x===b));pintarTab()});
    $$('#vLand [data-vista]').forEach(b=>b.onclick=()=>{L.vista=b.dataset.vista;$$('#vLand [data-vista]').forEach(x=>x.classList.toggle('on',x===b));$('.ld-marco').classList.toggle('movil',L.vista==='movil')});
    $('#ld-abrir').onclick=()=>{const w=window.open();if(w){w.document.open();w.document.write(html());w.document.close()}};
    enlazarTab();refrescar(true)}}

/* ---------- menú: «Landing» debajo de Historias ---------- */
const nav=document.querySelector('.navx');if(!nav)return;
const ICO='<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="4" width="18" height="16" rx="2"/><path d="M3 8h18M7 12h6M7 15.5h10"/></svg>';
const bt=document.createElement('button');bt.dataset.v='vLand';bt.innerHTML=ICO+'Landing';
const hist=nav.querySelector('[data-v=vHist]'),marca=nav.querySelector('[data-v=vMarca]');
if(hist)hist.after(bt);else if(marca)marca.before(bt);else nav.appendChild(bt);
document.querySelector('main').insertAdjacentHTML('beforeend','<section class="vista" id="vLand"></section>');
bt.onclick=()=>{$$('.navx button').forEach(b=>b.classList.toggle('on',b===bt));if(typeof mostrar==='function')mostrar('vLand');else $$('.vista').forEach(x=>x.classList.toggle('on',x.id==='vLand'));pintar()};
})();

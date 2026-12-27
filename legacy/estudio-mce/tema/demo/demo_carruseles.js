/* DEMO de Studio MCE (12-11): Carruseles, Historias, Mis fotos y videos y música, sin servidor.
   Se monta ENCIMA del fetch simulado de demo.js. Los textos salen de lo que escribe la persona (sin IA en la demo). */
(()=>{
const base=window.fetch, J=d=>Promise.resolve(new Response(JSON.stringify(d),{headers:{'Content-Type':'application/json'}}));
const CAR=[], id=()=>Math.random().toString(16).slice(2,12);
// fotos de ejemplo para los estilos con foto (Impacto / Suave)
const FOTOS_DEMO=['foto1','foto2','foto3','foto4'];
window.URL_FOTO=(i)=>FOTOS_DEMO.includes(i)?`fotos-demo/${i}.jpg`:'';
const resaltar=t=>{const w=String(t).split(' ');if(w.length<3)return '*'+t+'*';const k=Math.min(2,w.length-1);return w.slice(0,-k).join(' ')+' *'+w.slice(-k).join(' ')+'*'};
function frases(t){return String(t||'').replace(/\s+/g,' ').split(/(?<=[.!?¿])\s+|\n+/).map(s=>s.trim()).filter(s=>s.length>3)}
function armar(q){
  const hist=q.tipo==='historias', n=Math.max(3,Math.min(12,+q.placas||+q.cantidad||(hist?5:7)));
  const fr=frases(q.texto||q.idea||''); const tema=(fr[0]||'Tu idea').split(' ').slice(0,6).join(' ');
  const s=[];
  s.push({titulo:hist?'¿Te *pasa esto*?':resaltar(tema), texto:(fr[0]||'Una idea que vale la pena contar.').split(' ').slice(0,12).join(' ')});
  for(let i=1;i<n-1;i++){const f=fr[i]||fr[i%Math.max(1,fr.length)]||'Desarrollá acá esta idea con tus palabras.';
    s.push({titulo:resaltar(f.split(' ').slice(0,5).join(' ')), texto:f.split(' ').slice(0,hist?22:38).join(' ')});}
  s.push(hist?{titulo:'¿Querés *saber más*?',texto:'Respondé QUIERO',sticker:'Pregunta: ¿Qué te gustaría saber?'}
             :{titulo:'Guardalo *para después*',texto:'Si te sirvió, *compartilo* con alguien que lo necesite.'});
  if(hist&&s[1])s[1].sticker='Encuesta: ¿Te pasa? Sí / Todo el tiempo';
  return {id:id(),tipo:hist?'historias':'carrusel',creado:new Date().toISOString().slice(0,19),tema,origen:'',slides:s,
          caption:hist?'':tema+'\n\nEste es un texto de ejemplo de la demo: en Studio MCE lo escribe la IA con tu voz.\n\n#contenido #creadores #consciencia #mce #studio',
          diseno:q.diseno||{}};
}
window.fetch=(u,o={})=>{const s=String(u);
  if(s.includes('/api/carruseles')){
    if((o.method||'GET')==='POST'){const q=JSON.parse(o.body||'{}');const i=CAR.findIndex(c=>c.id===q.id);if(i<0)return J({error:'no'});
      if(q.borrar)CAR.splice(i,1);else{if(q.slides)CAR[i].slides=q.slides;if(q.diseno)CAR[i].diseno=q.diseno;if('caption' in q)CAR[i].caption=q.caption}
      return J({ok:true})}
    return J(CAR)}
  if(s.includes('/api/carrusel')){const c=armar(JSON.parse(o.body||'{}'));CAR.unshift(c);
    return new Promise(r=>setTimeout(()=>r(new Response(JSON.stringify(c),{headers:{'Content-Type':'application/json'}})),1400))}
  if(s.includes('/api/recursos/subir'))return J({ok:true,id:id(),tipo:'foto',estado:'listo'});
  if(/\/api\/recursos\/\w+$/.test(s))return J({ok:true});
  if(s.includes('/api/recursos'))return J({items:FOTOS_DEMO.map((f,i)=>({id:f,tipo:'foto',nombre:f+'.jpg',album:'Ejemplos',etiqueta:'Foto de ejemplo de la demo',estado:'listo',creado:'2026-12-11T10:0'+i+':00'})),albumes:['Ejemplos'],ocupado:4*350000,tope:2*1024**3,estilos:['basico-fotos','cine-fotos']});
  if(s.includes('/api/musica/subir'))return J({ok:true,id:'demo00000000',nombre:'mi-cancion.mp3'});
  if(s.includes('/api/ajustes'))return J({local:false});
  return base(u,o);
};
})();

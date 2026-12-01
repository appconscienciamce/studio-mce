// DEMO de Estudio MCE: simula el servidor dentro del navegador (sin internet ni servidor). Nada se sube a ningún lado.
(function(){
localStorage.removeItem('tec_llave'); // siempre arranca en la pantalla de acceso
const PASOS=['Recibido','Cortando retomas y silencios','Mejorando el audio','Subtítulos y formato','Terminando'];
const NOM={basico:'Básico',cine:'Cine','cine-fotos':'Cine con imágenes',explicador:'Explicador','basico-fotos':'Básico con fotos',neon:'Tarjetas de luz',paneles:'Paneles',puntos:'Ilustración'};
const ahora=()=>Date.now()/1000;
let n=10;
const L=[
 {id:'a1',nombre:'reel_lunes_intro.mov',formato:'basico',estado:'listo',duracion:42,seg_maquina:96,titulo:'¿Seguís pagándole a un EDITOR?'},
 {id:'a2',nombre:'historia_criterio.mp4',formato:'cine',estado:'revisar',revisar:true},
 {id:'a3',nombre:'tutorial_paneles.mov',formato:'paneles',fase:'proc',t0:ahora()-6,seg:4},
 {id:'a5',nombre:'neon_proposito.mp4',formato:'neon',estado:'listo',duracion:38,seg_maquina:240},
];
const FR=[{i:0,a:0.4,b:3.1,txt:'Antes de la estrategia, la dirección.',estado:'QUEDA'},{i:1,a:3.2,b:5.0,txt:'Antes de la estrategia… eh, esperá.',estado:'FUERA',motivo:'retoma'},
{i:2,a:5.3,b:9.8,txt:'Si no sabés a quién le hablás, ningún formato te salva.',estado:'QUEDA'},{i:3,a:10.1,b:12.0,txt:'Mmm… bueno.',estado:'FUERA',motivo:'muletilla'},
{i:4,a:12.4,b:17.2,txt:'Por eso primero escribimos el criterio, después grabamos.',estado:'QUEDA'},{i:5,a:17.5,b:21.9,txt:'Y recién ahí elegimos el estilo de edición.',estado:'QUEDA'}];
function vista(j){
  const t={...j,formato_nombre:NOM[j.formato]||j.formato,pasos:PASOS};
  if(j.fase==='proc'){
    const p=Math.floor((ahora()-j.t0)/j.seg);
    if(p>=PASOS.length){ if(j.revisar){j.fase=null;j.estado='revisar';j.revisar=false;} else {j.fase=null;j.estado='listo';j.duracion=40;j.seg_maquina=Math.round(j.seg*PASOS.length*12);} return vista(j);}
    t.estado='trabajando';t.paso=p;
  }
  return t;
}
const J=o=>Promise.resolve(new Response(JSON.stringify(o),{status:200,headers:{'Content-Type':'application/json'}}));
const nuevo=(nombre,formato,revisar)=>{const j={id:'n'+(n++),nombre,formato,fase:'proc',t0:ahora(),seg:3,revisar};L.unshift(j);return j};
window.fetch=(u,o={})=>{u=String(u);
 if(u.includes('/api/entrar')){const k=JSON.parse(o.body||'{}').llave;return k?J({ok:true,nombre:'Equipo MCE',licencia:true}):J({ok:false,error:'Pegá cualquier llave para entrar a la demo.'})}
 let m;
 if(m=u.match(/\/api\/trabajos\/(\w+)\/frases$/))return J(FR);
 if(m=u.match(/\/api\/trabajos\/(\w+)\/aprobar$/)){const j=L.find(x=>x.id===m[1]);Object.assign(j,{fase:'proc',t0:ahora()-2*3,seg:3,revisar:false});return J({ok:true})}
 if(m=u.match(/\/api\/trabajos\/(\w+)\/otro-estilo$/)){const b=L.find(x=>x.id===m[1]);const f=JSON.parse(o.body).formato;const j=nuevo(b.nombre.replace(/\.[^.]+$/,'')+'_'+f+'.mp4',f,false);j.t0-=6;return J({ok:true,id:j.id})}
 if(m=u.match(/\/api\/trabajos\/(\w+)\/(borrar)$/)){const i=L.findIndex(x=>x.id===m[1]);if(i>=0)L.splice(i,1);return J({ok:true})}
 if(m=u.match(/\/api\/trabajos\/(\w+)\/cancelar$/)){const j=L.find(x=>x.id===m[1]);j.fase=null;j.estado='cancelado';return J({ok:true})}
 if(m=u.match(/\/api\/trabajos\/(\w+)$/)){const j=L.find(x=>x.id===m[1]);return j?J(vista(j)):Promise.resolve(new Response('',{status:404}))}
 if(u.includes('/api/trabajos'))return J(L.map(vista));
 return J({});
};
// la subida usa XMLHttpRequest: se simula con una barra de progreso
const XO=window.XMLHttpRequest;
window.XMLHttpRequest=function(){const x={upload:{},status:200,responseText:'',_q:'',
  open(m,u){this._q=new URLSearchParams(u.split('?')[1]||'')},setRequestHeader(){},
  send(file){let p=0;const tot=file&&file.size||1;const iv=setInterval(()=>{p+=0.1;
    this.upload.onprogress&&this.upload.onprogress({lengthComputable:true,loaded:Math.min(p,1)*tot,total:tot});
    if(p>=1){clearInterval(iv);const j=nuevo(this._q.get('nombre')||'mi_video.mp4',this._q.get('formato')||'basico',this._q.get('revisar')==='1');
      this.responseText=JSON.stringify({ok:true,id:j.id});this.onload&&this.onload()}},120)}};return x};
})();

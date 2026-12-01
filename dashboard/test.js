const C=require('./carta.js'), A=require('astronomy-engine');
// 1) Ra Uru Hu: 9 abr 1948 00:14 Montreal -> Manifestador 5/1
const f=C.localAUTC('1948-04-09','00:14','America/Toronto'); console.log(f.toISOString());
const r=C.disenoHumano(f); console.log(r.tipo,r.perfil,r.autoridad,r.definicion,r.cruz,r.definidos);
// 2) ascendente al amanecer = longitud del sol
const obs=new A.Observer(-34.6,-58.4,0);
const sr=A.SearchRiseSet(A.Body.Sun,obs,+1,A.MakeTime(new Date('2026-06-01T00:00Z')),2).date;
console.log('sol',C.lonSol(A.MakeTime(sr)).toFixed(1),'asc',C.ascendente(sr,-34.6,-58.4).asc.toFixed(1));
const tr=A.SearchHourAngle(A.Body.Sun,obs,0,A.MakeTime(new Date('2026-06-01T00:00Z'))).time.date;
console.log('sol',C.lonSol(A.MakeTime(tr)).toFixed(1),'mc',C.ascendente(tr,-34.6,-58.4).mc.toFixed(1));
const a=C.cartaAstral(f,45.5,-73.57,true); console.log(a.planetas.Sun.signo,a.planetas.Moon.signo,a.asc.signo);

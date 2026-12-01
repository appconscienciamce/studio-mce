/* Motor de carta: Diseño Humano + Astrología. Usa Astronomy Engine (MIT).
   Funciona en navegador (window.Astronomy) y en Node (require). */
(function (root) {
  const A = root.Astronomy || (typeof require !== 'undefined' ? require('astronomy-engine') : null);

  // ---------- Diseño Humano: rueda de puertas ----------
  // Puerta 41 empieza en 2°00' Acuario (302° tropical); 64 puertas de 5,625°, 6 líneas de 0,9375°.
  const RUEDA = [41,19,13,49,30,55,37,63,22,36,25,17,21,51,42,3,27,24,2,23,8,20,16,35,45,12,15,52,39,53,62,56,
                 31,33,7,4,29,59,40,64,47,6,46,18,48,57,32,50,28,44,1,43,14,34,9,5,26,11,10,58,38,54,61,60];
  const CENTROS = {
    cabeza: [64,61,63], ajna: [47,24,4,17,43,11], garganta: [62,23,56,35,12,45,33,8,31,20,16],
    g: [1,13,25,46,2,15,10,7], corazon: [21,40,26,51], sacro: [5,14,29,59,9,3,42,27,34],
    plexo: [6,37,22,36,30,55,49], bazo: [48,57,44,50,32,28,18], raiz: [53,60,52,19,39,41,58,38,54]
  };
  const CANALES = [[1,8],[2,14],[3,60],[4,63],[5,15],[6,59],[7,31],[9,52],[10,20],[10,34],[10,57],[11,56],[12,22],
    [13,33],[16,48],[17,62],[18,58],[19,49],[20,34],[20,57],[21,45],[23,43],[24,61],[25,51],[26,44],[27,50],[28,38],
    [29,46],[30,41],[32,54],[34,57],[35,36],[37,40],[39,55],[42,53],[47,64]];
  const CENTRO_DE = {};
  for (const c in CENTROS) for (const g of CENTROS[c]) CENTRO_DE[g] = c;

  function puerta(lon) {
    const x = ((lon - 302) % 360 + 360) % 360;
    const i = Math.floor(x / 5.625);
    const linea = Math.floor((x - i * 5.625) / 0.9375) + 1;
    return { puerta: RUEDA[i], linea };
  }

  // ---------- Posiciones ----------
  const norm = d => ((d % 360) + 360) % 360;
  function lonSol(t) { return norm(A.SunPosition(t).elon); }
  function lonCuerpo(nombre, t) {
    if (nombre === 'Sun') return lonSol(t);
    if (nombre === 'Moon') return norm(A.EclipticGeoMoon(t).lon);
    const v = A.GeoVector(A.Body[nombre], t, true);
    return norm(A.Ecliptic(v).elon);
  }
  function nodoNorte(t) { // nodo medio
    const T = t.tt / 36525;
    return norm(125.04452 - 1934.136261 * T + 0.0020708 * T * T);
  }
  const PLANETAS = ['Sun','Moon','Mercury','Venus','Mars','Jupiter','Saturn','Uranus','Neptune','Pluto'];
  function posiciones(t) {
    const p = {};
    for (const n of PLANETAS) p[n] = lonCuerpo(n, t);
    p.Earth = norm(p.Sun + 180);
    p.NorthNode = nodoNorte(t);
    p.SouthNode = norm(p.NorthNode + 180);
    return p;
  }

  // Momento de diseño: cuando el Sol estaba 88° antes que al nacer (~88 días antes).
  function momentoDiseno(fecha) {
    const objetivo = norm(lonSol(A.MakeTime(fecha)) - 88);
    let a = new Date(fecha.getTime() - 100 * 864e5), b = new Date(fecha.getTime() - 80 * 864e5);
    const dif = d => { const x = norm(lonSol(A.MakeTime(d)) - objetivo); return x > 180 ? x - 360 : x; };
    for (let i = 0; i < 60; i++) {
      const m = new Date((a.getTime() + b.getTime()) / 2);
      if (dif(m) < 0) a = m; else b = m;
    }
    return new Date((a.getTime() + b.getTime()) / 2);
  }

  function disenoHumano(fechaUTC) {
    const pers = posiciones(A.MakeTime(fechaUTC));
    const fd = momentoDiseno(fechaUTC);
    const dis = posiciones(A.MakeTime(fd));
    const act = { personalidad: {}, diseno: {} };
    const puertas = new Set();
    const puertasP = new Set(), puertasD = new Set();
    for (const k in pers) {
      act.personalidad[k] = puerta(pers[k]); puertas.add(act.personalidad[k].puerta); puertasP.add(act.personalidad[k].puerta);
      act.diseno[k] = puerta(dis[k]); puertas.add(act.diseno[k].puerta); puertasD.add(act.diseno[k].puerta);
    }
    const canales = CANALES.filter(([x, y]) => puertas.has(x) && puertas.has(y));
    const definidos = new Set();
    canales.forEach(([x, y]) => { definidos.add(CENTRO_DE[x]); definidos.add(CENTRO_DE[y]); });
    // grafo de centros
    const ady = {};
    for (const c in CENTROS) ady[c] = new Set();
    canales.forEach(([x, y]) => { ady[CENTRO_DE[x]].add(CENTRO_DE[y]); ady[CENTRO_DE[y]].add(CENTRO_DE[x]); });
    const conectado = (desde, hasta) => {
      const vis = new Set([desde]), q = [desde];
      while (q.length) { const c = q.shift(); if (c === hasta) return true; ady[c].forEach(n => { if (!vis.has(n)) { vis.add(n); q.push(n); } }); }
      return false;
    };
    const motorAGarganta = ['sacro','corazon','plexo','raiz'].some(m => definidos.has(m) && conectado(m, 'garganta'));
    let tipo;
    if (definidos.size === 0) tipo = 'Reflector';
    else if (definidos.has('sacro')) tipo = motorAGarganta ? 'Generador Manifestante' : 'Generador';
    else tipo = motorAGarganta ? 'Manifestador' : 'Proyector';
    let autoridad;
    if (definidos.has('plexo')) autoridad = 'Emocional';
    else if (definidos.has('sacro')) autoridad = 'Sacral';
    else if (definidos.has('bazo')) autoridad = 'Esplénica';
    else if (definidos.has('corazon')) autoridad = conectado('corazon','garganta') ? 'Ego manifestada' : 'Ego proyectada';
    else if (definidos.has('g')) autoridad = 'Autoproyectada';
    else if (tipo === 'Reflector') autoridad = 'Lunar';
    else autoridad = 'Mental (del entorno)';
    // definición = cantidad de grupos de centros conectados
    const vis = new Set(); let grupos = 0;
    definidos.forEach(c => { if (!vis.has(c)) { grupos++; const q = [c]; vis.add(c); while (q.length) { const x = q.shift(); ady[x].forEach(n => { if (!vis.has(n)) { vis.add(n); q.push(n); } }); } } });
    const definicion = ['Sin definición','Simple','Partida','Triple partida','Cuádruple partida'][grupos] || 'Cuádruple partida';
    const perfil = act.personalidad.Sun.linea + '/' + act.diseno.Sun.linea;
    const cruz = [act.personalidad.Sun.puerta, act.personalidad.Earth.puerta, act.diseno.Sun.puerta, act.diseno.Earth.puerta];
    return { tipo, autoridad, perfil, definicion, cruz, canales, definidos: [...definidos], puertasP: [...puertasP], puertasD: [...puertasD],
             activaciones: act, fechaDiseno: fd };
  }

  // ---------- Astrología ----------
  const SIGNOS = ['Aries','Tauro','Géminis','Cáncer','Leo','Virgo','Libra','Escorpio','Sagitario','Capricornio','Acuario','Piscis'];
  const signo = lon => ({ signo: SIGNOS[Math.floor(norm(lon) / 30)], grado: Math.floor(norm(lon) % 30) });
  function ascendente(fechaUTC, lat, lon) {
    const t = A.MakeTime(fechaUTC);
    const ramc = norm(A.SiderealTime(t) * 15 + lon) * Math.PI / 180;
    const T = t.tt / 36525;
    const eps = (23.4392911 - 0.0130042 * T) * Math.PI / 180;
    const phi = lat * Math.PI / 180;
    let asc = Math.atan2(Math.cos(ramc), -(Math.sin(ramc) * Math.cos(eps) + Math.tan(phi) * Math.sin(eps))) * 180 / Math.PI;
    let mc = Math.atan2(Math.sin(ramc), Math.cos(ramc) * Math.cos(eps)) * 180 / Math.PI;
    return { asc: norm(asc), mc: norm(mc) };
  }
  function cartaAstral(fechaUTC, lat, lon, horaConocida) {
    const p = posiciones(A.MakeTime(fechaUTC));
    const r = { planetas: {}, horaConocida };
    for (const k of PLANETAS.concat(['NorthNode'])) r.planetas[k] = Object.assign({ lon: p[k] }, signo(p[k]));
    if (horaConocida && lat != null) {
      const a = ascendente(fechaUTC, lat, lon);
      r.asc = Object.assign({ lon: a.asc }, signo(a.asc));
      r.mc = Object.assign({ lon: a.mc }, signo(a.mc));
      // casas de signo entero
      const base = Math.floor(a.asc / 30);
      for (const k in r.planetas) r.planetas[k].casa = ((Math.floor(r.planetas[k].lon / 30) - base + 12) % 12) + 1;
    }
    return r;
  }

  // ---------- Hora local -> UTC (con zona horaria IANA histórica) ----------
  function localAUTC(fechaStr, horaStr, zona) {
    const [Y, M, D] = fechaStr.split('-').map(Number);
    const [h, m] = (horaStr || '12:00').split(':').map(Number);
    let guess = Date.UTC(Y, M - 1, D, h, m);
    const fmt = new Intl.DateTimeFormat('en-US', { timeZone: zona, hourCycle: 'h23', year: 'numeric', month: '2-digit', day: '2-digit', hour: '2-digit', minute: '2-digit' });
    for (let i = 0; i < 3; i++) {
      const parts = Object.fromEntries(fmt.formatToParts(new Date(guess)).map(x => [x.type, x.value]));
      const enZona = Date.UTC(+parts.year, +parts.month - 1, +parts.day, +parts.hour, +parts.minute);
      guess += Date.UTC(Y, M - 1, D, h, m) - enZona;
    }
    return new Date(guess);
  }

  const api = { disenoHumano, cartaAstral, ascendente, localAUTC, puerta, posiciones, CENTROS, CANALES, CENTRO_DE, SIGNOS, lonSol };
  if (typeof module !== 'undefined') module.exports = api; else root.Carta = api;
})(typeof window !== 'undefined' ? window : globalThis);

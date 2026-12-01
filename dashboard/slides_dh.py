a = open('app.js', encoding='utf8').read()
i = a.index("  if (tabCarta === 'dh') {")
j = a.index("  } else if (tabCarta === 'astro') {")
nuevo = r'''  if (tabCarta === 'dh') {
    const act = lado => Object.entries(dh.activaciones[lado]).map(([k, v]) => `<tr><td>${TX.glifos[k]}&#xFE0E;</td><td>${TX.nombresPl[k]}</td><td style="text-align:right;color:${lado === 'personalidad' ? '#EDE6D8' : '#d27a62'}">${v.puerta}.${v.linea}</td></tr>`).join('');
    const sl = slidesDH(dh, t), k = Math.min(slideDH, sl.length - 1), s = sl[k];
    cuerpo = `<div class="carta-grid">
      <div class="card oro" style="position:sticky;top:20px">${bodygraph(dh, 340, s.resaltar)}<div class="leyenda"><span><i style="background:#EDE6D8"></i>Consciente</span><span><i style="background:#B5523B"></i>Inconsciente</span></div></div>
      <div class="card oro" style="padding:34px 34px 26px;min-height:440px;display:flex;flex-direction:column">
        <div class="fila" style="justify-content:space-between"><div class="eyebrow">${s.eye}</div><span class="tenue" style="font-size:12px;letter-spacing:.2em">${k + 1} / ${sl.length}</span></div>
        <div class="vista" style="flex:1;margin-top:14px" key="${k}">
          <h1 style="font-size:40px;margin-bottom:6px">${s.titulo}</h1>
          ${s.sub ? `<div class="serif" style="font-size:22px;color:var(--oro2);margin-bottom:14px">${s.sub}</div>` : ''}
          <div style="font-size:16px;line-height:1.7;color:#E8E0D0">${s.cuerpo}</div>
        </div>
        <div class="fila" style="justify-content:space-between;margin-top:22px;flex-wrap:wrap;gap:12px">
          <button class="btn linea chico" data-sl="-1" ${k === 0 ? 'disabled style="opacity:.35"' : ''}>← Anterior</button>
          <div class="fila" style="gap:7px">${sl.map((_, x) => `<button data-sldot="${x}" title="${x + 1}" style="width:${x === k ? 22 : 8}px;height:8px;border-radius:8px;background:${x === k ? 'var(--oro)' : x < k ? 'var(--oroOsc)' : '#3A2E1C'};transition:.25s"></button>`).join('')}</div>
          ${k < sl.length - 1 ? '<button class="btn oro chico" data-sl="1">Siguiente →</button>' : '<button class="btn oro chico" data-tab="aplicado">Aplicalo a tu contenido →</button>'}
        </div>
      </div></div>
      <details class="card" style="margin-top:18px"><summary style="cursor:pointer" class="eyebrow">Ver datos técnicos de tu carta</summary>
        <div class="datos-carta" style="margin-top:16px">
          <div class="dato"><small>Tipo</small><b>${dh.tipo}</b></div><div class="dato"><small>Estrategia</small><b>${t.estrategia}</b></div>
          <div class="dato"><small>Autoridad</small><b>${dh.autoridad}</b></div><div class="dato"><small>Perfil</small><b>${dh.perfil}</b></div>
          <div class="dato"><small>Definición</small><b>${dh.definicion}</b></div><div class="dato"><small>Cruz</small><b style="font-size:19px">${dh.cruz[0]}/${dh.cruz[1]} | ${dh.cruz[2]}/${dh.cruz[3]}</b></div></div>
        <div class="grid g2" style="gap:14px;margin-top:16px"><div><div class="tenue" style="font-size:11px;letter-spacing:.2em;margin-bottom:6px">PERSONALIDAD</div><table class="tabla-act">${act('personalidad')}</table></div><div><div class="tenue" style="font-size:11px;letter-spacing:.2em;margin-bottom:6px">DISEÑO</div><table class="tabla-act">${act('diseno')}</table></div></div>
        <p class="tenue" style="font-size:11.5px;margin-top:12px">Canales definidos: ${dh.canales.map(c => c.join('-')).join(' · ') || 'ninguno'}</p></details>`;
'''
a = a[:i] + nuevo + a[j:]

R = [
 ("function vCarta() {", r'''let slideDH = 0;
const DEFINICIONES = {
  'Simple': 'Todo tu diseño está conectado en un solo bloque. Procesás rápido y por tu cuenta: no necesitás a otros para "cerrar" una idea.',
  'Partida': 'Tenés dos zonas de tu diseño que no se tocan. Por eso tus mejores ideas aparecen conversando: otras personas hacen de puente entre tus dos partes. Rodeate de gente con la que puedas pensar en voz alta.',
  'Triple partida': 'Tenés tres zonas separadas. Necesitás tiempo, movimiento y distintos ambientes para procesar. No te apures: tus decisiones maduran cambiando de lugar y de gente.',
  'Cuádruple partida': 'Tenés cuatro zonas separadas. Sos muy flexible y necesitás variedad de personas a tu alrededor. Tus decisiones se arman despacio: dales su tiempo.',
  'Sin definición': 'No tenés centros fijos: reflejás a tu entorno. Elegir bien dónde y con quién estás es lo más importante para vos.'
};
function slidesDH(dh, t) {
  const [l1, l2] = dh.perfil.split('/');
  const def = dh.definidos, abiertos = Object.keys(TX.centros).filter(c => !def.includes(c));
  const lista = (cs, i) => cs.map(c => `<div class="check" style="margin:6px 0"><i>${i}</i><span><b style="font-weight:600">${TX.centros[c][0]}</b> · <span class="muted">${def.includes(c) ? TX.centros[c][1] : TX.centros[c][2]}</span></span></div>`).join('');
  return [
    { eye: 'Tu tipo', titulo: dh.tipo, cuerpo: `<p>${t.esencia}</p><p class="muted" style="margin-top:12px">Es la forma en que tu energía funciona mejor. Todo lo demás de tu mapa se apoya en esto.</p>` },
    { eye: 'Tu estrategia', titulo: t.estrategia, cuerpo: `<p>Es tu manera natural de moverte para que las cosas fluyan.</p><p class="muted" style="margin-top:12px">${t.contenido}</p>` },
    { eye: 'Tus señales', titulo: 'Cómo saber si vas bien', cuerpo: `<div class="grid g2" style="gap:12px;margin-top:6px"><div class="dato"><small>Cuando vas bien sentís</small><b>${t.firma}</b></div><div class="dato"><small>Si te desviaste aparece</small><b>${t.nosi}</b></div></div><p class="muted" style="margin-top:14px">Usalas como brújula: si aparece ${t.nosi.toLowerCase()}, volvé a tu estrategia.</p>` },
    { eye: 'Tu autoridad', titulo: dh.autoridad, cuerpo: `<p>Es la forma correcta de tomar decisiones para vos.</p><p class="muted" style="margin-top:12px">${TX.autoridades[dh.autoridad]}</p>` },
    { eye: 'Tu perfil', titulo: dh.perfil, sub: 'Tu forma de relacionarte con el mundo', cuerpo: `<div class="check" style="margin:8px 0"><i>${l1}</i><span>${TX.lineas[l1]}</span></div><div class="check" style="margin:8px 0"><i>${l2}</i><span>${TX.lineas[l2]}</span></div>` },
    { eye: 'Tu definición', titulo: dh.definicion, cuerpo: `<p>${DEFINICIONES[dh.definicion] || ''}</p>` },
    { eye: 'Tu energía fija', titulo: 'Tus centros definidos', sub: `${def.length} de 9 · lo que es constante en vos`, resaltar: def, cuerpo: def.length ? lista(def, '●') : '<p class="muted">No tenés centros definidos.</p>' },
    { eye: 'Donde absorbés', titulo: 'Tus centros abiertos', sub: `${abiertos.length} de 9 · donde sentís la energía de los demás`, resaltar: abiertos, cuerpo: abiertos.length ? lista(abiertos, '○') + '<p class="muted" style="margin-top:12px">Acá está tu sabiduría y también tu trampa: no tomes como propio lo que absorbés.</p>' : '<p class="muted">Todos tus centros están definidos.</p>' },
    { eye: 'Tu cruz', titulo: `${dh.cruz[0]}/${dh.cruz[1]} | ${dh.cruz[2]}/${dh.cruz[3]}`, sub: 'Tu propósito', cuerpo: '<p>Es el tema de tu vida: lo que venís a expresar cuando vivís según tu tipo y tu autoridad.</p><p class="muted" style="margin-top:12px">No hace falta buscarlo: aparece solo cuando seguís tu estrategia.</p>' }
  ];
}
function vCarta() {'''),
 ("function bodygraph(dh, ancho = 320) {", "function bodygraph(dh, ancho = 320, resaltar) {"),
 ("  const fill = c => def.has(c) ? 'url(#oroGrad)' : '#121214', st = c => def.has(c) ? '#F0C873' : '#4a443a';",
  "  const fill = c => def.has(c) ? 'url(#oroGrad)' : '#121214', st = c => (resaltar && resaltar.includes(c)) ? '#FFF1CC' : def.has(c) ? '#F0C873' : '#4a443a';\n  const sw = c => (resaltar && resaltar.includes(c)) ? 'stroke-width=\"3.5\"' : '';\n  const op = c => (resaltar && !resaltar.includes(c)) ? 'opacity=\".35\"' : '';"),
 ("  document.querySelectorAll('[data-tab]').forEach(b => b.onclick = () => { tabCarta = b.dataset.tab; render(); });",
  "  document.querySelectorAll('[data-tab]').forEach(b => b.onclick = () => { tabCarta = b.dataset.tab; render(); });\n  document.querySelectorAll('[data-sl]').forEach(b => b.onclick = () => { slideDH = Math.max(0, slideDH + +b.dataset.sl); render(); window.scrollTo(0, 0); });\n  document.querySelectorAll('[data-sldot]').forEach(b => b.onclick = () => { slideDH = +b.dataset.sldot; render(); });"),
]
for o, n in R:
    assert a.count(o) == 1, o[:70]
    a = a.replace(o, n)
# aplicar resaltado a cada forma del bodygraph
import re
n0 = a.count('fill="${fill(c)}" stroke="${st(c)}"/>')
a = a.replace('fill="${fill(c)}" stroke="${st(c)}"/>', 'fill="${fill(c)}" stroke="${st(c)}" ${sw(c)} ${op(c)}/>')
print("formas con resaltado:", n0)
# flechas del teclado en el mapa
a = a.replace("addEventListener('hashchange', render);", "addEventListener('hashchange', render);\naddEventListener('keydown', e => { if (ruta === 'carta' && tabCarta === 'dh' && !e.target.closest('input,textarea,select')) { if (e.key === 'ArrowRight' && slideDH < 8) { slideDH++; render(); } if (e.key === 'ArrowLeft' && slideDH > 0) { slideDH--; render(); } } });", 1)
open('app.js', 'w', encoding='utf8').write(a)
print('ok')

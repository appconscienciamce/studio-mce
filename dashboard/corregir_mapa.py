a = open('app.js', encoding='utf8').read()
R = [
 ("""    <p class="muted">Nacimiento: ${new Date(n.fecha + 'T12:00').toLocaleDateString('es-AR', { day: 'numeric', month: 'long', year: 'numeric' })}${n.horaConocida ? ' · ' + n.hora + ' h' : ' · hora desconocida'} · ${esc(n.lugar)}</p>""",
  """    <div class="fila" style="flex-wrap:wrap;gap:10px"><p class="muted">Nacimiento: ${new Date(n.fecha + 'T12:00').toLocaleDateString('es-AR', { day: 'numeric', month: 'long', year: 'numeric' })}${n.horaConocida ? ' · ' + horaTexto(n.hora) : ' · hora desconocida'} · ${esc(n.lugar)}</p><button class="btn linea chico" id="corregir-mapa">Corregir mis datos</button></div>"""),
 ("function bodygraph(dh, ancho = 320) {",
  r'''function horaTexto(h) {
  if (!h) return '';
  const [hh, mm] = h.split(':').map(Number);
  const franja = hh < 6 ? 'de la madrugada' : hh < 12 ? 'de la mañana' : hh < 20 ? 'de la tarde' : 'de la noche';
  const h12 = hh % 12 || 12;
  return `${h12}:${String(mm).padStart(2, '0')} ${franja}`;
}
function corregirMapa() {
  const n = P().nacimiento || {}; const d = { ...n };
  const m = modal(`<div class="cab"><h3>Corregí tus <em>datos</em></h3><button class="btn linea chico" data-cerrar>Cerrar</button></div>
    <p class="muted" style="margin-bottom:14px">Tu mapa se recalcula al instante. La hora exacta cambia el ascendente y algunos detalles.</p>
    <div class="grid g2" style="gap:12px"><div class="campo"><label>Fecha</label><input id="cm-f" type="date" value="${esc(n.fecha || '')}"></div>
    <div class="campo"><label>Hora</label><input id="cm-h" type="time" value="${esc(n.hora || '')}" ${n.horaConocida === false ? 'disabled' : ''}></div></div>
    <p id="cm-ht" style="margin:-6px 0 10px;color:var(--oro2);font-size:13.5px">${n.horaConocida === false ? '' : horaTexto(n.hora)}</p>
    <label class="fila" style="font-size:13px;margin-bottom:14px;cursor:pointer"><input type="checkbox" id="cm-sin" style="width:auto" ${n.horaConocida === false ? 'checked' : ''}> No sé mi hora exacta</label>
    <div class="campo"><label>Ciudad de nacimiento</label><input id="cm-l" autocomplete="off" value="${esc(n.lugar || '')}"><div id="cm-sug"></div></div>
    <button class="btn oro" style="width:100%" id="cm-ok">Guardar y recalcular</button>`, 520);
  const q = s => m.querySelector(s);
  const pintarHora = () => { q('#cm-ht').textContent = q('#cm-sin').checked ? '' : (q('#cm-h').value ? 'Es decir: ' + horaTexto(q('#cm-h').value) : ''); };
  q('#cm-h').oninput = pintarHora; pintarHora();
  q('#cm-sin').onchange = e => { q('#cm-h').disabled = e.target.checked; pintarHora(); };
  let tmo;
  q('#cm-l').oninput = e => {
    clearTimeout(tmo); d.lugar = null; const txt = e.target.value.trim(); if (txt.length < 3) { q('#cm-sug').innerHTML = ''; return; }
    tmo = setTimeout(() => {
      const locales = CIUDADES.filter(c => c[0].toLowerCase().includes(txt.toLowerCase())).map(c => ({ n: c[0], lat: c[1], lon: c[2], tz: c[3] }));
      const pintar = lista => { q('#cm-sug').innerHTML = lista.length ? `<div class="sugerencias">${lista.slice(0, 6).map((c, i) => `<button type="button" data-i="${i}">${esc(c.n)}</button>`).join('')}</div>` : '';
        q('#cm-sug').querySelectorAll('button').forEach(b => b.onclick = () => { const c = lista[+b.dataset.i]; Object.assign(d, { lugar: c.n, lat: c.lat, lon: c.lon, zona: c.tz }); q('#cm-l').value = c.n; q('#cm-sug').innerHTML = ''; }); };
      pintar(locales);
      fetch(`https://geocoding-api.open-meteo.com/v1/search?name=${encodeURIComponent(txt)}&count=6&language=es`).then(r => r.json()).then(j => { if (j.results) pintar(j.results.map(r => ({ n: [r.name, r.admin1, r.country].filter(Boolean).join(', '), lat: r.latitude, lon: r.longitude, tz: r.timezone }))); }).catch(() => {});
    }, 300);
  };
  q('#cm-ok').onclick = () => {
    const sin = q('#cm-sin').checked, fecha = q('#cm-f').value, hora = q('#cm-h').value;
    if (!fecha) return toast('Falta la fecha');
    if (!sin && !hora) return toast('Poné tu hora o marcá "No sé mi hora"');
    if (!d.lugar) return toast('Elegí tu ciudad de la lista');
    guardarPerfil({ nacimiento: { fecha, hora, horaConocida: !sin, lugar: d.lugar, lat: d.lat, lon: d.lon, zona: d.zona } });
    m.remove(); toast('Listo: tu mapa se recalculó'); render();
  };
}
function bodygraph(dh, ancho = 320) {'''),
 ("  const fa = $('#foco-ahora');", "  const cmb = $('#corregir-mapa'); if (cmb) cmb.onclick = corregirMapa;\n  const fa = $('#foco-ahora');"),
]
for o, n in R:
    assert a.count(o) == 1, o[:70]
    a = a.replace(o, n)
open('app.js', 'w', encoding='utf8').write(a)
print('ok')

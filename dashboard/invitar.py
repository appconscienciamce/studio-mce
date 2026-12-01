a = open('app.js', encoding='utf8').read()
R = []
# 1) pantalla de registro por link + pantalla de pendiente
R.append(("function vistaLogin() {", r'''async function vistaUnirme(codigo) {
  $('#app').innerHTML = `<div style="min-height:100vh;display:grid;place-items:center"><div style="animation:latido 1.4s ease-in-out infinite">${logoSinapsis(110, true)}</div></div>`;
  let inv;
  try { inv = await pb.send('/api/sinapsis/invitacion/' + encodeURIComponent(codigo), { method: 'GET' }); }
  catch (err) { inv = { ok: false, motivo: err?.response?.motivo || 'Este link no existe o ya no está activo.' }; }
  if (!inv.ok) {
    $('#app').innerHTML = `<div style="min-height:100vh;display:grid;place-items:center;padding:20px" class="vista"><div class="card oro" style="max-width:440px;text-align:center;padding:34px">${logoSinapsis(80, true)}<h2 style="margin:14px 0 8px">Link no <em>disponible</em></h2><p class="muted">${esc(inv.motivo)}</p><a class="btn linea" style="margin-top:16px" href="#">Ir a entrar</a></div></div>`;
    return;
  }
  $('#app').innerHTML = `<div class="auth vista"><div class="arte">
      <div style="position:absolute;inset:0;background:radial-gradient(600px 420px at 60% 35%,rgba(217,164,65,.22),transparent 70%)"></div>
      <div style="position:absolute;top:7%;left:50%;transform:translateX(-50%);text-align:center"><div style="animation:latido 4s ease-in-out infinite">${logoSinapsis(260, true)}</div>
        <div style="font-family:'Cormorant Garamond',serif;font-weight:600;font-size:50px;letter-spacing:.3em;padding-left:.3em;margin-top:6px;line-height:1;background:linear-gradient(180deg,#F7DC9A,#D9A441);-webkit-background-clip:text;background-clip:text;-webkit-text-fill-color:transparent">SINAPSIS</div></div>
      <div style="position:relative"><div class="eyebrow">Invitación</div><h1 style="margin:10px 0 12px">${esc(inv.nombre)}</h1>
        <p class="muted" style="max-width:440px">Te invitaron a SINAPSIS. Creá tu cuenta en un minuto.</p></div></div>
    <div class="form"><div class="caja"><div class="eyebrow">Tu invitación</div><h2 style="margin:8px 0 18px">Creá tu <em>cuenta</em></h2>
      <form id="un-f"><div class="campo"><label>Nombre y apellido</label><input id="un-n" required autocomplete="name"></div>
      <div class="campo"><label>Correo</label><input id="un-e" type="email" required autocomplete="email"></div>
      <div class="campo"><label>WhatsApp</label><input id="un-w" placeholder="+54 9 11 ..." autocomplete="tel"></div>
      <div class="campo"><label>Contraseña</label><input id="un-p" type="password" required autocomplete="new-password" placeholder="Mínimo 8 caracteres"></div>
      <button class="btn oro" style="width:100%" id="un-ok">Crear mi cuenta</button></form>
      <p class="tenue" style="font-size:12px;margin-top:12px">${inv.aprobacion ? 'Tu acceso se activa cuando lo apruebe el equipo. Te avisamos por mail.' : 'Entrás apenas creás tu cuenta.'}</p>
      <div style="margin-top:12px"><a href="#" style="font-size:12.5px">¿Ya tenés cuenta? Entrá acá</a></div></div></div></div>`;
  $('#un-f').onsubmit = async e => {
    e.preventDefault(); const b = $('#un-ok'); b.disabled = true; b.textContent = 'Creando…';
    const email = $('#un-e').value.trim().toLowerCase(), password = $('#un-p').value;
    if (password.length < 8) { toast('La contraseña necesita 8 caracteres o más'); b.disabled = false; b.textContent = 'Crear mi cuenta'; return; }
    try {
      await pb.send('/api/sinapsis/unirme', { method: 'POST', body: { codigo, name: $('#un-n').value.trim(), email, password, whatsapp: $('#un-w').value.trim() } });
      await pb.collection('users').authWithPassword(email, password);
      location.hash = ''; await arrancar();
    } catch (err) { toast(err?.response?.motivo || 'No se pudo crear la cuenta. Probá de nuevo.'); b.disabled = false; b.textContent = 'Crear mi cuenta'; }
  };
}
function vistaPendiente() {
  $('#app').innerHTML = `<div style="min-height:100vh;display:grid;place-items:center;padding:20px" class="vista"><div class="card oro" style="max-width:480px;text-align:center;padding:38px">
    <div style="animation:latido 4s ease-in-out infinite">${logoSinapsis(110, true)}</div>
    <div class="eyebrow" style="margin-top:12px">Casi adentro</div><h2 style="margin:8px 0 10px">Tu acceso está en <em>revisión</em></h2>
    <p class="muted">${esc((yo().name || '').split(' ')[0])}, ya recibimos tu registro. Apenas lo aprobemos te llega un mail y entrás con tu correo y tu contraseña.</p>
    <div class="fila" style="justify-content:center;margin-top:20px;flex-wrap:wrap"><button class="btn oro chico" id="pe-ref">Ya me aprobaron</button><button class="btn linea chico" id="pe-sal">Salir</button></div></div></div>`;
  $('#pe-ref').onclick = () => arrancar();
  $('#pe-sal').onclick = () => { pb.authStore.clear(); location.hash = ''; render(); };
}
function vistaLogin() {'''))
R.append(("  if (ruta.startsWith('reset/')) return vistaReset(ruta.slice(6));\n  if (!pb.authStore.isValid) return vistaLogin();",
          "  if (ruta.startsWith('reset/')) return vistaReset(ruta.slice(6));\n  if (ruta.startsWith('unirme/')) return vistaUnirme(ruta.slice(7));\n  if (!pb.authStore.isValid) return vistaLogin();\n  if (yo().pendiente) return vistaPendiente();"))
R.append(("  try { await pb.collection('users').authRefresh(); PERF = null; } catch (e) { pb.authStore.clear(); return vistaLogin(); }",
          "  try { await pb.collection('users').authRefresh(); PERF = null; } catch (e) { pb.authStore.clear(); return vistaLogin(); }\n  if (yo().pendiente) return vistaPendiente();"))
R.append(("(pb.authStore.isValid && !location.hash.startsWith('#reset/')) ? arrancar() : render();",
          "(pb.authStore.isValid && !/^#(reset|unirme)\\//.test(location.hash)) ? arrancar() : render();"))
# 2) panel: pestaña Invitaciones + pendientes en Alumnos
R.append(("const tabs = `<div class=\"tabs\">${[['cursos', 'Cursos y clases'], ['alumnos', 'Alumnos']].map(",
          "const tabs = `<div class=\"tabs\">${[['cursos', 'Cursos y clases'], ['alumnos', 'Alumnos' + (PENDIENTES ? ' (' + PENDIENTES + ' por aprobar)' : '')], ['invitaciones', 'Links de invitación']].map("))
R.append(("  return `<div class=\"fila\" style=\"justify-content:space-between;flex-wrap:wrap;gap:10px\"><div><div class=\"eyebrow\">Panel de Alex</div><h1 style=\"margin:6px 0 0\">Tus <em>alumnos</em></h1>",
          r'''  if (tabAdmin === 'invitaciones') return `<div class="fila" style="justify-content:space-between;flex-wrap:wrap;gap:10px"><div><div class="eyebrow">Panel de Alex</div><h1 style="margin:6px 0 0">Links de <em>invitación</em></h1></div><button class="btn oro" id="nueva-inv">${mas} Crear link</button></div>${tabs}
    <p class="muted" style="margin-bottom:14px">Mandás el link al grupo y cada uno se registra solo, sin pagar. Si el link pide aprobación, nadie entra hasta que vos lo apruebes.</p><div id="inv-lista"><p class="muted">Cargando…</p></div>`;
  return `<div class="fila" style="justify-content:space-between;flex-wrap:wrap;gap:10px"><div><div class="eyebrow">Panel de Alex</div><h1 style="margin:6px 0 0">Tus <em>alumnos</em></h1>'''))
R.append(("async function cargarAlumnos() { ALUMNOS = await pb.collection('users').getFullList({ sort: '-created' }); pintarAlumnos(); }",
          "async function cargarAlumnos() { ALUMNOS = await pb.collection('users').getFullList({ sort: '-created' }); PENDIENTES = ALUMNOS.filter(u => u.pendiente).length; pintarAlumnos(); }"))
R.append(("  const l = ALUMNOS.filter(u => ((u.name || '') + ' ' + u.email).toLowerCase().includes(q));\n  el.innerHTML = l.length ?",
          r'''  const pend = ALUMNOS.filter(u => u.pendiente);
  const htmlPend = pend.length ? `<div class="card oro" style="margin-bottom:16px"><div class="eyebrow">Por aprobar (${pend.length})</div>${pend.map(u => `<div class="lista-item" style="margin-top:10px;flex-wrap:wrap"><div class="avatar">${esc((u.name || u.email)[0].toUpperCase())}</div><div style="flex:1;min-width:180px"><b style="font-weight:600">${esc(u.name || '')}</b><div class="tenue" style="font-size:12px">${esc(u.email)}${u.whatsapp ? ' · ' + esc(u.whatsapp) : ''} · se registró el ${new Date(u.created).toLocaleDateString('es-AR')}</div></div><button class="btn oro chico" data-aprobar="${u.id}">Aprobar</button><button class="btn linea chico" data-rechazar="${u.id}">Rechazar</button></div>`).join('')}</div>` : '';
  const l = ALUMNOS.filter(u => !u.pendiente && ((u.name || '') + ' ' + u.email).toLowerCase().includes(q));
  el.innerHTML = htmlPend + (l.length ?'''))
R.append(("    <button class=\"btn linea chico\" data-alumno=\"${u.id}\">Editar</button></div>`).join('') : '<p class=\"muted\">No hay alumnos todavía.</p>';",
          "    <button class=\"btn linea chico\" data-alumno=\"${u.id}\">Editar</button></div>`).join('') : '<p class=\"muted\">No hay alumnos todavía.</p>');\n  el.querySelectorAll('[data-aprobar],[data-rechazar]').forEach(b => b.onclick = async () => { const ok = !!b.dataset.aprobar, id = b.dataset.aprobar || b.dataset.rechazar; if (!ok && !confirm('¿Rechazar este registro? Se borra la cuenta.')) return; b.disabled = true; try { await pb.send('/api/sinapsis/aprobar/' + id, { method: 'POST', body: { aprobar: ok } }); toast(ok ? 'Aprobado: le llegó un mail avisándole' : 'Registro rechazado'); cargarAlumnos(); } catch (e) { toast('Error: ' + (e?.response?.motivo || e.message)); b.disabled = false; } });"))
R.append(("let ALUMNOS = [];", r'''let ALUMNOS = [], PENDIENTES = 0, INVS = [];
async function cargarInvitaciones() { INVS = await pb.collection('invitaciones').getFullList({ sort: '-created' }); pintarInvitaciones(); }
const linkInv = i => `${SERVIDOR}/#unirme/${i.codigo}`;
function pintarInvitaciones() {
  const el = $('#inv-lista'); if (!el) return;
  el.innerHTML = INVS.length ? INVS.map(i => `<div class="card" style="margin-bottom:12px;padding:18px"><div class="fila" style="justify-content:space-between;flex-wrap:wrap;gap:10px">
    <div style="min-width:200px;flex:1"><b class="serif" style="font-size:20px">${esc(i.nombre)}</b><div class="tenue" style="font-size:12px;margin-top:2px">Rango ${RANGOS[i.rango || 0].n}${(i.cursos || []).length ? ' + ' + i.cursos.length + ' curso(s)' : ''} · ${i.usos || 0}${i.usos_max ? ' de ' + i.usos_max : ''} registros · ${i.aprobacion ? 'con tu aprobación' : 'entran directo'}</div></div>
    <span class="tag ${i.activa ? 'ok' : ''}" style="cursor:pointer" data-invact="${i.id}" title="Tocá para activar o desactivar">${i.activa ? 'Activo' : 'Desactivado'}</span></div>
    <div class="codigo" style="margin-top:12px">${esc(linkInv(i))}<button class="btn linea chico copiar" data-invcp="${i.id}">Copiar link</button></div>
    <button class="btn linea chico" style="margin-top:10px" data-invwa="${i.id}">Copiar mensaje para WhatsApp</button></div>`).join('') : '<p class="muted">Todavía no creaste ningún link.</p>';
  el.querySelectorAll('[data-invcp]').forEach(b => b.onclick = () => copiar(linkInv(INVS.find(x => x.id === b.dataset.invcp))));
  el.querySelectorAll('[data-invwa]').forEach(b => b.onclick = () => { const i = INVS.find(x => x.id === b.dataset.invwa); copiar(`🧠 Ya pueden entrar a SINAPSIS, el centro de la mentoría.\n\nRegistrate acá con tu correo y una contraseña:\n${linkInv(i)}\n\n${i.aprobacion ? 'Cuando apruebe tu registro te llega un mail y ya entrás.' : 'Entrás apenas creás tu cuenta.'}`); });
  el.querySelectorAll('[data-invact]').forEach(b => b.onclick = async () => { const i = INVS.find(x => x.id === b.dataset.invact); await pb.collection('invitaciones').update(i.id, { activa: !i.activa }); cargarInvitaciones(); });
}
function formInvitacion() {
  const m = modal(`<div class="cab"><h3>Nuevo link de <em>invitación</em></h3><button class="btn linea chico" data-cerrar>Cerrar</button></div>
    <form id="fi"><div class="campo"><label>Nombre (lo ve el alumno)</label><input name="nombre" required placeholder="Ej: Mentoría Grupal · noviembre"></div>
    <div class="campo"><label>Rango que reciben al aprobarse</label><select name="rango">${RANGOS.map((r, i) => `<option value="${i}" ${i === 4 ? 'selected' : ''}>${r.n} · ${r.precio}</option>`).join('')}</select></div>
    <div class="campo"><label>Cursos sueltos que reciben (opcional)</label><div class="opciones" id="fi-cursos">${D.cursos.map(c => `<button type="button" data-c="${c.id}">${esc(c.titulo)}</button>`).join('')}</div></div>
    <div class="campo"><label>Cupo máximo de registros (0 = sin límite)</label><input name="usos_max" type="number" min="0" value="0"></div>
    <label class="fila" style="margin:4px 0 14px;cursor:pointer"><input type="checkbox" name="aprobacion" style="width:auto" checked> Cada registro necesita mi aprobación</label>
    <button class="btn oro" style="width:100%" id="fi-ok">Crear link</button></form>`, 600);
  m.querySelectorAll('#fi-cursos button').forEach(b => b.onclick = () => b.classList.toggle('on'));
  m.querySelector('#fi').onsubmit = async e => {
    e.preventDefault(); const f = e.target; m.querySelector('#fi-ok').disabled = true;
    try {
      await pb.collection('invitaciones').create({ codigo: claveNueva() + claveNueva().slice(0, 4), nombre: f.nombre.value.trim(), rango: +f.rango.value, cursos: [...m.querySelectorAll('#fi-cursos button.on')].map(b => b.dataset.c), usos_max: +f.usos_max.value || 0, usos: 0, activa: true, aprobacion: f.aprobacion.checked });
      m.remove(); toast('Link creado'); cargarInvitaciones();
    } catch (err) { toast('Error: ' + err.message); m.querySelector('#fi-ok').disabled = false; }
  };
}'''))
R.append(("  if (base === 'admin' && !a1 && tabAdmin === 'alumnos') { cargarAlumnos().catch(e => toast(e.message)); $('#al-q').oninput = pintarAlumnos; }",
          "  if (base === 'admin' && !a1 && tabAdmin === 'alumnos') { cargarAlumnos().catch(e => toast(e.message)); $('#al-q').oninput = pintarAlumnos; }\n  if (base === 'admin' && !a1 && tabAdmin === 'invitaciones') { cargarInvitaciones().catch(e => toast(e.message)); const ni = $('#nueva-inv'); if (ni) ni.onclick = formInvitacion; }"))
# badge de pendientes en el menú (solo admin)
R.append(("  if (esAdmin()) n.push(['grupo', 'Administrar'], ['admin', 'Panel de Alex', 'engranaje']);",
          "  if (esAdmin()) n.push(['grupo', 'Administrar'], ['admin', 'Panel de Alex', 'engranaje', PENDIENTES ? 'pend' : '']);"))
R.append(("    const chip = n[0] === 'mentoria' && rango() < 4 ? '<span class=\"chip nuevo\">Aplicar</span>' :",
          "    const chip = n[3] === 'pend' ? `<span class=\"chip nuevo\">${PENDIENTES}</span>` : n[0] === 'mentoria' && rango() < 4 ? '<span class=\"chip nuevo\">Aplicar</span>' :"))
R.append(("  Object.assign(D, { cursos, clases, progreso, cargado: true });",
          "  Object.assign(D, { cursos, clases, progreso, cargado: true });\n  if (esAdmin()) { try { PENDIENTES = (await pb.collection('users').getList(1, 1, { filter: 'pendiente = true' })).totalItems; } catch (e) {} }"))
for o, n in R:
    assert a.count(o) == 1, o[:80]
    a = a.replace(o, n)
open('app.js', 'w', encoding='utf8').write(a)
print('ok')

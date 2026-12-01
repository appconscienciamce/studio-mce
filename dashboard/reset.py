a = open('app.js', encoding='utf8').read()
R = [
 ("const WHATSAPP_SOPORTE = '';",
  "const WHATSAPP_SOPORTE = '';\nconst MAIL_ACTIVO = false; // true cuando el servidor tiene configurado el correo que envía"),
 ("  $('#li-olvide').onclick = e => { e.preventDefault(); window.open(wa(WHATSAPP_SOPORTE, 'Hola, olvidé mi contraseña de SINAPSIS. Mi correo es: '), '_blank'); };",
  """  $('#li-olvide').onclick = e => {
    e.preventDefault();
    if (!MAIL_ACTIVO) return window.open(wa(WHATSAPP_SOPORTE, 'Hola, olvidé mi contraseña de SINAPSIS. Mi correo es: '), '_blank');
    const m = modal(`<div class="cab"><h3>Recuperá tu <em>acceso</em></h3><button class="btn linea chico" data-cerrar>Cerrar</button></div>
      <p class="muted" style="margin-bottom:14px">Escribí el correo con el que entrás y te mandamos un enlace para crear una contraseña nueva.</p>
      <form id="ol-f"><div class="campo"><label>Correo</label><input id="ol-mail" type="email" required value="${esc($('#li-mail').value)}"></div>
      <button class="btn oro" style="width:100%" id="ol-ok">Mandarme el enlace</button></form>`, 460);
    m.querySelector('#ol-f').onsubmit = async ev => {
      ev.preventDefault(); m.querySelector('#ol-ok').disabled = true;
      try { await pb.collection('users').requestPasswordReset(m.querySelector('#ol-mail').value.trim().toLowerCase()); } catch (err) {}
      m.querySelector('.modal').innerHTML = `<div class="eyebrow">Listo</div><h3 style="margin:8px 0">Revisá tu <em>correo</em></h3><p class="muted">Si ese correo tiene cuenta, en unos minutos te llega el enlace. Mirá también en spam o promociones.</p><button class="btn linea" style="margin-top:16px" data-cerrar>Entendido</button>`;
    };
  };"""),
 ("function vistaLogin() {",
  """function vistaReset(token) {
  $('#app').innerHTML = `<div style="min-height:100vh;display:grid;place-items:center;padding:20px" class="vista"><div class="card oro" style="max-width:440px;width:100%;padding:34px">
    <div style="text-align:center;margin-bottom:10px">${logoSinapsis(90, true)}</div>
    <div class="eyebrow">SINAPSIS</div><h2 style="margin:8px 0 18px">Creá tu contraseña <em>nueva</em></h2>
    <form id="rs-f"><div class="campo"><label>Contraseña nueva</label><input id="rs-1" type="password" autocomplete="new-password" placeholder="Mínimo 8 caracteres" required></div>
    <div class="campo"><label>Repetila</label><input id="rs-2" type="password" autocomplete="new-password" required></div>
    <button class="btn oro" style="width:100%" id="rs-ok">Guardar y entrar</button></form></div></div>`;
  $('#rs-f').onsubmit = async e => {
    e.preventDefault(); const a = $('#rs-1').value, b = $('#rs-2').value;
    if (a.length < 8) return toast('Mínimo 8 caracteres');
    if (a !== b) return toast('Las dos contraseñas no coinciden');
    $('#rs-ok').disabled = true;
    try { await pb.collection('users').confirmPasswordReset(token, a, b); toast('Contraseña cambiada. Ya podés entrar.'); location.hash = ''; render(); }
    catch (err) { toast('El enlace venció o ya se usó. Pedí uno nuevo.'); $('#rs-ok').disabled = false; }
  };
}
function vistaLogin() {"""),
 ("  ruta = location.hash.slice(1) || 'inicio';\n  if (!pb.authStore.isValid) return vistaLogin();",
  "  ruta = location.hash.slice(1) || 'inicio';\n  if (ruta.startsWith('reset/')) return vistaReset(ruta.slice(6));\n  if (!pb.authStore.isValid) return vistaLogin();"),
 ("pb.authStore.isValid ? arrancar() : render();", "(pb.authStore.isValid && !location.hash.startsWith('#reset/')) ? arrancar() : render();"),
]
for o, n in R:
    assert a.count(o) == 1, o[:60]
    a = a.replace(o, n)
open('app.js', 'w', encoding='utf8').write(a)
print('ok')

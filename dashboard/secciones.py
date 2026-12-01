a = open('app.js', encoding='utf8').read()
i = a.index("function vOfertas() {"); j = a.index("function vMentoria() {")
nuevo = r'''let tabMent = 'todas';
const TABS_MENT = [['todas', 'Todas'], ['grupal', 'Grupal'], ['hibrida', 'Híbrida'], ['dwy', 'Consultoría'], ['dfy', 'Agencia']];
function seccionOferta(o) {
  const sinBen = !o.beneficios.length;
  return `<div class="grid g12" style="align-items:start">
    <div class="card ${o.destacada ? 'oro' : ''}" style="padding:34px;position:relative;overflow:hidden">
      <div style="position:absolute;right:-60px;top:-60px;width:240px;height:240px;border-radius:50%;background:radial-gradient(circle,rgba(217,164,65,.18),transparent 70%)"></div>
      ${o.destacada ? '<span class="tag oro">La más completa</span>' : ''}
      <div class="eyebrow" style="margin-top:12px">${o.bloque} · ${o.eye}</div>
      <h1 style="margin:10px 0">${o.n.replace(/(\S+)$/, '<em>$1</em>')}</h1>
      <p class="muted" style="font-size:15.5px;max-width:520px">${o.d}</p>
      <div class="sep"></div>
      ${o.precio ? `<div class="tenue" style="font-size:11px;letter-spacing:.2em;text-transform:uppercase">Inversión</div><div class="serif" style="font-size:44px;color:var(--oro2);line-height:1.1">${o.precio}</div>` : '<div class="tenue" style="font-size:11px;letter-spacing:.2em;text-transform:uppercase">Inversión</div><div class="serif" style="font-size:26px;color:var(--oro2)">Según tu proyecto</div>'}
      <button class="btn oro" style="margin-top:18px" data-aplicar="${o.n}">${o.precio ? 'Quiero entrar' : 'Agendar una llamada'}</button>
    </div>
    <div class="card"><div class="eyebrow">Qué incluye</div>
      ${sinBen ? `<p class="muted" style="margin-top:10px">${esAdmin() && !VER ? 'Solo lo ves vos: faltan los beneficios de esta opción.' : 'Te contamos todo el detalle en la llamada.'}</p>`
        : `<div style="margin-top:10px">${o.beneficios.map(b => `<div class="check"><i>✓</i><span>${esc(b)}</span></div>`).join('')}</div>`}
    </div></div>`;
}
function vOfertas() {
  const bloques = [...new Set(OFERTAS.map(o => o.bloque))];
  const tabs = `<div class="tabs">${TABS_MENT.map(t => `<button class="${tabMent === t[0] ? 'on' : ''}" data-tabm="${t[0]}">${t[1]}</button>`).join('')}</div>`;
  const of = OFERTAS.find(o => o.id === tabMent);
  return `<div class="eyebrow">Mentorías</div><h1 style="margin:6px 0 4px">Elegí cómo querés <em>crecer</em>.</h1>
    <p class="muted" style="max-width:640px">Cuatro formas de trabajar conmigo: en grupo, con acompañamiento personal, haciéndolo juntos o dejándolo en mis manos.</p>
    ${tabs}
    ${of ? seccionOferta(of) : bloques.map(b => `<div class="eyebrow" style="margin:8px 0 14px">${b}</div><div class="grid g2" style="margin-bottom:26px">${OFERTAS.filter(o => o.bloque === b).map(o => tarjetaOferta(o).replace('<button class="btn', `<button class="btn linea chico" style="width:100%;margin-top:10px" data-tabm="${o.id}">Ver detalle</button><button class="btn`)).join('')}</div>`).join('')}
    <p class="tenue" style="font-size:12.5px;margin-top:16px">Te respondemos en 24 h por WhatsApp. Cupos limitados por mes.</p>`;
}
'''
a = a[:i] + nuevo + a[j:]
o = "  document.querySelectorAll('[data-tabp]').forEach(b => b.onclick = () => { tabPerfil = b.dataset.tabp; render(); });"
assert a.count(o) == 1
a = a.replace(o, o + "\n  document.querySelectorAll('[data-tabm]').forEach(b => b.onclick = () => { tabMent = b.dataset.tabm; render(); });")
open('app.js', 'w', encoding='utf8').write(a)
print('ok')

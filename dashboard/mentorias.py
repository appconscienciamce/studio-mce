import re
a = open('app.js', encoding='utf8').read()
i = a.index("/* ---------------- MENTORÍA ---------------- */"); j = a.index("function aplicarMentoria() {")
nuevo = r'''/* ---------------- MENTORÍA ---------------- */
// Las 4 formas de trabajar con Alex. Beneficios: los define Alex (vacío = todavía no los pasó).
const OFERTAS = [
  { bloque: 'Mentoría', id: 'grupal', n: 'Mentoría Grupal', eye: 'En grupo', precio: 'USD 2.000', d: 'Crecé acompañado en grupo, con el método y la comunidad.', beneficios: [] },
  { bloque: 'Mentoría', id: 'hibrida', n: 'Mentoría Híbrida', eye: 'Grupo + acompañamiento personal', precio: 'USD 4.000', d: 'Lo mejor de la mentoría grupal, con acompañamiento personal.', beneficios: [], destacada: true },
  { bloque: 'Consultoría y agencia', id: 'dwy', n: 'Done With You', eye: 'Lo hago con vos', precio: null, d: 'Consultoría: trabajamos juntos sobre tu negocio, codo a codo.', beneficios: [] },
  { bloque: 'Consultoría y agencia', id: 'dfy', n: 'Done For You', eye: 'Agencia · lo hago por vos', precio: null, d: 'Te instalo todo y trabajo como tu growth operator.', beneficios: [] }
];
function tarjetaOferta(o) {
  const sinBen = !o.beneficios.length;
  return `<div class="card ${o.destacada ? 'oro' : ''}" style="display:flex;flex-direction:column;gap:10px;padding:26px">
    ${o.destacada ? '<span class="tag oro" style="align-self:flex-start">La más completa</span>' : ''}
    <div class="eyebrow">${o.eye}</div><h2>${o.n.replace(/(\S+)$/, '<em>$1</em>')}</h2><p class="muted">${o.d}</p>
    ${o.beneficios.map(b => `<div class="check"><i>✓</i><span>${esc(b)}</span></div>`).join('')}
    ${sinBen && esAdmin() && !VER ? '<p class="tenue" style="font-size:12px;border:1px dashed var(--linea);border-radius:10px;padding:8px 12px">Solo lo ves vos: faltan los beneficios de esta opción.</p>' : ''}
    <div style="margin-top:auto;padding-top:10px">${o.precio ? `<div class="serif" style="font-size:34px;color:var(--oro2);line-height:1">${o.precio}</div>` : '<div class="tenue" style="font-size:13px">Valor según tu proyecto</div>'}
    <button class="btn ${o.destacada ? 'oro' : 'linea'}" style="width:100%;margin-top:14px" data-aplicar="${o.n}">${o.precio ? 'Quiero entrar' : 'Agendar una llamada'}</button></div></div>`;
}
function vOfertas() {
  const bloques = [...new Set(OFERTAS.map(o => o.bloque))];
  return `<div class="card oro" style="padding:40px;position:relative;overflow:hidden">
      <div style="position:absolute;right:-80px;top:-80px;width:320px;height:320px;border-radius:50%;background:radial-gradient(circle,rgba(217,164,65,.25),transparent 70%)"></div>
      <div class="eyebrow">Trabajemos juntos</div><h1 style="margin:10px 0;max-width:700px">Elegí cómo querés <em>crecer</em>.</h1>
      <p class="muted" style="max-width:600px">Cuatro formas de trabajar conmigo: en grupo, con acompañamiento personal, haciéndolo juntos o dejándolo en mis manos.</p></div>
    ${bloques.map(b => `<div class="eyebrow" style="margin:30px 0 14px">${b}</div><div class="grid g2">${OFERTAS.filter(o => o.bloque === b).map(tarjetaOferta).join('')}</div>`).join('')}
    <p class="tenue" style="font-size:12.5px;margin-top:16px">Te respondemos en 24 h por WhatsApp. Cupos limitados por mes.</p>`;
}
function vMentoria() {
  const fases = [['Diagnóstico', 'Tu mapa, tu marca y tus números de hoy.'], ['Marca', 'Mensaje, tono y estética propios.'], ['Sistema de contenido', 'Estudio de Edición + Órbita armados para vos.'], ['Oferta', 'Tu producto y tu embudo de venta.'], ['Escala', 'Anuncios, equipo y automatización.']];
  const fase = P().mentoria?.fase ?? 0;
  if (rango() < 4 || (esAdmin() && !VER)) return vOfertas();
  return `<div><div class="eyebrow">Tu mentoría</div><h1 style="margin:6px 0 4px">Tu <em>plan</em></h1><p class="muted">Fase ${fase + 1} de ${fases.length}: ${fases[fase][0]}</p></div>
  <div class="card" style="margin-top:22px"><div class="grid" style="grid-template-columns:repeat(5,1fr);gap:10px">${fases.map((f, i) => `<div style="text-align:center"><div style="height:6px;border-radius:6px;background:${i < fase ? 'var(--oroOsc)' : i === fase ? 'linear-gradient(90deg,var(--oro),var(--oro2))' : '#26241f'}"></div><div style="margin-top:10px;font-size:13px;${i === fase ? 'color:var(--oro2)' : i < fase ? '' : 'color:var(--tenue)'}">${i < fase ? '✓ ' : ''}${f[0]}</div></div>`).join('')}</div></div>
  <div class="grid g2" style="margin-top:18px">
    <div class="card oro"><div class="eyebrow">Tu próxima sesión</div><h3 style="margin:8px 0">${esc(P().mentoria?.proxima || 'La agendamos por WhatsApp')}</h3><a class="btn oro chico" style="margin-top:12px" target="_blank" href="${wa(WHATSAPP_SOPORTE, 'Hola, quiero agendar mi sesión de mentoría')}">Agendar por WhatsApp</a></div>
    <div class="card"><div class="eyebrow">Tus tareas de esta fase</div>${(P().mentoria?.tareas || ['Tu mentor te carga las tareas después de cada sesión.']).map(t => `<div class="check"><i>·</i><span>${esc(t)}</span></div>`).join('')}</div>
  </div>`;
}
'''
a = a[:i] + nuevo + a[j:]
a = a.replace("function aplicarMentoria() {\n  const m = modal(`<div class=\"cab\"><h3>Aplicá a la <em>mentoría</em></h3>",
              "function aplicarMentoria(opcion) {\n  opcion = typeof opcion === 'string' ? opcion : 'la mentoría';\n  const m = modal(`<div class=\"cab\"><h3>${esc(opcion)}</h3>")
a, n = re.subn(r"Hola, quiero aplicar a la mentor\S+ 1 a 1\.", "Hola, quiero aplicar a ${opcion}.", a)
a = a.replace("  document.querySelectorAll('#aplicar').forEach(b => b.onclick = aplicarMentoria);",
              "  document.querySelectorAll('#aplicar').forEach(b => b.onclick = () => aplicarMentoria());\n  document.querySelectorAll('[data-aplicar]').forEach(b => b.onclick = () => aplicarMentoria(b.dataset.aplicar));")
a = a.replace("['mentoria', 'Mentoría', 'corona']", "['mentoria', 'Mentorías', 'corona']")
assert n == 1 and "function aplicarMentoria(opcion)" in a and "data-aplicar]').forEach" in a
open('app.js', 'w', encoding='utf8').write(a)
print('ok')

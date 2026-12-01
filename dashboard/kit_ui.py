a = open('app.js', encoding='utf8').read()
CARD = r'''<div class="card oro" style="padding:20px 22px;margin-bottom:18px;display:flex;align-items:center;gap:18px;flex-wrap:wrap"><div style="font-size:34px">📁</div><div style="flex:1;min-width:220px"><div class="eyebrow">Tu carpeta del Estudio</div><p style="margin-top:4px">Adentro está tu <b style="color:var(--oro2)">llave personal</b> para conectar tu Claude al Estudio. La vas a usar en la Clase 1. No la compartas: es solo tuya.</p></div><button class="btn oro chico" data-kit="1">Descargar mi carpeta</button></div>'''
R = [
 ("function vEstudio() {", r'''async function descargarKit(btn) {
  const txt = btn.textContent; btn.disabled = true; btn.textContent = 'Preparando…';
  try {
    const r = await fetch(SERVIDOR + '/api/sinapsis/mi-kit', { headers: { Authorization: pb.authStore.token } });
    if (!r.ok) { const j = await r.json().catch(() => ({})); throw new Error(j.motivo || 'No se pudo descargar'); }
    const blob = await r.blob(), url = URL.createObjectURL(blob), el = document.createElement('a');
    el.href = url; el.download = 'EstudioEdicion.zip'; document.body.appendChild(el); el.click(); el.remove(); setTimeout(() => URL.revokeObjectURL(url), 4000);
    toast('Listo: descomprimí el archivo y seguí la Clase 1');
  } catch (e) { toast(e.message); }
  btn.disabled = false; btn.textContent = txt;
}
function vEstudio() {'''),
 ("  if (pasoEstudio === 'instalar') c = `<h2>Instalalo <em>una vez</em></h2>",
  "  if (pasoEstudio === 'instalar') c = `" + CARD + "<h2>Instalalo <em>una vez</em></h2>"),
 ("La instalación paso a paso está en las clases del Estudio. Ahí te damos tu texto de instalación personal.",
  "Descargá tu carpeta (arriba) y seguí la Clase 1: la abrís con Claude y él instala todo solo."),
 ("['Abrí Claude Code', 'Elegí o creá una carpeta \"Mis videos\"', 'Pegá tu texto de instalación y Enter', 'Esperá unos minutos mientras instala', 'Contale tu marca: nombre, colores y tipografía']",
  "['Descargá tu carpeta del Estudio y descomprimila', 'Abrí Claude (pestaña Code) y elegí esa carpeta', 'Escribí: hola', 'Cuando te pregunte si confiás en el servidor \"estudio\", decile que sí', 'Esperá unos minutos mientras instala todo']"),
 ("  <div class=\"grid curso-grid\"",
  "  ${/estudio/i.test(c.titulo) ? `" + CARD + "` : ''}\n  <div class=\"grid curso-grid\""),
 ("  const cmb = $('#corregir-mapa');",
  "  document.querySelectorAll('[data-kit]').forEach(b => b.onclick = () => descargarKit(b));\n  const cmb = $('#corregir-mapa');"),
]
for o, n in R:
    assert a.count(o) == 1, o[:70]
    a = a.replace(o, n)
open('app.js', 'w', encoding='utf8').write(a)
print('ok')

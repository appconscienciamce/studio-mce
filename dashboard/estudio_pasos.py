a = open('app.js', encoding='utf8').read()
lines = a.split('\n')
# reemplazo las lineas 781-783 (paso instalar) por dos pasos: descargar + instalar
i = next(k for k, l in enumerate(lines) if l.startswith("  if (pasoEstudio === 'instalar') c = `"))
assert lines[i + 2].startswith("    ${cursoEst ?")
nuevo = r'''  if (pasoEstudio === 'descargar') c = `<div class="eyebrow">Paso 1</div><h2 style="margin:8px 0 8px">Descargá tu <em>carpeta</em></h2>
    <p class="muted" style="margin-bottom:20px;max-width:640px">Es tu llave para entrar al Estudio. Con esta carpeta tu Claude se conecta, instala todo solo y queda listo para editar tus videos.</p>
    <div class="card oro" style="padding:28px;display:flex;align-items:center;gap:24px;flex-wrap:wrap">
      <div style="font-size:64px;line-height:1">📁</div>
      <div style="flex:1;min-width:240px"><div class="serif" style="font-size:24px">EstudioEdicion.zip</div>
        <div class="check" style="margin-top:8px"><i>✓</i><span>Tu <b style="color:var(--oro2)">llave personal</b> (es solo tuya, no la compartas)</span></div>
        <div class="check"><i>✓</i><span>Las instrucciones para que Claude instale todo</span></div></div>
      <button class="btn oro" data-kit="1">Descargar mi carpeta</button></div>
    <div class="fila" style="justify-content:flex-end;margin-top:18px"><button class="btn linea chico" data-paso="instalar">Ya la descargué · Siguiente paso →</button></div>`;
  if (pasoEstudio === 'instalar') c = `<div class="eyebrow">Paso 2</div><h2 style="margin:8px 0 8px">Instalalo <em>una vez</em></h2>
    <p class="muted" style="margin-bottom:18px">Son 5 pasos y Claude hace el trabajo pesado. Si preferís verlo, está explicado en la Clase 1.</p>
    ${[['Descomprimí la carpeta', 'Doble clic en EstudioEdicion.zip y guardá la carpeta donde la encuentres fácil (por ejemplo, en Documentos).'], ['Abrí Claude', 'En la aplicación de Claude, entrá a la pestaña <b>Code</b> y elegí la carpeta <b>EstudioEdicion</b>.'], ['Escribí: hola', 'Claude lee tu carpeta y sabe qué hacer.'], ['Decile que sí', 'Cuando te pregunte si confiás en el servidor <b>"estudio"</b>, aceptá.'], ['Esperá unos minutos', 'Instala todo solo. Cuando termine, ya podés editar tu primer video.']].map((s, i) => `<div class="lista-item" style="margin-bottom:10px;align-items:flex-start"><div class="ico" style="background:linear-gradient(180deg,#F0C873,#D9A441);color:#1a1206;font-weight:800">${i + 1}</div><div><b style="font-weight:600">${s[0]}</b><div class="muted" style="font-size:13.5px;margin-top:2px">${s[1]}</div></div></div>`).join('')}
    <div class="fila" style="margin-top:16px;flex-wrap:wrap">${cursoEst ? `<button class="btn oro chico" data-go="curso/${cursoEst.id}">Ver la Clase 1</button>` : ''}<button class="btn linea chico" data-kit="1">Descargar mi carpeta de nuevo</button><button class="btn linea chico" data-paso="usar" style="margin-left:auto">Ya lo instalé · Cómo se usa →</button></div>`;'''
lines[i:i + 3] = nuevo.split('\n')
a = '\n'.join(lines)
R = [("let pasoEstudio = 'usar';", "let pasoEstudio = 'descargar';"),
     ("const pasos = [['usar', 'Cómo funciona'], ['instalar', 'Instalar'], ['formatos', 'Formatos'], ['pedidos', 'Pedí una mejora']];",
      "const pasos = [['descargar', 'Descargá tu carpeta'], ['instalar', 'Instalalo'], ['usar', 'Cómo se usa'], ['formatos', 'Formatos'], ['pedidos', 'Pedí una mejora']];"),
     ("<div class=\"eyebrow\">Cómo funciona</div><h2 style=\"margin:8px 0 8px\">Vos ponés la <em>cara</em>.", "<div class=\"eyebrow\">Paso 3 · Cómo se usa</div><h2 style=\"margin:8px 0 8px\">Vos ponés la <em>cara</em>.")]
for o, n in R:
    assert a.count(o) == 1, o[:60]
    a = a.replace(o, n)
open('app.js', 'w', encoding='utf8').write(a)
print('ok')

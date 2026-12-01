a = open('app.js', encoding='utf8').read()
R = [
 # el Done For You pasa a ser su propia sección del menú: Growth Operator
 ("{ bloque: 'Consultoría y agencia', id: 'dfy', n: 'Done For You', eye: 'Agencia · lo hago por vos', precio: null, d: 'Te instalo todo y trabajo como tu growth operator.', beneficios: [] }",
  "{ bloque: 'Growth Operator', id: 'dfy', n: 'Growth Operator', eye: 'Done For You · lo hago por vos', precio: null, d: 'Te instalo todo el sistema y trabajo como tu growth operator: yo opero, vos crecés.', beneficios: [] }"),
 ("{ bloque: 'Consultoría y agencia', id: 'dwy'", "{ bloque: 'Consultoría', id: 'dwy'"),
 ("const TABS_MENT = [['todas', 'Todas'], ['grupal', 'Grupal'], ['hibrida', 'Híbrida'], ['dwy', 'Consultoría'], ['dfy', 'Agencia']];",
  "const TABS_MENT = [['todas', 'Todas'], ['grupal', 'Grupal'], ['hibrida', 'Híbrida'], ['dwy', 'Consultoría']];"),
 ("  const bloques = [...new Set(OFERTAS.map(o => o.bloque))];\n  const tabs = ",
  "  const bloques = [...new Set(OFERTAS.filter(o => o.id !== 'dfy').map(o => o.bloque))];\n  const tabs = "),
 ("<p class=\"muted\" style=\"max-width:640px\">Cuatro formas de trabajar conmigo: en grupo, con acompañamiento personal, haciéndolo juntos o dejándolo en mis manos.</p>",
  "<p class=\"muted\" style=\"max-width:640px\">Tres formas de trabajar conmigo: en grupo, con acompañamiento personal o haciéndolo juntos. ¿Preferís que lo haga yo? Mirá <a href=\"#growth\">Growth Operator</a>.</p>"),
 ("['grupo', 'Crecer'], ['mentoria', 'Mentorías', 'corona'],",
  "['grupo', 'Crecer'], ['mentoria', 'Mentorías', 'corona'], ['growth', 'Growth Operator', 'grafico'],"),
 ("  arriba: '<path d=\"M6 15l6-6 6 6\"/>',",
  "  grafico: '<path d=\"M3 20h18\"/><path d=\"M5 16l5-5 4 3 6-7\"/><path d=\"M15 7h5v5\"/>',\n  arriba: '<path d=\"M6 15l6-6 6 6\"/>',"),
 ("mentoria: 'Mentorías', camino", "mentoria: 'Mentorías', growth: 'Growth Operator', camino"),
 ("mentoria: vMentoria, camino: vCamino", "mentoria: vMentoria, growth: vGrowth, camino: vCamino"),
 ("function vMentoria() {",
  """function vGrowth() {
  const o = OFERTAS.find(x => x.id === 'dfy');
  return `<div class="eyebrow">Growth Operator</div><h1 style="margin:6px 0 4px">Yo opero, <em>vos crecés</em>.</h1>
    <p class="muted" style="max-width:640px;margin-bottom:22px">Para cuando no querés hacerlo vos: instalo todo el sistema en tu negocio y lo opero con vos como socio de crecimiento.</p>
    ${seccionOferta(o)}
    <p class="tenue" style="font-size:12.5px;margin-top:16px">Cupos muy limitados. Te respondemos en 24 h por WhatsApp.</p>`;
}
function vMentoria() {"""),
]
for o, n in R:
    assert a.count(o) == 1, o[:70]
    a = a.replace(o, n)
open('app.js', 'w', encoding='utf8').write(a)
print('ok')

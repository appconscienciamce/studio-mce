/// SINAPSIS · Tu marca: puentes a /opt/sinapsis/marca/marca_ia.py.
/// Desde 2026-12-08: el servidor ARMA el pedido (preparar) y el navegador del alumno lo manda a Claude con SU llave.
/// /api/marca/ia (IA del servidor) queda solo para el admin.
/// El id del alumno sale SIEMPRE de su sesión (e.auth), nunca del cuerpo del pedido.

routerAdd("POST", "/api/marca/ia", (e) => {
  const u = e.auth
  if (!u || u.collection().name !== "users") return e.json(401, { ok: false, motivo: "Entrá de nuevo a SINAPSIS." })
  const body = e.requestInfo().body || {}
  const txt = JSON.stringify(body)
  if (txt.length > 200000) return e.json(400, { ok: false, motivo: "El pedido es demasiado largo." })
  const f = "/opt/sinapsis/marca/tmp_" + $security.randomString(16) + ".json"
  $os.writeFile(f, txt, 384)
  let salida = ""
  try { salida = toString($os.cmd("python3", "/opt/sinapsis/marca/marca_ia.py", "ia", u.id, f).combinedOutput()) }
  catch (err) { salida = "" }
  try { $os.remove(f) } catch (x) {}
  try { return e.json(200, JSON.parse(salida.trim().split("\n").pop())) }
  catch (err) { return e.json(500, { ok: false, motivo: "La IA no respondió. Probá de nuevo en un rato." }) }
})

routerAdd("POST", "/api/marca/preparar", (e) => {
  const u = e.auth
  if (!u || u.collection().name !== "users") return e.json(401, { ok: false, motivo: "Entrá de nuevo a SINAPSIS." })
  const txt = JSON.stringify(e.requestInfo().body || {})
  if (txt.length > 200000) return e.json(400, { ok: false, motivo: "El pedido es demasiado largo." })
  const f = "/opt/sinapsis/marca/tmp_" + $security.randomString(16) + ".json"
  $os.writeFile(f, txt, 384)
  let salida = ""
  try { salida = toString($os.cmd("python3", "/opt/sinapsis/marca/marca_ia.py", "preparar", u.id, f).combinedOutput()) }
  catch (err) { salida = "" }
  try { $os.remove(f) } catch (x) {}
  try { return e.json(200, JSON.parse(salida.trim().split("\n").pop())) }
  catch (err) { return e.json(500, { ok: false, motivo: "No pude armar el pedido. Probá de nuevo." }) }
})

routerAdd("POST", "/api/marca/desarmar/{id}", (e) => {
  const u = e.auth
  if (!u || u.collection().name !== "users") return e.json(401, { ok: false, motivo: "Entrá de nuevo a SINAPSIS." })
  const id = e.request.pathValue("id")
  if (!/^[a-z0-9]{15}$/.test(id)) return e.json(400, { ok: false, motivo: "Ficha inválida." })
  const modo = (e.request.url.query().get("modo") === "servidor") ? "servidor" : "navegador"
  let salida = ""
  try { salida = toString($os.cmd("python3", "/opt/sinapsis/marca/marca_ia.py", "desarmar-inicio", u.id, id, modo).combinedOutput()) }
  catch (err) { salida = "" }
  try { return e.json(200, JSON.parse(salida.trim().split("\n").pop())) }
  catch (err) { return e.json(500, { ok: false, motivo: "No pude arrancar el análisis." }) }
})

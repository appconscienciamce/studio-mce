/// ÓRBITA: conectar cuentas y comprobar llaves desde el panel (solo admin). El token nunca se guarda en PocketBase:
/// se escribe en un archivo 600 que conectar.py lee y borra al instante; las llaves quedan en /opt/orbita/.env.

routerAdd("POST", "/api/orbita/conectar", (e) => {
  const u = e.auth
  if (!u || u.collection().name !== "users" || !u.getBool("es_admin")) return e.json(403, { ok: false, motivo: "Solo el administrador puede conectar cuentas." })
  const tok = String((e.requestInfo().body || {}).token || "").trim()
  if (tok.length < 40) return e.json(400, { ok: false, motivo: "Pegá el token entero." })
  const f = "/opt/orbita/.tok_" + $security.randomString(16)
  $os.writeFile(f, tok, 384)
  let salida = ""
  try { salida = toString($os.cmd("python3", "/opt/orbita/conectar.py", "conectar", f).combinedOutput()) }
  catch (err) { try { $os.remove(f) } catch (x) {} return e.json(500, { ok: false, motivo: "No se pudo conectar. Probá de nuevo." }) }
  try { return e.json(200, JSON.parse(salida.trim().split("\n").pop())) }
  catch (err) { return e.json(500, { ok: false, motivo: "Respuesta rara del conector." }) }
})

routerAdd("GET", "/api/orbita/comprobar", (e) => {
  const u = e.auth
  if (!u || u.collection().name !== "users" || !u.getBool("es_admin")) return e.json(403, { ok: false, motivo: "Solo el administrador." })
  let salida = ""
  try { salida = toString($os.cmd("python3", "/opt/orbita/conectar.py", "comprobar").combinedOutput()) }
  catch (err) { return e.json(500, { ok: false, motivo: "No se pudo comprobar." }) }
  try { return e.json(200, JSON.parse(salida.trim().split("\n").pop())) }
  catch (err) { return e.json(500, { ok: false, motivo: "Respuesta rara del comprobador." }) }
})

// ── Botón «Conectar con Facebook» (inicio de sesión de Meta, flujo manual con config_id) ──
// 1) el panel pide la URL (con su sesión) -> se guarda un "state" de un solo uso por 10 min
routerAdd("POST", "/api/orbita/fb-inicio", (e) => {
  const u = e.auth
  if (!u || u.collection().name !== "users" || !u.getBool("es_admin")) return e.json(403, { ok: false, motivo: "Solo el administrador." })
  let app = {}
  try { app = JSON.parse(toString($os.cmd("python3", "/opt/orbita/conectar.py", "app").combinedOutput()).trim()) } catch (err) {}
  if (!app.app_id) return e.json(500, { ok: false, motivo: "Falta configurar la app de Meta en el servidor." })
  const state = $security.randomString(32)
  $app.store().set("orb_fb_" + state, { user: u.id, hasta: Date.now() + 600000 })
  const redirect = "https://app.sinapsiscreators.com/api/orbita/fb-vuelta"
  let url = "https://www.facebook.com/v23.0/dialog/oauth?client_id=" + encodeURIComponent(app.app_id) +
    "&redirect_uri=" + encodeURIComponent(redirect) + "&state=" + state + "&response_type=code"
  if (app.config_id) url += "&config_id=" + encodeURIComponent(app.config_id)
  else url += "&scope=" + encodeURIComponent("pages_show_list,pages_read_engagement,pages_manage_posts,business_management,instagram_basic,instagram_content_publish,instagram_manage_insights,instagram_manage_comments")
  return e.json(200, { ok: true, url: url })
})

// 2) Facebook vuelve acá con ?code&state -> conectar.py hace todo -> volvemos al panel con el resultado
routerAdd("GET", "/api/orbita/fb-vuelta", (e) => {
  const q = e.request.url.query()
  const state = q.get("state"), code = q.get("code")
  const guardado = state ? $app.store().get("orb_fb_" + state) : null
  if (state) $app.store().remove("orb_fb_" + state)
  let res = { ok: false, motivo: "El permiso venció o no es válido. Tocá «Conectar con Facebook» de nuevo." }
  if (guardado && guardado.hasta > Date.now()) {
    if (!code) res = { ok: false, motivo: "No se completó el inicio de sesión con Facebook (" + (q.get("error_reason") || "cancelado") + ")." }
    else {
      const f = "/opt/orbita/.cod_" + $security.randomString(16)
      $os.writeFile(f, code, 384)
      try {
        const salida = toString($os.cmd("python3", "/opt/orbita/conectar.py", "codigo", f, "https://app.sinapsiscreators.com/api/orbita/fb-vuelta").combinedOutput())
        res = JSON.parse(salida.trim().split("\n").pop())
      } catch (err) { try { $os.remove(f) } catch (x) {} res = { ok: false, motivo: "No se pudo terminar la conexión. Probá de nuevo." } }
    }
    $app.store().set("orb_res_" + guardado.user, res)
  }
  return e.redirect(302, "/#orbita/grande")
})

// 3) el panel pregunta si hay un resultado pendiente para mostrar (una sola vez)
routerAdd("GET", "/api/orbita/fb-resultado", (e) => {
  const u = e.auth
  if (!u || u.collection().name !== "users" || !u.getBool("es_admin")) return e.json(403, { ok: false })
  const r = $app.store().get("orb_res_" + u.id)
  if (r) $app.store().remove("orb_res_" + u.id)
  return e.json(200, { hay: !!r, res: r || null })
})

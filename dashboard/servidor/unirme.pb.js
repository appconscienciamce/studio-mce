/// SINAPSIS: registro con link de invitacion (sin pago) + aprobacion previa de Alex. Todo lo valida el servidor.

// GET /api/sinapsis/invitacion/{codigo} -> datos publicos de la invitacion
routerAdd("GET", "/api/sinapsis/invitacion/{codigo}", (e) => {
  let inv
  try { inv = $app.findFirstRecordByData("invitaciones", "codigo", e.request.pathValue("codigo")) } catch (err) { inv = null }
  if (!inv || !inv.getBool("activa")) return e.json(404, { ok: false, motivo: "Este link no existe o ya no está activo." })
  const max = inv.getInt("usos_max"), usos = inv.getInt("usos")
  if (max > 0 && usos >= max) return e.json(410, { ok: false, motivo: "Este link ya alcanzó su cupo." })
  return e.json(200, { ok: true, nombre: inv.getString("nombre"), aprobacion: inv.getBool("aprobacion") })
})

// POST /api/sinapsis/unirme  { codigo, name, email, password, whatsapp }
routerAdd("POST", "/api/sinapsis/unirme", (e) => {
  const b = e.requestInfo().body || {}
  const codigo = String(b.codigo || ""), email = String(b.email || "").trim().toLowerCase()
  const name = String(b.name || "").trim(), password = String(b.password || ""), whatsapp = String(b.whatsapp || "").trim()
  if (!name || !email || password.length < 8) return e.json(400, { ok: false, motivo: "Completá nombre, correo y una contraseña de 8 caracteres o más." })
  let resp = null
  $app.runInTransaction((tx) => {
    let inv
    try { inv = tx.findFirstRecordByData("invitaciones", "codigo", codigo) } catch (err) { inv = null }
    if (!inv || !inv.getBool("activa")) { resp = [404, "Este link no existe o ya no está activo."]; return }
    const max = inv.getInt("usos_max"), usos = inv.getInt("usos")
    if (max > 0 && usos >= max) { resp = [410, "Este link ya alcanzó su cupo."]; return }
    let existe = null
    try { existe = tx.findAuthRecordByEmail("users", email) } catch (err) { existe = null }
    if (existe) { resp = [409, "Ese correo ya tiene cuenta. Entrá con tu contraseña o tocá 'Olvidé mi contraseña'."]; return }
    const aprobar = inv.getBool("aprobacion")
    const u = new Record(tx.findCollectionByNameOrId("users"))
    u.set("email", email); u.set("name", name); u.set("whatsapp", whatsapp)
    u.set("verified", true); u.set("emailVisibility", true); u.set("perfil", {})
    u.set("invitacion", inv.id)
    if (aprobar) { u.set("rango", 0); u.set("cursos", []); u.set("pendiente", true) }
    else { u.set("rango", inv.getInt("rango")); u.set("cursos", inv.getStringSlice("cursos")); u.set("pendiente", false) }
    u.setPassword(password)
    tx.save(u)
    inv.set("usos", usos + 1)
    tx.save(inv)
    resp = [200, aprobar ? "pendiente" : "activo"]
  })
  if (resp[0] !== 200) return e.json(resp[0], { ok: false, motivo: resp[1] })
  // aviso a los admins: alguien nuevo se registro
  try {
    const meta = $app.settings().meta
    const admins = $app.findRecordsByFilter("users", "es_admin = true", "", 20, 0)
    console.log("aviso de registro: admins =", admins.length)
    const pend = resp[1] === "pendiente"
    const html = `<div style="background:#0B0907;padding:32px 16px;font-family:Arial,Helvetica,sans-serif"><div style="max-width:520px;margin:0 auto;background:#17120D;border:1px solid #6b5022;border-radius:18px;padding:30px;color:#EDE6D8">
      <p style="margin:0 0 6px;font-size:11px;letter-spacing:5px;color:#D9A441;font-weight:bold">SINAPSIS · NUEVO REGISTRO</p>
      <h1 style="margin:0 0 14px;font-family:Georgia,serif;font-size:24px;color:#F3EBDD">${name} ${pend ? "está esperando tu aprobación" : "ya entró"}</h1>
      <p style="margin:0 0 6px;color:#B9B2A4">Correo: ${email}</p><p style="margin:0 0 6px;color:#B9B2A4">WhatsApp: ${whatsapp || "—"}</p><p style="margin:0 0 22px;color:#B9B2A4">Link: ${codigo.slice(0, 4)}…</p>
      <p style="margin:0"><a href="${meta.appURL}/#admin" style="display:inline-block;background:#D9A441;color:#1a1206;text-decoration:none;font-weight:bold;letter-spacing:2px;font-size:13px;padding:13px 26px;border-radius:40px">${pend ? "APROBAR EN EL PANEL" : "VER EN EL PANEL"}</a></p></div></div>`
    for (const a of admins) {
      if (!a.email() || a.email().endsWith("@sinapsis.local")) continue
      console.log("aviso de registro: mando a", a.email())
      $app.newMailClient().send(new MailerMessage({ from: { address: meta.senderAddress, name: meta.senderName }, to: [{ address: a.email() }],
        subject: (pend ? "Nuevo registro para aprobar: " : "Nuevo alumno: ") + name, html: html }))
    }
  } catch (err) { console.log("aviso de registro fallo:", String(err)) }
  return e.json(200, { ok: true, estado: resp[1] })
})

// POST /api/sinapsis/aprobar/{id}  { aprobar: true|false }  (solo admin)
routerAdd("POST", "/api/sinapsis/aprobar/{id}", (e) => {
  if (!e.auth || !e.auth.getBool("es_admin")) return e.json(403, { ok: false, motivo: "Solo administradores." })
  const aprobar = !!(e.requestInfo().body || {}).aprobar
  let u
  try { u = $app.findRecordById("users", e.request.pathValue("id")) } catch (err) { return e.json(404, { ok: false, motivo: "No existe." }) }
  if (!aprobar) { $app.delete(u); return e.json(200, { ok: true, estado: "rechazado" }) }
  let inv = null
  try { inv = $app.findRecordById("invitaciones", u.getString("invitacion")) } catch (err) { inv = null }
  if (inv) { u.set("rango", inv.getInt("rango")); u.set("cursos", inv.getStringSlice("cursos")) }
  u.set("pendiente", false)
  $app.save(u)
  try {
    const url = $app.settings().meta.appURL
    const nombre = (u.getString("name") || "").split(" ")[0]
    const html = `<div style="background:#0B0907;padding:40px 16px;font-family:Arial,Helvetica,sans-serif"><div style="max-width:520px;margin:0 auto;background:#17120D;border:1px solid #6b5022;border-radius:18px;padding:36px 32px;color:#EDE6D8">
      <p style="margin:0 0 6px;font-size:11px;letter-spacing:5px;color:#D9A441;font-weight:bold">SINAPSIS</p>
      <h1 style="margin:0 0 16px;font-family:Georgia,serif;font-size:28px;color:#F3EBDD">¡${nombre}, ya tenés acceso!</h1>
      <p style="margin:0 0 24px;font-size:15px;line-height:1.6;color:#B9B2A4">Tu lugar en SINAPSIS está aprobado. Entrá con tu correo y la contraseña que elegiste.</p>
      <p style="margin:0"><a href="${url}" style="display:inline-block;background:#D9A441;color:#1a1206;text-decoration:none;font-weight:bold;letter-spacing:2px;font-size:13px;padding:14px 28px;border-radius:40px">ENTRAR A MI CEREBRO</a></p></div></div>`
    const msg = new MailerMessage({
      from: { address: $app.settings().meta.senderAddress, name: $app.settings().meta.senderName },
      to: [{ address: u.email() }], subject: "Ya tenés acceso a SINAPSIS", html: html,
    })
    $app.newMailClient().send(msg)
  } catch (err) { console.log("mail de aprobacion fallo:", err) }
  return e.json(200, { ok: true, estado: "aprobado" })
})

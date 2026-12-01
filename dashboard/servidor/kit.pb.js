/// SINAPSIS: cada alumno con acceso al Estudio baja SU carpeta (con su llave personal), sin que Alex haga nada.
routerAdd("GET", "/api/sinapsis/mi-kit", (e) => {
  const u = e.auth
  if (!u || u.collection().name !== "users") return e.json(401, { ok: false, motivo: "Entrá a tu cuenta." })
  if (u.getBool("pendiente")) return e.json(403, { ok: false, motivo: "Tu acceso todavía no está aprobado." })
  // acceso: admin, rango Llama o más, o compró el curso del Estudio
  let ok = u.getBool("es_admin") || u.getInt("rango") >= 2
  if (!ok) {
    const ids = u.getStringSlice("cursos")
    for (const id of ids) {
      try { const c = $app.findRecordById("cursos", id); if (/estudio/i.test(c.getString("titulo"))) { ok = true; break } } catch (err) {}
    }
  }
  if (!ok) return e.json(403, { ok: false, motivo: "Tu plan no incluye el Estudio de Edición." })

  // nombre unico para la llave: "Nombre (correo)"
  const nombre = (u.getString("name") || "Alumno").replace(/[()"']/g, "").trim() + " (" + u.email() + ")"
  const py = ["-u", "estudio", "--", "/opt/estudio-ia/venv/bin/python", "/opt/estudio-ia/llaves.py"]
  try { $os.cmd("runuser", ...py, "nueva", nombre, "completo").combinedOutput() } catch (err) {} // si ya existe, sigue
  let salida = ""
  try { salida = toString($os.cmd("runuser", ...py, "kit", nombre).combinedOutput()) }
  catch (err) { return e.json(500, { ok: false, motivo: "No se pudo armar tu carpeta. Escribinos." }) }
  const m = salida.match(/(\/opt\/estudio-ia\/datos\/kits\/\S+\.zip)/)
  if (!m) return e.json(500, { ok: false, motivo: "No se pudo armar tu carpeta. Escribinos." })
  const bytes = $os.readFile(m[1])
  e.response.header().set("Content-Disposition", 'attachment; filename="EstudioEdicion.zip"')
  return e.blob(200, "application/zip", bytes)
})

// si se borra (o se rechaza) un alumno en SINAPSIS, su llave del Estudio se corta sola
onRecordAfterDeleteSuccess((e) => {
  const nombre = (e.record.getString("name") || "Alumno").replace(/[()"']/g, "").trim() + " (" + e.record.email() + ")"
  try { $os.cmd("runuser", "-u", "estudio", "--", "/opt/estudio-ia/venv/bin/python", "/opt/estudio-ia/llaves.py", "cortar", nombre).combinedOutput() } catch (err) {}
  e.next()
}, "users")

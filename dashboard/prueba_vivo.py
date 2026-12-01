"""Prueba de punta a punta contra el SINAPSIS publicado. Crea un admin de prueba, curso, clase con video,
alumno; entra como alumno; verifica permisos; al final borra todo lo de prueba."""
import json, re, sys, urllib.request
from playwright.sync_api import sync_playwright

B = "https://app.TU-DOMINIO.com"
OUT = "~/herramientas/dashboard-proto/capturas/vivo-"
SUP = open("~/secretos/sinapsis.txt", encoding="utf8").readline().strip().split(" / ")[1]

def api(m, p, b=None, t=None):
    q = urllib.request.Request(B + p, method=m, data=json.dumps(b).encode() if b is not None else None,
                               headers={"Content-Type": "application/json", **({"Authorization": t} if t else {})})
    with urllib.request.urlopen(q) as x: return json.loads(x.read() or b"{}")

T = api("POST", "/api/collections/_superusers/auth-with-password", {"identity": "admin@sinapsis.local", "password": SUP})["token"]
ADM, ALU = "prueba-admin@sinapsis.local", "prueba-alumno@sinapsis.local"
for e in (ADM, ALU):
    for u in api("GET", f"/api/collections/users/records?filter=email%3D%22{e}%22", t=T)["items"]:
        api("DELETE", f"/api/collections/users/records/{u['id']}", t=T)
api("POST", "/api/collections/users/records", {"email": ADM, "password": "PruebaAdmin123", "passwordConfirm": "PruebaAdmin123", "name": "Admin Prueba", "rango": 5, "es_admin": True, "verified": True, "perfil": {}}, T)

errs, res = [], {}
def onboarding(pg, nombre):
    pg.fill("#ob-nombre", nombre); pg.click("text=Masculino"); pg.click("#ob-sig")
    pg.fill("#ob-fecha", "1990-08-21"); pg.fill("#ob-hora", "14:30"); pg.fill("#ob-lugar", "Buenos Aires")
    pg.wait_for_selector("#ob-sug button", timeout=8000); pg.click("#ob-sug button >> nth=0"); pg.click("#ob-sig")
    pg.click("text=Marca personal"); pg.click("text=Infoproductos"); res["modelo_multiple"] = pg.locator("[data-campo=modelo] button.on").count(); pg.click("text=Editar me lleva horas"); pg.click("[data-campo=clase] >> text=Creativo"); pg.click("[data-campo=clase] >> text=Vendedor"); res["perfil_multiple"] = pg.locator("[data-campo=clase] button.on").count(); pg.click("#ob-sig")
    try: pg.wait_for_selector("text=Tu mapa personal", timeout=15000)
    except Exception:
        pg.screenshot(path=OUT + "ERROR.png"); print("ERRORES hasta aca:", errs); print(pg.inner_text("body")[:600]); raise

with sync_playwright() as p:
    b = p.chromium.launch(channel="chrome", headless=True)
    ctx = b.new_context(viewport={"width": 1440, "height": 900})
    pg = ctx.new_page()
    pg.on("pageerror", lambda e: errs.append("pageerror: " + str(e)))
    pg.on("console", lambda m: m.type == "error" and errs.append("console: " + m.text))
    pg.goto(B); pg.wait_for_selector("#li-mail")
    pg.fill("#li-mail", "mal@x.com"); pg.fill("#li-pass", "nada"); pg.click("#li-ok"); pg.wait_for_selector("text=Correo o contraseña incorrectos")
    res["login_malo_rechazado"] = True
    pg.fill("#li-mail", ADM); pg.fill("#li-pass", "PruebaAdmin123"); pg.click("#li-ok")
    pg.wait_for_selector("#ob-nombre"); onboarding(pg, "Admin Prueba")
    pg.evaluate("location.hash='admin'"); pg.wait_for_selector("#nuevo-curso"); pg.screenshot(path=OUT + "01-admin.png")
    pg.click("#nuevo-curso"); pg.fill("input[name=titulo]", "Curso de prueba"); pg.fill("input[name=subtitulo]", "Solo para probar")
    pg.fill("textarea[name=incluye]", "Clase 1\nClase 2"); pg.check("input[name=publicado]"); pg.click("#fc-ok")
    pg.wait_for_selector("#nueva-clase", timeout=15000)
    curso_id = pg.evaluate("location.hash.split('/')[1]"); res["curso_id"] = curso_id
    pg.click("#nueva-clase"); pg.fill("#fk input[name=titulo]", "Clase de prueba")
    pg.set_input_files("#fk input[name=video]", "~/herramientas/dashboard-proto/capturas/prueba.mp4")
    pg.wait_for_timeout(800); res["duracion_auto"] = pg.input_value("#fk input[name=duracion]")
    pg.click("#fk-ok"); pg.wait_for_selector("text=Video subido", timeout=30000); pg.screenshot(path=OUT + "02-curso-admin.png")
    pg.evaluate("location.hash='admin'"); pg.wait_for_selector("[data-taba=alumnos]"); pg.click("[data-taba=alumnos]")
    pg.wait_for_selector("#nuevo-alumno"); pg.click("#nuevo-alumno")
    pg.fill("#fa input[name=name]", "Alumno Prueba"); pg.fill("#fa input[name=email]", ALU); pg.fill("#fa input[name=whatsapp]", "+54 9 11 0000 0000")
    pg.click("#fa-cursos button >> text=Curso de prueba"); pg.click("#fa-ok")
    pg.wait_for_selector("text=Acceso listo", timeout=15000)
    msg = pg.inner_text(".modal .codigo"); clave = re.search(r"Contraseña: (\S+)", msg).group(1)
    res["mensaje_tiene_link"] = B in msg
    pg.screenshot(path=OUT + "03-acceso-listo.png")
    ctx.close()

    ctx2 = b.new_context(viewport={"width": 1440, "height": 900}); al = ctx2.new_page()
    al.on("pageerror", lambda e: errs.append("alumno pageerror: " + str(e)))
    al.goto(B); al.wait_for_selector("#li-mail"); al.fill("#li-mail", ALU); al.fill("#li-pass", clave); al.click("#li-ok")
    al.wait_for_selector("#ob-nombre"); res["nombre_precargado"] = al.input_value("#ob-nombre") == "Alumno Prueba"
    onboarding(al, "Alumno Prueba")
    res["alumno_sin_panel_admin"] = al.locator("text=Panel de Alex").count() == 0
    al.evaluate("location.hash='biblioteca'"); al.wait_for_selector(f"[data-curso='{curso_id}']"); al.screenshot(path=OUT + "04-formacion-alumno.png")
    al.click(f"[data-curso='{curso_id}']"); al.wait_for_selector("#reproductor")
    al.wait_for_function("document.querySelector('#reproductor').readyState >= 1", timeout=20000)
    res["video_duracion_s"] = al.evaluate("document.querySelector('#reproductor').duration")
    al.screenshot(path=OUT + "05-clase-alumno.png")
    al.click("#marcar"); al.wait_for_selector("text=✓ Vista"); res["avance_100"] = al.locator("text=100%").count() > 0
    # permisos: el alumno no puede subirse el rango ni crear cursos
    res["auto_subir_rango"] = al.evaluate("""async()=>{const t=JSON.parse(localStorage.getItem('pocketbase_auth')).token;const id=JSON.parse(localStorage.getItem('pocketbase_auth')).record.id;
      const r=await fetch('/api/collections/users/records/'+id,{method:'PATCH',headers:{'Content-Type':'application/json',Authorization:t},body:JSON.stringify({rango:5,es_admin:true})});return r.status}""")
    res["crear_curso_alumno"] = al.evaluate("""async()=>{const t=JSON.parse(localStorage.getItem('pocketbase_auth')).token;
      const r=await fetch('/api/collections/cursos/records',{method:'POST',headers:{'Content-Type':'application/json',Authorization:t},body:JSON.stringify({titulo:'hack'})});return r.status}""")
    res["ver_otros_usuarios"] = al.evaluate("""async()=>{const t=JSON.parse(localStorage.getItem('pocketbase_auth')).token;
      const r=await (await fetch('/api/collections/users/records',{headers:{Authorization:t}})).json();return r.totalItems}""")
    al.set_viewport_size({"width": 390, "height": 844}); al.evaluate("location.hash='inicio'"); al.wait_for_timeout(1200); al.screenshot(path=OUT + "06-movil.png")
    ctx2.close()
    # sin sesión no se pueden listar clases
    res["clases_sin_login"] = api("GET", "/api/collections/clases/records")["totalItems"]
    b.close()

# limpieza
for e in (ADM, ALU):
    for u in api("GET", f"/api/collections/users/records?filter=email%3D%22{e}%22", t=T)["items"]:
        api("DELETE", f"/api/collections/users/records/{u['id']}", t=T)
if res.get("curso_id"): api("DELETE", f"/api/collections/cursos/records/{res['curso_id']}", t=T)
print(json.dumps(res, ensure_ascii=False, indent=1)); print("ERRORES:", errs)

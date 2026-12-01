import json, urllib.request
from playwright.sync_api import sync_playwright
B = "https://app.TU-DOMINIO.com"
SUP = open("~/secretos/sinapsis.txt", encoding="utf8").readline().strip().split(" / ")[1]
def api(m, p, b=None, t=None):
    q = urllib.request.Request(B + p, method=m, data=json.dumps(b).encode() if b is not None else None, headers={"Content-Type": "application/json", **({"Authorization": t} if t else {})})
    try:
        with urllib.request.urlopen(q) as x: return json.loads(x.read() or b"{}")
    except urllib.error.HTTPError as e: return {"_status": e.code, **json.loads(e.read() or b"{}")}
T = api("POST", "/api/collections/_superusers/auth-with-password", {"identity": "admin@sinapsis.local", "password": SUP})["token"]
ADM, ALU = "prueba-admin@sinapsis.local", "soporte@TU-DOMINIO.com"
def limpiar():
    for e in (ADM, ALU):
        for u in api("GET", f"/api/collections/users/records?filter=email%3D%22{e}%22", t=T).get("items", []): api("DELETE", f"/api/collections/users/records/{u['id']}", t=T)
    for i in api("GET", "/api/collections/invitaciones/records?filter=nombre%3D%22Prueba%20invitacion%22", t=T).get("items", []): api("DELETE", f"/api/collections/invitaciones/records/{i['id']}", t=T)
limpiar()
api("POST", "/api/collections/users/records", {"email": ADM, "password": "PruebaAdmin123", "passwordConfirm": "PruebaAdmin123", "name": "Admin Prueba", "rango": 5, "es_admin": True, "verified": True, "perfil": {"onboarding": True}}, T)
res, errs = {}, []
try:
    with sync_playwright() as p:
        b = p.chromium.launch(channel="chrome", headless=True)
        ad = b.new_context(viewport={"width": 1440, "height": 900}).new_page(); ad.on("pageerror", lambda e: errs.append("admin: " + str(e)))
        ad.goto(B); ad.fill("#li-mail", ADM); ad.fill("#li-pass", "PruebaAdmin123"); ad.click("#li-ok"); ad.wait_for_selector("text=Seguí donde quedaste")
        ad.evaluate("location.hash='admin'"); ad.wait_for_selector("[data-taba=invitaciones]"); ad.click("[data-taba=invitaciones]"); ad.wait_for_selector("#nueva-inv")
        ad.click("#nueva-inv"); ad.fill("#fi input[name=nombre]", "Prueba invitacion"); ad.click("#fi-ok"); ad.wait_for_selector("text=Copiar link")
        link = ad.inner_text("#inv-lista .codigo").strip().splitlines()[0].strip(); res["link"] = link.split("#")[0] + "#unirme/…"
        ad.screenshot(path="capturas/inv-01-admin.png")
        al = b.new_context(viewport={"width": 1440, "height": 900}).new_page(); al.on("pageerror", lambda e: errs.append("alumno: " + str(e)))
        al.goto(link); al.wait_for_selector("#un-f"); al.screenshot(path="capturas/inv-02-registro.png")
        al.fill("#un-n", "Alumna Invitada"); al.fill("#un-e", ALU); al.fill("#un-w", "+54 9 11 1111 1111"); al.fill("#un-p", "Invitada12345"); al.click("#un-ok")
        al.wait_for_selector("text=en revisión"); res["queda_pendiente"] = True; al.screenshot(path="capturas/inv-03-pendiente.png")
        res["alumno_se_autoaprueba"] = al.evaluate("""async()=>{const a=JSON.parse(localStorage.getItem('pocketbase_auth'));const r=await fetch('/api/collections/users/records/'+a.record.id,{method:'PATCH',headers:{'Content-Type':'application/json',Authorization:a.token},body:JSON.stringify({pendiente:false})});return r.status}""")
        res["alumno_ve_clases"] = al.evaluate("""async()=>{const a=JSON.parse(localStorage.getItem('pocketbase_auth'));return (await (await fetch('/api/collections/clases/records',{headers:{Authorization:a.token}})).json()).totalItems}""")
        res["link_otra_vez_mismo_mail"] = api("POST", "/api/sinapsis/unirme", {"codigo": link.split("unirme/")[1], "name": "x", "email": ALU, "password": "12345678x"}).get("motivo")
        ad.evaluate("location.hash='inicio'"); ad.evaluate("location.reload()"); ad.wait_for_selector("text=Seguí donde quedaste")
        res["badge_panel"] = ad.inner_text("[data-ir=admin]").strip().replace("\n", " ")
        ad.evaluate("location.hash='admin'"); ad.click("[data-taba=alumnos]"); ad.wait_for_selector("[data-aprobar]"); ad.screenshot(path="capturas/inv-04-por-aprobar.png")
        ad.click("[data-aprobar]"); ad.wait_for_selector("text=Aprobado"); res["aprobado"] = True
        al.click("#pe-ref"); al.wait_for_selector("#ob-nombre", timeout=15000); res["entra_tras_aprobacion"] = True
        res["rango_final"] = api("GET", f"/api/collections/users/records?filter=email%3D%22{ALU}%22", t=T)["items"][0]["rango"]
        b.close()
finally:
    limpiar()
print(json.dumps(res, ensure_ascii=False, indent=1)); print("ERRORES:", errs)

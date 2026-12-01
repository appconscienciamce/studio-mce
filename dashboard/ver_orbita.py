import json, urllib.request
from playwright.sync_api import sync_playwright
B="https://app.TU-DOMINIO.com"; SUP=open("~/secretos/sinapsis.txt",encoding="utf8").readline().strip().split(" / ")[1]
def api(m,p,b=None,t=None):
    q=urllib.request.Request(B+p,method=m,data=json.dumps(b).encode() if b is not None else None,headers={"Content-Type":"application/json",**({"Authorization":t} if t else {})})
    with urllib.request.urlopen(q) as x: return json.loads(x.read() or b"{}")
T=api("POST","/api/collections/_superusers/auth-with-password",{"identity":"admin@sinapsis.local","password":SUP})["token"]
print("clases con caracter roto:", sum("\ufffd" in json.dumps(c,ensure_ascii=False) for c in api("GET","/api/collections/clases/records?perPage=200",t=T)["items"]))
u=api("POST","/api/collections/users/records",{"email":"prueba-orbita@sinapsis.local","password":"PruebaOrbita123","passwordConfirm":"PruebaOrbita123","name":"Prueba","rango":2,"verified":True,"perfil":{"onboarding":True}},T)
try:
  with sync_playwright() as p:
    b=p.chromium.launch(channel="chrome",headless=True); pg=b.new_page(viewport={"width":1440,"height":900})
    pg.goto(B); pg.fill("#li-mail","prueba-orbita@sinapsis.local"); pg.fill("#li-pass","PruebaOrbita123"); pg.click("#li-ok")
    pg.wait_for_selector("text=Seguí donde quedaste"); pg.evaluate("location.hash='mentoria'"); pg.wait_for_selector("[data-aplicar]"); pg.wait_for_timeout(1500)
    pg.screenshot(path="capturas/mentorias.png",full_page=True)
    pg.click("[data-aplicar='Mentoría Híbrida']"); pg.wait_for_selector(".modal"); pg.wait_for_timeout(800); pg.screenshot(path="capturas/mentorias-modal.png"); b.close()
finally: api("DELETE",f"/api/collections/users/records/{u['id']}",t=T)

import json, urllib.request
from playwright.sync_api import sync_playwright
B="https://app.TU-DOMINIO.com"; SUP=open("~/secretos/sinapsis.txt",encoding="utf8").readline().strip().split(" / ")[1]
def api(m,p,b=None,t=None):
    q=urllib.request.Request(B+p,method=m,data=json.dumps(b).encode() if b is not None else None,headers={"Content-Type":"application/json",**({"Authorization":t} if t else {})})
    with urllib.request.urlopen(q) as x: return json.loads(x.read() or b"{}")
T=api("POST","/api/collections/_superusers/auth-with-password",{"identity":"admin@sinapsis.local","password":SUP})["token"]
curso=api("GET","/api/collections/cursos/records?filter=titulo%3D%22Estudio%20de%20Edici%C3%B3n%22",t=T)["items"][0]["id"]
u=api("POST","/api/collections/users/records",{"email":"prueba-clases@sinapsis.local","password":"PruebaClases123","passwordConfirm":"PruebaClases123","name":"Prueba Clases","rango":0,"cursos":[curso],"verified":True,"perfil":{"onboarding":True,"nacimiento":{"fecha":"1990-01-01","hora":"12:00","horaConocida":True,"lugar":"Buenos Aires, Argentina","lat":-34.61,"lon":-58.38,"zona":"America/Argentina/Buenos_Aires"}}},T)
res={}
try:
  with sync_playwright() as p:
    b=p.chromium.launch(channel="chrome",headless=True); pg=b.new_page(viewport={"width":1440,"height":900})
    pg.goto(B); pg.fill("#li-mail","prueba-clases@sinapsis.local"); pg.fill("#li-pass","PruebaClases123"); pg.click("#li-ok")
    pg.wait_for_selector("text=Seguí donde quedaste"); pg.screenshot(path="capturas/clases-01-inicio.png")
    pg.evaluate("location.hash='biblioteca'"); pg.wait_for_selector(f"[data-curso='{curso}']"); pg.wait_for_timeout(1500); pg.screenshot(path="capturas/clases-02-formacion.png")
    res["estudio_desbloqueado"]=pg.locator("[data-ir=estudio] .chip").count()==0
    pg.click(f"[data-curso='{curso}']"); pg.wait_for_selector("#reproductor")
    pg.wait_for_function("document.querySelector('#reproductor').readyState>=1",timeout=30000)
    res["duracion"]=pg.evaluate("Math.round(document.querySelector('#reproductor').duration)")
    pg.evaluate("document.querySelector('#reproductor').currentTime=60")
    pg.wait_for_function("document.querySelector('#reproductor').readyState>=2",timeout=30000)
    res["salto_al_minuto"]=pg.evaluate("Math.round(document.querySelector('#reproductor').currentTime)")
    res["clases_en_lista"]=pg.locator(".card [data-go^='curso/']").count()
    pg.wait_for_timeout(800); pg.screenshot(path="capturas/clases-03-reproductor.png")
    b.close()
finally:
  api("DELETE",f"/api/collections/users/records/{u['id']}",t=T)
print(res)

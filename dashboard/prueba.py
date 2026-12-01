import sys
from playwright.sync_api import sync_playwright
base = "file:///~/herramientas/dashboard-proto/index.html"
out = "~/herramientas/dashboard-proto/capturas/"
import os; os.makedirs(out, exist_ok=True)
errs=[]
with sync_playwright() as p:
    b = p.chromium.launch(channel="chrome", headless=True)
    pg = b.new_page(viewport={"width":1440,"height":900})
    pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.on("console", lambda m: m.type=="error" and errs.append(m.text))
    pg.goto(base); pg.wait_for_timeout(1200); pg.screenshot(path=out+"01-login.png")
    pg.click("#li-activar"); pg.fill("#ac-mail","alex@correo.com"); pg.fill("#ac-pass","12345678"); pg.click("#ac-ok")
    pg.fill("#ob-nombre","Alex Morales"); pg.fill("#ob-wa","+54 9 11 5555"); pg.click("text=Masculino"); pg.click("#ob-sig")
    pg.fill("#ob-fecha","1990-08-21"); pg.fill("#ob-hora","14:30"); pg.fill("#ob-lugar","Buenos"); pg.wait_for_timeout(1500)
    pg.click("#ob-sug button >> nth=0"); pg.screenshot(path=out+"02-onb.png"); pg.click("#ob-sig")
    for t in ["Marca personal","1-2 por semana","Hasta USD 1.000","Editar me lleva horas","No soy constante","Creativo"]: pg.click(f"text={t}")
    pg.screenshot(path=out+"03-onb3.png"); pg.click("#ob-sig"); pg.wait_for_timeout(4500)
    pg.screenshot(path=out+"04-carta.png", full_page=True)
    pg.click("text=Carta astral"); pg.wait_for_timeout(500); pg.screenshot(path=out+"05-astro.png", full_page=True)
    pg.click("text=Aplicado a tu contenido"); pg.wait_for_timeout(500); pg.screenshot(path=out+"06-aplicado.png", full_page=True)
    for r in ["inicio","biblioteca","estudio","orbita","mentoria","camino","insignias","perfil"]:
        pg.evaluate(f"location.hash='{r}'"); pg.wait_for_timeout(700); pg.screenshot(path=out+f"10-{r}.png", full_page=True)
    pg.select_option("#demo-sel","mentoria"); pg.wait_for_timeout(600)
    pg.evaluate("location.hash='mentoria'"); pg.wait_for_timeout(600); pg.screenshot(path=out+"20-mentoria-sol.png", full_page=True)
    pg.evaluate("location.hash='orbita'"); pg.wait_for_timeout(600); pg.screenshot(path=out+"21-orbita.png", full_page=True)
    pg.select_option("#demo-sel","comprador"); pg.wait_for_timeout(600)
    pg.evaluate("location.hash='orbita'"); pg.wait_for_timeout(600); pg.screenshot(path=out+"22-orbita-bloq.png", full_page=True)
    m = pg; m.set_viewport_size({"width":390,"height":844}); m.evaluate("location.hash='inicio'"); m.wait_for_timeout(1000); m.screenshot(path=out+"30-movil.png", full_page=False)
    print(pg.evaluate("JSON.stringify(JSON.parse(localStorage.sinapsis_v1).nacimiento)"))
    b.close()
print("ERRORES:", errs)

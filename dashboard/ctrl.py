"""Maneja la ventana de Chrome controlada (puerto 9333).
python ctrl.py <filtro-url> <accion> [arg]   acciones: goto URL | shot ARCHIVO | text | click TEXTO | clicksel SELECTOR | fill SELECTOR=VALOR | links | buttons"""
import sys
from playwright.sync_api import sync_playwright
filtro, accion = sys.argv[1], sys.argv[2]
arg = sys.argv[3] if len(sys.argv) > 3 else None
with sync_playwright() as p:
    b = p.chromium.connect_over_cdp("http://127.0.0.1:9333"); ctx = b.contexts[0]
    pg = next((x for x in ctx.pages if filtro in x.url), None)
    if pg is None: print("no hay pestaña con", filtro, [x.url for x in ctx.pages]); sys.exit(1)
    pg.bring_to_front()
    if accion == "goto": pg.goto(arg, wait_until="domcontentloaded"); pg.wait_for_timeout(4000); print(pg.url)
    elif accion == "shot": pg.wait_for_timeout(800); pg.screenshot(path=arg, timeout=60000); print(arg)
    elif accion == "text": print(pg.inner_text("body")[:6000])
    elif accion == "click": pg.get_by_text(arg, exact=False).first.click(); pg.wait_for_timeout(3000); print(pg.url)
    elif accion == "clicksel": pg.locator(arg).first.click(); pg.wait_for_timeout(3000); print(pg.url)
    elif accion == "fill": s, v = arg.split("=", 1); pg.locator(s).first.fill(v); print("ok")
    elif accion == "buttons":
        for t in pg.eval_on_selector_all("button,a[role=button],[role=tab],a", "els=>els.filter(e=>e.offsetParent).map(e=>(e.innerText||e.getAttribute('aria-label')||'').trim().slice(0,50)).filter(Boolean)"): print(t)

"""Pasa el Descargador YT de Fran (repo studio-mce, carpeta descargador-yt/app) a la identidad de Consciencia MCE,
la misma de Studio MCE (estudio-mce/tema.css): negro, Averia Serif + DM Sans + DM Mono, botón dorado,
tarjetas como ventana de Mac y el atlas como logo.

Solo cambia lo visual (ui.html), el nombre de la ventana y el ícono: la lógica de descargador.py queda de Fran
(el arreglo de seguridad lo hace Lauri en el repo). Se puede volver a correr cuando Fran actualice:
    python aplicar_mce.py <carpeta app/>
Si algo cambió y un reemplazo ya no encaja, FRENA y dice cuál.
"""
import base64
import os
import shutil
import sys

APP = os.path.abspath(sys.argv[1])
MARCA = os.path.expanduser("~/herramientas/studio-mce/estudio-mce/marca")
NOMBRE = "Descargador MCE"


def cambiar(texto, viejo, nuevo, donde):
    if nuevo in texto:
        return texto  # ya aplicado
    if texto.count(viejo) != 1:
        sys.exit(f"FRENO: en {donde} no encuentro (una sola vez): {viejo[:80]!r}")
    return texto.replace(viejo, nuevo)


atlas = base64.b64encode(open(os.path.join(MARCA, "atlas-mark.webp"), "rb").read()).decode()

CSS = """<style id="consciencia-mce">
/* ===== IDENTIDAD CONSCIENCIA MCE (la de Studio MCE, BRANDING.md §3) ===== */
:root{color-scheme:dark;
  --bg:#080808; --fg:#f5f5f3; --muted:rgba(245,245,243,.58); --faint:rgba(255,255,255,.05);
  --glass-top:rgba(26,26,26,.78); --glass-bot:rgba(14,14,14,.66);
  --edge:rgba(255,255,255,.1); --edge-low:rgba(255,255,255,.06);
  --inset:rgba(0,0,0,.45); --inset-edge:rgba(245,245,243,.1);
  --shadow:0 18px 50px rgba(0,0,0,.45);
  --acc:#c9a04a; --acc-2:#f1e2b8; --acc-ink:#1a1306; --err:#E5484D; --ok:#4ADE80;
  --btn-fill:linear-gradient(180deg,#f1e2b8 0%,#c9a04a 55%,#a07829 100%);
  --btn-edge:rgba(112,82,24,.62); --btn-halo:rgba(201,160,74,.34); --btn-glow:rgba(255,238,190,.5);
  --display:"Averia Serif Libre",Georgia,serif; --sans:"DM Sans",system-ui,"Segoe UI",sans-serif; --mono:"DM Mono",ui-monospace,Consolas,monospace;
  --lit:inset 0 1px 0 rgba(255,255,255,.08),inset 0 -1px 0 rgba(0,0,0,.6)}
body{font-family:var(--sans);color:var(--fg);font-size:14px;
  background:radial-gradient(900px 520px at 100% 0,rgba(255,255,255,.05),transparent 62%),var(--bg)}
.aura{display:none}
.glass{border-radius:12px;background:rgba(14,14,14,.58);-webkit-backdrop-filter:blur(18px);backdrop-filter:blur(18px);
  box-shadow:0 0 0 1px var(--edge),0 18px 50px rgba(0,0,0,.45),var(--lit)}
.glass::after{display:none}
/* la tarjeta principal y el pie llevan la barra de ventana con los tres puntos (firma de la marca) */
.card,footer.glass{padding-top:58px}
.card::before,footer.glass::before{content:attr(data-archivo);position:absolute;left:0;right:0;top:0;height:40px;display:flex;align-items:center;
  justify-content:center;font-family:var(--mono);font-size:12px;color:var(--muted);background:rgba(30,30,30,.6);border-bottom:1px solid var(--edge);
  border-radius:12px 12px 0 0;background-image:radial-gradient(circle at 18px 50%,#4a4a4a 5.5px,transparent 6px),
  radial-gradient(circle at 38px 50%,#4a4a4a 5.5px,transparent 6px),radial-gradient(circle at 58px 50%,#4a4a4a 5.5px,transparent 6px)}
.job{border-radius:12px}
textarea,.cutbox,.dest,.drop,.text{border-radius:10px}
.logo{width:50px;height:50px;border-radius:0;background:none;box-shadow:none}
.logo img{width:50px;height:auto;display:block}
h1{font-family:var(--display);font-weight:400;font-size:25px;letter-spacing:-.02em}
h1 i{font-style:italic}
.by{font-family:var(--mono);font-size:10px;letter-spacing:.14em;color:var(--muted);margin-top:4px}
h2{font-family:var(--mono);font-size:11px;font-weight:500;letter-spacing:.12em;text-transform:uppercase}
.nets span{font-family:var(--mono);font-size:10.5px;letter-spacing:.06em;border-radius:6px}
.go,.drop .big{background:radial-gradient(65.28% 65.28% at 50% 100%,var(--btn-glow),transparent),var(--btn-fill);color:var(--acc-ink);
  font-weight:600;border-radius:12px;box-shadow:0 0 0 1px var(--btn-edge),0 2px 6px rgba(0,0,0,.3),0 0 22px var(--btn-halo)}
.go:hover{filter:brightness(1.05)}
.sw:checked,.tabs .dot{background:var(--btn-fill)}
.bar i{background:var(--btn-fill);box-shadow:0 0 10px var(--btn-halo)}
.ghost{background:rgba(255,255,255,.04);box-shadow:inset 0 0 0 .5px var(--edge),var(--lit);border-radius:10px}
.seg,.seg .pill,select{border-radius:10px}
.job.listo .badge{color:var(--ok);background:rgba(74,222,128,.1)}
#ver{font-family:var(--mono);font-size:11px}
select option{background:#171717;color:#f5f5f3}
</style>
<link href="https://fonts.googleapis.com/css2?family=Averia+Serif+Libre:ital,wght@0,400;0,700;1,400&family=DM+Sans:opsz,wght@9..40,400;9..40,500;9..40,600&family=DM+Mono:wght@400;500&display=swap" rel="stylesheet">
"""

# ---------- ui.html ----------
ui_p = os.path.join(APP, "ui.html")
ui = open(ui_p, encoding="utf-8").read()
ui = cambiar(ui, "<title>Descargador YT</title>", f"<title>{NOMBRE} · Consciencia MCE</title>", "ui.html")
ui = cambiar(ui, "</style></head>", "</style>\n" + CSS + "</head>", "ui.html")
if 'alt="Consciencia MCE"' not in ui:
    i = ui.find('<div class="logo"><svg viewBox="0 0 24 24"')
    j = ui.find("</svg></div>", i)
    if i < 0 or j < 0:
        sys.exit("FRENO: no encuentro el logo en ui.html")
    ui = ui[:i] + f'<div class="logo"><img alt="Consciencia MCE" src="data:image/webp;base64,{atlas}"></div>' + ui[j + len("</svg></div>"):]
ui = cambiar(ui, "<h1>Descargador</h1>", '<h1>Descargador <i>MCE</i></h1><div class="by">CONSCIENCIA MCE</div>', "ui.html")
ui = cambiar(ui, '<section class="glass card">\n <textarea', '<section class="glass card" data-archivo="descargar.app">\n <textarea', "ui.html")
ui = cambiar(ui, '<section class="glass card">\n <button class="drop"', '<section class="glass card" data-archivo="transcribir.app">\n <button class="drop"', "ui.html")
ui = cambiar(ui, '<footer class="glass">', '<footer class="glass" data-archivo="ajustes">', "ui.html")
open(ui_p, "w", encoding="utf-8").write(ui)

# ---------- descargador.py: solo el nombre de la ventana ----------
py_p = os.path.join(APP, "descargador.py")
py = open(py_p, encoding="utf-8").read()
py = cambiar(py, 'webview.create_window("Descargador YT", url,', f'webview.create_window("{NOMBRE}", url,', "descargador.py")
open(py_p, "w", encoding="utf-8").write(py)
compile(py, py_p, "exec")

for src, dst in (("icono.ico", "icono.ico"), ("icono-512.png", "icono.png")):
    shutil.copyfile(os.path.join(MARCA, src), os.path.join(APP, dst))
print("Listo: identidad Consciencia MCE aplicada en", APP)

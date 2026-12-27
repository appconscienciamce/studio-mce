"""Estilos animados (HyperFrames): instalar, verificar y probar, sin bajar nada durante un render.

Uso (lo corre el instalador de un comando, con Node 22 fijado en el PATH):
  python animados.py instalar    npm ci del paquete fijado (package-lock.json, sin scripts), el navegador fijado de
                                 HyperFrames (chrome-headless-shell, comparado con el sha256 de su plataforma en
                                 pins.py; si no coincide falla cerrado y no se prende nada) y un render de prueba
                                 sin red. Si el render sale bien, prende enable_hyperframes en esta compu.
  python animados.py verificar   el navegador sigue siendo el archivo fijado en pins.py
  python animados.py probar      solo el render de prueba

Durante un render del editor (studio_home.hyperframes_env) el navegador viene de la ruta anotada acá
(HYPERFRAMES_BROWSER_PATH), sin telemetría, sin chequeo de versiones y sin habilidades extra: nada sale a internet.
"""
import hashlib
import json
import os
import platform
import shutil
import subprocess
import sys
import tempfile

AQUI = os.path.dirname(os.path.abspath(__file__))
for cand in (os.path.join(AQUI, "..", "..", "..", "studio_home.py"), os.path.join(AQUI, "..", "..", "editor", "studio_home.py")):
    if os.path.exists(cand):
        sys.path.insert(0, os.path.dirname(os.path.abspath(cand)))
        break
import studio_home as SH  # noqa: E402
sys.path.insert(0, AQUI)
from pins import CHROME_HS, CHROME_HS_VER  # noqa: E402

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")


def _sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def navegador_fijado():
    """sha256 esperado del navegador en esta compu, o None si la plataforma no tiene uno fijado."""
    return CHROME_HS.get((platform.system(), platform.machine()))


def comprobar_navegador(path):
    """Falla cerrado: el ejecutable tiene que ser el chrome-headless-shell fijado para esta plataforma."""
    want = navegador_fijado()
    if not want:
        sys.exit(f"FALLO: no hay navegador fijado para {platform.system()} {platform.machine()}; "
                 "los estilos animados quedan apagados en esta compu.")
    if CHROME_HS_VER not in path.replace("\\", "/"):
        sys.exit(f"FALLO: HyperFrames no dejó la versión fijada del navegador ({CHROME_HS_VER}).")
    got = _sha(path)
    if got != want:
        sys.exit(f"FALLO: el navegador de HyperFrames no coincide con su sha256 fijado (esperado {want}, "
                 f"salió {got}). No se usa y los estilos animados quedan apagados.")
    return got


def _run(cmd, env, cwd=None, timeout=1800):
    r = subprocess.run(cmd, env=env, cwd=cwd, capture_output=True, text=True, timeout=timeout)
    if r.returncode:
        sys.exit(f"FALLO: {os.path.basename(str(cmd[0]))} {' '.join(map(str, cmd[1:3]))}\n{(r.stdout or '')[-800:]}{(r.stderr or '')[-1500:]}")
    return r.stdout


def instalar():
    node = shutil.which("node")
    npm = shutil.which("npm") or shutil.which("npm.cmd")
    if not node or not npm:
        sys.exit("Falta Node 22 (lo pone el instalador de Studio).")
    env = SH.hyperframes_env(with_browser=False)
    print("==> HyperFrames con las versiones del lockfile (npm ci, sin scripts)", flush=True)
    _run([npm, "ci", "--ignore-scripts", "--no-audit", "--no-fund", "--prefix", str(SH.PAQUETE)], env)
    print(f"==> Navegador fijado de HyperFrames ({CHROME_HS_VER}, se compara con su sha256)", flush=True)
    if not navegador_fijado():
        comprobar_navegador("")       # unsupported platform: stop before downloading anything
    hf = SH.hyperframes_cmd()
    _run([*hf, "browser", "ensure"], env)
    path = _run([*hf, "browser", "path"], env).strip().splitlines()[-1].strip()
    if not os.path.isfile(path):
        sys.exit("FALLO: HyperFrames no dejó el navegador donde dijo.")
    sha = comprobar_navegador(path)
    SH.HYPERFRAMES_STATE.parent.mkdir(parents=True, exist_ok=True)
    SH.HYPERFRAMES_STATE.write_text(json.dumps({"browser": path, "sha256": sha,
                                                "node": _run([node, "--version"], env).strip()}, indent=1),
                                    encoding="utf-8")
    probar()


def verificar():
    st = SH.hyperframes_state()
    if not st:
        sys.exit("estilos animados no instalados")
    if st["sha256"] != navegador_fijado():
        sys.exit("FALLO: el navegador anotado no es el fijado en pins.py; volvé a correr animados.py instalar")
    if _sha(st["browser"]) != st["sha256"]:
        sys.exit("FALLO: el navegador de HyperFrames cambió desde la instalación")
    print("ok")


def probar():
    """2 s de una composición con texto y GSAP local: si renderiza sin red, el estilo queda prendido."""
    env = SH.hyperframes_env()
    with tempfile.TemporaryDirectory(prefix="studio-hf-") as tmp:
        SH.copy_gsap(tmp)
        SH.copy_fonts(tmp)
        with open(os.path.join(tmp, "index.html"), "w", encoding="utf-8") as f:
            f.write("""<!doctype html>
<html><head><meta charset="utf-8"><link rel="stylesheet" href="fuentes.css"><script src="gsap.min.js"></script></head>
<body style="margin:0;background:#0b0b0d">
<div id="root" data-composition-id="main" data-start="0" data-duration="2" data-width="540" data-height="960">
  <div id="t" style="position:absolute;top:400px;width:100%;text-align:center;color:#ede6d8;font:700 64px Inter">Studio</div>
</div>
<script>
const tl = gsap.timeline({ paused: true });
tl.fromTo("#t", {opacity: 0, y: 30}, {opacity: 1, y: 0, duration: 0.6}, 0);
window.__timelines["main"] = tl;
</script>
</body></html>""")
        out = os.path.join(tmp, "prueba.mp4")
        print("==> Render de prueba de los estilos animados", flush=True)
        _run([*SH.hyperframes_cmd(), "render", tmp, "-o", out, "--quality", "draft", "--workers", "1"], env, timeout=600)
        if not os.path.isfile(out) or os.path.getsize(out) < 1000:
            sys.exit("FALLO: el render de prueba no dejó un video")
    SH.update_config(lambda c: (c.__setitem__("enable_hyperframes", True), True)[1])
    print("estilos animados OK: quedan prendidos en esta compu")


if __name__ == "__main__":
    {"instalar": instalar, "verificar": verificar, "probar": probar}.get(sys.argv[1] if len(sys.argv) > 1 else "",
                                                                         lambda: sys.exit(__doc__))()

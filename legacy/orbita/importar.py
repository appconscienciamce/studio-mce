"""Importa a ÓRBITA la cuenta y los reels de import/datos.json (portadas en import/portadas/). Idempotente por (cuenta, numero)."""
import json, os, subprocess
import requests
from orbita import Base, PB, log

AQUI = os.path.dirname(os.path.abspath(__file__))
D = json.load(open(os.path.join(AQUI, "import", "datos.json"), encoding="utf-8"))
b = Base()

c = D["cuenta"]
ex = b.lista("orbita_cuentas", f'clave="{c["clave"]}"')
if ex:
    b.cambiar("orbita_cuentas", ex[0]["id"], c)
else:
    requests.post(f"{PB}/api/collections/orbita_cuentas/records", headers=b.h, json=c, timeout=20).raise_for_status()
log("cuenta", c["clave"])

ya = {int(p["numero"]) for p in b.lista("orbita_piezas", f'cuenta="{c["clave"]}"') if p.get("numero") is not None}
n = 0
for p in D["piezas"]:
    if p["numero"] in ya:
        continue
    if not os.path.exists(p["video_ruta"]):
        log("FALTA video", p["numero"]); continue
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p["video_ruta"]],
                               capture_output=True, text=True).stdout.strip() or 0)
    datos = {"cuenta": c["clave"], "numero": p["numero"], "titulo": p["titulo"], "pie": p["pie"],
             "video_ruta": p["video_ruta"], "duracion": round(dur, 2), "estado": "esperando", "intentos": 0}
    with open(os.path.join(AQUI, "import", "portadas", p["portada"]), "rb") as f:
        r = requests.post(f"{PB}/api/collections/orbita_piezas/records", headers=b.h,
                          data={k: str(v) for k, v in datos.items()}, files={"portada": (p["portada"], f, "image/jpeg")}, timeout=60)
    r.raise_for_status()
    n += 1
log("importados", n)

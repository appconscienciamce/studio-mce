"""Genera imagenes y musica con IA usando la llave de APIMART DEL ALUMNO (solo edicion COMPLETA).
Uso:
  python generar.py llave <LLAVE>                                    -> guarda la llave (una sola vez, queda en esta compu)
  python generar.py saldo                                            -> prueba la llave
  python generar.py imagenes <carpeta> <pedidos.json> [--estilo E1]  -> {"01-nombre": "descripcion en ingles", ...} -> <carpeta>/imagenes/*.png
  python generar.py musica <carpeta> "<descripcion en ingles>"       -> <carpeta>/musica-1.mp3 y musica-2.mp3
  python generar.py gasto <carpeta>                                  -> cuanto lleva gastado ese video
Tope por video: USD 0,60 (cambiar con --tope 1.0). Si el pedido se pasa del tope, NO genera y avisa.
La llave se guarda en ~/.estudio-edicion/apimart.txt y nunca sale de esta computadora (solo va a APIMART)."""
import concurrent.futures as cf
import json
import os
import sys
import time
import urllib.error
import urllib.request

BASE = os.environ.get("APIMART_BASE_URL", "https://api.apimart.ai/v1").rstrip("/")
CFG = os.path.join(os.path.expanduser("~"), ".estudio-edicion")
LLAVE_F = os.path.join(CFG, "apimart.txt")
TOPE = float(sys.argv[sys.argv.index("--tope") + 1]) if "--tope" in sys.argv else 0.60
# costo estimado ANTES de pedir (para el tope); el real lo informa APIMART y se anota
EST_IMAGEN, EST_MUSICA = 0.012, 0.06
ESTILOS = {
    "E1": " Cinematic vertical photograph, mystical and elegant, deep shadows, warm gold and deep violet palette, volumetric light,"
          " subtle film grain, ultra detailed, no text, no letters, no logos, no watermark.",
    "neutro": " Cinematic vertical photograph, natural light, realistic, ultra detailed, no text, no letters, no logos, no watermark.",
}


def llave():
    k = os.environ.get("APIMART_API_KEY") or (open(LLAVE_F).read().strip() if os.path.exists(LLAVE_F) else "")
    if not k:
        sys.exit("Falta la llave de APIMART. Guardala con: python generar.py llave <LLAVE>")
    return k


def pedir(metodo, path, cuerpo=None, intentos=3):
    for i in range(intentos):
        req = urllib.request.Request(f"{BASE}{path}", method=metodo,
                                     data=json.dumps(cuerpo).encode() if cuerpo is not None else None,
                                     headers={"Authorization": f"Bearer {llave()}", "Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                return json.loads(r.read())
        except urllib.error.HTTPError as e:
            txt = e.read().decode(errors="ignore")[:300]
            if e.code == 401:
                sys.exit("APIMART rechazo la llave (401). Revisala en apimart.ai -> API Keys y guardala de nuevo.")
            if e.code == 402 or "insufficient" in txt.lower() or "balance" in txt.lower():
                sys.exit("APIMART: saldo insuficiente. Carga saldo en apimart.ai y volve a intentar.")
            if e.code < 500 or i == intentos - 1:
                sys.exit(f"APIMART {path} {e.code}: {txt}")
        except (urllib.error.URLError, TimeoutError):
            if i == intentos - 1:
                raise
        time.sleep(2 * 3 ** i)


def esperar(tid, limite=600, cada=5):
    fin = time.time() + limite
    while time.time() < fin:
        j = pedir("GET", f"/tasks/{tid}")
        d = j.get("data", j)
        s = str(d.get("status") or d.get("state") or "").lower()
        if s in ("completed", "succeeded", "success", "done"):
            return d
        if s in ("failed", "error", "canceled", "cancelled"):
            raise RuntimeError(f"la tarea fallo: {json.dumps(d)[:300]}")
        time.sleep(cada)
    raise RuntimeError("se agoto el tiempo de espera")


def task_id(j):
    d = j.get("data")
    return (d[0] if isinstance(d, list) else d or {}).get("task_id") or j.get("task_id")


def bajar(url, destino):
    with urllib.request.urlopen(url, timeout=120) as r, open(destino, "wb") as f:
        f.write(r.read())


def gastos(carpeta):
    f = os.path.join(carpeta, "costos.json")
    return json.load(open(f, encoding="utf-8")) if os.path.exists(f) else []


def anotar(carpeta, fila):
    g = gastos(carpeta) + [fila]
    json.dump(g, open(os.path.join(carpeta, "costos.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)


def total(carpeta):
    return round(sum(x.get("usd", 0) for x in gastos(carpeta)), 4)


def control_tope(carpeta, estimado):
    if total(carpeta) + estimado > TOPE:
        sys.exit(f"FRENO DE GASTO: este video lleva USD {total(carpeta):.2f} y el pedido costaria ~USD {estimado:.2f}; "
                 f"el tope es USD {TOPE:.2f}. Preguntale al alumno si quiere subirlo (--tope).")


def imagen(nombre, prompt, carpeta):
    t = time.time()
    tid = task_id(pedir("POST", "/images/generations", {"model": os.environ.get("APIMART_IMAGE_MODEL", "gpt-image-2"),
                                                        "prompt": prompt, "size": "1024x1536", "output_format": "png"}))
    d = esperar(tid, limite=300, cada=4)
    url = (((d.get("result") or {}).get("images") or [{}])[0].get("url") or [None])[0]
    if not url:
        raise RuntimeError(f"imagen sin url: {json.dumps(d)[:200]}")
    bajar(url, os.path.join(carpeta, "imagenes", f"{nombre}.png"))
    return {"que": f"imagen {nombre}", "usd": float(d.get("cost") or 0), "seg": round(time.time() - t)}


cmd = sys.argv[1] if len(sys.argv) > 1 else ""
if cmd == "llave":
    os.makedirs(CFG, exist_ok=True)
    open(LLAVE_F, "w").write(sys.argv[2].strip())
    try:
        os.chmod(LLAVE_F, 0o600)
    except OSError:
        pass
    print("Llave de APIMART guardada en esta computadora. Ya podes usar la edicion COMPLETA.")
elif cmd == "saldo":
    try:
        pedir("GET", "/tasks/prueba-de-llave", intentos=1)
    except SystemExit as e:
        msg = str(e)
        if "401" in msg or "saldo" in msg:
            sys.exit(msg)
    print("La llave de APIMART responde bien.")
elif cmd == "imagenes":
    carpeta, pedidos = sys.argv[2], json.load(open(sys.argv[3], encoding="utf-8"))
    est = ESTILOS[sys.argv[sys.argv.index("--estilo") + 1]] if "--estilo" in sys.argv else ESTILOS["E1"]
    os.makedirs(os.path.join(carpeta, "imagenes"), exist_ok=True)
    faltan = {k: v for k, v in pedidos.items() if not os.path.exists(os.path.join(carpeta, "imagenes", f"{k}.png"))}
    control_tope(carpeta, EST_IMAGEN * len(faltan))
    with cf.ThreadPoolExecutor(4) as ex:
        futs = {ex.submit(imagen, k, v + est, carpeta): k for k, v in faltan.items()}
        for fu in cf.as_completed(futs):
            try:
                r = fu.result(); anotar(carpeta, r); print(f"ok {futs[fu]}  USD {r['usd']:.3f}")
            except Exception as e:
                print(f"FALLO {futs[fu]}: {e}")
    print(f"gasto de este video: USD {total(carpeta):.3f}")
elif cmd == "musica":
    carpeta, desc = sys.argv[2], sys.argv[3]
    control_tope(carpeta, EST_MUSICA)
    t = time.time()
    tid = task_id(pedir("POST", "/music/generations", {"model": "suno", "version": os.environ.get("APIMART_MUSIC_VERSION", "v6"),
                                                       "custom": False, "instrumental": True, "prompt": desc}))
    d = esperar(tid, limite=600, cada=8)
    pistas = (d.get("result") or {}).get("music") or []
    for i, p in enumerate(pistas):
        bajar(p["audio_url"], os.path.join(carpeta, f"musica-{i + 1}.mp3"))
    anotar(carpeta, {"que": "musica", "usd": float(d.get("cost") or 0), "seg": round(time.time() - t)})
    print(f"ok {len(pistas)} pistas: musica-1.mp3 ... · gasto de este video: USD {total(carpeta):.3f}")
elif cmd == "gasto":
    for x in gastos(sys.argv[2]):
        print(f"  {x['que']:<30} USD {x['usd']:.3f}")
    print(f"TOTAL de este video: USD {total(sys.argv[2]):.3f}")
else:
    sys.exit(__doc__)

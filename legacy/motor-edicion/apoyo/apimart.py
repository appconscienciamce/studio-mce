"""Cliente mínimo de ApiMart para el método 6C: manda un video, espera y lo baja.

  python apimart.py --prompt-file p.txt --salida clip.mp4 [--imagen URL_o_ruta] [--modelo gemini-omni-1.1-flash-ext]
                    [--duracion 6] [--resolucion 1080p] [--aspecto 9:16] [--modo frame]

La clave sale de APIMART_KEY (en ~/herramientas/.env o en el entorno) o de ~/.config/apimart/key. Cada pedido queda anotado en registro-apimart.jsonl (al lado de la salida)
para no volver a pagar lo ya bajado si la corrida se corta.
"""
import argparse
import base64
import subprocess
import uuid
import json
import mimetypes
import os
import sys
import time
import urllib.error
import urllib.request

BASE = "https://api.apimart.ai/v1"
KEY_RUTA = os.path.expanduser("~/.config/apimart/key")
ENV_RUTA = os.path.join(os.path.expanduser("~"), "herramientas", ".env")


def _leer_clave():
    if os.environ.get("APIMART_KEY"):
        return os.environ["APIMART_KEY"].strip()
    if os.path.exists(ENV_RUTA):
        for linea in open(ENV_RUTA, encoding="utf-8", errors="ignore"):
            if linea.strip().startswith("APIMART_KEY="):
                v = linea.split("=", 1)[1].strip().strip('"\'')
                if v:
                    return v
    return open(KEY_RUTA).read().strip() if os.path.exists(KEY_RUTA) else None


KEY = _leer_clave()


def _clave():
    if not KEY:
        sys.exit(f"Falta la clave de ApiMart: completá APIMART_KEY= en {ENV_RUTA} (nunca la pegues en el chat)")
    return KEY


def pedir(metodo, ruta, cuerpo=None):
    req = urllib.request.Request(BASE + ruta, method=metodo,
                                 data=json.dumps(cuerpo).encode() if cuerpo is not None else None,
                                 headers={"Authorization": f"Bearer {_clave()}", "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            return json.loads(r.read().decode())
    except urllib.error.HTTPError as e:
        return {"error": {"http": e.code, "cuerpo": e.read().decode()[:600]}}


def subir_imagen(ruta):
    """Depósito propio de ApiMart (doc oficial: POST /v1/uploads/images; la URL dura 72 h). Base64 ya no se acepta."""
    # multipart a mano (sin curl: igual en Windows y en Mac)
    borde = uuid.uuid4().hex
    tipo = mimetypes.guess_type(ruta)[0] or "image/jpeg"
    cuerpo = (f"--{borde}\r\nContent-Disposition: form-data; name=\"file\"; filename=\"{os.path.basename(ruta)}\"\r\n"
              f"Content-Type: {tipo}\r\n\r\n").encode() + open(ruta, "rb").read() + f"\r\n--{borde}--\r\n".encode()
    req = urllib.request.Request(BASE + "/uploads/images", data=cuerpo, method="POST",
                                 headers={"Authorization": f"Bearer {_clave()}",
                                          "Content-Type": f"multipart/form-data; boundary={borde}"})
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            texto = r.read().decode()
        url = json.loads(texto)["url"]
    except Exception as e:
        raise RuntimeError(f"subida a ApiMart falló: {str(e)[:300]}")
    return url


def imagen_a_url(x):
    if not x or x.startswith("http"):
        return x
    return subir_imagen(x)


def generar(prompt, salida, imagen=None, modelo="gemini-omni-1.1-flash-ext", duracion=6,
            resolucion="1080p", aspecto="9:16", modo="frame", espera=900):
    cuerpo = {"model": modelo, "prompt": prompt, "duration": duracion, "resolution": resolucion,
              "aspect_ratio": aspecto}
    if imagen:
        cuerpo["image_urls"] = [imagen_a_url(imagen)]
        cuerpo["generation_type"] = modo
    r = pedir("POST", "/videos/generations", cuerpo)
    reg = os.path.join(os.path.dirname(os.path.abspath(salida)), "registro-apimart.jsonl")
    if "error" in r or not r.get("data"):
        return {"estado": "rechazado", "respuesta": r}
    tid = r["data"][0]["task_id"]
    with open(reg, "a") as f:
        f.write(json.dumps({"salida": salida, "task": tid, "t": time.time(), "prompt": prompt[:400]}) + "\n")
    time.sleep(8)
    fin = time.time() + espera
    while time.time() < fin:
        t = pedir("GET", f"/tasks/{tid}")
        d = t.get("data") or {}
        if d.get("status") == "completed":
            url = d["result"]["videos"][0]["url"]
            url = url[0] if isinstance(url, list) else url
            urllib.request.urlretrieve(url, salida)
            return {"estado": "ok", "task": tid, "costo_usd": d.get("cost"), "creditos": d.get("credits_cost"),
                    "segundos": d.get("actual_time"), "salida": salida}
        if d.get("status") in ("failed", "cancelled"):
            return {"estado": d.get("status"), "task": tid, "error": d.get("error"), "costo_usd": d.get("cost")}
        time.sleep(8)
    return {"estado": "timeout", "task": tid}


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--prompt-file", required=True)
    p.add_argument("--salida", required=True)
    p.add_argument("--imagen")
    p.add_argument("--modelo", default="gemini-omni-1.1-flash-ext")
    p.add_argument("--duracion", type=int, default=6)
    p.add_argument("--resolucion", default="1080p")
    p.add_argument("--aspecto", default="9:16")
    p.add_argument("--modo", default="frame")
    a = p.parse_args()
    print(json.dumps(generar(open(a.prompt_file).read().strip(), a.salida, a.imagen, a.modelo, a.duracion,
                             a.resolucion, a.aspecto, a.modo), ensure_ascii=False))

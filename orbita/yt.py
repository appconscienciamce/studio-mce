#!/usr/bin/env python3
"""ORBITA · YouTube (2026-11-25). Sube Shorts y videos largos con la YouTube Data API v3.

Llaves en /opt/orbita/.env: YT_CLIENT_ID, YT_CLIENT_SECRET, YT_CONECTAR_KEY (clave del enlace de conexion).
Permisos de cada canal (refresh token) en /opt/orbita/yt_tokens.json (600), por clave de cuenta. Nada se imprime.

Conectar un canal (una vez):  https://orbita.sinapsiscreators.com/youtube/conectar?cuenta=<clave>&k=<YT_CONECTAR_KEY>
Servidor de conexion:         python3 yt.py servir   (systemd orbita-yt, 127.0.0.1:8797, Caddy /youtube/*)
Ver un canal conectado:       python3 yt.py canal <clave>   |   python3 yt.py conectados
"""
import hashlib, hmac, html, json, os, sys, time, urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import requests

AQUI = os.path.dirname(os.path.abspath(__file__))
ENV = dict(l.strip().split("=", 1) for l in open(os.path.join(AQUI, ".env")) if "=" in l and not l.startswith("#"))
TOKENS = os.path.join(AQUI, "yt_tokens.json")
VUELTA = "https://orbita.sinapsiscreators.com/youtube/vuelta"
SCOPES = "https://www.googleapis.com/auth/youtube.upload https://www.googleapis.com/auth/youtube.readonly"
API = "https://www.googleapis.com/youtube/v3"
TROZO = 32 * 1024 * 1024  # subida por partes (multiplo de 256 KiB), sirve para videos largos


def _leer():
    return json.load(open(TOKENS)) if os.path.exists(TOKENS) else {}


def _guardar(d):
    tmp = TOKENS + ".tmp"
    with open(os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600), "w") as f:
        json.dump(d, f, indent=1)
    os.replace(tmp, TOKENS)


def conectado(clave):
    return clave in _leer()


def _acceso(clave):
    t = _leer().get(clave)
    if not t:
        raise RuntimeError(f"El canal de YouTube de {clave} no esta conectado")
    if t.get("acceso") and t.get("vence", 0) > time.time() + 120:
        return t["acceso"]
    r = requests.post("https://oauth2.googleapis.com/token", data={
        "client_id": ENV["YT_CLIENT_ID"], "client_secret": ENV["YT_CLIENT_SECRET"],
        "refresh_token": t["refresh"], "grant_type": "refresh_token"}, timeout=30)
    j = r.json()
    if "access_token" not in j:
        raise RuntimeError(f"YouTube: no pude renovar el permiso de {clave} ({j.get('error')}: {j.get('error_description', '')}). Volver a conectar el canal.")
    d = _leer()
    d[clave].update(acceso=j["access_token"], vence=time.time() + int(j.get("expires_in", 3600)))
    _guardar(d)
    return j["access_token"]


def _err(r):
    try:
        e = r.json().get("error", {})
        m = e.get("message") or r.text[:300]
        razon = ((e.get("errors") or [{}])[0]).get("reason", "")
    except Exception:
        m, razon = r.text[:300], ""
    return f"YouTube {r.status_code} {razon}: {m}"


def subir(clave, ruta, titulo, descripcion, privacidad="public", categoria="27", etiquetas=None):
    """Sube el video y devuelve su id. Vertical y <=3 min: YouTube lo toma como Short solo."""
    tok = _acceso(clave)
    meta = {"snippet": {"title": (titulo or "Video")[:100], "description": (descripcion or "")[:4900],
                        "categoryId": categoria, **({"tags": etiquetas} if etiquetas else {})},
            "status": {"privacyStatus": privacidad, "selfDeclaredMadeForKids": False}}
    tam = os.path.getsize(ruta)
    r = requests.post("https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status",
                      headers={"Authorization": f"Bearer {tok}", "Content-Type": "application/json; charset=UTF-8",
                               "X-Upload-Content-Length": str(tam), "X-Upload-Content-Type": "video/mp4"},
                      data=json.dumps(meta), timeout=60)
    if r.status_code >= 400:
        raise RuntimeError(_err(r))
    destino = r.headers["Location"]
    hecho = 0
    with open(ruta, "rb") as f:
        while hecho < tam:
            f.seek(hecho)
            trozo = f.read(TROZO)
            fin = hecho + len(trozo) - 1
            for intento in range(5):
                try:
                    r = requests.put(destino, headers={"Authorization": f"Bearer {_acceso(clave)}",
                                                       "Content-Range": f"bytes {hecho}-{fin}/{tam}"}, data=trozo, timeout=600)
                    break
                except requests.RequestException:
                    time.sleep(5 * (intento + 1))
            else:
                raise RuntimeError("YouTube: la subida se corto 5 veces seguidas")
            if r.status_code in (200, 201):
                return r.json()["id"]
            if r.status_code == 308:
                rango = r.headers.get("Range")
                hecho = int(rango.split("-")[1]) + 1 if rango else 0
                continue
            raise RuntimeError(_err(r))
    raise RuntimeError("YouTube: termino la subida sin devolver el video")


def canal(clave):
    r = requests.get(f"{API}/channels", params={"part": "snippet,statistics", "mine": "true"},
                     headers={"Authorization": f"Bearer {_acceso(clave)}"}, timeout=30)
    if r.status_code >= 400:
        raise RuntimeError(_err(r))
    it = (r.json().get("items") or [{}])[0]
    return {"id": it.get("id"), "titulo": it.get("snippet", {}).get("title"),
            "suscriptores": it.get("statistics", {}).get("subscriberCount")}


# -- Conexion de un canal (OAuth web) ---------------------------------------
def _firma(clave):
    return hmac.new(ENV["YT_CONECTAR_KEY"].encode(), clave.encode(), hashlib.sha256).hexdigest()[:32]


PAGINA = """<!doctype html><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1">
<title>ORBITA - YouTube</title><body style="font-family:system-ui;background:#0b0b10;color:#eee;display:grid;place-items:center;min-height:90vh">
<div style="max-width:440px;text-align:center"><h2>{t}</h2><p style="color:#aaa">{m}</p></div></body>"""


class Manejador(BaseHTTPRequestHandler):
    def _resp(self, cod, cuerpo=None, ubic=None):
        self.send_response(cod)
        if ubic:
            self.send_header("Location", ubic)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        if cuerpo:
            self.wfile.write(cuerpo.encode())

    def do_GET(self):
        u = urllib.parse.urlparse(self.path)
        q = dict(urllib.parse.parse_qsl(u.query))
        if u.path == "/youtube/conectar":
            clave = q.get("cuenta", "")
            if not clave or not hmac.compare_digest(q.get("k", ""), ENV.get("YT_CONECTAR_KEY", "")):
                return self._resp(403, PAGINA.format(t="Enlace no valido", m="Pedi un enlace nuevo."))
            params = {"client_id": ENV["YT_CLIENT_ID"], "redirect_uri": VUELTA, "response_type": "code", "scope": SCOPES,
                      "access_type": "offline", "prompt": "consent select_account", "include_granted_scopes": "true",
                      "state": f"{clave}.{_firma(clave)}"}
            return self._resp(302, ubic="https://accounts.google.com/o/oauth2/v2/auth?" + urllib.parse.urlencode(params))
        if u.path == "/youtube/vuelta":
            clave, _, firma = q.get("state", "").rpartition(".")
            if not clave or not hmac.compare_digest(firma, _firma(clave)):
                return self._resp(403, PAGINA.format(t="Enlace no valido", m="Volve a abrir el enlace de conexion."))
            if "code" not in q:
                return self._resp(400, PAGINA.format(t="No se conecto", m=html.escape(q.get("error", "Se cancelo el permiso."))))
            r = requests.post("https://oauth2.googleapis.com/token", data={
                "code": q["code"], "client_id": ENV["YT_CLIENT_ID"], "client_secret": ENV["YT_CLIENT_SECRET"],
                "redirect_uri": VUELTA, "grant_type": "authorization_code"}, timeout=30).json()
            if "refresh_token" not in r:
                msg = str(r.get("error_description") or r.get("error") or "Google no devolvio el permiso permanente.")
                return self._resp(400, PAGINA.format(t="No se conecto", m=html.escape(msg)))
            d = _leer()
            d[clave] = {"refresh": r["refresh_token"], "acceso": r["access_token"],
                        "vence": time.time() + int(r.get("expires_in", 3600)), "conectado": time.strftime("%Y-%m-%d %H:%M")}
            _guardar(d)
            try:
                c = canal(clave)
                d = _leer(); d[clave]["canal"] = c; _guardar(d)
                nombre = html.escape(c.get("titulo") or "tu canal")
            except Exception as e:
                nombre = "el canal (no pude leer el nombre: " + html.escape(str(e)[:120]) + ")"
            return self._resp(200, PAGINA.format(t="YouTube conectado", m=f"ORBITA ya puede publicar en <b>{nombre}</b>. Podes cerrar esta pestana."))
        self._resp(404, PAGINA.format(t="No encontrado", m=""))

    def log_message(self, *a):
        pass


if __name__ == "__main__":
    accion = sys.argv[1] if len(sys.argv) > 1 else ""
    if accion == "servir":
        ThreadingHTTPServer(("127.0.0.1", 8797), Manejador).serve_forever()
    elif accion == "canal":
        print(canal(sys.argv[2]))
    elif accion == "conectados":
        for k, v in _leer().items():
            print(k, v.get("canal", {}).get("titulo"), v.get("conectado"))
    else:
        print(__doc__)

#!/usr/bin/env python3
"""ÓRBITA · motor de publicación de SINAPSIS (código propio, 2026-11-22).

Uso (en el VPS):
  python3 orbita.py publicar          una pasada: programa lo aprobado y publica lo que toca (systemd cada 10 min)
  python3 orbita.py numeros           lee vistas/likes de lo publicado (una vez al día)
  python3 orbita.py estado            resumen de la cola
  python3 orbita.py probar <id>       publica YA esa pieza (debe estar aprobada); para la prueba inicial

Datos en PocketBase (colecciones orbita_cuentas y orbita_piezas). Llaves en /opt/orbita/.env:
  PB_EMAIL, PB_PASS (superusuario) y TOKEN_<CLAVE> (llave de página de cada cuenta). Nada se imprime.
Estados: esperando → aprobado → programado → publicando → publicado (o fallido tras 3 intentos).
"""
import json, os, sys, time, datetime as dt, subprocess, fcntl
from zoneinfo import ZoneInfo
import requests

AQUI = os.path.dirname(os.path.abspath(__file__))
ENV = dict(l.strip().split("=", 1) for l in open(os.path.join(AQUI, ".env")) if "=" in l and not l.startswith("#"))
PB = "http://127.0.0.1:8790"
PUBLICO = "https://app.TU-DOMINIO.com"
GRAPH_V = "v23.0"
GRAPH = f"https://graph.facebook.com/{GRAPH_V}"
MAX_INTENTOS = 3
FB_MAX_SEG = 90  # los reels de página aceptan 3-90 s


def log(*a):
    print(dt.datetime.now().strftime("%Y-%m-%d %H:%M:%S"), *a, flush=True)


# ── PocketBase ─────────────────────────────────────────────────────────────
class Base:
    def __init__(self):
        r = requests.post(f"{PB}/api/collections/_superusers/auth-with-password",
                          json={"identity": ENV["PB_EMAIL"], "password": ENV["PB_PASS"]}, timeout=20)
        r.raise_for_status()
        self.h = {"Authorization": r.json()["token"]}

    def lista(self, col, filtro="", orden="", n=500):
        r = requests.get(f"{PB}/api/collections/{col}/records", headers=self.h,
                         params={"filter": filtro, "sort": orden, "perPage": n}, timeout=30)
        r.raise_for_status()
        return r.json()["items"]

    def uno(self, col, rid):
        r = requests.get(f"{PB}/api/collections/{col}/records/{rid}", headers=self.h, timeout=20)
        r.raise_for_status()
        return r.json()

    def cambiar(self, col, rid, datos):
        r = requests.patch(f"{PB}/api/collections/{col}/records/{rid}", headers=self.h, json=datos, timeout=30)
        r.raise_for_status()
        return r.json()


def url_portada(p):
    if not p.get("portada"):
        return None
    return f"{PUBLICO}/api/files/{p['collectionId']}/{p['id']}/{p['portada']}"


def token(cuenta):
    t = ENV.get("TOKEN_" + cuenta["clave"].upper().replace(".", "_"))
    if not t:
        raise RuntimeError(f"Falta la llave de @{cuenta['usuario']} en .env")
    return t


# ── Meta ───────────────────────────────────────────────────────────────────
def meta(metodo, ruta, tok, **params):
    params["access_token"] = tok
    r = requests.request(metodo, f"{GRAPH}/{ruta}", data=params if metodo == "POST" else None,
                         params=params if metodo == "GET" else None, timeout=60)
    j = r.json() if r.content else {}
    if r.status_code >= 400 or "error" in j:
        e = j.get("error", {})
        raise RuntimeError(f"Meta {e.get('code', r.status_code)}: {e.get('error_user_msg') or e.get('message') or r.text[:200]}")
    return j


def subir_bytes(url, tok, ruta_video):
    tam = os.path.getsize(ruta_video)
    with open(ruta_video, "rb") as f:
        r = requests.post(url, data=f, timeout=900,
                          headers={"Authorization": f"OAuth {tok}", "offset": "0", "file_size": str(tam),
                                   "Content-Type": "application/octet-stream"})
    j = r.json() if r.content else {}
    if r.status_code >= 400 or j.get("success") is False:
        raise RuntimeError(f"Meta no aceptó el video: {(j.get('debug_info') or {}).get('message') or j or r.status_code}")


def ig_crear(cuenta, p, tok):
    params = {"media_type": "REELS", "upload_type": "resumable", "share_to_feed": "true", "caption": p.get("pie") or ""}
    portada = url_portada(p)
    if portada:
        params["cover_url"] = portada
    # 2026-11-22: la subida por bytes (rupload) devolvio "Request processing failed"; por video_url publica anda.
    # Va primero el link publico (video_publico o copia a MEDIA_DIR/MEDIA_URL del .env); si no hay, bytes.
    url = p.get("video_publico") or ""
    if not url and ENV.get("MEDIA_DIR") and ENV.get("MEDIA_URL"):
        import shutil
        nombre = f"{p['id']}.mp4"
        destino = os.path.join(ENV["MEDIA_DIR"], nombre)
        if not os.path.exists(destino) or os.path.getsize(destino) != os.path.getsize(p["video_ruta"]):
            shutil.copyfile(p["video_ruta"], destino)
        url = ENV["MEDIA_URL"].rstrip("/") + "/" + nombre
    if url:
        params.pop("upload_type", None)
        params["video_url"] = url
        return meta("POST", f"{cuenta['ig_id']}/media", tok, **params)["id"]
    c = meta("POST", f"{cuenta['ig_id']}/media", tok, **params)
    subir_bytes(f"https://rupload.facebook.com/ig-api-upload/{GRAPH_V}/{c['id']}", tok, p["video_ruta"])
    return c["id"]


def ig_estado(cont, tok):
    r = meta("GET", cont, tok, fields="status_code,status")
    return r.get("status_code") or "IN_PROGRESS", r.get("status")


def ig_publicar(cuenta, cont, tok):
    r = meta("POST", f"{cuenta['ig_id']}/media_publish", tok, creation_id=cont)
    enlace = None
    try:
        enlace = meta("GET", r["id"], tok, fields="permalink").get("permalink")
    except Exception:
        pass
    return r["id"], enlace


def fb_subir(cuenta, p, tok):
    ini = meta("POST", f"{cuenta['page_id']}/video_reels", tok, upload_phase="start")
    subir_bytes(f"https://rupload.facebook.com/video-upload/{GRAPH_V}/{ini['video_id']}", tok, p["video_ruta"])
    return ini["video_id"]


def fb_estado(vid, tok):
    s = meta("GET", vid, tok, fields="status").get("status") or {}
    return s.get("video_status", "processing")


def fb_publicar(cuenta, vid, desc, tok):
    meta("POST", f"{cuenta['page_id']}/video_reels", tok, video_id=vid, upload_phase="finish",
         video_state="PUBLISHED", description=desc or "")


def fb_video_largo(cuenta, p, tok):
    """Video normal de la página (sin el tope de 90 s de los reels). Subida por partes: la directa da 413 con videos pesados."""
    url = f"https://graph-video.facebook.com/{GRAPH_V}/{cuenta['page_id']}/videos"
    def paso(datos, archivo=None):
        r = requests.post(url, data={"access_token": tok, **datos}, files=archivo, timeout=900)
        j = r.json() if r.content else {}
        if r.status_code >= 400 or "error" in j:
            e = j.get("error", {})
            raise RuntimeError(f"Meta {e.get('code', r.status_code)}: {e.get('error_user_msg') or e.get('message') or r.text[:200]}")
        return j
    tam = os.path.getsize(p["video_ruta"])
    ini = paso({"upload_phase": "start", "file_size": str(tam)})
    sesion, ini_off, fin_off = ini["upload_session_id"], int(ini["start_offset"]), int(ini["end_offset"])
    with open(p["video_ruta"], "rb") as f:
        while ini_off < fin_off:
            f.seek(ini_off)
            trozo = f.read(fin_off - ini_off)
            r = paso({"upload_phase": "transfer", "upload_session_id": sesion, "start_offset": str(ini_off)},
                     {"video_file_chunk": ("parte", trozo, "application/octet-stream")})
            ini_off, fin_off = int(r["start_offset"]), int(r["end_offset"])
    paso({"upload_phase": "finish", "upload_session_id": sesion,
          "description": p.get("pie") or "", "title": p.get("titulo") or ""})
    return ini.get("video_id")


def siguiente_hueco(cuenta, ocupados):
    zona = ZoneInfo(cuenta.get("zona") or "America/Argentina/Buenos_Aires")
    horas = sorted(cuenta.get("horas") or ["09:00"])
    ahora = dt.datetime.now(zona) + dt.timedelta(minutes=5)
    ocup = {o.astimezone(zona).replace(second=0, microsecond=0) for o in ocupados}
    dia = ahora.date()
    for _ in range(400):
        for h in horas:
            hh, mm = map(int, h.split(":"))
            t = dt.datetime(dia.year, dia.month, dia.day, hh, mm, tzinfo=zona)
            if t > ahora and t not in ocup:
                return t
        dia += dt.timedelta(days=1)
    raise RuntimeError("No encontré hueco")


def fecha(s):
    return dt.datetime.fromisoformat(s.replace("Z", "+00:00")) if s else None


def iso(t):
    return t.astimezone(dt.timezone.utc).strftime("%Y-%m-%d %H:%M:%S.000Z")


# ── La pasada ──────────────────────────────────────────────────────────────
def programar(b, cuentas):
    for c in cuentas:
        nuevos = b.lista("orbita_piezas", f'cuenta="{c["clave"]}" && estado="aprobado"', "numero,created")
        if not nuevos:
            continue
        ocupados = [fecha(x["publicar_en"]) for x in b.lista("orbita_piezas", f'cuenta="{c["clave"]}" && (estado="programado" || estado="publicando") && publicar_en!=""')]
        for p in nuevos:
            t = siguiente_hueco(c, ocupados)
            ocupados.append(t)
            b.cambiar("orbita_piezas", p["id"], {"estado": "programado", "publicar_en": iso(t)})
            log(f"programado @{c['usuario']} · {p['titulo']} → {t:%a %d %H:%M}")


def fallo(b, p, err):
    n = int(p.get("intentos") or 0) + 1
    datos = {"intentos": n, "error": str(err)[:1900], "ig_contenedor": ""}
    datos["estado"] = "fallido" if n >= MAX_INTENTOS else "programado"
    b.cambiar("orbita_piezas", p["id"], datos)
    log(f"FALLO ({n}/{MAX_INTENTOS}) {p['titulo']}: {err}")


def avanzar(b, c, p):
    tok = token(c) if c.get("ig_id") else None
    # 1) Instagram: contenedor (solo cuentas con Instagram)
    if c.get("ig_id") and p["estado"] == "programado":
        cont = ig_crear(c, p, tok)
        p = b.cambiar("orbita_piezas", p["id"], {"estado": "publicando", "ig_contenedor": cont, "error": ""})
        log(f"subido a Instagram, procesando · {p['titulo']}")
    # 2) Instagram: esperar y publicar
    if c.get("ig_id") and not p.get("ig_media"):
        fin = time.time() + 240
        while True:
            est, det = ig_estado(p["ig_contenedor"], tok)
            if est in ("FINISHED", "PUBLISHED"):
                break
            if est in ("ERROR", "EXPIRED"):
                raise RuntimeError(f"Instagram no pudo procesar el video: {det}")
            if time.time() > fin:
                log(f"sigue procesando, la pasada siguiente lo retoma · {p['titulo']}")
                return
            time.sleep(10)
        mid, enlace = ig_publicar(c, p["ig_contenedor"], tok)
        p = b.cambiar("orbita_piezas", p["id"], {"ig_media": mid, "ig_enlace": enlace or "", "publicado_en": iso(dt.datetime.now(dt.timezone.utc))})
        log(f"PUBLICADO en Instagram · {p['titulo']} · {enlace}")
    # 3) Página de Facebook (si corresponde)
    if c.get("en_pagina") and not p.get("fb_estado"):
        if (p.get("duracion") or 0) > FB_MAX_SEG:
            # más de 90 s: la página no lo toma como reel → va como video normal de la página
            try:
                vid = fb_video_largo(c, p, tok)
                p = b.cambiar("orbita_piezas", p["id"], {"fb_video": vid, "fb_estado": "publicado (video)"})
                log(f"PUBLICADO en la página como video · {p['titulo']}")
            except Exception as e:
                p = b.cambiar("orbita_piezas", p["id"], {"fb_estado": f"error: {str(e)[:300]}"})
                log(f"página falló: {e}")
        else:
            try:
                vid = p.get("fb_video") or fb_subir(c, p, tok)
                p = b.cambiar("orbita_piezas", p["id"], {"fb_video": vid})
                fin = time.time() + 180
                while fb_estado(vid, tok) not in ("ready", "upload_complete"):
                    if time.time() > fin:
                        log("Facebook sigue procesando; se retoma en la pasada siguiente")
                        return
                    time.sleep(10)
                fb_publicar(c, vid, p.get("pie"), tok)
                p = b.cambiar("orbita_piezas", p["id"], {"fb_estado": "publicado"})
                log(f"PUBLICADO en la página · {p['titulo']}")
            except Exception as e:  # la página es un extra: no bloquea lo que ya salió en Instagram
                p = b.cambiar("orbita_piezas", p["id"], {"fb_estado": f"error: {str(e)[:300]}"})
                log(f"página falló: {e}")
    # 4) YouTube (si la cuenta tiene canal). Cuenta solo-YouTube: el error es fallo; si tiene Instagram, es un extra.
    if c.get("en_youtube") and not p.get("yt_video"):
        import yt
        try:
            vid = yt.subir(c["clave"], p["video_ruta"], p.get("yt_titulo") or p.get("titulo"), p.get("pie"))
            datos = {"yt_video": vid, "yt_estado": "publicado"}
            if not p.get("publicado_en"):
                datos["publicado_en"] = iso(dt.datetime.now(dt.timezone.utc))
            p = b.cambiar("orbita_piezas", p["id"], datos)
            log(f"PUBLICADO en YouTube · {p['titulo']} · https://youtu.be/{vid}")
        except Exception as e:
            if not c.get("ig_id"):
                raise
            p = b.cambiar("orbita_piezas", p["id"], {"yt_estado": f"error: {str(e)[:300]}"})
            log(f"YouTube fallo: {e}")
    b.cambiar("orbita_piezas", p["id"], {"estado": "publicado"})


def pasada(solo=None):
    b = Base()
    cuentas = {c["clave"]: c for c in b.lista("orbita_cuentas", "activa=true")}
    if not solo:
        programar(b, list(cuentas.values()))
    ahora = iso(dt.datetime.now(dt.timezone.utc))
    if solo:
        piezas = [b.uno("orbita_piezas", solo)]
    else:
        piezas = b.lista("orbita_piezas", f'estado="publicando" || (estado="programado" && publicar_en<="{ahora}")', "publicar_en")
    hechas = set()
    for p in piezas:
        c = cuentas.get(p["cuenta"])
        if not c or (p["cuenta"] in hechas and p["estado"] == "programado"):
            continue  # una nueva por cuenta por pasada
        try:
            avanzar(b, c, p)
        except Exception as e:
            fallo(b, p, e)
        hechas.add(p["cuenta"])


def numeros():
    b = Base()
    cuentas = {c["clave"]: c for c in b.lista("orbita_cuentas")}
    desde = iso(dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=30))
    for p in b.lista("orbita_piezas", f'estado="publicado" && ig_media!="" && publicado_en>="{desde}"'):
        try:
            r = meta("GET", f"{p['ig_media']}/insights", token(cuentas[p["cuenta"]]), metric="views,reach,likes,comments,saved,shares")
            n = {m["name"]: (m.get("values") or [{}])[0].get("value", 0) for m in r.get("data", [])}
            n["leido"] = iso(dt.datetime.now(dt.timezone.utc))
            b.cambiar("orbita_piezas", p["id"], {"numeros": n})
        except Exception as e:
            log(f"números de {p['titulo']}: {e}")


def estado():
    b = Base()
    ps = b.lista("orbita_piezas", "", "estado,publicar_en,numero")
    from collections import Counter
    print(dict(Counter(p["estado"] for p in ps)))
    for p in ps:
        if p["estado"] in ("programado", "publicando", "fallido"):
            print(p["estado"], p.get("publicar_en", "")[:16], p["titulo"], p.get("error", "")[:120])


if __name__ == "__main__":
    accion = sys.argv[1] if len(sys.argv) > 1 else "estado"
    with open("/tmp/orbita.lock", "w") as candado:
        try:
            fcntl.flock(candado, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            log("otra pasada en curso; salgo")
            sys.exit(0)
        if accion == "publicar":
            pasada()
        elif accion == "probar":
            pasada(solo=sys.argv[2])
        elif accion == "numeros":
            numeros()
        else:
            estado()

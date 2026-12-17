#!/usr/bin/env python3
"""ÓRBITA · conectar cuentas desde el panel (código propio, 2026-11-24). Nunca imprime una llave.

  python3 conectar.py conectar <archivo_con_token>   del token del Explorador a la llave de cada página con Instagram
  python3 conectar.py comprobar                      prueba la llave de cada cuenta contra Meta

conectar: 1) cambia el token por uno de 60 días con la app (META_APP_ID / META_APP_SECRET de .env);
2) pide las páginas con su Instagram profesional; 3) guarda la llave de cada página en .env (TOKEN_<CLAVE>)
y crea o actualiza la cuenta en orbita_cuentas sin pisar sus ajustes (horas, zona, aprobación, activa).
El archivo con el token se borra apenas se lee. Responde JSON en una línea.
"""
import json, os, re, sys
import requests

AQUI = os.path.dirname(os.path.abspath(__file__))
ENVF = os.path.join(AQUI, ".env")
ENV = dict(l.strip().split("=", 1) for l in open(ENVF) if "=" in l and not l.startswith("#"))
PB = "http://127.0.0.1:8790"
GRAPH = "https://graph.facebook.com/v23.0"
POR_DEFECTO = {"horas": ["09:00", "13:00", "19:00"], "zona": "America/Argentina/Buenos_Aires",
               "aprobacion": "manual", "en_pagina": True, "activa": True}


def salir(d, code=0):
    print(json.dumps(d, ensure_ascii=False)); sys.exit(code)


def pb():
    r = requests.post(f"{PB}/api/collections/_superusers/auth-with-password",
                      json={"identity": ENV["PB_EMAIL"], "password": ENV["PB_PASS"]}, timeout=30)
    r.raise_for_status(); return {"Authorization": r.json()["token"]}


def graph(ruta, **params):
    r = requests.get(f"{GRAPH}/{ruta}", params=params, timeout=60)
    j = r.json()
    if "error" in j:
        raise RuntimeError(j["error"].get("message", "error de Meta")[:200])
    return j


def guardar_env(clave, valor):
    lineas = open(ENVF).read().splitlines()
    k = f"TOKEN_{clave.upper().replace('.', '_')}"
    lineas = [l for l in lineas if not l.startswith(k + "=")] + [f"{k}={valor}"]
    tmp = ENVF + ".tmp"
    with open(tmp, "w") as f: f.write("\n".join(lineas) + "\n")
    os.chmod(tmp, 0o600); os.replace(tmp, ENVF)


def leer_y_borrar(archivo):
    try:
        return open(archivo).read().strip()
    finally:
        try: os.remove(archivo)
        except OSError: pass


def codigo(archivo, redirect):
    """botón «Conectar con Facebook»: cambia el code del inicio de sesión por un token de usuario y sigue igual"""
    code = leer_y_borrar(archivo)
    try:
        tok = graph("oauth/access_token", client_id=ENV["META_APP_ID"], client_secret=ENV["META_APP_SECRET"],
                    redirect_uri=redirect, code=code)["access_token"]
    except (RuntimeError, KeyError) as e:
        salir({"ok": False, "motivo": f"Facebook no confirmó el inicio de sesión: {e}"})
    conectar(None, tok)


def conectar(archivo, tok=None):
    if tok is None:
        tok = leer_y_borrar(archivo)
    if not re.fullmatch(r"[A-Za-z0-9]{40,600}", tok):
        salir({"ok": False, "motivo": "Eso no parece un token de Meta. Copialo entero del Explorador."})
    if not ENV.get("META_APP_ID") or not ENV.get("META_APP_SECRET"):
        salir({"ok": False, "motivo": "Falta configurar la app de Meta en el servidor."})
    try:
        larga = graph("oauth/access_token", grant_type="fb_exchange_token", client_id=ENV["META_APP_ID"],
                      client_secret=ENV["META_APP_SECRET"], fb_exchange_token=tok)["access_token"]
        pags, url = [], "me/accounts"
        j = graph(url, fields="id,name,access_token,instagram_business_account{id,username}", limit=100, access_token=larga)
        pags += j.get("data", [])
        # páginas concedidas que me/accounts no devuelve (p. ej. páginas de un portfolio comercial): pedirlas una por una
        try:
            dbg = graph("debug_token", input_token=larga, access_token=ENV["META_APP_ID"] + "|" + ENV["META_APP_SECRET"])["data"]
            ids = set()
            for g in dbg.get("granular_scopes", []):
                if g.get("scope") in ("pages_show_list", "pages_manage_posts", "pages_read_engagement"):
                    ids.update(g.get("target_ids") or [])
            ya = {x["id"] for x in pags}
            for pid in ids - ya:
                try:
                    pags.append(graph(pid, fields="id,name,access_token,instagram_business_account{id,username}", access_token=larga))
                except RuntimeError:
                    pass
        except (RuntimeError, KeyError):
            pass
    except RuntimeError as e:
        salir({"ok": False, "motivo": f"Meta no aceptó el token: {e}"})
    h = pb()
    existentes = {c["clave"]: c for c in requests.get(f"{PB}/api/collections/orbita_cuentas/records",
                                                       headers=h, params={"perPage": 500}).json()["items"]}
    hechas, sin_ig = [], []
    for p in pags:
        ig = p.get("instagram_business_account")
        if not ig or not p.get("access_token"):
            sin_ig.append(p.get("name", "")); continue
        usuario = ig.get("username") or ig["id"]
        clave = re.sub(r"[^a-z0-9_.]", "", usuario.lower())
        guardar_env(clave, p["access_token"])
        datos = {"clave": clave, "usuario": usuario, "nombre_pagina": p.get("name", ""), "ig_id": ig["id"], "page_id": p["id"]}
        if clave in existentes:
            requests.patch(f"{PB}/api/collections/orbita_cuentas/records/{existentes[clave]['id']}", headers=h, json=datos, timeout=30)
            hechas.append({"usuario": usuario, "nueva": False})
        else:
            r = requests.post(f"{PB}/api/collections/orbita_cuentas/records", headers=h, json={**POR_DEFECTO, **datos}, timeout=30)
            hechas.append({"usuario": usuario, "nueva": r.status_code < 300})
    salir({"ok": True, "cuentas": hechas, "sin_instagram": sin_ig})


def comprobar():
    h = pb()
    out = []
    for c in requests.get(f"{PB}/api/collections/orbita_cuentas/records", headers=h, params={"perPage": 500}).json()["items"]:
        t = ENV.get("TOKEN_" + c["clave"].upper().replace(".", "_"))
        if not t:
            out.append({"usuario": c["usuario"], "ok": False, "motivo": "Falta su llave: conectá de nuevo"}); continue
        try:
            u = graph(c["ig_id"], fields="username", access_token=t)
            out.append({"usuario": c["usuario"], "ok": u.get("username", "").lower() == c["usuario"].lower(), "motivo": ""})
        except RuntimeError as e:
            out.append({"usuario": c["usuario"], "ok": False, "motivo": str(e)})
    salir({"ok": True, "cuentas": out})


if __name__ == "__main__":
    if len(sys.argv) >= 3 and sys.argv[1] == "conectar":
        conectar(sys.argv[2])
    elif len(sys.argv) >= 4 and sys.argv[1] == "codigo":
        codigo(sys.argv[2], sys.argv[3])
    elif len(sys.argv) >= 2 and sys.argv[1] == "app":
        salir({"ok": True, "app_id": ENV.get("META_APP_ID", ""), "config_id": ENV.get("META_CONFIG_ID", "")})
    elif len(sys.argv) >= 2 and sys.argv[1] == "comprobar":
        comprobar()
    else:
        salir({"ok": False, "motivo": "uso: conectar <archivo> | comprobar"}, 1)

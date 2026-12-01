"""Crea/actualiza las colecciones de ORBITA en el PocketBase de SINAPSIS. Uso (en el VPS): python3 esquema_orbita.py"""
import json, urllib.request, urllib.error

BASE = "http://127.0.0.1:8790"
ENV = dict(l.strip().split("=", 1) for l in open("/opt/orbita/.env") if "=" in l)

def req(method, path, body=None, token=None):
    r = urllib.request.Request(BASE + path, method=method, data=json.dumps(body).encode() if body is not None else None,
                               headers={"Content-Type": "application/json", **({"Authorization": token} if token else {})})
    try:
        with urllib.request.urlopen(r) as x:
            return json.loads(x.read() or b"{}")
    except urllib.error.HTTPError as e:
        print("ERROR", method, path, e.code, e.read().decode()[:1500]); raise

tok = req("POST", "/api/collections/_superusers/auth-with-password", {"identity": ENV["PB_EMAIL"], "password": ENV["PB_PASS"]})["token"]

def col(name):
    try:
        return req("GET", f"/api/collections/{name}", token=tok)
    except Exception:
        return None

AUTO = [{"name": "created", "type": "autodate", "onCreate": True, "onUpdate": False},
        {"name": "updated", "type": "autodate", "onCreate": True, "onUpdate": True}]
ADMIN = "@request.auth.es_admin = true"
REGLAS = {"listRule": ADMIN, "viewRule": ADMIN, "createRule": ADMIN, "updateRule": ADMIN, "deleteRule": ADMIN}

def upsert(name, fields, rules, indexes=None):
    c = col(name)
    body = {"name": name, "type": "base", "fields": fields, **rules}
    if indexes:
        body["indexes"] = indexes
    if c:
        ex = {f["name"]: f for f in c["fields"]}
        for f in body["fields"]:
            if f["name"] in ex:
                f["id"] = ex[f["name"]]["id"]
        body["fields"] = [f for f in c["fields"] if f["name"] == "id"] + [f for f in body["fields"] if f["name"] != "id"]
        return req("PATCH", f"/api/collections/{c['id']}", body, tok)
    return req("POST", "/api/collections", body, tok)

cuentas = upsert("orbita_cuentas", [
    {"name": "clave", "type": "text", "required": True},
    {"name": "usuario", "type": "text"},
    {"name": "nombre_pagina", "type": "text"},
    {"name": "ig_id", "type": "text"},
    {"name": "page_id", "type": "text"},
    {"name": "horas", "type": "json", "maxSize": 2000},
    {"name": "zona", "type": "text"},
    {"name": "activa", "type": "bool"},
    {"name": "aprobacion", "type": "select", "values": ["manual", "automatica"], "maxSelect": 1},
    {"name": "en_pagina", "type": "bool"},
    {"name": "foto", "type": "file", "maxSelect": 1, "maxSize": 5242880, "mimeTypes": ["image/jpeg", "image/png", "image/webp"]},
] + AUTO, REGLAS, ["CREATE UNIQUE INDEX idx_orbita_cuentas_clave ON orbita_cuentas (clave)"])
print("orbita_cuentas", cuentas["id"])

piezas = upsert("orbita_piezas", [
    {"name": "cuenta", "type": "text", "required": True},
    {"name": "numero", "type": "number", "onlyInt": True},
    {"name": "titulo", "type": "text"},
    {"name": "pie", "type": "text", "max": 2200},
    {"name": "video_ruta", "type": "text"},
    {"name": "video_publico", "type": "text"},
    {"name": "duracion", "type": "number"},
    {"name": "portada", "type": "file", "maxSelect": 1, "maxSize": 10485760, "mimeTypes": ["image/jpeg", "image/png", "image/webp"]},
    {"name": "estado", "type": "select", "maxSelect": 1,
     "values": ["esperando", "cambios", "aprobado", "programado", "publicando", "publicado", "fallido", "pausado"]},
    {"name": "cambios_nota", "type": "text", "max": 2000},
    {"name": "publicar_en", "type": "date"},
    {"name": "publicado_en", "type": "date"},
    {"name": "ig_contenedor", "type": "text"},
    {"name": "ig_media", "type": "text"},
    {"name": "ig_enlace", "type": "text"},
    {"name": "fb_video", "type": "text"},
    {"name": "fb_estado", "type": "text"},
    {"name": "intentos", "type": "number", "onlyInt": True},
    {"name": "error", "type": "text", "max": 2000},
    {"name": "numeros", "type": "json", "maxSize": 20000},
] + AUTO, REGLAS, ["CREATE INDEX idx_orbita_piezas_estado ON orbita_piezas (estado)"])
print("orbita_piezas", piezas["id"])

"""Crea/actualiza las colecciones de SINAPSIS en PocketBase. Uso (en el VPS): python3 esquema.py EMAIL PASS"""
import json, sys, urllib.request

BASE = "http://127.0.0.1:8790"
def req(method, path, body=None, token=None):
    r = urllib.request.Request(BASE + path, method=method, data=json.dumps(body).encode() if body is not None else None,
                               headers={"Content-Type": "application/json", **({"Authorization": token} if token else {})})
    try:
        with urllib.request.urlopen(r) as x: return json.loads(x.read() or b"{}")
    except urllib.error.HTTPError as e:
        print("ERROR", method, path, e.code, e.read().decode()[:1500]); raise

tok = req("POST", "/api/collections/_superusers/auth-with-password", {"identity": sys.argv[1], "password": sys.argv[2]})["token"]
def col(name):
    try: return req("GET", f"/api/collections/{name}", token=tok)
    except Exception: return None

AUTO = [{"name": "created", "type": "autodate", "onCreate": True, "onUpdate": False},
        {"name": "updated", "type": "autodate", "onCreate": True, "onUpdate": True}]
ADMIN = "@request.auth.es_admin = true"

def upsert(name, fields, rules, indexes=None):
    c = col(name)
    body = {"name": name, "type": "base", "fields": fields, **rules}
    if indexes: body["indexes"] = indexes
    if c:
        existentes = {f["name"]: f for f in c["fields"]}
        for f in body["fields"]:
            if f["name"] in existentes: f["id"] = existentes[f["name"]]["id"]
        body["fields"] = [f for f in c["fields"] if f["name"] == "id"] + [f for f in body["fields"] if f["name"] != "id"]
        return req("PATCH", f"/api/collections/{c['id']}", body, tok)
    return req("POST", "/api/collections", body, tok)

# 1) cursos
cursos = upsert("cursos", [
    {"name": "titulo", "type": "text", "required": True},
    {"name": "subtitulo", "type": "text"},
    {"name": "descripcion", "type": "text", "max": 5000},
    {"name": "incluye", "type": "text", "max": 3000},
    {"name": "tipo", "type": "select", "values": ["Formación", "Herramienta", "Ruta", "Plantilla", "Clase en vivo"], "maxSelect": 1},
    {"name": "rango_min", "type": "number", "min": 0, "max": 5, "onlyInt": True},
    {"name": "precio", "type": "number", "min": 0},
    {"name": "gratis", "type": "bool"},
    {"name": "portada", "type": "file", "maxSelect": 1, "maxSize": 15728640, "mimeTypes": ["image/jpeg", "image/png", "image/webp", "image/gif"]},
    {"name": "orden", "type": "number"},
    {"name": "publicado", "type": "bool"},
] + AUTO, {
    "listRule": f'@request.auth.id != "" && (publicado = true || {ADMIN})',
    "viewRule": f'@request.auth.id != "" && (publicado = true || {ADMIN})',
    "createRule": ADMIN, "updateRule": ADMIN, "deleteRule": ADMIN})
print("cursos", cursos["id"])

# 2) usuarios: campos propios + reglas (el alumno no puede subirse el rango ni darse cursos)
u = col("users")
nombres = {f["name"] for f in u["fields"]}
extra = [
    {"name": "rango", "type": "number", "min": 0, "max": 5, "onlyInt": True},
    {"name": "cursos", "type": "relation", "collectionId": cursos["id"], "maxSelect": 999, "cascadeDelete": False},
    {"name": "es_admin", "type": "bool"},
    {"name": "perfil", "type": "json", "maxSize": 200000},
    {"name": "whatsapp", "type": "text"},
]
u["fields"] += [f for f in extra if f["name"] not in nombres]
PROPIO = '@request.body.rango:isset = false && @request.body.cursos:isset = false && @request.body.es_admin:isset = false && @request.body.verified:isset = false'
u.update({
    "listRule": f'id = @request.auth.id || {ADMIN}',
    "viewRule": f'id = @request.auth.id || {ADMIN}',
    "createRule": ADMIN,
    "updateRule": f'(id = @request.auth.id && {PROPIO}) || {ADMIN}',
    "deleteRule": ADMIN,
    "manageRule": ADMIN,
})
u = req("PATCH", f"/api/collections/{u['id']}", u, tok)
print("users ok")

# 3) clases
ACCESO = f'@request.auth.id != "" && ({ADMIN} || (curso.publicado = true && publicado = true && (curso.gratis = true || @request.auth.rango >= curso.rango_min || @request.auth.cursos.id ?= curso)))'
clases = upsert("clases", [
    {"name": "curso", "type": "relation", "collectionId": cursos["id"], "maxSelect": 1, "cascadeDelete": True, "required": True},
    {"name": "titulo", "type": "text", "required": True},
    {"name": "descripcion", "type": "text", "max": 10000},
    {"name": "video", "type": "file", "maxSelect": 1, "maxSize": 5368709120, "mimeTypes": []},
    {"name": "video_url", "type": "text"},
    {"name": "duracion", "type": "text"},
    {"name": "recursos", "type": "file", "maxSelect": 20, "maxSize": 104857600, "mimeTypes": []},
    {"name": "orden", "type": "number"},
    {"name": "publicado", "type": "bool"},
] + AUTO, {"listRule": ACCESO, "viewRule": ACCESO, "createRule": ADMIN, "updateRule": ADMIN, "deleteRule": ADMIN})
print("clases", clases["id"])

# 4) progreso
prog = upsert("progreso", [
    {"name": "user", "type": "relation", "collectionId": u["id"], "maxSelect": 1, "cascadeDelete": True, "required": True},
    {"name": "clase", "type": "relation", "collectionId": clases["id"], "maxSelect": 1, "cascadeDelete": True, "required": True},
] + AUTO, {
    "listRule": f'user = @request.auth.id || {ADMIN}', "viewRule": f'user = @request.auth.id || {ADMIN}',
    "createRule": '@request.auth.id != "" && @request.body.user = @request.auth.id',
    "updateRule": None, "deleteRule": f'user = @request.auth.id || {ADMIN}'},
    ["CREATE UNIQUE INDEX idx_prog_user_clase ON progreso (user, clase)"])
print("progreso", prog["id"])

# 5) ajustes: subir el límite del cuerpo para videos grandes
s = req("GET", "/api/settings", token=tok)
s["meta"]["appName"] = "SINAPSIS"
s["meta"]["appURL"] = sys.argv[3] if len(sys.argv) > 3 else s["meta"].get("appURL", "")
req("PATCH", "/api/settings", {"meta": s["meta"]}, tok)
print("listo")

"""Crea la coleccion 'invitaciones' (solo admin). Uso (VPS): echo '{"sup":"..."}' | python3 invitaciones.py"""
import json, sys, urllib.request, urllib.error
B = "http://127.0.0.1:8790"
def req(m, p, b=None, t=None):
    r = urllib.request.Request(B + p, method=m, data=json.dumps(b).encode() if b is not None else None,
                               headers={"Content-Type": "application/json", **({"Authorization": t} if t else {})})
    try:
        with urllib.request.urlopen(r) as x: return json.loads(x.read() or b"{}")
    except urllib.error.HTTPError as e:
        if e.code == 404 and m == "GET": return None
        print("ERROR", m, p, e.code, e.read().decode()[:800]); raise
d = json.load(sys.stdin)
t = req("POST", "/api/collections/_superusers/auth-with-password", {"identity": "admin@sinapsis.local", "password": d["sup"]})["token"]
cursos = req("GET", "/api/collections/cursos", t=t)
ADMIN = "@request.auth.es_admin = true"
body = {"name": "invitaciones", "type": "base", "fields": [
    {"name": "codigo", "type": "text", "required": True},
    {"name": "nombre", "type": "text", "required": True},
    {"name": "rango", "type": "number", "min": 0, "max": 5, "onlyInt": True},
    {"name": "cursos", "type": "relation", "collectionId": cursos["id"], "maxSelect": 999},
    {"name": "usos_max", "type": "number", "min": 0, "onlyInt": True},
    {"name": "usos", "type": "number", "min": 0, "onlyInt": True},
    {"name": "activa", "type": "bool"},
    {"name": "created", "type": "autodate", "onCreate": True, "onUpdate": False},
], "indexes": ["CREATE UNIQUE INDEX idx_inv_codigo ON invitaciones (codigo)"],
   "listRule": ADMIN, "viewRule": ADMIN, "createRule": ADMIN, "updateRule": ADMIN, "deleteRule": ADMIN}
if req("GET", "/api/collections/invitaciones", t=t): print("ya existe")
else: req("POST", "/api/collections", body, t); print("coleccion creada")

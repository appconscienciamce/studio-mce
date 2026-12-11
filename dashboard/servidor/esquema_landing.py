"""Colección del módulo "Tu landing". Uso (VPS): python3 esquema_landing.py EMAIL PASS
Cada alumno ve y toca solo lo suyo; el admin ve todo."""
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

USERS = col("users")["id"]
AUTO = [{"name": "created", "type": "autodate", "onCreate": True, "onUpdate": False},
        {"name": "updated", "type": "autodate", "onCreate": True, "onUpdate": True}]
ADMIN = "@request.auth.es_admin = true"
DUENO = {
    "listRule": f'@request.auth.id != "" && (user = @request.auth.id || {ADMIN})',
    "viewRule": f'@request.auth.id != "" && (user = @request.auth.id || {ADMIN})',
    "createRule": '@request.auth.id != "" && @request.body.user = @request.auth.id',
    "updateRule": '@request.auth.id != "" && user = @request.auth.id && (@request.body.user:isset = false || @request.body.user = @request.auth.id)',
    "deleteRule": '@request.auth.id != "" && user = @request.auth.id',
}
USER = {"name": "user", "type": "relation", "collectionId": USERS, "maxSelect": 1, "cascadeDelete": True, "required": True}

def upsert(name, fields, rules, indexes=None):
    c = col(name)
    body = {"name": name, "type": "base", "fields": fields + AUTO, **rules}
    if indexes: body["indexes"] = indexes
    if c:
        ex = {f["name"]: f for f in c["fields"]}
        for f in body["fields"]:
            if f["name"] in ex: f["id"] = ex[f["name"]]["id"]
        body["fields"] = [f for f in c["fields"] if f["name"] == "id"] + body["fields"]
        return req("PATCH", f"/api/collections/{c['id']}", body, tok)
    return req("POST", "/api/collections", body, tok)

landings = upsert("landings", [USER,
    {"name": "nombre", "type": "text", "max": 200},
    {"name": "formato", "type": "text", "max": 40},
    {"name": "datos", "type": "json", "maxSize": 400000},
    {"name": "brief", "type": "json", "maxSize": 60000},
    {"name": "dominio", "type": "text", "max": 200},
], DUENO, ["CREATE INDEX idx_landings_user ON landings (user)"])
print("landings OK", landings["id"])

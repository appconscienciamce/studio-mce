"""Agrega aprobacion previa: invitaciones.aprobacion + users.pendiente/invitacion (no editables por el alumno)."""
import json, sys, urllib.request, urllib.error
B = "http://127.0.0.1:8790"
def req(m, p, b=None, t=None):
    r = urllib.request.Request(B + p, method=m, data=json.dumps(b).encode() if b is not None else None,
                               headers={"Content-Type": "application/json", **({"Authorization": t} if t else {})})
    try:
        with urllib.request.urlopen(r) as x: return json.loads(x.read() or b"{}")
    except urllib.error.HTTPError as e:
        print("ERROR", m, p, e.code, e.read().decode()[:800]); raise
d = json.load(sys.stdin)
t = req("POST", "/api/collections/_superusers/auth-with-password", {"identity": "admin@sinapsis.local", "password": d["sup"]})["token"]
inv = req("GET", "/api/collections/invitaciones", t=t)
if "aprobacion" not in [f["name"] for f in inv["fields"]]:
    inv["fields"].append({"name": "aprobacion", "type": "bool"})
    req("PATCH", f"/api/collections/{inv['id']}", inv, t)
u = req("GET", "/api/collections/users", t=t)
nombres = [f["name"] for f in u["fields"]]
if "pendiente" not in nombres: u["fields"].append({"name": "pendiente", "type": "bool"})
if "invitacion" not in nombres: u["fields"].append({"name": "invitacion", "type": "relation", "collectionId": inv["id"], "maxSelect": 1})
extra = " && @request.body.pendiente:isset = false && @request.body.invitacion:isset = false"
if "pendiente:isset" not in u["updateRule"]:
    u["updateRule"] = u["updateRule"].replace("@request.body.verified:isset = false", "@request.body.verified:isset = false" + extra)
req("PATCH", f"/api/collections/{u['id']}", u, t)
print("ok:", u["updateRule"])

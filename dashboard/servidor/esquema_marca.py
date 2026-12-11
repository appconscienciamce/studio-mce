"""Colecciones del módulo "Tu marca" (ADN va en users.perfil.adn). Uso (VPS): python3 esquema_marca.py EMAIL PASS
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

GANCHOS = ["Negativo", "Curiosidad", "Promesa", "Transformación", "Historia", "Polémica", "Pregunta", "Lista"]

piezas = upsert("marca_piezas", [USER,
    {"name": "titulo", "type": "text", "required": True, "max": 300},
    {"name": "tipo", "type": "select", "values": ["Reel", "Carrusel", "Historia", "YouTube", "Anuncio"], "maxSelect": 1},
    {"name": "estado", "type": "select", "values": ["idea", "guion", "grabado", "editando", "listo", "publicado"], "maxSelect": 1},
    {"name": "fecha", "type": "text", "max": 20},
    {"name": "referencia", "type": "text", "max": 1000},
    {"name": "gancho", "type": "select", "values": GANCHOS, "maxSelect": 1},
    {"name": "guion", "type": "text", "max": 30000},
    {"name": "caption", "type": "text", "max": 5000},
    {"name": "palabra", "type": "text", "max": 60},
    {"name": "link", "type": "text", "max": 1000},
    {"name": "metricas", "type": "json", "maxSize": 20000},
    {"name": "notas", "type": "text", "max": 5000},
    {"name": "orden", "type": "number"},
], DUENO, ["CREATE INDEX idx_mp_user ON marca_piezas (user)"])
print("marca_piezas", piezas["id"])

comp = upsert("marca_competidores", [USER,
    {"name": "nombre", "type": "text", "required": True, "max": 200},
    {"name": "usuario", "type": "text", "max": 200},
    {"name": "red", "type": "select", "values": ["Instagram", "TikTok", "YouTube", "Otra"], "maxSelect": 1},
    {"name": "seguidores", "type": "number"},
    {"name": "nota_marca", "type": "text", "max": 3000},
    {"name": "nota_contenido", "type": "text", "max": 3000},
], DUENO, ["CREATE INDEX idx_mc_user ON marca_competidores (user)"])
print("marca_competidores", comp["id"])

fichas = upsert("marca_fichas", [USER,
    {"name": "competidor", "type": "relation", "collectionId": comp["id"], "maxSelect": 1, "cascadeDelete": False},
    {"name": "link", "type": "text", "max": 1000},
    {"name": "video", "type": "file", "maxSelect": 1, "maxSize": 314572800, "mimeTypes": ["video/mp4", "video/quicktime", "video/webm", "video/x-m4v"]},
    {"name": "texto", "type": "text", "max": 20000},
    {"name": "vistas", "type": "number"}, {"name": "likes", "type": "number"}, {"name": "comentarios", "type": "number"},
    {"name": "estado", "type": "select", "values": ["pendiente", "procesando", "transcripta", "lista", "error"], "maxSelect": 1},
    {"name": "transcripcion", "type": "text", "max": 30000},
    {"name": "analisis", "type": "json", "maxSize": 100000},
    {"name": "error", "type": "text", "max": 2000},
], DUENO, ["CREATE INDEX idx_mf_user ON marca_fichas (user)"])
print("marca_fichas", fichas["id"])

ventas = upsert("marca_ventas", [USER,
    {"name": "fecha", "type": "text", "max": 20},
    {"name": "cliente", "type": "text", "max": 200},
    {"name": "producto", "type": "text", "max": 200},
    {"name": "monto", "type": "number"},
    {"name": "cobrado", "type": "number"},
    {"name": "fuente", "type": "select", "values": ["Reel", "Historia", "Carrusel", "YouTube", "Anuncio", "Referido", "Otro"], "maxSelect": 1},
    {"name": "pieza", "type": "relation", "collectionId": piezas["id"], "maxSelect": 1, "cascadeDelete": False},
    {"name": "notas", "type": "text", "max": 2000},
], DUENO, ["CREATE INDEX idx_mv_user ON marca_ventas (user)"])
print("marca_ventas", ventas["id"])

chat = upsert("marca_chats", [USER,
    {"name": "titulo", "type": "text", "max": 200},
    {"name": "mensajes", "type": "json", "maxSize": 400000},
], DUENO, ["CREATE INDEX idx_mch_user ON marca_chats (user)"])
print("marca_chats", chat["id"])

# uso de IA por día (solo lo escribe el servidor; el alumno puede ver el suyo)
uso = upsert("marca_uso", [USER,
    {"name": "dia", "type": "text", "max": 10},
    {"name": "tipo", "type": "text", "max": 30},
    {"name": "n", "type": "number"},
], {"listRule": f'@request.auth.id != "" && (user = @request.auth.id || {ADMIN})', "viewRule": f'@request.auth.id != "" && (user = @request.auth.id || {ADMIN})',
    "createRule": None, "updateRule": None, "deleteRule": None},
   ["CREATE UNIQUE INDEX idx_uso ON marca_uso (user, dia, tipo)"])
print("marca_uso", uso["id"])

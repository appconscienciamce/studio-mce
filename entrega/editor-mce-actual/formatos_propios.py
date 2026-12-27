# TU EDITOR CONSCIENTE · Formatos propios (2026-12-20, mismo pedido que Studio MCE del 19/12).
# La persona guarda un formato de carrusel o de historias con nombre, portada y un brief detallado.
# Queda en datos/formatos/<huella>.json y la IA lo sigue cada vez que crea con ese formato.
# servidor.py inyecta S = el módulo del servidor (exigir, huella, BASE, JSONResponse) para no importarlo dos veces.
import datetime, json, re, secrets

S = None
MAX = 30


def _dir():
    d = S.BASE / "datos" / "formatos"; d.mkdir(parents=True, exist_ok=True)
    return d


def de(h):
    f = _dir() / f"{h}.json"
    try:
        return json.loads(f.read_text(encoding="utf-8")) if f.exists() else []
    except Exception:
        return []


def _guardar(h, todos):
    (_dir() / f"{h}.json").write_text(json.dumps(todos[:MAX], ensure_ascii=False, indent=1), encoding="utf-8")


def texto_ia(h, fid):
    """lo que se le suma al pedido de la IA cuando la persona crea con uno de sus formatos ("" si no hay)"""
    if not fid or not re.fullmatch(r"[0-9a-f]{6,16}", str(fid)):
        return ""
    f = next((x for x in de(h) if x.get("id") == fid), None)
    if not f:
        return ""
    out = (f"FORMATO PROPIO de la persona, «{f['nombre']}». Seguilo al pie de la letra (estructura, cantidad y orden de placas, "
           f"tono y palabras), por encima de las pautas generales cuando choquen:\n{f.get('brief', '')}\n")
    if f.get("ejemplo"):
        out += ("Ejemplo de un carrusel hecho con este formato (copiá la estructura y el tono, NUNCA el contenido):\n"
                + "\n".join(f"- {e.get('titulo', '')} | {e.get('texto', '')}" for e in f["ejemplo"][:10]) + "\n")
    return out


async def formatos(req):
    """GET: los formatos de la persona. POST: crea uno {nombre, tipo, brief, portada, diseno, ejemplo} o borra {id, borrar}."""
    k, v = S.exigir(req)
    if not v:
        return S.JSONResponse({"error": "llave"}, 401)
    h = S.huella(k); todos = de(h)
    if req.method != "POST":
        return S.JSONResponse(todos)
    try:
        q = await req.json()
    except Exception:
        return S.JSONResponse({"error": "datos"}, 400)
    if q.get("borrar"):
        todos = [x for x in todos if x.get("id") != q.get("id")]
        _guardar(h, todos)
        return S.JSONResponse({"ok": True})
    nombre = str(q.get("nombre") or "").strip()[:60]
    brief = str(q.get("brief") or "").strip()[:2500]
    if not nombre:
        return S.JSONResponse({"error": "Ponele un nombre al formato."}, 400)
    if len(brief) < 15:
        return S.JSONResponse({"error": "Contá en el brief cómo es el formato (para qué sirve, qué va en cada placa, el tono)."}, 400)
    portada = str(q.get("portada") or "")
    if not re.match(r"data:image/(jpeg|png|webp);base64,[A-Za-z0-9+/=]+$", portada) or len(portada) > 250_000:
        portada = ""
    dis = q.get("diseno") if isinstance(q.get("diseno"), dict) else {}
    f = {"id": secrets.token_hex(5), "nombre": nombre, "tipo": "historias" if q.get("tipo") == "historias" else "carrusel",
         "brief": brief, "portada": portada,
         "diseno": {a: str(b)[:40] for a, b in dis.items() if a in ("plantilla", "combo", "medida", "alternar")},
         "ejemplo": [{"titulo": str(e.get("titulo") or "")[:140], "texto": str(e.get("texto") or "")[:300]}
                     for e in (q.get("ejemplo") or [])[:10] if isinstance(e, dict)],
         "creado": datetime.datetime.now().isoformat(timespec="seconds")}
    _guardar(h, [f] + todos)
    return S.JSONResponse(f)

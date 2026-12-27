# TU EDITOR CONSCIENTE · Paquete para YouTube (2026-12-20, mismo pedido que Studio MCE del 19/12).
# De un video terminado: 3 títulos, descripción con capítulos (de la transcripción con tiempos), etiquetas
# y 3 ganchos cortos para las miniaturas (las miniaturas se dibujan en el navegador, sin costo).
# La subida directa a YouTube se activa cuando exista la conexión con el canal (app de Google pendiente).
# servidor.py inyecta S = el módulo del servidor.
import asyncio, json

S = None


def _frases(d):
    f = d / "recepcion" / "frases.json"
    if not f.exists():
        return [], None
    fr = [x for x in json.loads(f.read_text(encoding="utf-8")) if x.get("estado") == "QUEDA"]
    k = d / "recepcion" / "keep.json"
    keep = json.loads(k.read_text(encoding="utf-8")) if k.exists() else None
    return fr, keep


def al_final(t, keep):
    """segundo del crudo -> segundo del video terminado (suma lo que quedó antes de ese punto)"""
    if not keep:
        return t
    acc = 0.0
    for a, b in keep:
        if t < a:
            return acc
        if t <= b:
            return acc + (t - a)
        acc += b - a
    return acc


def mmss(s):
    s = int(max(0, s)); h, s = divmod(s, 3600); m, s = divmod(s, 60)
    return f"{h}:{m:02d}:{s:02d}" if h else f"{m:02d}:{s:02d}"


def capitulos_validos(caps, dur):
    """YouTube pide: el primero en 00:00, al menos 3, cada uno de 10 s o más"""
    out = []
    for c in sorted(caps, key=lambda c: c["t"]):
        t = 0 if not out else c["t"]
        if out and (t - out[-1]["t"] < 10 or (dur and dur - t < 10)):
            continue
        out.append({"t": round(t, 1), "titulo": c["titulo"]})
    return out if len(out) >= 3 else []


async def youtube(req):
    t = S.propio(req)
    if not t or t.get("estado") != "listo":
        return S.JSONResponse({"error": "no"}, 404)
    try:
        q = await req.json()
    except Exception:
        q = {}
    d = S.TRAB / t["id"]; cache = d / "youtube.json"
    if cache.exists() and not q.get("otra"):
        return S.JSONResponse(json.loads(cache.read_text(encoding="utf-8")))
    fr, keep = _frases(d)
    if not fr and t.get("origen"):
        fr, keep = _frases(S.TRAB / t["origen"])
    if not fr or not S.formatos_ia:
        return S.JSONResponse({"error": "Todavía no tengo la transcripción de este video."}, 400)
    dur = S.duracion(d / "final.mp4") or 0
    largo = dur >= 90
    lineas = "\n".join(f"[{mmss(al_final(x['a'], keep))}] {x['txt']}" for x in fr)[:9000]
    m = S.marca_de(t["dueno"])
    sis = ("Preparás la publicación en YouTube del video de un creador de contenido, en español rioplatense neutro (voseo), con SU voz: "
           "auténtico, sin humo, sin promesas exageradas, sin clickbait engañoso, sin emojis. No inventes datos que no dijo. Respondé SOLO un JSON.")
    ped = (f"Transcripción con tiempos del video TERMINADO (dura {mmss(dur)}):\n{lineas}\n\n"
           + (f"Marca: {json.dumps(m, ensure_ascii=False)}\n" if m else "")
           + (f"Terminá la descripción con su frase de cierre, tal cual: {m['firma']}\n" if m.get("firma") else "")
           + (f"Que sea distinto a esta versión anterior: {cache.read_text(encoding='utf-8')[:1500]}\n" if q.get("otra") and cache.exists() else "")
           + "Devolvé {\"titulos\": [3 títulos de hasta 70 caracteres, distintos entre sí, que den ganas de ver sin engañar], "
             "\"descripcion\": \"2 a 4 líneas que cuenten de qué va y por qué verlo (SIN los capítulos)\", "
             "\"etiquetas\": \"8 a 12 etiquetas separadas por comas\", "
             "\"ganchos\": [3 textos de miniatura de 2 a 5 palabras, en mayúsculas, que no repitan el título; marcá entre asteriscos la palabra de más peso]"
           + (", \"capitulos\": [{\"t\": segundos, \"titulo\": \"título corto del tramo\"}] (de 3 a 8, el primero en 0, usando los tiempos de arriba)}"
              if largo else "}"))
    try:
        r = await asyncio.to_thread(S.formatos_ia.llm, sis, ped, str(d / "registro.txt"), "")
        caps = []
        if largo:
            for c in r.get("capitulos") or []:
                try:
                    caps.append({"t": float(c["t"]), "titulo": str(c["titulo"]).strip()[:80]})
                except Exception:
                    pass
            caps = capitulos_validos(caps, dur)
        out = {"titulos": [str(x).strip()[:100] for x in (r.get("titulos") or [])][:3],
               "descripcion": str(r.get("descripcion", "")).strip()[:3000],
               "etiquetas": str(r.get("etiquetas", "")).strip()[:500],
               "ganchos": [str(x).strip()[:60] for x in (r.get("ganchos") or [])][:3],
               "capitulos": [{"t": c["t"], "txt": f"{mmss(c['t'])} {c['titulo']}"} for c in caps],
               "dur": dur, "corto": not largo}
        if not out["titulos"]:
            raise ValueError("vacio")
    except Exception:
        return S.JSONResponse({"error": "No pude prepararlo ahora. Probá de nuevo en un momento."}, 502)
    cache.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    return S.JSONResponse(out)

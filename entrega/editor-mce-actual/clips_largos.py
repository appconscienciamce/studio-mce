"""CLIPS DE UN VIDEO LARGO (Tu Editor Consciente, 2026-12-20; pedido de MCE el 19/12, al estilo de Opus).

La persona sube una masterclass o un vivo (horizontal o vertical). El servidor lo escucha, la IA (Claude, a través de MCE Business) elige
los mejores momentos con gancho (título, primera frase, puntaje), la persona elige cuáles quiere y cada uno se corta, se pasa
a 9:16 con la cara centrada (o entero sobre su fondo desenfocado si no hay cara) y entra al flujo NORMAL de edición con el
estilo elegido: cada clip es un trabajo más de la lista, con la misma cola.

Fases del trabajo tipo "clips":  buscar (escuchar + elegir momentos) -> elegir (espera a la persona) -> cortar -> listo
Endpoints:  POST /api/clips/subir?nombre&cuantos&largo&tema   (cuerpo = el video)
            GET  /api/clips/{tid}                              (momentos encontrados)
            POST /api/clips/{tid}/elegir {clips:[i], formato, silencios:bool, titulos:{i: "..."}}
"""
import datetime, json, os, re, secrets, shutil, subprocess

from starlette.responses import JSONResponse

S = None                      # el módulo servidor (lo pone servidor.py al importar)
PASOS = ["Subido", "Escuchando el video", "Buscando los mejores momentos", "Elegí tus clips", "Cortando los clips", "Listo"]
LARGOS = {"cortos": (15, 30), "medios": (30, 60), "largos": (60, 90)}
MAX_SEG = 3 * 3600            # hasta 3 horas
MAX_BYTES = 8 * 1024 ** 3

SIS = ("Sos el editor de clips de la base: de un video largo (una clase, un vivo, una charla) sacás los momentos que funcionan "
       "solos como reels. Recibís la transcripción en frases con su segundo de inicio y fin. Devolvés SOLO un JSON válido, "
       "sin texto extra. Español rioplatense, sin exclamaciones.")


def _log(d):
    return d / "registro.txt"


def _anotar(d, txt):
    with open(_log(d), "a", encoding="utf-8") as f:
        f.write(f"\n[clips] {txt}\n")


# ---------------- 1. escuchar ----------------
def transcribir(video, salida, log, dur):
    """[[palabra, ini, fin], ...] del video entero. Para elegir momentos alcanza el modelo chico en videos largos
    (cada clip se vuelve a escuchar con precisión cuando entra a la edición)."""
    if os.path.exists(salida):
        return json.load(open(salida, encoding="utf-8"))
    modelo = "small" if dur > 900 else "medium"
    S.correr([S.PY, "-c", f"""
import json, subprocess, numpy as np
from faster_whisper import WhisperModel
raw = subprocess.run(["ffmpeg","-v","error","-protocol_whitelist", "file", "-i",{str(video)!r},"-ac","1","-ar","16000","-f","s16le","-"], capture_output=True).stdout
m = WhisperModel({modelo!r}, device="cpu", compute_type="int8", cpu_threads={max(4, os.cpu_count() or 4)})
seg, _ = m.transcribe(np.frombuffer(raw, np.int16).astype(np.float32)/32768, language="es", word_timestamps=True, beam_size=1, vad_filter=True)
w = [[x.word.strip(), round(x.start,2), round(x.end,2)] for s in seg for x in s.words if x.word.strip()]
json.dump(w, open({str(salida)!r},"w",encoding="utf-8"), ensure_ascii=False)
"""], str(video.parent), str(log))
    return json.load(open(salida, encoding="utf-8"))


def frases(words):
    """agrupa palabras en frases: corta en punto, en pausas largas o a las ~28 palabras -> [{"a","b","txt"}]"""
    out, cur = [], []
    for i, w in enumerate(words):
        cur.append(w)
        pausa = (words[i + 1][1] - w[2]) if i + 1 < len(words) else 9
        if (re.search(r"[.?!…]$", w[0]) and len(cur) >= 4) or pausa > 0.9 or len(cur) >= 28:
            out.append({"a": cur[0][1], "b": cur[-1][2], "txt": " ".join(x[0] for x in cur)}); cur = []
    if cur:
        out.append({"a": cur[0][1], "b": cur[-1][2], "txt": " ".join(x[0] for x in cur)})
    return out


# ---------------- 2. elegir momentos ----------------
def pedir_momentos(fr, cuantos, largo, tema, extra, log, llm):
    mn, mx = LARGOS.get(largo, LARGOS["medios"])
    tx = "\n".join(f"[{f['a']:.1f}-{f['b']:.1f}] {f['txt']}" for f in fr)
    pedido = f"""Transcripción por frases [inicio-fin en segundos]:
{tx}

Elegí los {cuantos} mejores momentos para reels de {mn} a {mx} segundos cada uno.
Reglas:
- Cada momento se entiende SOLO, sin haber visto el resto (no arranca con "y", "entonces", "como te decía" ni con algo que se explicó antes).
- En los primeros 3 segundos hay un gancho: una pregunta, una frase fuerte, un dato o una historia que engancha.
- Termina en una idea cerrada (no a mitad de frase). "de" = inicio EXACTO de una frase; "a" = fin EXACTO de una frase.
- Sin pisarse entre ellos. Preferí opiniones fuertes, historias con un giro, pasos concretos y frases que se citan.
{('- Priorizá momentos sobre: ' + tema) if tema else ''}
Devolvé {{"clips": [{{"de": s, "a": s, "titulo": "título corto para el reel (3 a 7 palabras)", "gancho": "la primera frase tal como la dice",
 "por_que": "por qué funciona, en una línea", "puntaje": 1 a 100}}, ...]}} ordenados del mejor al peor."""
    return llm(SIS, pedido, log, extra=extra)


def ajustar(clips, fr, dur, largo):
    """pega cada momento a bordes de frase, respeta el largo pedido, saca los que se pisan"""
    mn, mx = LARGOS.get(largo, LARGOS["medios"])
    inicios = [f["a"] for f in fr]; fines = [f["b"] for f in fr]
    out = []
    for c in clips or []:
        try:
            a, b = float(c["de"]), float(c["a"])
        except (KeyError, TypeError, ValueError):
            continue
        a = max([x for x in inicios if x <= a + 0.6] or [inicios[0]])
        cands = [x for x in fines if x >= a + mn * 0.75 and x <= a + mx * 1.25]
        if not cands:
            continue
        b = min(cands, key=lambda x: abs(x - b))
        if b - a < 8 or any(not (b <= o["a"] or a >= o["b"]) for o in out):
            continue
        out.append({"a": round(max(0.0, a - 0.15), 2), "b": round(min(dur, b + 0.3), 2),
                    "titulo": str(c.get("titulo") or "")[:90], "gancho": str(c.get("gancho") or "")[:200],
                    "por_que": str(c.get("por_que") or "")[:200], "puntaje": int(c.get("puntaje") or 0) if str(c.get("puntaje") or "0").isdigit() else 0})
    return [dict(c, i=i) for i, c in enumerate(out)]


# ---------------- 3. cortar y pasar a 9:16 ----------------
def cara_x(video, a, b, log):
    """centro horizontal de la cara (0 a 1) en ese tramo, o None si no se ve una cara en al menos 2 de 7 cuadros"""
    salida = os.path.join(os.path.dirname(str(log)), f"_cara_{int(a)}.json")
    try:
        S.correr([S.PY, "-c", f"""
import json, subprocess, numpy as np, mediapipe as mp
from mediapipe.tasks.python import vision, BaseOptions
det = vision.FaceLandmarker.create_from_options(vision.FaceLandmarkerOptions(
    base_options=BaseOptions(model_asset_path={S.MOTOR + '/modelos/face_landmarker.task'!r}),
    min_face_detection_confidence=0.3, min_face_presence_confidence=0.3))
xs = []
# el detector es de rostro cercano: en un cuadro horizontal la cara queda chica, así que se mira en 3 ventanas cuadradas
for t in np.linspace({a + 0.5}, {max(a + 0.6, b - 0.5)}, 7):
    r = subprocess.run(["ffmpeg","-v","error","-ss",f"{{t:.2f}}","-protocol_whitelist", "file", "-i",{str(video)!r},"-frames:v","1","-vf","scale=1920:1080","-f","rawvideo","-pix_fmt","rgb24","-"], capture_output=True).stdout
    if len(r) != 1920*1080*3: continue
    img = np.frombuffer(r, np.uint8).reshape(1080, 1920, 3)
    for x0 in (420, 0, 840):
        res = det.detect(mp.Image(image_format=mp.ImageFormat.SRGB, data=np.ascontiguousarray(img[:, x0:x0 + 1080])))
        if res.face_landmarks:
            xs.append(float((x0 + np.mean([p.x for p in res.face_landmarks[0]]) * 1080) / 1920)); break
json.dump(xs, open({salida!r}, "w"))
"""], os.path.dirname(str(log)), str(log))
        xs = json.load(open(salida))
        os.remove(salida)
        if len(xs) >= 2:
            xs.sort()
            return xs[len(xs) // 2]
    except Exception as e:
        _anotar(pathlib_parent(log), f"no se pudo buscar la cara ({str(e)[-160:]}): va entero sobre fondo desenfocado")
    return None


def pathlib_parent(log):
    import pathlib
    return pathlib.Path(str(log)).parent


def a_vertical(video, a, b, salida, log):
    """corta [a, b] y lo deja en 1080x1920: vertical recortado; horizontal centrado en la cara o entero sobre su fondo desenfocado"""
    w, h = S.dimensiones(video)
    fr = S._rec._franjas(str(video), S.duracion(video) or 60)          # franjas negras incrustadas (las saca antes)
    if fr:
        m = re.match(r"crop=(\d+):(\d+)", fr); w, h = int(m.group(1)), int(m.group(2))
    if h >= w:
        vf = f"{fr}scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,setsar=1"
        modo = "vertical"
    else:
        cx = cara_x(video, a, b, log)
        if cx is not None:
            ancho = w * 1920 / h
            x = int(min(max(cx * ancho - 540, 0), ancho - 1080))
            vf = f"{fr}scale=-2:1920,crop=1080:1920:{x}:0,setsar=1"
            modo = f"recortado a la cara (x={cx:.2f})"
        else:
            vf = (f"{fr}split[f][g];[f]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=30:2,"
                  f"eq=brightness=-0.15[fb];[g]scale=1080:-2[gg];[fb][gg]overlay=0:(H-h)/2,setsar=1")
            modo = "entero sobre fondo desenfocado"
    S.correr(["ffmpeg", "-v", "error", "-y", "-ss", f"{a:.2f}", "-to", f"{b:.2f}", "-protocol_whitelist", "file", "-i", str(video),
              "-filter_complex" if "split" in vf else "-vf", vf, "-r", "30", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
              "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(salida)],
             os.path.dirname(str(log)), str(log))
    return modo


# ---------------- trabajo en la cola ----------------
def procesar(tid):
    """lo llama servidor.procesar cuando el trabajo es de tipo clips"""
    t = S.leer(tid); d = S.TRAB / tid
    try:
        if S.cancelado(d):
            raise S.Cancelado()
        video = next(d.glob("crudo.*"))
        if t.get("fase") == "buscar":
            t.update(estado="trabajando", paso=1); S.escribir(t)
            dur = S.duracion(video) or 0
            if dur > MAX_SEG:
                raise ValueError("El video dura más de 3 horas. Cortalo en partes y subilas por separado.")
            words = transcribir(video, d / "palabras_largo.json", _log(d), dur)
            if len(words) < 40:
                raise ValueError("No se escucha a nadie hablando en este video (o casi nada). Probá con otro.")
            t.update(paso=2); S.escribir(t)
            S.hacer_previa(d, str(_log(d)))      # light 480p copy so the page never downloads the multi-GB original
            fr = frases(words)
            extra = S.extra_ia({"dueno": t.get("dueno", "")})
            plan = pedir_momentos(fr, t.get("cuantos", 5), t.get("largo", "medios"), t.get("tema", ""), extra, str(_log(d)),
                                  S.formatos_ia.llm)
            clips = ajustar(plan.get("clips"), fr, dur, t.get("largo", "medios"))
            if not clips:
                raise ValueError("No encontré momentos que funcionen solos en este video. Probá con otro largo de clip o sin tema.")
            (d / "momentos.json").write_text(json.dumps(clips, ensure_ascii=False, indent=1), encoding="utf-8")
            t.update(estado="elegir", paso=3, duracion=round(dur, 1), n_momentos=len(clips)); S.escribir(t)
            return
        if t.get("fase") == "cortar":
            t.update(estado="trabajando", paso=4); S.escribir(t)
            momentos = {c["i"]: c for c in json.loads((d / "momentos.json").read_text(encoding="utf-8"))}
            hijos = []
            for n, i in enumerate(t.get("elegidos", []), 1):
                c = momentos.get(i)
                if not c:
                    continue
                hid = datetime.datetime.now().strftime("%m%d-%H%M%S-") + secrets.token_hex(3)
                hd = S.TRAB / hid; hd.mkdir(parents=True)
                modo = a_vertical(video, c["a"], c["b"], hd / "crudo.mp4", _log(d))
                titulo = (t.get("titulos") or {}).get(str(i)) or c["titulo"]
                ind = f"Este reel es un clip de un video largo. Tema del clip: {titulo}. Arranca con: «{c['gancho']}»."
                if t.get("indicaciones"):
                    ind += " " + t["indicaciones"]
                formato = t.get("formato_clips") or "basico"
                h = {"id": hid, "dueno": t["dueno"], "alumno": t.get("alumno"), "wsp": t.get("wsp"), "nombre": f"Clip {n} · {titulo}"[:80],
                     "formato": formato, "formato_nombre": S.FORMATOS[formato], "titulo": "", "cta": "",
                     "revisar": False, "sin_corte": not t.get("silencios", True), "audio_ia": t.get("audio_ia", True),
                     "fase": "recepcion", "indicaciones": ind[:1200], "version": 1, "recursos": S.album_pedido("", formato), "transcripcion": "whisperx",
                     "musica": None, "vol_musica": "media", "subs": t.get("subs"), "origen_clips": tid,
                     "estado": "en cola", "paso": 0, "pasos": S.PASOS, "creado": datetime.datetime.now().isoformat(timespec="seconds"),
                     "bytes": (hd / "crudo.mp4").stat().st_size}
                S.escribir(h); S.COLA.put(hid); hijos.append(hid)
                _anotar(d, f"clip {n} ({c['a']:.1f}-{c['b']:.1f} s, {modo}) -> trabajo {hid}")
            t.update(estado="listo", paso=5, hijos=hijos, terminado=datetime.datetime.now().isoformat(timespec="seconds"))
            S.escribir(t)
    except S.Cancelado:
        t["estado"] = "cancelado"; S.escribir(t)
    except Exception as e:
        if S.cancelado(d):
            t["estado"] = "cancelado"; S.escribir(t); return
        t["estado"] = "error"
        t["error"] = str(e) if isinstance(e, ValueError) else "No se pudieron sacar los clips. Ya quedó registrado para revisarlo."
        t["detalle"] = str(e)[-600:]; S.escribir(t)


# ---------------- endpoints ----------------
EXT_LARGO = (".mp4", ".mov", ".m4v", ".webm", ".mkv")


def crear(k, v, q, nombre, tid, n):
    """the job of a long video already at TRAB/<tid>/crudo.* (`q` = the options the old upload took as a query)"""
    try:
        cuantos = max(3, min(6, int(q.get("cuantos") or 5)))
    except ValueError:
        cuantos = 5
    t = {"id": tid, "tipo": "clips", "dueno": S.huella(k), "alumno": v["alumno"], "wsp": v.get("wsp"), "nombre": nombre,
         "formato": "clips", "formato_nombre": "Clips de un video largo", "cuantos": cuantos,
         "largo": q.get("largo") if q.get("largo") in LARGOS else "medios", "tema": (q.get("tema") or "").strip()[:200],
         "fase": "buscar", "estado": "en cola", "paso": 0, "pasos": PASOS, "version": 1, "titulo": "", "cta": "",
         "creado": datetime.datetime.now().isoformat(timespec="seconds"), "bytes": n}
    S.escribir(t); S.COLA.put(tid)
    return t


async def subir(req):
    """one-request upload: only the local token. A business uses /api/subidas."""
    k, v = S.exigir(req)
    if not v:
        return JSONResponse({"error": "llave"}, 401)
    if (r := S.usar_subidas(req)):
        return r
    q = req.query_params
    nombre = (q.get("nombre") or "video largo")[:80]
    ext = os.path.splitext(nombre)[1].lower()
    if ext not in EXT_LARGO:
        return JSONResponse({"error": "Subí un video .mp4 o .mov"}, 400)
    tid = datetime.datetime.now().strftime("%m%d-%H%M%S-") + secrets.token_hex(3)
    d = S.TRAB / tid; d.mkdir(parents=True)
    dest = d / ("crudo" + (ext if ext in (".mov", ".mkv", ".webm") else ".mp4"))
    n = 0
    with open(dest, "wb") as f:
        async for trozo in req.stream():
            n += len(trozo)
            if n > MAX_BYTES:
                f.close(); shutil.rmtree(d, ignore_errors=True)
                return JSONResponse({"error": "El video pesa más de 8 GB."}, 413)
            f.write(trozo)
    if n < 10000:
        shutil.rmtree(d, ignore_errors=True)
        return JSONResponse({"error": "El archivo llegó vacío."}, 400)
    return JSONResponse(S.publico(crear(k, v, q, nombre, tid, n)))


async def momentos(req):
    t = S.propio(req)
    f = S.TRAB / t["id"] / "momentos.json" if t and t.get("tipo") == "clips" else None
    if not f or not f.exists():
        return JSONResponse({"error": "Todavía no están los momentos."}, 404)
    hijos = []
    for hid in t.get("hijos") or []:
        h = S.leer(hid)
        if h:
            hijos.append(S.publico(h))
    return JSONResponse({"momentos": json.loads(f.read_text(encoding="utf-8")), "estado": t["estado"], "hijos": hijos,
                         "elegidos": t.get("elegidos", []), "formato": t.get("formato_clips")})


async def elegir(req):
    t = S.propio(req)
    if not t or t.get("tipo") != "clips" or t.get("estado") != "elegir":
        return JSONResponse({"error": "Estos clips ya se están cortando o todavía no están listos."}, 400)
    try:
        q = await req.json()
    except Exception:
        q = {}
    validos = {c["i"] for c in json.loads((S.TRAB / t["id"] / "momentos.json").read_text(encoding="utf-8"))}
    elegidos = [int(i) for i in q.get("clips", []) if str(i).isdigit() and int(i) in validos][:6]
    if not elegidos:
        return JSONResponse({"error": "Elegí al menos un clip."}, 400)
    formato = q.get("formato") if q.get("formato") in S.FORMATOS else "basico"
    # the photo styles take the whole library for every clip (album_pedido), so the same minimum as /api/subir applies
    if (falta := S.faltan_fotos(t["dueno"], formato, "")):
        return JSONResponse({"error": falta, "mensaje": falta}, 400)
    titulos = {str(k): str(v).strip()[:90] for k, v in (q.get("titulos") or {}).items() if str(v).strip()}
    t.update(elegidos=elegidos, formato_clips=formato, silencios=bool(q.get("silencios", True)), titulos=titulos,
             subs=S.subs_pedidos(q.get("subs")), indicaciones=(q.get("indicaciones") or "").strip()[:600],
             fase="cortar", estado="en cola", paso=4)
    S.escribir(t); S.COLA.put(t["id"])
    return JSONResponse(S.publico(t))

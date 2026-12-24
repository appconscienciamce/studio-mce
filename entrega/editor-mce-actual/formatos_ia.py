"""FORMATOS CON IA de Tu Editor Consciente (la base, 2026-11-25). Alex: "sumalas a la app del editor".
Para los estilos que necesitan decidir algo (qué imagen va en qué palabra, qué dice cada panel), un PLANIFICADOR
(Claude vía ApiMart) lee lo que dijo la persona y arma el plan; las imágenes se generan con ApiMart en paralelo; después
corre el motor de cada estilo. Costo aprox.: USD 0,05-0,10 por video (cuenta ApiMart del servidor).

Estilos:  basico · basico-fotos · neon · puntos · paneles · explicador · cine · cine-fotos
Uso:      run(estilo, carpeta_trabajo, bruto_mp4, final_mp4, titulo="", cta="", log=ruta)
"""
import concurrent.futures as cf
import json, os, re, shutil, subprocess, sys

import studio_home as _home
PY = _home.venv_python()
E = str(_home.MOTOR)
sys.path.insert(0, str(_home.CREATIVOS / "metodo-6c" / "scripts"))
sys.path.insert(0, str(_home.CREATIVOS))
MODELO_TEXTO = os.environ.get("EDITOR_LLM", "claude-sonnet-5-5")
MODELO_IMG = os.environ.get("EDITOR_IMG", "gpt-image-2")

ESTILOS = {
    "basico": "Básico", "basico-fotos": "Básico con fotos", "neon": "Tarjetas de luz", "puntos": "Ilustración",
    "paneles": "Paneles", "explicador": "Explicador", "cine": "Cine", "cine-fotos": "Cine con imágenes",
}
ESTILOS_HF = ("paneles", "explicador")      # necesitan el renderizador HyperFrames: apagados salvo enable_hyperframes
if not _home.hyperframes_enabled():
    for _k in ESTILOS_HF:
        ESTILOS.pop(_k, None)
ESTILO_IMG = {
    "neon": "mystical cinematic digital art, deep purple and warm gold glowing light, rich detail, vertical 3:4 composition",
    "puntos": "stippling dot illustration made of thousands of tiny white dots on pure black, high contrast, spiritual and minimal, vertical 9:16",
    "foto": "photorealistic cinematic photo, natural light, shallow depth of field, vertical 9:16",
    "cine": "photorealistic cinematic still, anamorphic film look, warm tones, horizontal 4:3",
    "paneles": "cinematic digital art, warm gold and deep purple light, vertical 3:4",
}

def _cancelado(log):
    return os.path.exists(os.path.join(os.path.dirname(log), "cancelado"))


def sh(cmd, log, cwd=None):
    if _cancelado(log):
        raise Cancelado()
    with open(log, "a", encoding="utf-8") as lf:
        lf.write("\n$ " + " ".join(map(str, cmd)) + "\n"); lf.flush()
        r = subprocess.run(list(map(str, cmd)), cwd=cwd, stdout=lf, stderr=subprocess.STDOUT, text=True)
    if _cancelado(log):
        raise Cancelado()
    if r.returncode:
        raise RuntimeError(open(log, encoding="utf-8", errors="ignore").read()[-700:])


def duracion(v):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", v],
                                capture_output=True, text=True).stdout)


def palabras(bruto, d, log):
    """[[palabra, ini, fin], ...] del video ya cortado (se guarda para reusar)"""
    f = os.path.join(d, "palabras_ia.json")
    if os.path.exists(f):
        return json.load(open(f, encoding="utf-8"))
    pb = os.path.join(d, "recepcion", "palabras_bruto.json")      # ya alineadas por el control del corte: no transcribir otra vez
    if os.path.exists(pb) and os.path.getmtime(pb) >= os.path.getmtime(bruto) - 5:
        w = [[str(p).strip(), round(float(a), 2), round(float(b), 2)] for p, a, b in json.load(open(pb, encoding="utf-8")) if str(p).strip()]
        if w:
            json.dump(w, open(f, "w", encoding="utf-8"), ensure_ascii=False)
            return w
    sh([PY, "-c", f"""
import json, subprocess, numpy as np
from faster_whisper import WhisperModel
raw = subprocess.run(["ffmpeg","-v","error","-i",{bruto!r},"-ac","1","-ar","16000","-f","s16le","-"], capture_output=True).stdout
m = WhisperModel({os.environ.get("MODELO_ESCUCHA", "medium")!r}, device="cpu", compute_type="int8", cpu_threads={max(4, os.cpu_count() or 4)})
seg, _ = m.transcribe(np.frombuffer(raw, np.int16).astype(np.float32)/32768, language="es", word_timestamps=True, beam_size=1)
w = [[x.word.strip(), round(x.start,2), round(x.end,2)] for s in seg for x in s.words if x.word.strip()]
json.dump(w, open({f!r},"w",encoding="utf-8"), ensure_ascii=False)
"""], log)
    return json.load(open(f, encoding="utf-8"))


EXTRA = ""


def llm(sistema, pedido, log, extra=None):
    """Claude vía ApiMart. ApiMart puede responder en partes (SSE) aunque se pida sin streaming: se juntan."""
    import apimart, urllib.request
    extra = EXTRA if extra is None else extra
    if extra:   # indicaciones de la persona y su marca (Pedí cambios / Indicaciones / Mi marca)
        pedido = pedido + "\n\n" + extra
    cuerpo = {"model": MODELO_TEXTO, "max_tokens": 16000, "reasoning_effort": "low",   # sin esto el modelo gasta todo pensando y no escribe el plan "temperature": 0.4, "stream": False,
              "messages": [{"role": "system", "content": sistema}, {"role": "user", "content": pedido}]}
    req = urllib.request.Request(apimart.BASE + "/chat/completions", method="POST", data=json.dumps(cuerpo).encode(),
                                 headers={"Authorization": "Bearer " + apimart._clave(), "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=240) as r:
        crudo = r.read().decode("utf-8", errors="ignore")
    txt = ""
    if crudo.lstrip().startswith("data:"):
        for linea in crudo.splitlines():
            linea = linea.strip()
            if not linea.startswith("data:") or linea.endswith("[DONE]"):
                continue
            try:
                ch = json.loads(linea[5:].strip())["choices"][0]
                txt += (ch.get("delta") or {}).get("content") or (ch.get("message") or {}).get("content") or ""
            except Exception:
                pass
    else:
        try:
            txt = json.loads(crudo)["choices"][0]["message"]["content"]
        except Exception:
            raise RuntimeError(f"planificador sin respuesta: {crudo[:300]}")
    open(log, "a", encoding="utf-8").write("\n[plan]\n" + txt[:4000] + "\n")
    m = re.search(r"\{.*\}", txt, re.S)
    if not m:
        raise RuntimeError("el planificador no devolvió JSON")
    return json.loads(m.group(0))


def llm_vision(rutas, tipo, album="", nombre=""):
    """MIS FOTOS Y VIDEOS: la IA mira una foto (o la tira de 3 cuadros de un video) y escribe en una línea qué se ve.
    Se hace una sola vez por archivo, al subirlo. Claude vía ApiMart con la imagen achicada (~USD 0,002)."""
    import apimart, urllib.request
    from recursos import imagen_b64
    pista = (f"Está en el álbum «{album}». " if album else "") + (f"El archivo se llama «{nombre}». " if nombre else "")
    txt = ("Esto es un VIDEO: ves 3 cuadros (inicio, medio y final) de izquierda a derecha. Contá también el movimiento. "
           if tipo == "video" else "Esto es una FOTO. ")
    pedido = (txt + pista + "Describí en español, en UNA línea de máximo 30 palabras, qué se ve, para que un editor de video "
              "la encuentre después: el lugar (si es reconocible, nombralo: ej. pirámides de Giza, templo de Karnak), quién aparece "
              "(una persona de espaldas, un grupo, nadie), qué hace, objetos importantes, luz y ambiente. Sin adornos ni opiniones. "
              "Respondé SOLO la línea.")
    contenido = [{"type": "text", "text": pedido}] + [
        {"type": "image_url", "image_url": {"url": "data:image/jpeg;base64," + imagen_b64(r)}} for r in rutas]
    cuerpo = {"model": MODELO_TEXTO, "max_tokens": 400, "reasoning_effort": "low", "stream": False,
              "messages": [{"role": "user", "content": contenido}]}
    req = urllib.request.Request(apimart.BASE + "/chat/completions", method="POST", data=json.dumps(cuerpo).encode(),
                                 headers={"Authorization": "Bearer " + apimart._clave(), "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=120) as r:
        crudo = r.read().decode("utf-8", errors="ignore")
    out = ""
    if crudo.lstrip().startswith("data:"):
        for linea in crudo.splitlines():
            linea = linea.strip()
            if linea.startswith("data:") and not linea.endswith("[DONE]"):
                try:
                    ch = json.loads(linea[5:].strip())["choices"][0]
                    out += (ch.get("delta") or {}).get("content") or (ch.get("message") or {}).get("content") or ""
                except Exception:
                    pass
    else:
        out = json.loads(crudo)["choices"][0]["message"]["content"]
    return re.sub(r"\s+", " ", out).strip().strip('"')


# ---------------- MIS FOTOS Y VIDEOS en el plan ----------------
def catalogo(recursos):
    """el texto con la biblioteca de la persona que lee el planificador"""
    filas = []
    for i, r in enumerate(recursos, 1):
        extra = f", {r['dur']:.0f} s" if r["tipo"] == "video" and r.get("dur") else ""
        filas.append(f"R{i} ({r['tipo']}{extra}{', ' + r['orient'] if r.get('orient') else ''}): {r['etiqueta']}")
    return "\n".join(filas)


REGLAS_PROPIAS = ("FOTOS Y VIDEOS PROPIOS DE LA PERSONA (son reales, de su vida: tienen prioridad sobre cualquier imagen inventada):\n"
                  "{cat}\n"
                  "Usá uno de estos (por su código R) solo cuando encaje con lo que dice en ese momento (el lugar, la situación, la idea). "
                  "Cada código una sola vez. Un video propio puede durar de 2 a 4 s. Si en las indicaciones pide un archivo puntual "
                  "para un momento, respetalo.")


def elegir_propios(plan_items, recursos, prompt_permitido):
    """normaliza lo que devolvió el planificador: cada item queda con 'recurso' (ruta, tipo, dur) o 'prompt' (o se descarta)"""
    out, usados = [], set()
    for it in plan_items or []:
        if isinstance(it, (list, tuple)) and len(it) >= 3:
            it = {"de": it[0], "a": it[1], ("recurso" if re.fullmatch(r"\s*R\d+\s*", str(it[2])) else "prompt"): it[2]}
        if not isinstance(it, dict):
            continue
        cod = str(it.get("recurso") or "").strip().upper()
        m = re.fullmatch(r"R(\d+)", cod)
        if m and 1 <= int(m.group(1)) <= len(recursos) and cod not in usados:
            usados.add(cod)
            out.append({**it, "r": recursos[int(m.group(1)) - 1]})
        elif prompt_permitido and it.get("prompt"):
            out.append({k: v for k, v in it.items() if k != "recurso"})
    return out


def desde_video(r, largo):
    """de qué segundo del video propio arrancar: evita el primer segundo (suele moverse la cámara)"""
    dur = float(r.get("dur") or 0)
    if dur <= largo + 0.5:
        return 0.0
    return round(min(dur - largo - 0.2, max(0.8, dur * 0.2)), 2)


def anotar_usados(d, items):
    """guarda qué archivo propio cayó en qué momento (la app lo muestra en el video terminado)"""
    us = [{"id": it["r"]["id"], "de": it.get("de"), "a": it.get("a")} for it in items if it.get("r")]
    json.dump(us, open(os.path.join(d, "recursos_usados.json"), "w", encoding="utf-8"), ensure_ascii=False)


def imagenes(pedidos, d, log, size="3:4"):
    """pedidos: [(nombre.png, prompt), ...] -> se generan en paralelo en <d>/img/"""
    import gen_img
    os.makedirs(os.path.join(d, "img"), exist_ok=True)

    def una(nombre, prompt):
        salida = os.path.join(d, "img", nombre)
        if os.path.exists(salida):
            return salida
        for intento in range(2):
            r = gen_img.img(prompt, salida, modelo=MODELO_IMG, size=size)
            if r.get("estado") == "ok":
                return salida
        open(log, "a", encoding="utf-8").write(f"\n[imagen fallida] {nombre}: {str(r)[:200]}\n")
        return None
    with cf.ThreadPoolExecutor(4) as ex:
        res = list(ex.map(lambda p: una(*p), pedidos))
    return res


def texto_con_tiempos(w):
    return " ".join(f"{p}@{a:.1f}" for p, a, _ in w)


def silencio(d, dur):
    f = os.path.join(d, "musica.mp3")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo", "-t", f"{dur + 5:.1f}",
                    "-c:a", "libmp3lame", "-b:a", "64k", f], check=True)
    return f


def claves_sueltas(claves):
    """los subs comparan palabra por palabra: 'salto cuántico' nunca se resaltaba. Se queda con la palabra más larga de cada una."""
    out = []
    for c in claves:
        c = (c.get("palabra") or c.get("texto") or "") if isinstance(c, dict) else str(c)
        ps = [re.sub(r"[^\wáéíóúñü]", "", x.lower()) for x in c.split()]
        ps = [x for x in ps if len(x) > 2] or ps
        if ps and ps[0]: out.append(max(ps, key=len))
    return out


def cara(bruto):
    """(centro y, arriba de la cabeza y, menton y) aproximados en un lienzo 1080x1920"""
    try:
        import numpy as np, mediapipe as mp
        from mediapipe.tasks.python import vision, BaseOptions
        det = vision.FaceLandmarker.create_from_options(vision.FaceLandmarkerOptions(
            base_options=BaseOptions(model_asset_path=f"{E}/modelos/face_landmarker.task")))
        dur = duracion(bruto); ys, tops, chins = [], [], []
        for t in np.linspace(1, max(1.5, dur - 1), 7):
            r = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.2f}", "-i", bruto, "-frames:v", "1", "-vf",
                                "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                               capture_output=True).stdout
            if len(r) != 1080 * 1920 * 3: continue
            res = det.detect(mp.Image(image_format=mp.ImageFormat.SRGB, data=np.frombuffer(r, np.uint8).reshape(1920, 1080, 3).copy()))
            if res.face_landmarks:
                y = [p.y * 1920 for p in res.face_landmarks[0]]
                ys.append(np.mean(y)); tops.append(min(y) - (max(y) - min(y)) * 0.35); chins.append(max(y))
        if ys:
            return float(np.median(ys)), float(np.median(tops)), float(np.median(chins))
    except Exception:
        pass
    return 900.0, 520.0, 1150.0


def titulo_partes(titulo):
    """'¿Seguís pagándole|a un EDITOR?' -> (over, texto, palabra dorada)"""
    if not titulo:
        return None
    partes = titulo.split("|")
    over, texto = (partes[0], partes[1]) if len(partes) > 1 else ("", partes[0])
    dor = next((p for p in texto.split() if re.sub(r"[^\wÁÉÍÓÚÑ]", "", p).isupper() and len(re.sub(r"[^\w]", "", p)) > 1), "")
    texto = " ".join(p.lower() if p == dor else p for p in texto.split())
    return {"over": over.upper().strip(), "texto": texto.strip(), "dorada": dor.lower()}


SIS = ("Sos el editor de video de la base. Recibís la transcripción de un video vertical de una persona hablando a cámara, "
       "con el segundo de cada palabra (palabra@segundo). Devolvés SOLO un JSON válido, sin texto extra. Español rioplatense. "
       "Elegí momentos que coincidan EXACTO con la palabra que nombra la idea. Prompts de imagen en inglés, concretos y visuales, "
       "sin texto escrito en la imagen y sin describir lo que NO debe aparecer.")


# ---------------- estilos ----------------
ESTILOS_PROPIOS = ("basico", "basico-fotos", "cine", "cine-fotos")   # donde entran las fotos y videos de la persona


def run(estilo, d, bruto, final, titulo="", cta="", log=None, extra="", recursos=None, subs=None):
    """subs = subtítulos configurables (letra, palabras por renglón, resaltado): solo Básico y Básico con fotos; los demás estilos traen los suyos"""
    global EXTRA
    EXTRA = extra or ""
    log = log or os.path.join(d, "registro.txt")
    w = palabras(bruto, d, log)
    dur = duracion(bruto)
    tx = texto_con_tiempos(w)
    tit = titulo_partes(titulo)
    recursos = recursos if estilo in ESTILOS_PROPIOS else []
    propios = REGLAS_PROPIAS.format(cat=catalogo(recursos)) + "\n" if recursos else ""


    if estilo in ("basico", "basico-fotos"):
        props = os.path.join(d, "props_ia.json")
        json.dump({"palabras": [{"w": p, "ini": a, "fin": b} for p, a, b in w]}, open(props, "w", encoding="utf-8"), ensure_ascii=False)
        pedir_fotos = estilo == "basico-fotos"
        if recursos:
            item = ('{"de": palabra_inicio_exacta, "a": palabra_fin_exacta, "recurso": "R3"}'
                    + (' o, si ningún archivo propio encaja, {"de": ..., "a": ..., "prompt": "image prompt"}' if pedir_fotos else ''))
            pide = (f', "broll": [{item}, ... 3 a 6 en total, en orden, sin pisarse, de 1.5 a 3 s cada una (video propio: hasta 4 s)'
                    + (']' if pedir_fotos else '; solo archivos propios; si ninguno encaja, lista vacía]'))
        else:
            pide = ', "broll": [[palabra_inicio_exacta, palabra_fin_exacta, "image prompt"], ... 3 a 5, en orden, de 1.5 a 3 s cada una]' if pedir_fotos else ''
        plan = llm(SIS, f"""Transcripción ({dur:.1f} s): {tx}
{propios}Devolvé {{"italica": [3 a 6 palabras clave EXACTAS de la transcripción],
 "titulo": {{"over": "LÍNEA CHICA EN MAYÚSCULAS (2-4 palabras)", "texto": "línea grande corta (3-5 palabras)", "dorada": "una palabra de 'texto'"}}
 {pide}}}
El título toca el dolor o la idea central de lo que dice.""", log)
        titulo_d = tit or plan.get("titulo")
        video = bruto
        if recursos and plan.get("broll"):
            items = elegir_propios(plan["broll"], recursos, pedir_fotos)
            pend = [(f"b{i}.png", f"{it['prompt']}. {ESTILO_IMG['foto']}") for i, it in enumerate(items) if not it.get("r")]
            rutas = dict(zip([n for n, _ in pend], imagenes(pend, d, log, size="9:16"))) if pend else {}
            br = []
            for i, it in enumerate(items):
                if it.get("r"):
                    r = it["r"]
                    br.append([it["de"], it["a"], r["ruta"]] + ([desde_video(r, 4)] if r["tipo"] == "video" else []))
                elif rutas.get(f"b{i}.png"):
                    br.append([it["de"], it["a"], rutas[f"b{i}.png"]])
            anotar_usados(d, items)
            if br:
                cfg = os.path.join(d, "broll_ia.json")
                json.dump({"video": bruto, "props": props, "broll": br, "salida": os.path.join(d, "broll_ia.mp4"), "preset": "veryfast", "crf": 16,
                           "encajar_horizontales": True}, open(cfg, "w", encoding="utf-8"), ensure_ascii=False)
                sh([PY, str(_home.CREATIVOS / "broll_reel.py"), cfg], log)
                video = os.path.join(d, "broll_ia.mp4")
        elif pedir_fotos and plan.get("broll"):
            nombres = [(f"b{i}.png", f"{pr}. {ESTILO_IMG['foto']}") for i, (_, _, pr) in enumerate(plan["broll"])]
            rutas = imagenes(nombres, d, log, size="9:16")
            br = [[a, b, r] for (a, b, _), r in zip(plan["broll"], rutas) if r]
            cfg = os.path.join(d, "broll_ia.json")
            json.dump({"video": bruto, "props": props, "broll": br, "salida": os.path.join(d, "broll_ia.mp4"), "preset": "veryfast", "crf": 16}, open(cfg, "w", encoding="utf-8"), ensure_ascii=False)
            sh([PY, str(_home.CREATIVOS / "broll_reel.py"), cfg], log)
            video = os.path.join(d, "broll_ia.mp4")
        cfg = os.path.join(d, "subs_ia.json")
        json.dump({"video": video, "props": props, "guion": " ".join(p for p, _, _ in w), "salida": final, "y": 1240, "preset": "veryfast", "crf": 20,
                   "italica": plan.get("italica", []), "titulo_dorado": dict(titulo_d or {}, y=130), **({"subs_opciones": subs} if subs else {})},
                  open(cfg, "w", encoding="utf-8"), ensure_ascii=False)
        sh([PY, str(_home.CREATIVOS / "subtitular_reel.py"), cfg], log)
        return

    if estilo in ("cine", "cine-fotos"):
        pal = os.path.join(d, "palabras_ia.json")
        gancho = titulo
        broll = []
        if recursos:
            con_ia = estilo == "cine-fotos"
            item = ('{"de": segundo_inicio, "a": segundo_fin, "recurso": "R3"}'
                    + (' o, si ningún archivo propio encaja, {"de": s, "a": s, "prompt": "image prompt"}' if con_ia else ''))
            plan = llm(SIS, f"""Transcripción ({dur:.1f} s): {tx}
{propios}Devolvé {{"gancho": "frase fija arriba en 2 renglones separados con |, máximo 7 palabras en total",
 "broll": [{item}, ... 3 a 6 en total, en orden, sin pisarse, de 1.5 a 3 s cada una (video propio: hasta 4 s){'' if con_ia else '; solo archivos propios; si ninguno encaja, lista vacía'}]}}""", log)
            gancho = gancho or plan.get("gancho", "Mirá esto|hasta el final")
            items = elegir_propios(plan.get("broll"), recursos, con_ia)
            pend = [(f"c{i}.png", f"{it['prompt']}. {ESTILO_IMG['cine']}") for i, it in enumerate(items) if not it.get("r")]
            rutas = dict(zip([n for n, _ in pend], imagenes(pend, d, log, size="4:3"))) if pend else {}
            for i, it in enumerate(items):
                try:
                    a, b = float(it["de"]), float(it["a"])
                except (KeyError, TypeError, ValueError):
                    continue
                if it.get("r"):
                    r = it["r"]
                    broll.append([a, b, r["ruta"]] + ([desde_video(r, b - a)] if r["tipo"] == "video" else []))
                elif rutas.get(f"c{i}.png"):
                    broll.append([a, b, rutas[f"c{i}.png"]])
            anotar_usados(d, items)
        elif estilo == "cine-fotos" or not gancho:
            plan = llm(SIS, f"""Transcripción ({dur:.1f} s): {tx}
Devolvé {{"gancho": "frase fija arriba en 2 renglones separados con |, máximo 7 palabras en total"
 {', "broll": [[segundo_inicio, segundo_fin, "image prompt"], ... 3 a 5, de 1.5 a 3 s cada una, sin pisarse]' if estilo == 'cine-fotos' else ''}}}""", log)
            gancho = gancho or plan.get("gancho", "Mirá esto|hasta el final")
            if estilo == "cine-fotos":
                nombres = [(f"c{i}.png", f"{pr}. {ESTILO_IMG['cine']}") for i, (_, _, pr) in enumerate(plan.get("broll", []))]
                rutas = imagenes(nombres, d, log, size="4:3")
                broll = [[a, b, r] for (a, b, _), r in zip(plan.get("broll", []), rutas) if r]
        cmd = [PY, f"{E}/estilos/E5-cine/cine.py", bruto, final, gancho, "--palabras", pal]
        if broll:
            bj = os.path.join(d, "cine_broll.json"); json.dump(broll, open(bj, "w", encoding="utf-8"))
            cmd += ["--broll", bj]
        sh(cmd, log, cwd=d)
        return

    if estilo in ("neon", "puntos"):
        P = os.path.join(d, "corto"); os.makedirs(os.path.join(P, "imagenes"), exist_ok=True)
        shutil.copy(bruto, os.path.join(P, "crudo.mp4"))
        json.dump(w, open(os.path.join(P, "palabras.json"), "w", encoding="utf-8"), ensure_ascii=False)
        silencio(P, dur)
        centro, tope, menton = cara(bruto)
        # los subs van debajo del menton (Alex 12-10: le tapaban la cara); el video ya viene cortado: sin otra pasada de silencios ni zoom
        y_subs = int(min(1600, max(1320, menton + 110)))
        n_img = max(4, min(14, round(dur / 10)))
        n_cla = max(4, min(14, round(dur / 12))); n_med = max(3, min(10, round(dur / 15)))   # Alex 12-10: "no destacás ninguna palabra"     # una imagen cada ~10 s (antes 3-6 fijas: en 2 min casi no se veian)
        if estilo == "neon":
            plan = llm(SIS, f"""Transcripción ({dur:.1f} s): {tx}
Estilo: tarjetas de luz (imágenes chicas con borde de neón que aparecen sobre la cabeza cuando nombra algo visual).
Devolvé {{"claves": [{n_cla} a {n_cla + 3} palabras SUELTAS (una sola palabra cada una, tal como se dice) que salen enormes: las de más peso emocional, repartidas en todo el video], "medianas": [[s, s], ... {n_med} a {n_med + 2} frases cortas de énfasis (1.5 a 4 s) que salen en letra gruesa], "tarjetas": [{{"de": s, "a": s, "prompt": "..."}}, ... {n_img - 1} a {n_img + 1}, de 2 a 3.5 s, sin pisarse, repartidas a lo largo de TODO el video]}}
Solo cosas que se pueden ver (objetos, lugares, símbolos, escenas). Si nombra algo abstracto, buscale una imagen concreta que lo represente.""", log)
            items = plan.get("tarjetas", [])
            rutas = imagenes([(f"t{i}.png", f"{t['prompt']}. {ESTILO_IMG['neon']}") for i, t in enumerate(items)], os.path.join(P), log, size="3:4")
            for r in rutas:
                if r: shutil.copy(r, os.path.join(P, "imagenes", os.path.basename(r)))
            abajo = int(max(430, min(700, tope - 20)))
            tarjetas = [{"img": f"t{i}.png", "de": t["de"], "a": t["a"], "cx": 400 if i % 2 == 0 else 690, "abajo": abajo, "w": 300,
                         **({"sfx": "whoosh", "vol": 0.15} if i % 2 == 0 else {})} for i, (t, r) in enumerate(zip(items, rutas)) if r]
            plan_c = {"inicio": 0.0, "fin": round(dur - 0.05, 2), "subs": "santiago", "y_subs": y_subs, "salida": "final.mp4",
                      "cortes": [], "claves": claves_sueltas(plan.get("claves", [])), "tarjetas": tarjetas}
        else:
            plan = llm(SIS, f"""Transcripción ({dur:.1f} s): {tx}
Estilo: ilustraciones de puntitos a pantalla completa en los momentos fuertes.
Devolvé {{"claves": [{n_cla} a {n_cla + 3} palabras SUELTAS (una sola palabra cada una, tal como se dice) que salen enormes: las de más peso emocional, repartidas en todo el video], "medianas": [[s, s], ... {n_med} a {n_med + 2} frases cortas de énfasis (1.5 a 4 s) que salen en letra gruesa], "broll": [{{"de": s, "a": s, "prompt": "..."}}, ... {n_img - 1} a {n_img + 1}, de 1.8 a 3 s, sin pisarse, repartidas a lo largo de TODO el video]}}""", log)
            items = plan.get("broll", [])
            rutas = imagenes([(f"p{i}.png", f"{t['prompt']}. {ESTILO_IMG['puntos']}") for i, t in enumerate(items)], os.path.join(P), log, size="9:16")
            for r in rutas:
                if r: shutil.copy(r, os.path.join(P, "imagenes", os.path.basename(r)))
            plan_c = {"inicio": 0.0, "fin": round(dur - 0.05, 2), "subs": "santiago", "y_subs": y_subs, "salida": "final.mp4",
                      "cortes": [], "claves": claves_sueltas(plan.get("claves", [])),
                      "broll": [{"img": f"p{i}.png", "de": t["de"], "a": t["a"], "sfx": "whoosh", "vol": 0.14} for i, (t, r) in enumerate(zip(items, rutas)) if r]}
        plan_c["audio_listo"] = True
        plan_c["sin_silencios"] = True; plan_c["zoom"] = False; plan_c["cara_y"] = int(centro)
        plan_c["medianas"] = [m[:2] for m in plan.get("medianas", []) if isinstance(m, list) and len(m) >= 2 and all(isinstance(x, (int, float)) for x in m[:2])]
        json.dump(plan_c, open(os.path.join(P, "plan.json"), "w", encoding="utf-8"), ensure_ascii=False)
        sh([PY, f"{E}/editar_corto.py", P], log, cwd=P)
        shutil.copy(os.path.join(P, "final.mp4"), final)
        return

    if estilo in ESTILOS_HF and not _home.hyperframes_enabled():
        raise RuntimeError("Este estilo animado está desactivado en esta instalación (ver docs/LOCAL_MODE.md).")

    if estilo == "explicador":
        R = os.path.join(d, "e4", "recepcion"); os.makedirs(R, exist_ok=True)
        D4 = os.path.dirname(R)
        shutil.copy(bruto, os.path.join(R, "bruto.mp4"))
        json.dump(w, open(os.path.join(R, "palabras_bruto.json"), "w", encoding="utf-8"), ensure_ascii=False)
        doc = open(_home.PAQUETE / "motor" / "armar_e4.py", encoding="utf-8").read().split('"""')[1]
        plan = llm(SIS, f"""Transcripción ({dur:.1f} s): {tx}
Armá el plan_e4.json del estilo EXPLICADOR siguiendo EXACTO este formato y sus tipos de escena:
{doc}
Tipos de escena PERMITIDOS (no inventes otros): gancho, telefono, ventana, archivo, antes_despues, chips, comparacion, tarjetas, grilla, terminal, cta, placa_final.
Reglas: escenas en orden, sin pisarse, cubriendo de 0 a {dur:.1f}; la cara se ve al menos un tercio del video (escenas "telefono");
textos cortos (3 a 6 palabras); montos en USD; nada inventado que no diga la persona; usá "cta" al final solo si pide comentar.
"marca": {{"acento": "#C98A1E", "fondo": "#F3E6D8", "tinta": "#2A1F1A", "verde": "#22A55A", "nombre": "la base", "cierre": "Seguime"}},
"musica" vacío. Devolvé SOLO el JSON del plan.""", log)
        validas = {"gancho", "telefono", "ventana", "archivo", "antes_despues", "chips", "comparacion", "tarjetas", "grilla",
                   "terminal", "cta", "placa_final"}
        esc = []
        for e_ in plan.get("escenas", []):
            if e_.get("tipo") not in validas:   # el planificador inventó una escena: queda la cara en el celular
                e_ = {"tipo": "telefono", "de": e_.get("de", 0), "a": e_.get("a", 0), "etiqueta": e_.get("etiqueta", "")}
            esc.append(e_)
        plan["escenas"] = esc
        plan["musica"] = ""; plan.setdefault("marca", {})
        json.dump(plan, open(os.path.join(D4, "plan_e4.json"), "w", encoding="utf-8"), ensure_ascii=False)
        sh([PY, "motor/armar_e4.py", D4, "--workers", "3"], log, cwd=str(_home.PAQUETE))
        shutil.copy(os.path.join(D4, "final_e4.mp4"), final)
        return

    if estilo == "paneles":
        D3 = os.path.join(d, "e3"); P3 = os.path.join(D3, "proy"); os.makedirs(os.path.join(P3, "assets", "img"), exist_ok=True)
        os.makedirs(os.path.join(P3, "assets", "sfx"), exist_ok=True)
        plan = llm(SIS, f"""Transcripción ({dur:.1f} s): {tx}
Estilo PANELES: título de entrada, la cámara se achica en un marco mientras aparece un panel tipo app, tarjetas en 3D, frase grande y placa final.
Devolvé {{
 "titulo": {{"over": "2-3 PALABRAS", "texto": "frase corta", "dorada": "una palabra de texto"}},
 "chat": {{"de": s, "a": s, "pedido": "lo que se le pide a la IA en 1 frase", "items": ["paso 1", "paso 2", "paso 3"]}},
 "imagenes": {{"de": s, "a": s, "over": "2-4 PALABRAS", "titulo": "frase corta", "dorada": "palabra", "prompts": ["...", "...", "..."]}},
 "frase": {{"de": s, "a": s, "over": "2-4 PALABRAS", "texto": "frase muy corta", "dorada": "palabra"}},
 "circulos": [{{"de": s, "a": s, "prompt": "...", "etiqueta": "1-2 palabras"}}, ... 0 a 2],
 "claves": [palabras clave del subtítulo]
}}
Tiempos: título de 0 a 3; chat entre 3 y 9 s de largo; imagenes 3.5 a 4.5 s; frase 2.5 a 3 s; nada se pisa; todo termina antes de {dur - 0.5:.1f}.""", log)
        pedidos = [(f"i{i}.png", f"{p}. {ESTILO_IMG['paneles']}") for i, p in enumerate(plan["imagenes"]["prompts"][:3])]
        pedidos += [(f"g{i}.png", f"{c['prompt']}. {ESTILO_IMG['paneles']}") for i, c in enumerate(plan.get("circulos", [])[:2])]
        rutas = imagenes(pedidos, D3, log, size="3:4")
        for r in rutas:
            if r: shutil.copy(r, os.path.join(P3, "assets", "img", os.path.basename(r)))
        shutil.copy(bruto, os.path.join(P3, "assets", "cam.mp4"))
        sfx_dir = _home.MOTOR / "e3" / "proy" / "assets" / "sfx"
        for f in os.listdir(sfx_dir):
            shutil.copy(sfx_dir / f, os.path.join(P3, "assets", "sfx", f))
        silencio(os.path.join(P3, "assets"), dur)
        plan["dur"] = round(dur, 2)
        json.dump(plan, open(os.path.join(D3, "plan_e3.json"), "w", encoding="utf-8"), ensure_ascii=False)
        json.dump([[p, a] for p, a, _ in w], open(os.path.join(D3, "palabras_out.json"), "w", encoding="utf-8"), ensure_ascii=False)
        sh([PY, str(_home.EDITOR / "armar_e3_plan.py"), P3, os.path.join(D3, "palabras_out.json"), os.path.join(D3, "plan_e3.json")], log)
        sh([_home.hyperframes_bin(), "render", "--output", final], log, cwd=P3)
        return

    raise ValueError(f"estilo desconocido: {estilo}")

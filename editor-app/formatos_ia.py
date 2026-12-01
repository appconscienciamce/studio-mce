"""FORMATOS CON IA de Tu Editor Consciente (SINAPSIS, 2026-11-25). Alex: "sumalas a la app del editor".
Para los estilos que necesitan decidir algo (qué imagen va en qué palabra, qué dice cada panel), un PLANIFICADOR
(Claude vía ApiMart) lee lo que dijo la persona y arma el plan; las imágenes se generan con ApiMart en paralelo; después
corre el motor de cada estilo. Costo aprox.: USD 0,05-0,10 por video (cuenta ApiMart del servidor).

Estilos:  basico · basico-fotos · neon · puntos · paneles · explicador · cine · cine-fotos
Uso:      run(estilo, carpeta_trabajo, bruto_mp4, final_mp4, titulo="", cta="", log=ruta)
"""
import concurrent.futures as cf
import json, os, re, shutil, subprocess, sys

PY = "/opt/creativos/venv-wx/bin/python"
E = "/opt/creativos/edicion"
sys.path.insert(0, "/opt/creativos/metodo-6c/scripts")
sys.path.insert(0, "/opt/creativos")
MODELO_TEXTO = os.environ.get("EDITOR_LLM", "claude-sonnet-5-5")
MODELO_IMG = os.environ.get("EDITOR_IMG", "gpt-image-2")

ESTILOS = {
    "basico": "Básico", "basico-fotos": "Básico con fotos", "neon": "Tarjetas de luz", "puntos": "Ilustración",
    "paneles": "Paneles", "explicador": "Explicador", "cine": "Cine", "cine-fotos": "Cine con imágenes",
}
ESTILO_IMG = {
    "neon": "mystical cinematic digital art, deep purple and warm gold glowing light, rich detail, vertical 3:4 composition",
    "puntos": "stippling dot illustration made of thousands of tiny white dots on pure black, high contrast, spiritual and minimal, vertical 9:16",
    "foto": "photorealistic cinematic photo, natural light, shallow depth of field, vertical 9:16",
    "cine": "photorealistic cinematic still, anamorphic film look, warm tones, horizontal 4:3",
    "paneles": "cinematic digital art, warm gold and deep purple light, vertical 3:4",
}


# ---------------- utilidades ----------------
class Cancelado(Exception):
    pass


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
m = WhisperModel("medium", device="cpu", compute_type="int8", cpu_threads=4)
seg, _ = m.transcribe(np.frombuffer(raw, np.int16).astype(np.float32)/32768, language="es", word_timestamps=True)
w = [[x.word.strip(), round(x.start,2), round(x.end,2)] for s in seg for x in s.words if x.word.strip()]
json.dump(w, open({f!r},"w",encoding="utf-8"), ensure_ascii=False)
"""], log)
    return json.load(open(f, encoding="utf-8"))


def llm(sistema, pedido, log):
    """Claude vía ApiMart. ApiMart puede responder en partes (SSE) aunque se pida sin streaming: se juntan."""
    import apimart, urllib.request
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


def cara(bruto):
    """(centro y, arriba de la cabeza y) aproximados en un lienzo 1080x1920"""
    try:
        import numpy as np, mediapipe as mp
        from mediapipe.tasks.python import vision, BaseOptions
        det = vision.FaceLandmarker.create_from_options(vision.FaceLandmarkerOptions(
            base_options=BaseOptions(model_asset_path=f"{E}/modelos/face_landmarker.task")))
        dur = duracion(bruto); ys, tops = [], []
        for t in np.linspace(1, max(1.5, dur - 1), 7):
            r = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.2f}", "-i", bruto, "-frames:v", "1", "-vf",
                                "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                               capture_output=True).stdout
            if len(r) != 1080 * 1920 * 3: continue
            res = det.detect(mp.Image(image_format=mp.ImageFormat.SRGB, data=np.frombuffer(r, np.uint8).reshape(1920, 1080, 3).copy()))
            if res.face_landmarks:
                y = [p.y * 1920 for p in res.face_landmarks[0]]
                ys.append(np.mean(y)); tops.append(min(y) - (max(y) - min(y)) * 0.35)
        if ys:
            return float(np.median(ys)), float(np.median(tops))
    except Exception:
        pass
    return 900.0, 520.0


def titulo_partes(titulo):
    """'¿Seguís pagándole|a un EDITOR?' -> (over, texto, palabra dorada)"""
    if not titulo:
        return None
    partes = titulo.split("|")
    over, texto = (partes[0], partes[1]) if len(partes) > 1 else ("", partes[0])
    dor = next((p for p in texto.split() if re.sub(r"[^\wÁÉÍÓÚÑ]", "", p).isupper() and len(re.sub(r"[^\w]", "", p)) > 1), "")
    texto = " ".join(p.lower() if p == dor else p for p in texto.split())
    return {"over": over.upper().strip(), "texto": texto.strip(), "dorada": dor.lower()}


SIS = ("Sos el editor de video de SINAPSIS. Recibís la transcripción de un video vertical de una persona hablando a cámara, "
       "con el segundo de cada palabra (palabra@segundo). Devolvés SOLO un JSON válido, sin texto extra. Español rioplatense. "
       "Elegí momentos que coincidan EXACTO con la palabra que nombra la idea. Prompts de imagen en inglés, concretos y visuales, "
       "sin texto escrito en la imagen y sin describir lo que NO debe aparecer.")


# ---------------- estilos ----------------
def run(estilo, d, bruto, final, titulo="", cta="", log=None):
    log = log or os.path.join(d, "registro.txt")
    w = palabras(bruto, d, log)
    dur = duracion(bruto)
    tx = texto_con_tiempos(w)
    tit = titulo_partes(titulo)

    if estilo in ("basico", "basico-fotos"):
        props = os.path.join(d, "props_ia.json")
        json.dump({"palabras": [{"w": p, "ini": a, "fin": b} for p, a, b in w]}, open(props, "w", encoding="utf-8"), ensure_ascii=False)
        pedir_fotos = estilo == "basico-fotos"
        plan = llm(SIS, f"""Transcripción ({dur:.1f} s): {tx}
Devolvé {{"italica": [3 a 6 palabras clave EXACTAS de la transcripción],
 "titulo": {{"over": "LÍNEA CHICA EN MAYÚSCULAS (2-4 palabras)", "texto": "línea grande corta (3-5 palabras)", "dorada": "una palabra de 'texto'"}}
 {', "broll": [[palabra_inicio_exacta, palabra_fin_exacta, "image prompt"], ... 3 a 5, en orden, de 1.5 a 3 s cada una]' if pedir_fotos else ''}}}
El título toca el dolor o la idea central de lo que dice.""", log)
        titulo_d = tit or plan.get("titulo")
        video = bruto
        if pedir_fotos and plan.get("broll"):
            nombres = [(f"b{i}.png", f"{pr}. {ESTILO_IMG['foto']}") for i, (_, _, pr) in enumerate(plan["broll"])]
            rutas = imagenes(nombres, d, log, size="9:16")
            br = [[a, b, r] for (a, b, _), r in zip(plan["broll"], rutas) if r]
            cfg = os.path.join(d, "broll_ia.json")
            json.dump({"video": bruto, "props": props, "broll": br, "salida": os.path.join(d, "broll_ia.mp4"), "preset": "veryfast", "crf": 16}, open(cfg, "w", encoding="utf-8"), ensure_ascii=False)
            sh([PY, "/opt/creativos/broll_reel.py", cfg], log)
            video = os.path.join(d, "broll_ia.mp4")
        cfg = os.path.join(d, "subs_ia.json")
        json.dump({"video": video, "props": props, "guion": " ".join(p for p, _, _ in w), "salida": final, "y": 1240, "preset": "veryfast", "crf": 20,
                   "italica": plan.get("italica", []), "titulo_dorado": dict(titulo_d or {}, y=130)},
                  open(cfg, "w", encoding="utf-8"), ensure_ascii=False)
        sh([PY, "/opt/creativos/subtitular_reel.py", cfg], log)
        return

    if estilo in ("cine", "cine-fotos"):
        pal = os.path.join(d, "palabras_ia.json")
        gancho = titulo
        broll = []
        if estilo == "cine-fotos" or not gancho:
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
        if estilo == "neon":
            plan = llm(SIS, f"""Transcripción ({dur:.1f} s): {tx}
Estilo: tarjetas de luz (imágenes chicas con borde de neón que aparecen sobre la cabeza cuando nombra algo visual).
Devolvé {{"claves": [4 a 7 palabras que salen grandes], "tarjetas": [{{"de": s, "a": s, "prompt": "..."}}, ... 3 a 6, de 1.8 a 3 s, sin pisarse]}}
Solo cosas que se pueden ver (objetos, lugares, símbolos). Nada para emociones abstractas.""", log)
            items = plan.get("tarjetas", [])
            rutas = imagenes([(f"t{i}.png", f"{t['prompt']}. {ESTILO_IMG['neon']}") for i, t in enumerate(items)], os.path.join(P), log, size="3:4")
            for r in rutas:
                if r: shutil.copy(r, os.path.join(P, "imagenes", os.path.basename(r)))
            _, tope = cara(bruto)
            abajo = int(max(430, min(700, tope - 20)))
            tarjetas = [{"img": f"t{i}.png", "de": t["de"], "a": t["a"], "cx": 400 if i % 2 == 0 else 690, "abajo": abajo, "w": 300,
                         **({"sfx": "whoosh", "vol": 0.15} if i % 2 == 0 else {})} for i, (t, r) in enumerate(zip(items, rutas)) if r]
            plan_c = {"inicio": 0.0, "fin": round(dur - 0.05, 2), "subs": "santiago", "y_subs": 1320, "salida": "final.mp4",
                      "cortes": [], "claves": [(c.get("palabra") or c.get("texto") or "") if isinstance(c, dict) else c for c in plan.get("claves", [])], "tarjetas": tarjetas}
        else:
            plan = llm(SIS, f"""Transcripción ({dur:.1f} s): {tx}
Estilo: ilustraciones de puntitos a pantalla completa en los momentos fuertes.
Devolvé {{"claves": [4 a 7 palabras que salen grandes], "broll": [{{"de": s, "a": s, "prompt": "..."}}, ... 3 a 5, de 1.8 a 3 s, sin pisarse]}}""", log)
            items = plan.get("broll", [])
            rutas = imagenes([(f"p{i}.png", f"{t['prompt']}. {ESTILO_IMG['puntos']}") for i, t in enumerate(items)], os.path.join(P), log, size="9:16")
            for r in rutas:
                if r: shutil.copy(r, os.path.join(P, "imagenes", os.path.basename(r)))
            plan_c = {"inicio": 0.0, "fin": round(dur - 0.05, 2), "subs": "santiago", "y_subs": 1320, "salida": "final.mp4",
                      "cortes": [], "claves": [(c.get("palabra") or c.get("texto") or "") if isinstance(c, dict) else c for c in plan.get("claves", [])],
                      "broll": [{"img": f"p{i}.png", "de": t["de"], "a": t["a"], "sfx": "whoosh", "vol": 0.14} for i, (t, r) in enumerate(zip(items, rutas)) if r]}
        plan_c["audio_listo"] = True
        json.dump(plan_c, open(os.path.join(P, "plan.json"), "w", encoding="utf-8"), ensure_ascii=False)
        sh([PY, f"{E}/editar_corto.py", P], log, cwd=P)
        shutil.copy(os.path.join(P, "final.mp4"), final)
        return

    if estilo == "explicador":
        R = os.path.join(d, "e4", "recepcion"); os.makedirs(R, exist_ok=True)
        D4 = os.path.dirname(R)
        shutil.copy(bruto, os.path.join(R, "bruto.mp4"))
        json.dump(w, open(os.path.join(R, "palabras_bruto.json"), "w", encoding="utf-8"), ensure_ascii=False)
        doc = open("/opt/estudio-ia/paquete/motor/armar_e4.py", encoding="utf-8").read().split('"""')[1]
        plan = llm(SIS, f"""Transcripción ({dur:.1f} s): {tx}
Armá el plan_e4.json del estilo EXPLICADOR siguiendo EXACTO este formato y sus tipos de escena:
{doc}
Tipos de escena PERMITIDOS (no inventes otros): gancho, telefono, ventana, archivo, antes_despues, chips, comparacion, tarjetas, grilla, terminal, cta, placa_final.
Reglas: escenas en orden, sin pisarse, cubriendo de 0 a {dur:.1f}; la cara se ve al menos un tercio del video (escenas "telefono");
textos cortos (3 a 6 palabras); montos en USD; nada inventado que no diga la persona; usá "cta" al final solo si pide comentar.
"marca": {{"acento": "#C98A1E", "fondo": "#F3E6D8", "tinta": "#2A1F1A", "verde": "#22A55A", "nombre": "SINAPSIS", "cierre": "Seguime"}},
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
        sh([PY, "motor/armar_e4.py", D4, "--workers", "3"], log, cwd="/opt/estudio-ia/paquete")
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
        for f in os.listdir("/opt/creativos/edicion/e3/proy/assets/sfx"):
            shutil.copy(os.path.join("/opt/creativos/edicion/e3/proy/assets/sfx", f), os.path.join(P3, "assets", "sfx", f))
        silencio(os.path.join(P3, "assets"), dur)
        plan["dur"] = round(dur, 2)
        json.dump(plan, open(os.path.join(D3, "plan_e3.json"), "w", encoding="utf-8"), ensure_ascii=False)
        json.dump([[p, a] for p, a, _ in w], open(os.path.join(D3, "palabras_out.json"), "w", encoding="utf-8"), ensure_ascii=False)
        sh(["python3", "/opt/editor-consciente/armar_e3_plan.py", P3, os.path.join(D3, "palabras_out.json"), os.path.join(D3, "plan_e3.json")], log)
        sh(["npx", "--yes", "hyperframes", "render", "--output", final], log, cwd=P3)
        return

    raise ValueError(f"estilo desconocido: {estilo}")

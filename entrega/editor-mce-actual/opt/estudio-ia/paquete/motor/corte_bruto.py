"""Corte en bruto + CONTROL automático. Corre después de recepcion.py.
Uso: python corte_bruto.py <carpeta> [--ancho W --alto H --cara_y Y]  (sin datos: se detecta vertical u horizontal solo)
Salida: <carpeta>/recepcion/bruto.mp4 (voz limpia, sin efectos) y control.md (APROBADO / FRENADO con motivos).
- fundido de audio de 30 ms en cada unión (sin "clic")
- zoom alternado SOLO en tramos de 2,5 s o más (los micro-cortes no saltan)
- control: re-transcribe con WhisperX; frena si hay 3+ palabras repetidas cerca, palabras partidas en una unión,
  o si el texto final se aleja del texto elegido."""
import json, os, re, subprocess, sys, unicodedata
from difflib import SequenceMatcher

D = sys.argv[1]
arg = lambda k, d: type(d)(sys.argv[sys.argv.index(k) + 1]) if k in sys.argv else d
R = os.path.join(D, "recepcion")
CRUDO = next(os.path.join(D, f) for f in sorted(os.listdir(D)) if f.lower().startswith("crudo."))
IDIOMA = arg("--idioma", "es")
import cv2 as _cv
_c = _cv.VideoCapture(CRUDO); _w, _h = _c.get(_cv.CAP_PROP_FRAME_WIDTH), _c.get(_cv.CAP_PROP_FRAME_HEIGHT); _c.release()
VERTICAL = _h > _w
W, H = arg("--ancho", 1080 if VERTICAL else 1920), arg("--alto", 1920 if VERTICAL else 1080)
CARA_Y = arg("--cara_y", 620 if VERTICAL else 330)
keep = json.load(open(os.path.join(R, "keep.json")))
VOZ = json.load(open(os.path.join(R, "voz.json"))) if os.path.exists(os.path.join(R, "voz.json")) else [[a, b, a, b] for a, b in keep]
COBERTURAS = []   # lugares donde mira el guion MIENTRAS habla: se tapan en la etapa de efectos (panel, marco, imagen)
def sh(*a):
    r = subprocess.run(a, capture_output=True, text=True)
    if r.returncode: print(r.stderr[-1500:]); sys.exit(1)
    return r

# ---------- mirada: ¿está mirando el guion (abajo) al inicio/fin de cada tramo? ----------
import cv2, mediapipe as mp
from mediapipe.tasks.python import vision, BaseOptions
DET = vision.FaceLandmarker.create_from_options(vision.FaceLandmarkerOptions(
    base_options=BaseOptions(model_asset_path=os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "modelos", "face_landmarker.task")), output_face_blendshapes=True, num_faces=1))
CAP = cv2.VideoCapture(CRUDO)
def abajo(t):
    CAP.set(cv2.CAP_PROP_POS_MSEC, t * 1000); ok, fr = CAP.read()
    if not ok: return None
    h, w = fr.shape[:2]; fr = fr[0:int(h * 0.62), int(w * 0.2):int(w * 0.8)]          # zona de la cara
    if fr.shape[1] < 900: fr = cv2.resize(fr, None, fx=2, fy=2)
    r = DET.detect(mp.Image(image_format=mp.ImageFormat.SRGB, data=cv2.cvtColor(fr, cv2.COLOR_BGR2RGB)))
    if not r.face_blendshapes: return None
    b = {c.category_name: c.score for c in r.face_blendshapes[0]}
    ab, pa = (b["eyeLookDownLeft"] + b["eyeLookDownRight"]) / 2, (b["eyeBlinkLeft"] + b["eyeBlinkRight"]) / 2
    return 1.0 if (ab > 0.45 or (ab > 0.3 and pa > 0.3)) else 0.0
def mirada_inicio(a, b):
    """segundos desde 'a' hasta que levanta la vista (0 si ya mira a cámara)"""
    t = a
    while t < min(a + 0.6, b - 0.3):
        v = abajo(t)
        if v is None or v < 0.5: return round(t - a + (0.1 if t > a else 0), 2)
        t += 0.05
    return round(t - a, 2)
def mirada_fin(a, b):
    t = b - 0.04
    while t > max(b - 0.6, a + 0.3):
        v = abajo(t)
        if v is None or v < 0.5: return round(b - t - 0.04 + (0.15 if t < b - 0.04 else 0), 2)
        t -= 0.05
    return round(b - t, 2)
MIR = []
ZOOMS = []   # tramos del bruto con zoom 1.14 (segundos del corte)

# ---------- corte ----------
os.makedirs(os.path.join(R, "_t"), exist_ok=True)
lista, z, uniones, acc = [], 1.0, [], 0.0
for i, (a, b) in enumerate(keep):
    d = b - a
    if i and d >= 2.5: z = 1.14 if z == 1.0 else 1.0
    cw, ch = int(W / z) // 2 * 2, int(H / z) // 2 * 2
    cx, cy = (W - cw) // 2, max(0, min(H - ch, int(CARA_Y - ch * 0.33)))
    f = os.path.join(R, "_t", f"t{i:03d}.mkv")
    di, df = mirada_inicio(a, b), mirada_fin(a, b)
    v_ini, v_fin = VOZ[i][2], VOZ[i][3]
    # mirando el guion SIN hablar (antes de la primera palabra / después de la última): se corta de verdad, imagen y audio.
    # mirando el guion MIENTRAS habla: no se toca; se marca para tapar en efectos (panel, marco o imagen).
    a0, b0 = a, b
    if di > 0.04: a = max(a0, min(a0 + di, v_ini - 0.06))
    if df > 0.04: b = min(b0, max(b0 - df, v_fin + 0.12))
    if a > a0 + 0.04: MIR.append(f"tramo {i}: mira el guion antes de hablar -> se corta {a - a0:.2f}s")
    if b < b0 - 0.04: MIR.append(f"tramo {i}: mira el guion después de hablar -> se corta {b0 - b:.2f}s")
    if di > 0.04 and a0 + di > v_ini: COBERTURAS.append([round(acc, 2), round(acc + (a0 + di - a), 2), "mira el guion al empezar a hablar"])
    if df > 0.04 and b0 - df < v_fin: COBERTURAS.append([round(acc + (b0 - df - a), 2), round(acc + (b - a), 2), "mira el guion al terminar de hablar"])
    # ninguna pausa de más en las uniones: como máximo 0,2 s sin voz antes y después
    if v_fin > a: b = min(b, max(v_fin + 0.20, a + 0.3))
    if v_ini < b: a = max(a, min(v_ini - 0.10, b - 0.3))
    d = b - a
    vf = ""
    sh("ffmpeg", "-y", "-v", "error", "-ss", f"{a:.3f}", "-protocol_whitelist", "file", "-i", CRUDO, "-t", f"{d:.3f}",
       "-vf", f"{vf}scale={W}:{H},crop={cw}:{ch}:{cx}:{cy},scale={W}:{H},fps=30,setsar=1",
       "-af", f"afade=t=in:d=0.03,afade=t=out:st={max(0, d-0.03):.3f}:d=0.03",
       "-c:v", "libx264", "-preset", "veryfast", "-crf", "16", "-c:a", "pcm_s16le", "-ar", "48000", f)
    if z > 1.0: ZOOMS.append([round(acc, 2), round(acc + d, 2)])   # para que el armado avise si un titulo cae sobre un zoom
    lista.append(f"file '{os.path.basename(f)}'"); acc += d; uniones.append(round(acc, 2))
open(os.path.join(R, "_t", "lista.txt"), "w").write("\n".join(lista) + "\n")
json.dump(ZOOMS, open(os.path.join(R, "zooms.json"), "w"))
# limpieza de voz SUAVE (2026-11-25: la fuerte "se escucha medio feo"; reduce ruido sin sonar a robot)
LIMPIEZA_SUAVE = ("highpass=f=80,afftdn=nf=-32:nr=10:tn=1,equalizer=f=250:t=q:w=1:g=-2,equalizer=f=3500:t=q:w=1.2:g=2,"
                  "acompressor=threshold=-20dB:ratio=2.5:attack=15:release=200:makeup=2,loudnorm=I=-14:TP=-1.5:LRA=11")
BR = os.path.join(R, "bruto.mp4")
# limpieza con IA (2026-11-28 eligio "IA maxima" en la comparativa): DeepFilterNet sin tope + EQ suave
import shutil as _sh
_aqui = os.path.dirname(os.path.abspath(__file__))
DF = next((p for p in (os.environ.get("DEEP_FILTER", ""),
                       os.path.join(_aqui, "..", "herramientas", "deep-filter.exe" if os.name == "nt" else "deep-filter"),
                       _home.deepfilter_bin(), _sh.which("deep-filter") or "") if p and os.path.exists(p)), "")
POST_IA = ("highpass=f=70,equalizer=f=250:t=q:w=1:g=-1.5,equalizer=f=3500:t=q:w=1.2:g=1.5,"
           "acompressor=threshold=-20dB:ratio=2.5:attack=15:release=200:makeup=2,loudnorm=I=-14:TP=-1.5:LRA=11")
LISTA = os.path.join(R, "_t", "lista.txt")
ia_ok = False
if os.environ.get("LIMPIEZA_IA", "1") != "0" and "LIMPIEZA_VOZ" not in os.environ and DF:
    try:
        voz = os.path.join(R, "_t", "voz.wav"); dfd = os.path.join(R, "_t", "df")
        os.makedirs(dfd, exist_ok=True)
        sh("ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", LISTA, "-vn", "-ac", "1", "-ar", "48000", "-c:a", "pcm_s16le", voz)
        r_ = subprocess.run([DF, "-D", "-o", dfd, voz], capture_output=True, text=True)
        limpio = os.path.join(dfd, "voz.wav")
        if r_.returncode == 0 and os.path.getsize(limpio) > 1000:
            sh("ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", LISTA, "-i", limpio,
               "-map", "0:v", "-map", "1:a", "-af", POST_IA,
               "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", BR)
            ia_ok = True; print("audio: limpieza IA maxima")
        else:
            print("audio: deep-filter fallo, uso la suave:", (r_.stderr or "")[-300:])
    except (Exception, SystemExit) as e_:
        print("audio: IA fallo, uso la suave:", e_)
if not ia_ok:
    sh("ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", LISTA,
       "-af", os.environ.get("LIMPIEZA_VOZ", LIMPIEZA_SUAVE),
       "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", BR)
print(f"bruto: {acc:.1f}s en {len(keep)} tramos")
json.dump(COBERTURAS, open(os.path.join(R, "coberturas.json"), "w"), ensure_ascii=False)
for c_ in COBERTURAS: print("tapar en efectos:", c_)
for l_ in MIR: print(l_)

# ---------- control ----------
import whisperx
audio = whisperx.load_audio(BR)
m = whisperx.load_model("medium", device="cpu", compute_type="int8", language=IDIOMA)
r = m.transcribe(audio, batch_size=8, language=IDIOMA)
am, meta = whisperx.load_align_model(language_code=IDIOMA, device="cpu")
al = whisperx.align(r["segments"], am, meta, audio, "cpu", return_char_alignments=False)
ws = [x for x in al["word_segments"] if x.get("start") is not None]
json.dump([[x["word"], round(x["start"], 2), round(x["end"], 2)] for x in ws], open(os.path.join(R, "palabras_bruto.json"), "w", encoding="utf-8"), ensure_ascii=False)
def norm(s):
    s = unicodedata.normalize("NFD", s.lower()); s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    return re.sub(r"[^\w\s]", "", s).strip()
tok = [(norm(x["word"]), x["start"], x["end"]) for x in ws]
VACIAS = {"que", "de", "la", "el", "en", "y", "a", "los", "las", "un", "una", "su", "lo", "es", "no", "se", "con", "por"}
prob = []
for i in range(len(tok) - 2):          # 1) 3 palabras seguidas que se repiten dentro de 20 s
    tri = [t[0] for t in tok[i:i + 3]]
    if all(w in VACIAS for w in tri): continue
    for j in range(i + 3, len(tok) - 2):
        if tok[j][1] - tok[i][1] > 20: break
        if [t[0] for t in tok[j:j + 3]] == tri:
            prob.append(f"REPETICIÓN '{' '.join(tri)}' en {tok[i][1]:.1f}s y {tok[j][1]:.1f}s"); break
for u in uniones[:-1]:                  # 1b) misma palabra pegada a los dos lados de un corte ("única | única")
    lado = [x for x in ws if abs(x["end"] - u) < 0.6 or abs(x["start"] - u) < 0.6]
    for p_, q_ in zip(lado, lado[1:]):
        if norm(p_["word"]) == norm(q_["word"]) and len(norm(p_["word"])) > 3 and q_["start"] - p_["end"] < 1.0:
            prob.append(f"REPETICIÓN EN EL CORTE '{p_['word']}' en {u:.2f}s")
for u in uniones[:-1]:                  # 2) palabra partida en una unión: palabra muy corta pegada al corte o con puntaje bajo
    for x in ws:
        if x["start"] - 0.05 <= u <= x["end"] + 0.05 and (x["end"] - x["start"] < 0.09 or (x.get("score") or 1) < 0.25) and len(norm(x["word"])) > 2:
            prob.append(f"POSIBLE PALABRA CORTADA '{x['word']}' en la unión {u:.2f}s")
elegido = [norm(f["txt"]) for f in json.load(open(os.path.join(R, "frases.json"), encoding="utf-8")) if f["estado"] == "QUEDA"]
ref = " ".join(elegido).split(); hyp = [t[0] for t in tok]
sm = SequenceMatcher(None, ref, hyp, autojunk=False); sim = sm.ratio()       # 3) palabra por palabra contra el texto elegido
for op, i1, i2, j1, j2 in sm.get_opcodes():
    falta = [w for w in ref[i1:i2] if w not in VACIAS]; sobra = [w for w in hyp[j1:j2] if w not in VACIAS]
    t0 = tok[min(j1, len(tok) - 1)][1] if tok else 0
    if op == "replace" and SequenceMatcher(None, " ".join(ref[i1:i2]), " ".join(hyp[j1:j2])).ratio() >= 0.6: continue   # mismo dicho, escrito distinto (nombres)
    if op in ("delete", "replace") and falta and not (op == "replace" and len(falta) == len(sobra) == 1 and SequenceMatcher(None, falta[0], sobra[0]).ratio() > 0.6):
        prob.append(f"FALTA '{' '.join(ref[i1:i2])}' cerca de {t0:.1f}s")
    if op in ("insert", "replace") and sobra and not (op == "replace" and len(falta) == len(sobra) == 1):
        prob.append(f"SOBRA '{' '.join(hyp[j1:j2])}' cerca de {t0:.1f}s")
res = "APROBADO" if not prob else "FRENADO"
txt = [f"# Control · {res}", f"duración {acc:.1f}s · uniones {len(uniones)-1} · parecido con el texto elegido {sim:.2f}", ""] + [f"- {p}" for p in prob]
open(os.path.join(R, "control.md"), "w", encoding="utf-8").write("\n".join(txt) + "\n")
print("\n".join(txt))

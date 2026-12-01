"""RECEPCIÓN de un crudo: entender el video antes de editar y armar un corte en bruto limpio.
Uso:  python recepcion.py <carpeta> [--modelo medium] [--idioma es]
Entrada: <carpeta>/crudo.(mov|mp4).  Salida en <carpeta>/recepcion/:
  palabras.json   tiempos de palabra con alineación forzada (WhisperX)
  frases.json     frases con su estado: QUEDA / RETOMA (se descarta) / REVISAR (posible charla fuera de cámara)
  informe.md      lo que se cortó y por qué, para que Claude (y el dueño) lo revisen
  keep.json       tramos a conservar (segundos del crudo), listos para el corte
Reglas: se queda la ÚLTIMA toma completa de cada frase; cortes en el silencio más cercano con margen;
pausas internas largas se acortan (no se cortan en seco)."""
import json, os, re, subprocess, sys, unicodedata
from difflib import SequenceMatcher
import numpy as np

D = sys.argv[1]
MODELO = sys.argv[sys.argv.index("--modelo") + 1] if "--modelo" in sys.argv else "medium"
IDIOMA = sys.argv[sys.argv.index("--idioma") + 1] if "--idioma" in sys.argv else "es"
OUT = os.path.join(D, "recepcion"); os.makedirs(OUT, exist_ok=True)
CRUDO = next(os.path.join(D, f) for f in sorted(os.listdir(D)) if f.lower().startswith("crudo."))
GAP_FRASE, PAUSA_MAX, PAUSA_QUEDA = 0.55, 0.45, 0.22
M_ANTES, M_DESPUES = 0.10, 0.16

# ---------- 1. transcripción + alineación forzada ----------
pal_f = os.path.join(OUT, "palabras.json")
if os.path.exists(pal_f):
    W = json.load(open(pal_f, encoding="utf-8"))
else:
    import whisperx
    audio = whisperx.load_audio(CRUDO)
    m = whisperx.load_model(MODELO, device="cpu", compute_type="int8", language=IDIOMA)
    r = m.transcribe(audio, batch_size=8, language=IDIOMA, chunk_size=6)   # pedazos chicos: las retomas seguidas no se fusionan
    am, meta = whisperx.load_align_model(language_code=IDIOMA, device="cpu")
    al = whisperx.align(r["segments"], am, meta, audio, "cpu", return_char_alignments=False)
    W = [{"w": x["word"], "a": x.get("start"), "b": x.get("end"), "s": round(x.get("score", 0) or 0, 2)} for x in al["word_segments"]]
    for i, x in enumerate(W):                      # números sin tiempo (ej. "13.600"): interpolar con los vecinos
        if x["a"] is None:
            pa = next((W[j]["b"] for j in range(i - 1, -1, -1) if W[j]["b"] is not None), 0)
            nb = next((W[j]["a"] for j in range(i + 1, len(W)) if W[j]["a"] is not None), pa + 0.4)
            x["a"], x["b"], x["s"] = pa + 0.02, max(pa + 0.05, nb - 0.02), 0
    json.dump(W, open(pal_f, "w", encoding="utf-8"), ensure_ascii=False)

# energía del audio (para cortar en el silencio)
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", CRUDO, "-ac", "1", "-ar", "16000", "-f", "s16le", "-"], capture_output=True).stdout
A = np.frombuffer(raw, np.int16).astype(np.float32) / 32768
RMS = np.array([np.sqrt((A[i:i + 160] ** 2).mean() + 1e-12) for i in range(0, len(A), 160)])   # cada 10 ms
PISO = float(np.percentile(RMS, 20)); UMBRAL = max(PISO * 3.0, 10 ** (-36 / 20))   # debajo de -36 dB no es habla (respiración, papel, mirar el guion)
def fin_real(t, tope):
    """desde t hacia adelante: primer tramo de 0,25 s en silencio real -> ahí termina la voz"""
    i, top = int(t * 100), min(len(RMS) - 26, int(tope * 100))
    while i < top:
        if (RMS[i:i + 45] < UMBRAL).all(): return i / 100 + 0.10   # fin de frase = casi medio segundo sin habla
        i += 1
    return silencio_cerca(t, t - 0.03, min(t + 0.35, tope))   # sin silencio claro: el punto más bajo cercano
def inicio_real(t, tope):
    """desde t hacia atrás: último tramo de 0,2 s en silencio antes de que arranque la voz"""
    i, top = int(t * 100), max(20, int(tope * 100))
    while i > top:
        if (RMS[i - 20:i] < UMBRAL).all(): return i / 100 - 0.06
        i -= 1
    return silencio_cerca(t, max(t - 0.35, tope), t + 0.03)   # sin silencio claro: el punto más bajo cercano
def silencio_cerca(t, lo, hi):
    """punto más silencioso entre lo y hi (segundos)"""
    a, b = max(0, int(lo * 100)), min(len(RMS) - 1, int(hi * 100))
    if b <= a: return t
    return (a + int(np.argmin(RMS[a:b + 1]))) / 100

# ---------- 2. frases ----------
def norm(s):
    s = unicodedata.normalize("NFD", s.lower()); s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    return re.sub(r"[^\w\s]", "", s).strip()
F, cur = [], []
for x in W:
    if cur and x["a"] - cur[-1]["b"] > GAP_FRASE: F.append(cur); cur = []
    cur.append(x)
if cur: F.append(cur)
frases = [{"i": i, "a": f[0]["a"], "b": f[-1]["b"], "txt": " ".join(x["w"] for x in f), "tok": [norm(x["w"]) for x in f],
           "pal": f, "estado": "QUEDA", "motivo": ""} for i, f in enumerate(F)]

# ---------- 2b. retomas DENTRO de la misma frase (sin pausa en el medio) ----------
for f in frases:
    t = f["tok"]; cambio = True
    while cambio:
        cambio = False
        for k in range(len(t) - 3):
            for m2 in range(k + 3, len(t) - 2):
                if t[k:k + 3] == t[m2:m2 + 3]:
                    # si la frase se abandonó con "..." entre k y m2, la retoma arranca después del abandono (ej. "...Y una historia única que venimos")
                    ab = next((q + 1 for q in range(k, m2) if f["pal"][q]["w"].endswith("...")), m2)
                    f["pal"] = f["pal"][:k] + f["pal"][ab:]; t = t[:k] + t[ab:]
                    f["motivo"] += f" retoma interna '{' '.join(t[k:k+3])}' (se saca el 1er intento)"; cambio = True; break
            if cambio: break
    f["tok"] = t; f["txt"] = " ".join(x["w"] for x in f["pal"])
    if f["pal"]: f["a"] = f["pal"][0]["a"]

# ---------- 3. retomas: quedarse con la última toma completa ----------
def prefijo_igual(p, q, n):
    return len(p) >= n and len(q) >= n and p[:n] == q[:n]
for i, fi in enumerate(frases):
    for fj in frases[i + 1:]:
        if fj["a"] - fi["b"] > 45: break
        p, q = fi["tok"], fj["tok"]
        if not p or not q: continue
        if len(q) < 4 and len(p) > len(q) + 2: continue   # un "pero bueno" suelto no reemplaza una frase entera (Alex 2026-11-17)
        k = min(len(p), len(q))
        sim = SequenceMatcher(None, p[:k], q[:k]).ratio()
        if prefijo_igual(p, q, 2) or (k >= 3 and sim >= 0.72) or (k >= 4 and p[0] == q[0] and sim >= 0.55) or (len(p) <= 3 and " ".join(p) in " ".join(q)):
            fi["estado"], fi["motivo"] = "RETOMA", f"se repite en {fj['a']:.1f}s"; break
        # la toma nueva arranca a mitad de esta frase ("...conectado a su integridad" -> "sino algo profundamente integrado...")
        if len(q) >= 3:
            for pos in range(1, len(p) - 2):
                if p[pos:pos + 3] == q[:3]:
                    fi["corta_en"] = pos; fi["motivo"] = f"se retoma desde '{' '.join(q[:3])}' en {fj['a']:.1f}s"; break
            if "corta_en" in fi: break
for f in frases:      # correcciones dentro de la misma frase: "...con su conocimiento, no, uniendo su..."
    t = f["tok"]
    for pos in range(1, len(t) - 2):
        if t[pos] in ("no", "perdon", "mejor") and pos + 3 < len(t):
            nxt = t[pos + 1:pos + 3]
            for k in range(0, pos - 1):
                if t[k:k + 2] == nxt:
                    f["corrige"] = (k, pos + 1); f["motivo"] += f" corrección '{' '.join(t[k:pos+1])}' -> se saca"; break

# charla fuera de cámara (para revisar): frases cortas con pregunta o respuestas sueltas
DIALOGO = ["lo dijiste", "queda mal", "no ya se", "por que", "no era asi", "te parece", "esta bien asi", "lo hago de nuevo", "otra vez", "corta", "arranco de nuevo"]
for f in frases:
    j = " ".join(f["tok"]); preg = f["txt"].count("?")
    if f["estado"] == "QUEDA" and (preg >= 2 or sum(d in j for d in DIALOGO) >= 2):
        f["estado"], f["motivo"] = "REVISAR", "parece charla fuera de cámara (preguntas/diálogo) -> se saca"
for f in frases:
    if f["estado"] == "QUEDA" and len(f["tok"]) <= 4 and (re.search(r"[¿?]", f["txt"]) or f["tok"][:2] in (["no", "ya"], ["bueno", "asi"], ["si", "si"])):
        f["estado"], f["motivo"] = "REVISAR", "posible charla fuera de cámara"

for k in range(1, len(frases)):   # lo que sigue pegado a una charla fuera de cámara también es charla
    f, prev = frases[k], frases[k - 1]
    if prev["estado"] == "REVISAR" and f["estado"] == "QUEDA" and f["a"] - prev["b"] < 2.5 and len(f["tok"]) <= 6:
        f["estado"], f["motivo"] = "REVISAR", "sigue a una charla fuera de cámara -> se saca"
for f in frases:   # murmullos sueltos: muy cortos y de 1-2 palabras
    if f["estado"] == "QUEDA" and len(f["tok"]) <= 2 and f["b"] - f["a"] < 0.5:
        f["estado"], f["motivo"] = "REVISAR", "murmullo suelto (muy corto) -> se saca"
aj = os.path.join(D, "recepcion_ajustes.json")
if os.path.exists(aj):
    for k, v in json.load(open(aj, encoding="utf-8")).get("forzar", {}).items():
        frases[int(k)]["estado"] = v; frases[int(k)]["motivo"] += " (ajuste manual)"

# ---------- 4. tramos a conservar, cortando en el silencio ----------
keep = []
for f in frases:
    if f["estado"] != "QUEDA": continue
    pal = f["pal"]
    if "corta_en" in f: pal = pal[:f["corta_en"]]
    if "corrige" in f:
        k, e = f["corrige"]; pal = pal[:k] + pal[e:]
    if not pal: continue
    # dentro de la frase: acortar pausas largas
    seg = [[pal[0]["a"], pal[0]["b"]]]
    for x in pal[1:]:
        gap = x["a"] - seg[-1][1]
        if gap > PAUSA_MAX: seg.append([x["a"], x["b"]])
        else: seg[-1][1] = x["b"]
    for a, b in seg:
        sig = next((g["a"] for g in frases if g["a"] > b + 0.05), b + 2.0)   # no pisar la frase siguiente
        ant = max([g["b"] for g in frases if g["b"] < a - 0.05] or [0])
        a2 = max(inicio_real(a, a - 0.8), ant + 0.03)
        b2 = min(fin_real(b, min(b + 3.0, sig - 0.05)), sig - 0.05)   # la voz real puede seguir hasta 3 s después de lo que dice el transcriptor
        keep.append([round(a2, 3), round(b2, 3), f["i"]])
keep.sort()
fus = []
for a, b, i in keep:
    if fus and a - fus[-1][1] < PAUSA_QUEDA: fus[-1][1] = max(fus[-1][1], b)
    else: fus.append([a, b, i])
# ---------- 4b. segunda escucha, tramo por tramo: tartamudeos / retomas que el transcriptor no escribió ----------
from faster_whisper import WhisperModel
fw = WhisperModel(MODELO, device="cpu", compute_type="int8", cpu_threads=os.cpu_count() or 4)
VAC = {"que", "de", "la", "el", "en", "a", "los", "las", "un", "una", "su", "lo", "es", "se", "con", "por", "mi", "tu"}
nuevos, log2 = [], []
for a, b, fi in fus:
    seg = A[int(a * 16000):int(b * 16000)]
    r2, _ = fw.transcribe(np.concatenate([np.zeros(4000, np.float32), seg]), language=IDIOMA, word_timestamps=True,
                          condition_on_previous_text=False, vad_filter=False, beam_size=5)
    ww = [(norm(x.word), a + x.start - 0.25, a + x.end - 0.25) for q in r2 for x in q.words if norm(x.word)]
    cortes = []
    i = 0
    while i < len(ww) - 1:
        hecho = False
        for j in range(i + 1, min(i + 13, len(ww))):
            # retoma real = corta ("este video... este video") o repite 3+ palabras; si entre medio hay frase nueva
            # y solo coinciden 2 palabras ("este video DE prueba ... este video LO esta") NO es retoma (Alex 2026-11-17)
            dos = (j + 1 < len(ww) and j > i + 1 and ww[i][0] == ww[j][0] and ww[i + 1][0] == ww[j + 1][0]
                   and (ww[i][0] not in VAC or ww[i + 1][0] not in VAC)
                   and (j - i <= 3 or (j + 2 < len(ww) and ww[i + 2][0] == ww[j + 2][0])))
            uno = j == i + 1 and ww[i][0] == ww[j][0] and ww[i][0] not in VAC
            if dos or uno:
                cortes.append((ww[i][1], ww[j][1])); log2.append(f"tartamudeo '{' '.join(w[0] for w in ww[i:j])}' en {ww[i][1]:.1f}s -> se saca")
                i = j; hecho = True; break
        if not hecho: i += 1
    p_ini = ww[0][1] if ww else a; p_fin = ww[-1][2] if ww else b
    ini = a
    for c0, c1 in cortes:
        x0 = silencio_cerca(c0, c0 - 0.15, c0 + 0.03); x1 = silencio_cerca(c1, c1 - 0.15, c1 + 0.03)
        if x0 - ini > 0.25: nuevos.append([ini, x0, fi, p_ini, c0])
        ini = x1; p_ini = c1
    nuevos.append([ini, b, fi, p_ini, p_fin])
fus = [x for x in nuevos if x[1] - x[0] > 0.2]
json.dump([[round(x[0], 3), round(x[1], 3), round(x[3], 3), round(x[4], 3)] for x in fus], open(os.path.join(OUT, "voz.json"), "w"))   # tramo + donde arranca/termina la voz
if log2:
    print("segunda escucha:")
    for l_ in log2: print("  " + l_)
json.dump([[x[0], x[1]] for x in fus], open(os.path.join(OUT, "keep.json"), "w"))
json.dump([{k: v for k, v in f.items() if k not in ("pal", "tok")} for f in frases], open(os.path.join(OUT, "frases.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)

# ---------- informe ----------
dur_crudo = W[-1]["b"] if W else 0
dur_keep = sum(x[1] - x[0] for x in fus)
L = [f"# Recepción · {os.path.basename(D)}", f"Crudo: {dur_crudo:.0f} s · queda: {dur_keep:.0f} s en {len(fus)} tramos · frases: {len(frases)}", ""]
for f in frases:
    marca = {"QUEDA": "✓", "RETOMA": "✗", "REVISAR": "?"}[f["estado"]]
    L.append(f"{marca} [{f['a']:6.1f}] {f['txt']}" + (f"   ← {f['motivo'].strip()}" if f["motivo"] else ""))
open(os.path.join(OUT, "informe.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")
print("\n".join(L))

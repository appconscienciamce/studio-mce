"""RECEPCIÓN de un crudo: entender el video antes de editar y armar un corte en bruto limpio.
Uso (Python de Studio MCE): python recepcion.py <carpeta> [--modelo medium]
Entrada: <carpeta>/crudo.(mov|mp4).  Salida en <carpeta>/recepcion/:
  palabras.json   tiempos de palabra. Normalmente las escribe el motor (studio-engine transcribe_local) antes de
                  correr esto; si no están, se transcribe acá con faster-whisper y su VAD Silero (MIT)
  mirada.json     (opcional, del motor) tramos donde la persona no mira a cámara: la frase se marca, no se corta
  frases.json     frases con su estado: QUEDA / RETOMA (se descarta) / REVISAR (posible charla fuera de cámara)
  informe.md      lo que se cortó y por qué, para que Claude (y el dueño) lo revisen
  keep.json       tramos a conservar (segundos del crudo), listos para el corte
Reglas: se queda la ÚLTIMA toma completa de cada frase; cortes en el silencio más cercano con margen;
pausas internas largas se acortan (no se cortan en seco)."""
import json, os, re, subprocess, sys, unicodedata
from difflib import SequenceMatcher
import numpy as np

D = sys.argv[1]
MODELO = sys.argv[sys.argv.index("--modelo") + 1] if "--modelo" in sys.argv else os.environ.get("MODELO_ESCUCHA", "medium")
HILOS = max(4, os.cpu_count() or 4)
BEAM2 = int(os.environ.get("BEAM_ESCUCHA2", "1"))
RAPIDA = "--rapida" in sys.argv                 # (2026-12-11) transcripcion de CapCut: sin 2da escucha (no se carga Whisper)
# (2026-12-26) el motor ya transcribió con large-v3-turbo sobre el audio entero: no hay 2da escucha con otro modelo
RAPIDA = RAPIDA or "--motor" in sys.argv
SOLO_PALABRAS = "--solo-palabras" in sys.argv   # (2026-12-11) Maxima calidad: escribe palabras.json y sale (se combina con CapCut)
RESPETAR_ = "--respetar" in sys.argv   # (2026-12-11) todos los núcleos: en la compu del cliente suele haber 8 o más
_FW = None
def modelo_fw():
    """(2026-12-11, velocidad) el modelo se carga UNA vez y sirve para las dos escuchas (cargarlo tarda ~1 min).
    (2026-12-26) faster-whisper directo con su VAD Silero: sin WhisperX ni el alineador (S-046)."""
    global _FW
    if _FW is None:
        from faster_whisper import WhisperModel
        _FW = WhisperModel(MODELO, device="cpu", compute_type="int8", cpu_threads=HILOS, local_files_only=True)
    return _FW
OUT = os.path.join(D, "recepcion"); os.makedirs(OUT, exist_ok=True)
CRUDO = next(os.path.join(D, f) for f in ("crudo.mov", "crudo.mp4", "crudo.MOV") if os.path.exists(os.path.join(D, f)))
GAP_FRASE, PAUSA_MAX, PAUSA_QUEDA = 0.55, 1.0, 0.22
PAUSA_NATURAL = 1.0   # (2026-12-10) pausas de menos de 1 s NO se cortan: en plano fijo el corte hace saltar la imagen
# murmullo = sonido de relleno, no una palabra con sentido ("eh", "mmm", "iiiim"); "Yo", "todo", "un lugar" se quedan
RELLENO = re.compile(r"^(e+h*|e+m+|m+|h+m+|a+h+|a+|u+h*m*|u+m+|i+m*|o+h+|ajam|aja|eeh)$")
M_ANTES, M_DESPUES = 0.10, 0.16

# ---------- 1. transcripción + alineación forzada ----------
pal_f = os.path.join(OUT, "palabras.json")
if os.path.exists(pal_f):
    W = json.load(open(pal_f, encoding="utf-8"))
else:
    # respaldo cuando el motor no puede transcribir en esta compu: VAD Silero de faster-whisper (MIT); silencios de
    # medio segundo separan segmentos, así dos retomas seguidas no se fusionan
    _raw = subprocess.run(["ffmpeg", "-v", "error", "-protocol_whitelist", "file", "-i", CRUDO, "-map", "0:a:0", "-ac", "1",
                           "-ar", "16000", "-f", "f32le", "-"], capture_output=True).stdout
    segs, _ = modelo_fw().transcribe(np.frombuffer(_raw, np.float32), language="es", word_timestamps=True, beam_size=5,
                                     vad_filter=True, vad_parameters={"min_silence_duration_ms": 500, "speech_pad_ms": 200},
                                     condition_on_previous_text=False)
    W = [{"w": x.word.strip(), "a": round(x.start, 3), "b": round(x.end, 3), "s": round(x.probability or 0, 2)}
         for q in segs for x in (q.words or []) if x.word.strip()]
    for i, x in enumerate(W):                      # números sin tiempo (ej. "13.600"): interpolar con los vecinos
        if x["a"] is None:
            pa = next((W[j]["b"] for j in range(i - 1, -1, -1) if W[j]["b"] is not None), 0)
            nb = next((W[j]["a"] for j in range(i + 1, len(W)) if W[j]["a"] is not None), pa + 0.4)
            x["a"], x["b"], x["s"] = pa + 0.02, max(pa + 0.05, nb - 0.02), 0
    json.dump(W, open(pal_f, "w", encoding="utf-8"), ensure_ascii=False)
if SOLO_PALABRAS:
    sys.exit(0)

# energía del audio (para cortar en el silencio)
raw = subprocess.run(["ffmpeg", "-v", "error", "-protocol_whitelist", "file", "-i", CRUDO, "-ac", "1", "-ar", "16000", "-f", "s16le", "-"], capture_output=True).stdout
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
        if (RMS[i - 20:i] < UMBRAL).all(): return i / 100 - 0.14   # margen antes de la 1ra consonante ("qu", "p", "s" arrancan bajo el umbral)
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
            for m2 in range(k + 3, min(len(t) - 2, k + 9)):   # retoma interna = cerca; repetir lejos es estilo ("es tu momento... es tu momento")
                # "no es un viaje de turismo, no es un viaje común": si el 1er intento cierra con coma/punto (no "...") es estructura, se queda
                if t[k:k + 3] == t[m2:m2 + 3] and not any(re.search(r"[.,;:!?]$", f["pal"][q]["w"]) and not f["pal"][q]["w"].endswith("...") for q in range(k, m2)):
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
def cubre(p, q):
    """qué parte de p vuelve a decirse en q (0..1). Una retoma REPITE lo dicho; dos frases que solo arrancan
    igual ("en el mismo agua..." / "en el gran río Nilo") son contenido distinto (2026-12-10, Nilo día 3)"""
    if not p: return 0
    return sum(b.size for b in SequenceMatcher(None, p, q, autojunk=False).get_matching_blocks()) / len(p)
CONECT = {"que", "y", "o", "pero", "como", "porque", "entonces", "este", "es", "de", "en", "a", "el", "la"}
for f in frases:   # palabra suelta abandonada ("que...", "y...") entre pausas = arranque que no siguió
    if len(f["tok"]) == 1 and f["tok"][0] in CONECT and f["txt"].rstrip().endswith("..."):
        f["estado"], f["motivo"] = "RETOMA", "palabra suelta abandonada"
for i, fi in enumerate(frases):
    if fi["estado"] != "QUEDA": continue
    for fj in frases[i + 1:]:
        if fj["a"] - fi["b"] > 45: break
        p, q = fi["tok"], fj["tok"]
        if not p or not q: continue
        if len(q) < 4 and len(p) > len(q) + 2: continue   # un "pero bueno" suelto no reemplaza una frase entera (2026-11-17)
        k = min(len(p), len(q))
        sim = SequenceMatcher(None, p[:k], q[:k]).ratio()
        cov = cubre(p, q)
        arranque = len(p) <= 3 and q[:len(p)] == p and fi["txt"].rstrip().endswith(("...", "-", ","))   # "hoy te..." -> "hoy te voy a contar"
        if arranque or (cov >= 0.6 and (prefijo_igual(p, q, 2) or (k >= 3 and sim >= 0.72) or (k >= 4 and p[0] == q[0] and sim >= 0.55))):
            fi["estado"], fi["motivo"] = "RETOMA", f"se repite en {fj['a']:.1f}s"; break
        # la toma nueva arranca a mitad de esta frase ("...conectado a su integridad" -> "sino algo profundamente integrado...")
        if len(q) >= 3:
            for pos in range(1, len(p) - 2):
                if p[pos:pos + 3] == q[:3] and cubre(p[pos:], q) >= 0.6:
                    fi["corta_en"] = pos; fi["motivo"] = f"se retoma desde '{' '.join(q[:3])}' en {fj['a']:.1f}s"; break
            if "corta_en" in fi: break
for f in frases:      # correcciones dentro de la misma frase: "...con su conocimiento, no, uniendo su..."
    t = f["tok"]
    for pos in range(1, len(t) - 2):
        if t[pos] in ("no", "perdon", "mejor") and pos + 3 < len(t):
            nxt = t[pos + 1:pos + 3]
            for k in range(0, pos - 1):
                if k > 0 and t[k - 1] == t[pos]: continue   # "no es tu ego, no es tu mente" es estructura, no corrección
                if t[k:k + 2] == nxt:
                    f["corrige"] = (k, pos + 1); f["motivo"] += f" corrección '{' '.join(t[k:pos+1])}' -> se saca"; break

# charla fuera de cámara (para revisar): frases cortas con pregunta o respuestas sueltas
DIALOGO = ["lo dijiste", "queda mal", "no ya se", "por que", "no era asi", "te parece", "esta bien asi", "lo hago de nuevo", "otra vez", "corta", "arranco de nuevo"]
# (Blanca 2026-12-01) una pregunta retorica dentro del guion va pegada a lo que sigue; la charla con alguien fuera de camara
# queda suelta, con pausa larga antes y despues. Las preguntas solo cuentan si la frase esta aislada.
def aislada(f, gap=1.2):
    k = frases.index(f)
    antes = f["a"] - frases[k - 1]["b"] if k > 0 else 99
    despues = frases[k + 1]["a"] - f["b"] if k + 1 < len(frases) else 99
    return antes >= gap and despues >= gap
for f in frases:
    j = " ".join(f["tok"]); preg = f["txt"].count("?")
    if f["estado"] == "QUEDA" and ((preg >= 2 and aislada(f)) or sum(d in j for d in DIALOGO) >= 2):
        f["estado"], f["motivo"] = "REVISAR", "parece charla fuera de cámara (preguntas/diálogo) -> se saca"
for f in frases:
    if f["estado"] == "QUEDA" and len(f["tok"]) <= 4 and ((re.search(r"[¿?]", f["txt"]) and aislada(f)) or f["tok"][:2] in (["no", "ya"], ["bueno", "asi"], ["si", "si"])):
        f["estado"], f["motivo"] = "REVISAR", "posible charla fuera de cámara"

for k in range(1, len(frases)):   # lo que sigue pegado a una charla fuera de cámara también es charla
    f, prev = frases[k], frases[k - 1]
    if prev["estado"] == "REVISAR" and f["estado"] == "QUEDA" and f["a"] - prev["b"] < 2.5 and len(f["tok"]) <= 6:
        f["estado"], f["motivo"] = "REVISAR", "sigue a una charla fuera de cámara -> se saca"
for f in frases:   # murmullos sueltos: solo sonidos de relleno o algo que el transcriptor casi no reconoció
    if f["estado"] == "QUEDA" and len(f["tok"]) <= 2 and f["b"] - f["a"] < 0.8:
        relleno = all(RELLENO.match(x) for x in f["tok"] if x)
        dudoso = sum(x["s"] for x in f["pal"]) / max(1, len(f["pal"])) < 0.3 and f["b"] - f["a"] < 0.5
        if relleno or dudoso:
            f["estado"], f["motivo"] = "REVISAR", "murmullo suelto (muy corto) -> se saca"
# (2026-12-26) mirada del motor: una frase dicha casi toda mirando fuera de cámara (leyendo, hablando con alguien)
# se MARCA para que la persona la vea en «Revisá el corte». Nunca se corta sola: sigue tildada (S-047).
_mir = os.path.join(OUT, "mirada.json")
if os.path.exists(_mir):
    for a_, b_ in json.load(open(_mir, encoding="utf-8")):
        for f in frases:
            dentro = min(f["b"], b_) - max(f["a"], a_)
            if f["estado"] == "QUEDA" and not f.get("mirada") and dentro > 0 and dentro >= 0.6 * max(0.01, f["b"] - f["a"]):
                f["mirada"] = True
                f["motivo"] += " no mira a cámara: revisala"
aj = os.path.join(D, "recepcion_ajustes.json")
if os.path.exists(aj):
    for k, v in json.load(open(aj, encoding="utf-8")).get("forzar", {}).items():
        frases[int(k)]["estado"] = v; frases[int(k)]["motivo"] += " (ajuste manual)"

# ---------- 4. tramos a conservar, cortando en el silencio ----------
keep, fuera = [], []   # fuera = tramos de voz descartados: una pausa corta solo se conserva si no esconde nada de esto
for f in frases:
    if f["estado"] != "QUEDA":
        fuera.append((f["a"], f["b"])); continue
    pal = f["pal"]
    if "corta_en" in f: pal = pal[:f["corta_en"]]
    if "corrige" in f:
        k, e = f["corrige"]; pal = pal[:k] + pal[e:]
    ids = {id(x) for x in pal}
    fuera += [(x["a"], x["b"]) for x in F[f["i"]] if id(x) not in ids]   # F = la frase entera antes de sacarle retomas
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
def limpio(x0, x1):
    return not any(fa < x1 and fb > x0 for fa, fb in fuera)
for a, b, i in keep:
    if fus and (a - fus[-1][1] < PAUSA_QUEDA or (a - fus[-1][1] < PAUSA_NATURAL and limpio(fus[-1][1], a))):
        fus[-1][1] = max(fus[-1][1], b)
    else: fus.append([a, b, i])
# ---------- 4b. segunda escucha, tramo por tramo: tartamudeos / retomas que el transcriptor no escribió ----------
fw = None if (RESPETAR_ or RAPIDA) else modelo_fw()   # el mismo modelo de la 1ra escucha (sin cargarlo otra vez)
VAC = {"que", "de", "la", "el", "en", "a", "los", "las", "un", "una", "su", "lo", "es", "se", "con", "por", "mi", "tu"}
ENFASIS = {"chau", "si", "no", "muy", "mucho", "mucha", "muchas", "muchos", "gracias", "dale", "bueno", "ya", "hola", "nunca", "siempre", "todo"}
nuevos, log2 = [], []
RESPETAR = "--respetar" in sys.argv   # (Blanca 2026-12-01) video que ya viene editado: no se corta nada
for a, b, fi in ([] if (RESPETAR or RAPIDA) else fus):
    seg = A[int(a * 16000):int(b * 16000)]
    r2, _ = fw.transcribe(np.concatenate([np.zeros(4000, np.float32), seg]), language="es", word_timestamps=True,
                          condition_on_previous_text=False, vad_filter=False, beam_size=BEAM2)
    ww = [(norm(x.word), a + x.start - 0.25, a + x.end - 0.25, x.word.strip()) for q in r2 for x in q.words if norm(x.word)]
    # (2026-12-10) repetir A PROPÓSITO no es tartamudear: "no dudes. No dudes", "muchísima abundancia, muchísima
    # abundancia", "chau chau". Si la primera copia cierra con puntuación (no "...") es énfasis y se queda.
    def adrede(k): return bool(re.search(r"[.,;:!?]$", ww[k][3])) and not ww[k][3].endswith("...")
    cortes = []
    i = 0
    while i < len(ww) - 1:
        hecho = False
        for j in range(i + 1, min(i + 13, len(ww))):
            # retoma real = corta ("este video... este video") o repite 3+ palabras; si entre medio hay frase nueva
            # y solo coinciden 2 palabras ("este video DE prueba ... este video LO esta") NO es retoma (2026-11-17)
            dos = (j + 1 < len(ww) and j > i + 1 and ww[i][0] == ww[j][0] and ww[i + 1][0] == ww[j + 1][0]
                   and (ww[i][0] not in VAC or ww[i + 1][0] not in VAC)
                   and (j - i <= 2 or (j + 2 < len(ww) and ww[i + 2][0] == ww[j + 2][0]))   # "a nivel X, a nivel Y" = estructura, se queda
                   and not any(adrede(k) for k in range(i, j)))
            uno = j == i + 1 and ww[i][0] == ww[j][0] and ww[i][0] not in VAC and ww[i][0] not in ENFASIS and not adrede(i)
            if dos or uno:
                cortes.append((ww[i][1], ww[j][1])); log2.append(f"tartamudeo '{' '.join(w[0] for w in ww[i:j])}' en {ww[i][1]:.1f}s -> se saca")
                i = j; hecho = True; break
        if not hecho: i += 1
    p_ini = ww[0][1] if ww else a; p_fin = ww[-1][2] if ww else b
    # la 2da escucha a veces no oye la 1ra o la última palabra ("Lo dejo con esta..."): el corte final recorta hasta
    # donde termina la voz, así que se toma lo más amplio entre las dos transcripciones (2026-12-10)
    wa = [x for x in W if x["a"] >= a - 0.05 and x["b"] <= b + 0.05]
    if wa: p_ini = min(p_ini, wa[0]["a"]); p_fin = max(p_fin, wa[-1]["b"])
    ini = a
    for c0, c1 in cortes:
        x0 = silencio_cerca(c0, c0 - 0.15, c0 + 0.03); x1 = silencio_cerca(c1, c1 - 0.15, c1 + 0.03)
        if x0 - ini > 0.25: nuevos.append([ini, x0, fi, p_ini, c0])
        ini = x1; p_ini = c1
    nuevos.append([ini, b, fi, p_ini, p_fin])
if RAPIDA:   # sin 2da escucha: los tramos de la 1ra quedan tal cual (voz = el tramo entero)
    fus = [[a, b, fi, a, b] for a, b, fi in fus if b - a > 0.2]
else:
    fus = [x for x in nuevos if x[1] - x[0] > 0.2]
if RESPETAR:
    fin = round(len(A) / 16000, 3)
    # la "voz" va de punta a punta: corte_bruto no recorta silencios ni la cola con musica (aviso 2026-12-11)
    fus = [[0.0, fin, 0, 0.0, fin]]
    for f in frases: f["estado"], f["motivo"] = "QUEDA", "video ya editado (--respetar): no se corta nada"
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

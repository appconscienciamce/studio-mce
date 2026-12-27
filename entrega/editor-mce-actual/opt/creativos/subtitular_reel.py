"""Subtitulos estilo reel (2026-11-16, ref. reel DfzxIB0hmSl): blancos, 2-3 palabras por vez, a la altura del pecho,
palabras clave en serif italica TAMBIEN blanca. Toma un video limpio (sin subtitulos) + el guion ESCRITO.
Uso: python subtitular_isabel.py config.json   {video, guion, italica[], salida, y(opc, default 1180)}"""
import json, os, re, subprocess, sys, difflib, unicodedata
import numpy as np
from faster_whisper import WhisperModel
c = json.load(open(sys.argv[1], encoding="utf-8"))
V, OUT = c["video"], c["salida"]
nrm = lambda s: unicodedata.normalize("NFD", s.lower()).encode("ascii", "ignore").decode().strip(".,:;!?¡¿…\"'")
dur = float(subprocess.run(["ffprobe", "-v", "error", "-protocol_whitelist", "file", "-show_entries", "format=duration", "-of", "csv=p=0", V], capture_output=True, text=True).stdout)
if c.get("props"):   # tiempos exactos del montaje 6C (montaje/props.json)
    w = [[x["w"], x["ini"], x["fin"]] for x in json.load(open(c["props"], encoding="utf-8"))["palabras"]]
else:
    raw = subprocess.run(["ffmpeg", "-v", "error", "-protocol_whitelist", "file", "-i", V, "-ac", "1", "-ar", "16000", "-f", "s16le", "-"], capture_output=True).stdout
    m = WhisperModel("small", device="cpu", compute_type="int8", cpu_threads=4)
    seg, _ = m.transcribe(np.frombuffer(raw, np.int16).astype(np.float32) / 32768, language="es", word_timestamps=True)
    w = [[x.word.strip(), x.start, x.end] for s in seg for x in s.words if x.word.strip()]
G = c["guion"].split()
sm = difflib.SequenceMatcher(None, [nrm(x) for x in G], [nrm(x[0]) for x in w], autojunk=False)
t = [None] * len(G)
for b in sm.get_matching_blocks():
    for k in range(b.size): t[b.a + k] = (w[b.b + k][1], w[b.b + k][2])
for i in range(len(G)):          # palabras que Whisper no alineo: entre la anterior y la siguiente
    if t[i] is None:
        p = next((t[j] for j in range(i - 1, -1, -1) if t[j]), (0, 0)); n = next((t[j] for j in range(i + 1, len(G)) if t[j]), (dur, dur))
        t[i] = ((p[1] + n[0]) / 2, (p[1] + n[0]) / 2 + 0.25)
# grupos de 2-3 palabras: corta en puntuacion; nunca deja una palabra sola si puede evitarlo
grupos, cur = [], []
for i, p in enumerate(G):
    cur.append(i)
    if re.search(r"[.?!:…,;]$", p) or len(cur) >= 3:
        grupos.append(cur); cur = []
if cur: grupos.append(cur)
ital = {nrm(x) for x in c.get("italica", [])}
def ts(s): return f"{int(s // 3600)}:{int(s % 3600 // 60):02d}:{s % 60:05.2f}"
Y = c.get("y", 1180)
TB, TI = c.get("tam", 98), c.get("tam_italica", 128)   # antes 70 / 92: se veian chicos en el celular
# titulo fijo arriba (16-nov): que se entienda de entrada que es el protocolo de 7 dias para mujeres +40
TIT = c.get("titulo")  # {"marca", "linea1", "linea2", "y", "hasta"}
ev = []
# (2026-12-20) subtítulos configurables de Tu Editor Consciente: {"subs_opciones": {...}}. Sin eso, igual que siempre.
SUBOP = None
if c.get("subs_opciones"):
    import studio_home as _home
    sys.path.insert(0, str(_home.MOTOR)); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import subs_opciones
    SUBOP = subs_opciones.limpiar(c["subs_opciones"])
if SUBOP:
    ev += subs_opciones.eventos([[G[i], t[i][0], t[i][1]] for i in range(len(G))], SUBOP, Y, dur)
    grupos = []
for k, gr in enumerate(grupos):
    a = t[gr[0]][0]; nxt = t[grupos[k + 1][0]][0] if k + 1 < len(grupos) else dur
    b = min(t[gr[-1]][1] + 0.25, nxt)
    txt = []
    for i in gr:
        p = re.sub(r"[.,:;…]$", "", G[i])
        txt.append(r"{\fnInstrument Serif\i1\fs" + str(TI) + "}" + p + r"{\r\blur1}" if nrm(p) in ital else p)
    ev.append("Dialogue: 0," + ts(a) + "," + ts(b) + r",Base,,0,0,0,,{\pos(540," + str(Y) + r")\blur1}" + " ".join(txt))
if TIT:
    fin_t = ts(TIT.get("hasta", dur)); y0 = TIT.get("y", 250)
    if TIT.get("marca"):
        ev.append("Dialogue: 1,0:00:00.00," + fin_t + r",Titulo,,0,0,0,,{\pos(540," + str(y0) + r")\fs40\fsp6}" + TIT["marca"])
    ev.append("Dialogue: 1,0:00:00.00," + fin_t + r",Titulo,,0,0,0,,{\pos(540," + str(y0 + 82) + r")\fs84}" + TIT["linea1"])
    if TIT.get("linea2"):
        ev.append("Dialogue: 1,0:00:00.00," + fin_t + r",Titulo,,0,0,0,,{\pos(540," + str(y0 + 180) + r")\fnInstrument Serif\i1\fs112}" + TIT["linea2"])

TD = c.get("titulo_dorado")
if TD:
    fin_d = ts(TD.get("hasta", dur)); yd = TD.get("y", 140)
    if TD.get("over"):
        ev.append("Dialogue: 2,0:00:00.00," + fin_d + r",TitOver,,0,0,0,,{\pos(540," + str(yd) + r")\fad(300,0)}" + TD["over"])
    pal = []
    for x in TD["texto"].split():
        if TD.get("dorada") and nrm(x) == nrm(TD["dorada"]):
            pal.append(r"{\i1\c&H73C8F0&}" + x + r"{\i0\c&HD8E6ED&}")
        else:
            pal.append(x)
    ev.append("Dialogue: 2,0:00:00.00," + fin_d + r",TitBig,,0,0,0,,{\pos(540," + str(yd + 92) + r")\fad(400,0)}" + " ".join(pal))
    ev.append("Dialogue: 2,0:00:00.00," + fin_d + r",TitLinea,,0,0,0,,{\an7\pos(370," + str(yd + 168) + r")\p1\fad(600,0)}m 0 0 l 340 0 l 340 4 l 0 4{\p0}")
# GANCHO arriba los primeros segundos: misma letra, caja de color (2026-11-16: verde del logo o rojo)
_gc = c.get("gancho_color", "00BF63"); GBGR = "&H00" + _gc[4:6] + _gc[2:4] + _gc[0:2]
GT, GI, GS = c.get("gancho_tam", 62), c.get("gancho_tam_italica", 80), c.get("gancho_salto", 100)
if c.get("gancho"):
    col = c.get("gancho_color", "00BF63")
    bgr = "&H00" + col[4:6] + col[2:4] + col[0:2] + "&"
    lineas = c["gancho"].split("|")
    gi = {nrm(x) for x in c.get("gancho_italica", [])}
    for k, ln in enumerate(lineas):
        pal = [(r"{\fnInstrument Serif\i1\fs" + str(GI) + "}" + x + r"{\r}" if nrm(x) in gi else x) for x in ln.split()]
        y = c.get("gancho_y", 190) + k * GS
        ev.append("Dialogue: 1,0:00:00.00," + ts(c.get("gancho_hasta", dur)) + r",Gancho,,0,0,0,,{\pos(540," + str(y) + ")}" + " ".join(pal))
ass = os.path.splitext(OUT)[0] + ".ass"
open(ass, "w", encoding="utf-8").write(
    "[Script Info]\nScriptType: v4.00+\nPlayResX: 1080\nPlayResY: 1920\nWrapStyle: 2\n\n[V4+ Styles]\n"
    "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, "
    "StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding\n"
    "Style: Titulo,Poppins SemiBold,84,&H00FFFFFF,&H00FFFFFF,&H60000000,&H80000000,0,0,0,0,100,100,0,0,1,3,4,5,40,40,0,1\n"
    "Style: Gancho,Poppins SemiBold," + str(GT) + ",&H00FFFFFF,&H00FFFFFF," + GBGR + ",&H00000000,0,0,0,0,100,100,0,0,3,20,0,5,40,40,0,1\n"
    "Style: TitOver,Montserrat ExtraBold,32,&H26D8E6ED,&H26D8E6ED,&H00000000,&H90000000,0,0,0,0,100,100,9,0,1,0,2,5,40,40,0,1\n"
    "Style: TitBig,Playfair Display,100,&H00D8E6ED,&H00D8E6ED,&H00000000,&H90000000,1,0,0,0,100,100,0,0,1,0,3,5,40,40,0,1\n"
    "Style: TitLinea,Arial,20,&H0041A4D9,&H0041A4D9,&H0041A4D9,&H00000000,0,0,0,0,100,100,0,0,1,0,0,7,0,0,0,1\n"
    "Style: Base,Poppins SemiBold," + str(TB) + ",&H00FFFFFF,&H00FFFFFF,&H50000000,&H70000000,0,0,0,0,100,100,0,0,1,3,3,5,60,60,0,1\n"
    + (subs_opciones.estilo(SUBOP) + "\n" if SUBOP else "") + "\n"
    "[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n" + "\n".join(ev) + "\n")
fil = "subtitles='" + ass + "':fontsdir='" + _home.ffpath(_home.FUENTES) + "'"
subprocess.run(["ffmpeg", "-v", "error", "-y", "-protocol_whitelist", "file", "-i", V, "-vf", fil, "-c:v", "libx264", "-preset", c.get("preset", "medium"), "-crf", str(c.get("crf", 18)),
                "-pix_fmt", "yuv420p", "-c:a", "copy", "-movflags", "+faststart", OUT], check=True)
print("ok", OUT, len(grupos), "grupos", round(dur, 1), "s")

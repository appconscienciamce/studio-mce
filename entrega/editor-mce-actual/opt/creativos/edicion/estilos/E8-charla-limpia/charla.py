"""charla.py — E8 CHARLA LIMPIA (la base, 2026-11-23). Código propio.
Un tramo seguido donde la persona habla, sin efectos: TÍTULO arriba (una frase suya con UNA palabra en mayúsculas, en dorado),
subtítulos de 1-2 palabras, la LLAMADA abajo ("Comentá MAPA y te lo mando") y música tranquila muy por debajo de la voz.
Entrada: video YA CORTADO (corte en bruto aprobado). Vertical: se usa entero. Horizontal: ventana 4:3 de 1080x810 a 555 px.

Uso (con el Python del entorno de Studio MCE):
  charla.py <video> <salida.mp4> --titulo "Tu respiración sabe algo que vos TODAVÍA no" --cta "Comentá RESPIRAR y te lo mando"
            [--palabras p.json] [--musica pista.mp3] [--vol-musica -19] [--acento F0C873]
Si no se pasa --palabras, transcribe con faster-whisper medium (español) y guarda <salida>_palabras.json.
"""
import json, os, re, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw

a = sys.argv[1:]
V, OUT = a[0], a[1]
op = lambda k, d=None: a[a.index(k) + 1] if k in a else d
TITULO, CTA = op("--titulo", ""), op("--cta", "")
PAL, MUS = op("--palabras"), op("--musica")
VOLM = float(op("--vol-musica", -19))
AC = op("--acento", "F0C873").lstrip("#")
# (2026-12-20) subtítulos configurables desde la app (letra, palabras por renglón, resaltado). Sin esto, igual que siempre.
SUBOP = None
if op("--subs-opciones"):
    sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")))
    import subs_opciones
    SUBOP = subs_opciones.limpiar(json.load(open(op("--subs-opciones"), encoding="utf-8")))
W, H, SAFE = 1080, 1920, 80
import studio_home as _home
FONTS = _home.ffpath(_home.FUENTES)
TMP = os.path.splitext(OUT)[0] + "_tmp"; os.makedirs(TMP, exist_ok=True)

def sh(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode: print(r.stderr[-2500:]); sys.exit(1)
    return r.stdout
def probe(e, sel="v:0"):
    return sh(["ffprobe", "-v", "error", "-protocol_whitelist", "file", "-select_streams", sel, "-show_entries", e, "-of", "csv=p=0", V]).strip()
dur = float(sh(["ffprobe", "-v", "error", "-protocol_whitelist", "file", "-show_entries", "format=duration", "-of", "csv=p=0", V]))
vw, vh = [int(x) for x in probe("stream=width,height").split(",")[:2]]
vertical = vh >= vw

# 1) palabras
if PAL:
    words = json.load(open(PAL, encoding="utf-8"))
else:
    from faster_whisper import WhisperModel
    raw = subprocess.run(["ffmpeg", "-v", "error", "-protocol_whitelist", "file", "-i", V, "-ac", "1", "-ar", "16000", "-f", "s16le", "-"], capture_output=True).stdout
    m = WhisperModel("medium", device="cpu", compute_type="int8", cpu_threads=4)
    seg, _ = m.transcribe(np.frombuffer(raw, np.int16).astype(np.float32) / 32768, language="es", word_timestamps=True)
    words = [[w.word.strip(), round(w.start, 3), round(w.end, 3)] for s in seg for w in s.words if w.word.strip()]
    json.dump(words, open(os.path.splitext(OUT)[0] + "_palabras.json", "w", encoding="utf-8"), ensure_ascii=False)

# 2) encuadre
if vertical:
    vf_base = f"[0:v]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},setsar=1[base]"
    SUB_Y, TIT_Y, CTA_Y = 1330, 250, 1640
else:
    BH, BY = 810, 555
    vf_base = (f"[0:v]scale=-2:{BH},crop={W}:{BH},setsar=1[cam];color=c=black:s={W}x{H}:d={dur:.3f}[fondo];"
               f"[fondo][cam]overlay=0:{BY}[base]")
    SUB_Y, TIT_Y, CTA_Y = BY + int(810 * 0.84), 330, BY + 810 + 150

# 3) sombra suave arriba y abajo para que el texto se lea sobre cualquier fondo (solo vertical)
grad = os.path.join(TMP, "grad.png")
g = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(g)
if vertical:
    for y in range(0, 520):
        d.line([(0, y), (W, y)], fill=(0, 0, 0, int(150 * (1 - y / 520) ** 1.6)))
    for y in range(H - 560, H):
        t = (y - (H - 560)) / 560
        d.line([(0, y), (W, y)], fill=(0, 0, 0, int(170 * t ** 1.4)))
g.save(grad)

# 4) textos (ASS)
def ts(s): return f"{int(s // 3600)}:{int(s % 3600 // 60):02d}:{s % 60:05.2f}"
def acento(txt):
    """la(s) palabra(s) en MAYÚSCULAS van en el color de acento"""
    out = []
    for p in txt.split(" "):
        limpia = re.sub(r"[^\wÁÉÍÓÚÑÜ]", "", p)
        out.append(f"{{\\c&H{AC[4:6]}{AC[2:4]}{AC[0:2]}&}}{p}{{\\c&HFFFFFF&}}" if len(limpia) > 1 and limpia.isupper() else p)
    return " ".join(out)
def partir(txt, maxc=24):
    l, cur = [], ""
    for p in txt.split():
        if len(cur) + len(p) + 1 > maxc and cur: l.append(cur); cur = p
        else: cur = (cur + " " + p).strip()
    if cur: l.append(cur)
    return "\\N".join(l)

grupos, cur = [], []
for w in words:
    cur.append(w)
    if re.search(r"[.,;:?!…]$", w[0]) or len(cur) >= 2 or len(" ".join(x[0] for x in cur)) > 12:
        grupos.append(cur); cur = []
if cur: grupos.append(cur)
ev = []
if TITULO:
    ev.append(f"Dialogue: 1,{ts(0)},{ts(dur)},Tit,,0,0,0,,{{\\pos(540,{TIT_Y})\\fad(250,0)}}{acento(partir(TITULO))}")
if CTA:
    ev.append(f"Dialogue: 1,{ts(0)},{ts(dur)},Cta,,0,0,0,,{{\\pos(540,{CTA_Y})\\fad(250,0)}}{acento(partir(CTA, 30))}")
for i, gr in enumerate([] if SUBOP else grupos):
    a0 = gr[0][1]; nx = grupos[i + 1][0][1] if i + 1 < len(grupos) else dur
    b0 = min(max(gr[-1][2] + 0.12, a0 + 0.25), nx)
    txt = " ".join(x[0] for x in gr).strip(".,;:…")
    ev.append(f"Dialogue: 0,{ts(a0)},{ts(b0)},Sub,,0,0,0,,{{\\pos(540,{SUB_Y})\\fad(60,0)}}{txt}")
if SUBOP:
    ev += subs_opciones.eventos(words, SUBOP, SUB_Y, dur)
ass = os.path.join(TMP, "textos.ass")
open(ass, "w", encoding="utf-8").write(f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
WrapStyle: 2

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Tit,Montserrat ExtraBold,62,&H00FFFFFF,&H00FFFFFF,&H00000000,&H80000000,1,0,0,0,100,100,0,0,1,3,2,5,{SAFE},{SAFE},0,1
Style: Sub,Poppins SemiBold,74,&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,1,0,0,0,100,100,0,0,1,5,0,5,{SAFE},{SAFE},0,1
{subs_opciones.estilo(SUBOP) + chr(10) if SUBOP else ""}Style: Cta,Poppins Medium,42,&H00FFFFFF,&H00FFFFFF,&H00000000,&H96000000,0,0,0,0,100,100,0,0,3,14,0,5,{SAFE},{SAFE},0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
""" + "\n".join(ev) + "\n")

# 5) render: base + sombra + textos; voz comprimida + música baja; -14 LUFS
ins = ["-i", V, "-loop", "1", "-t", f"{dur:.3f}", "-i", grad]
if MUS: ins += ["-stream_loop", "-1", "-i", MUS]
assf = ass.replace(":", "\\:")
vf = f"{vf_base};[base][1:v]overlay=0:0,subtitles='{assf}':fontsdir={FONTS}[v]"
voz = "[0:a]highpass=f=80,acompressor=threshold=0.09:ratio=3:attack=8:release=180:makeup=1.6[voz]"
if MUS:
    af = (f";{voz};[2:a]atrim=0:{dur:.3f},asetpts=PTS-STARTPTS,volume={VOLM}dB,afade=t=in:d=1,afade=t=out:st={max(0, dur - 2.5):.2f}:d=2.5[mus];"
          f"[voz][mus]amix=inputs=2:normalize=0:duration=first,loudnorm=I=-14:TP=-1.5:LRA=11[a]")
else:
    af = f";{voz};[voz]loudnorm=I=-14:TP=-1.5:LRA=11[a]"
sh(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", vf + af, "-map", "[v]", "-map", "[a]",
    "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "-r", "30",
    "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-t", f"{dur:.3f}", OUT])
print(f"listo {OUT} · {dur:.1f} s · {'vertical' if vertical else 'horizontal en 4:3'} · {len(grupos)} subtítulos")

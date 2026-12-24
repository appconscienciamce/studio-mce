"""mecanicos.py — formatos SIN IA de Tu Editor Consciente (la base, 2026-11-24). Código propio.

  facto       E9  · al final de cada frase completa: NEGRO de 0,7 s con un golpe de sonido; el video cierra con otro negro.
  calavera    E10 · en el remate de frases fuertes la imagen se CONGELA en blanco y negro, cae la 💀 grande y suena el golpe.
  horizontal  E12 · video horizontal entero en el centro de un 9:16, bandas oscuras, título arriba los primeros segundos,
                    subtítulos al 65 % del alto del video (no tapan la cara).

Entrada: el video YA CORTADO (corte en bruto aprobado). Uso (con el Python del entorno de Studio MCE):
  mecanicos.py <modo> <video> <salida.mp4> [--titulo "Frase de arriba"] [--palabras p.json] [--golpe sonido.mp3]
"""
import json, os, re, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont

a = sys.argv[1:]
MODO, V, OUT = a[0], a[1], a[2]
op = lambda k, d=None: a[a.index(k) + 1] if k in a else d
TITULO, PAL = (op("--titulo", "") or "").strip(), op("--palabras")
def primero(*rutas): return next((r for r in rutas if os.path.exists(r)), rutas[0])
GOLPE = op("--golpe") or primero(str(_home.CREATIVOS / "anunciante-supremo" / "public" / "sfx" / "glitch.mp3"), str(_home.EDITOR / "extras" / "sonidos" / "golpe.mp3"))
W, H, SAFE, FPS = 1080, 1920, 80, 30
import studio_home as _home
FONTS = _home.ffpath(_home.FUENTES)
EMOJI = primero(str(_home.FUENTES / "NotoColorEmoji.ttf"), "/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf")
TMP = os.path.splitext(OUT)[0] + "_tmp"; os.makedirs(TMP, exist_ok=True)
NEGRO, CONGELA = 0.7, 0.9           # duración de cada inserto (s)
if MODO not in ("facto", "calavera", "horizontal"):
    sys.exit("modo: facto | calavera | horizontal")


def sh(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode: print(r.stderr[-2500:]); sys.exit(1)
    return r.stdout


dur = float(sh(["ffprobe", "-v", "error", "-protocol_whitelist", "file", "-show_entries", "format=duration", "-of", "csv=p=0", V]))
vw, vh = [int(x) for x in sh(["ffprobe", "-v", "error", "-protocol_whitelist", "file", "-select_streams", "v:0", "-show_entries", "stream=width,height",
                               "-of", "csv=p=0", V]).strip().split(",")[:2]]
vertical = vh >= vw

# 1) palabras
if PAL:
    words = json.load(open(PAL, encoding="utf-8"))
else:
    from faster_whisper import WhisperModel
    raw = subprocess.run(["ffmpeg", "-v", "error", "-protocol_whitelist", "file", "-i", V, "-ac", "1", "-ar", "16000", "-f", "s16le", "-"], capture_output=True).stdout
    m = WhisperModel("medium", device="cpu", compute_type="int8", cpu_threads=4)
    seg, _ = m.transcribe(np.frombuffer(raw, np.int16).astype(np.float32) / 32768, language="es", word_timestamps=True,
                          initial_prompt="Hola. ¿Cómo estás? Bien, gracias. Te cuento algo: esto cambia todo.")
    words = [[w.word.strip(), round(w.start, 3), round(w.end, 3)] for s in seg for w in s.words if w.word.strip()]
    json.dump(words, open(os.path.splitext(OUT)[0] + "_palabras.json", "w", encoding="utf-8"), ensure_ascii=False)
if not words:
    sys.exit("no se escuchó voz en el video")

# 2) dónde van los insertos (negro o congelado): en el final REAL de una frase
CONECTORES = ("así que", "ahora bien", "por ejemplo", "pero", "entonces", "porque", "y ahora", "lo que", "o sea",
              "la verdad", "fíjate", "mira", "imagínate", "después", "además", "de todas maneras", "y como", "donde")
def finales():
    """índices de palabra donde termina una frase: puntuación; si no hay, antes de un conector; tope ~7 s"""
    MIN = 2.2 if MODO == "facto" else 3.0
    out, ini = [], words[0][1]
    for i, w in enumerate(words[:-1]):
        largo = w[2] - ini
        sig = " ".join(x[0].lower().strip(",.") for x in words[i + 1:i + 4])
        punto = re.search(r"[.?!…]$", w[0])
        conector = any(sig.startswith(c + " ") or sig == c for c in CONECTORES)
        hueco = words[i + 1][1] - w[2] >= 0.25
        if largo >= MIN and (punto or ((conector or hueco) and largo >= MIN + 0.8) or largo >= 7.0):
            out.append(i); ini = words[i + 1][1]
    return out

cortes = []                         # (t_en_el_original, índice de palabra)
if MODO == "facto":
    cortes = [(words[i][2] + 0.06, i) for i in finales()]
    cortes.append((min(dur, words[-1][2] + 0.06), len(words) - 1))          # el negro del final
elif MODO == "calavera":
    ult = -99
    for i in finales():
        t = words[i][2] + 0.04
        if t < 4.0 or t - ult < 6.0 or t > dur - 1.0:      # la primera después de 4 s; ~1 cada 6 s o más
            continue
        cortes.append((t, i)); ult = t
cortes = sorted(set(cortes))

# 3) encuadre
if MODO == "horizontal" and not vertical:
    BH = round(W * vh / vw / 2) * 2; BY = (H - BH) // 2
    base = f"scale={W}:{BH},setsar=1,pad={W}:{H}:0:{BY}:color=0x0B0A09"
    SUB_Y, TIT_Y = BY + int(BH * 0.654), BY // 2 + 10
elif vertical:
    base = f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},setsar=1"
    SUB_Y, TIT_Y = 1330, 250
else:                               # horizontal en facto/calavera: ventana 4:3 de 1080x810 a 555 px
    BH, BY = 810, 555
    base = f"scale=-2:{BH},crop={W}:{BH},setsar=1,pad={W}:{H}:0:{BY}:color=black"
    SUB_Y, TIT_Y = BY + int(BH * 0.84), 330

# 4) la calavera (PNG con el emoji a color)
if MODO == "calavera":
    calav = os.path.join(TMP, "calavera.png")
    f = ImageFont.truetype(EMOJI, 109)
    im = Image.new("RGBA", (160, 160), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((80, 80), "\U0001F480", font=f, embedded_color=True, anchor="mm")
    im = im.resize((520, 520), Image.LANCZOS); im.save(calav)

# 5) armado: tramos del original + insertos, todo en una pasada
piezas, prev = [], 0.0               # ("v", a, b) | ("negro",) | ("congela", t)
for t, _ in cortes:
    if t - prev > 0.05:
        piezas.append(("v", prev, t))
    piezas.append(("negro",) if MODO == "facto" else ("congela", t))
    prev = t
if dur - prev > 0.05 and not (MODO == "facto" and prev >= words[-1][2]):
    piezas.append(("v", prev, dur))

fc, nv = [], 0
ins = ["-i", V]
if MODO == "calavera":
    ins += ["-loop", "1", "-i", calav]
for k, p in enumerate(piezas):
    if p[0] == "v":
        fc.append(f"[0:v]trim={p[1]:.3f}:{p[2]:.3f},setpts=PTS-STARTPTS,{base},fps={FPS},format=yuv420p[v{k}];"
                  f"[0:a]atrim={p[1]:.3f}:{p[2]:.3f},asetpts=PTS-STARTPTS,aresample=48000,aformat=channel_layouts=stereo,afade=t=out:st={max(0, p[2] - p[1] - 0.02):.3f}:d=0.02[a{k}]")
    elif p[0] == "negro":
        fc.append(f"color=c=black:s={W}x{H}:r={FPS}:d={NEGRO},format=yuv420p[v{k}];"
                  f"anullsrc=r=48000:cl=stereo,atrim=0:{NEGRO}[a{k}]")
    else:
        t = p[1]
        fc.append(f"[0:v]trim={max(0, t - 0.05):.3f}:{t:.3f},setpts=PTS-STARTPTS,{base},fps={FPS},hue=s=0,eq=contrast=1.15,"
                  f"trim=end_frame=1,tpad=stop_mode=clone:stop_duration={CONGELA},format=yuv420p[fz{k}];"
                  f"[1:v]format=rgba,scale=520:520,trim=0:{CONGELA},setpts=PTS-STARTPTS,"
                  f"fade=in:st=0:d=0.06:alpha=1[sk{k}];"
                  f"[fz{k}][sk{k}]overlay=(W-w)/2:1150:shortest=1,trim=0:{CONGELA},setpts=PTS-STARTPTS[v{k}];"
                  f"anullsrc=r=48000:cl=stereo,atrim=0:{CONGELA}[a{k}]")
    nv += 1
fc.append("".join(f"[v{k}][a{k}]" for k in range(nv)) + f"concat=n={nv}:v=1:a=1[vc][ac]")

# 6) tiempos nuevos (lo insertado corre el resto) -> subtítulos y golpes
ins_t = []                            # momentos en la salida donde arranca cada inserto
def nuevo(t):
    corr = 0.0
    for c, _ in cortes:
        if t >= c: corr += NEGRO if MODO == "facto" else CONGELA
    return t + corr
for c, _ in cortes:
    ins_t.append(nuevo(c) - (NEGRO if MODO == "facto" else CONGELA))
total = nuevo(dur) if MODO != "facto" else sum((p[2] - p[1]) if p[0] == "v" else NEGRO for p in piezas)

def ts(s): return f"{int(s // 3600)}:{int(s % 3600 // 60):02d}:{s % 60:05.2f}"
def partir(txt, maxc=22):
    l, cur = [], ""
    for p in txt.split():
        if len(cur) + len(p) + 1 > maxc and cur: l.append(cur); cur = p
        else: cur = (cur + " " + p).strip()
    if cur: l.append(cur)
    if MODO == "horizontal" and len(l) > 2:          # el título va en 2 renglones parejos
        ps = txt.split(); mejor = min(range(1, len(ps)), key=lambda i: abs(len(" ".join(ps[:i])) - len(" ".join(ps[i:]))))
        l = [" ".join(ps[:mejor]), " ".join(ps[mejor:])]
    return "\\N".join(l)

grupos, cur = [], []
for w in words:
    cur.append(w)
    if re.search(r"[.,;:?!…]$", w[0]) or len(cur) >= 2 or len(" ".join(x[0] for x in cur)) > 12:
        grupos.append(cur); cur = []
if cur: grupos.append(cur)
ev = []
if TITULO:
    t_tit = 4.0 if MODO == "horizontal" else 3.5
    tt = TITULO.upper() if MODO == "horizontal" else TITULO
    ev.append(f"Dialogue: 1,{ts(0)},{ts(t_tit)},Tit,,0,0,0,,{{\\pos(540,{TIT_Y})\\fad(200,250)}}{partir(tt)}")
for i, gr in enumerate(grupos):
    a0, b0 = gr[0][1], gr[-1][2] + 0.12
    nx = grupos[i + 1][0][1] if i + 1 < len(grupos) else dur
    b0 = min(max(b0, a0 + 0.25), nx)
    for c, _ in cortes:                              # ningún subtítulo cruza un negro o un congelado
        if a0 < c < b0: b0 = c
    txt = " ".join(x[0] for x in gr).strip(".,;:…")
    txt = txt.upper() if MODO == "horizontal" else txt
    ev.append(f"Dialogue: 0,{ts(nuevo(a0))},{ts(nuevo(b0) - (CONGELA if MODO == 'calavera' and b0 in [c for c, _ in cortes] else NEGRO if MODO == 'facto' and b0 in [c for c, _ in cortes] else 0))},Sub,,0,0,0,,"
              f"{{\\pos(540,{SUB_Y})\\fad(50,0)}}{txt}")
ass = os.path.join(TMP, "textos.ass")
tam_sub = 66 if MODO == "horizontal" else 74
open(ass, "w", encoding="utf-8").write(f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
WrapStyle: 2

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Tit,Montserrat ExtraBold,64,&H00FFFFFF,&H00FFFFFF,&H00000000,&H80000000,1,0,0,0,100,100,0,0,1,0,3,5,{SAFE},{SAFE},0,1
Style: Sub,Poppins SemiBold,{tam_sub},&H00FFFFFF,&H00FFFFFF,&H00000000,&H78000000,1,0,0,0,100,100,0,0,1,{0 if MODO == 'horizontal' else 5},{3 if MODO == 'horizontal' else 0},5,{SAFE},{SAFE},0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
""" + "\n".join(ev) + "\n")
assf = ass.replace(":", "\\:")
fc.append(f"[vc]subtitles='{assf}':fontsdir={FONTS}[v]")

voz = "[ac]highpass=f=80,acompressor=threshold=0.09:ratio=3:attack=8:release=180:makeup=1.6[voz]"
if ins_t:
    gi = len([x for x in ins if x == "-i"])
    ins += ["-i", GOLPE]
    sp = "".join(f"[g{j}]" for j in range(len(ins_t)))
    fc.append(f"[{gi}:a]asplit={len(ins_t)}{sp}")
    for j, t in enumerate(ins_t):
        ms = max(0, int((t - 0.03) * 1000))
        fc.append(f"[g{j}]volume=1.6,adelay={ms}|{ms}[gd{j}]")
    fc.append(voz)
    fc.append("[voz]" + "".join(f"[gd{j}]" for j in range(len(ins_t))) +
              f"amix=inputs={len(ins_t) + 1}:normalize=0:duration=first,loudnorm=I=-14:TP=-1.5:LRA=11[a]")
else:
    fc.append(voz); fc.append("[voz]loudnorm=I=-14:TP=-1.5:LRA=11[a]")

sh(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", ";".join(fc), "-map", "[v]", "-map", "[a]",
    "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "-r", str(FPS),
    "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", "-map_metadata", "-1", OUT])
print(f"listo {OUT} · {MODO} · {total:.1f} s · {'vertical' if vertical else 'horizontal'} · {len(cortes)} insertos · {len(grupos)} subtítulos")

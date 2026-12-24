"""EDICION BASICA: termina un corte aprobado con subtitulos + musica. Corre despues de corte_bruto.py.
Uso: python terminar_basico.py <carpeta> [--musica archivo.mp3] [--color FFFFFF] [--borde 000000]
                               [--titulo "linea chica|LINEA GRANDE"] [--volumen 0.34] [--subida SEG] [--sin_subs]
Entrada: <carpeta>/recepcion/bruto.mp4 y palabras_bruto.json (los deja corte_bruto.py).
Salida:  <carpeta>/final.mp4 listo para subir.
Subtitulos: una palabra por vez, Anton, mayusculas, borde, con un pequeno "pop" al entrar.
Musica: entra suave, baja sola cuando habla la persona (ducking), puede subir en el cierre, fundido al final."""
import json
import os
import re
import shutil
import subprocess
import sys

D = os.path.abspath(sys.argv[1])
arg = lambda k, d: type(d)(sys.argv[sys.argv.index(k) + 1]) if k in sys.argv else d
R = os.path.join(D, "recepcion")
BR, PAL = os.path.join(R, "bruto.mp4"), os.path.join(R, "palabras_bruto.json")
MUSICA, COLOR, BORDE = arg("--musica", ""), arg("--color", "FFFFFF").lstrip("#"), arg("--borde", "000000").lstrip("#")
TITULO, VOL, SUBIDA = arg("--titulo", ""), arg("--volumen", 0.34), arg("--subida", -1.0)
FUENTES = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "fuentes")


def sh(*a, cwd=None):
    r = subprocess.run(a, capture_output=True, text=True, cwd=cwd)
    if r.returncode:
        print(r.stderr[-2000:]); sys.exit(1)
    return r


for f in (BR, PAL):
    if not os.path.exists(f):
        sys.exit(f"Falta {f}: primero corre recepcion.py y corte_bruto.py (y que el corte este aprobado).")

info = json.loads(sh("ffprobe", "-v", "error", "-protocol_whitelist", "file", "-select_streams", "v:0", "-show_entries", "stream=width,height:format=duration",
                     "-of", "json", BR).stdout)
W, H = info["streams"][0]["width"], info["streams"][0]["height"]
DUR = float(info["format"]["duration"])
VERTICAL = H > W


def bgr(hexrgb):  # ASS usa &HBBGGRR
    return f"&H00{hexrgb[4:6]}{hexrgb[2:4]}{hexrgb[0:2]}".upper()


def ts(t):
    t = max(0, t); h = int(t // 3600); m = int(t % 3600 // 60); s = t % 60
    return f"{h}:{m:02d}:{s:05.2f}"


# ---------- subtitulos ----------
tam, margen = (118, 520) if VERTICAL else (92, 110)
esc = min(W, H) / 1080
tam, margen = int(tam * esc), int(margen * (H / (1920 if VERTICAL else 1080)))
ass = ["[Script Info]", "ScriptType: v4.00+", f"PlayResX: {W}", f"PlayResY: {H}", "WrapStyle: 2", "",
       "[V4+ Styles]",
       "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, "
       "StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
       f"Style: Sub,Anton,{tam},{bgr(COLOR)},{bgr(COLOR)},{bgr(BORDE)},&H8C000000,0,0,0,0,100,100,1,0,1,{max(3, int(7*esc))},{max(2, int(5*esc))},2,60,60,{margen},1",
       f"Style: TitA,Anton,{int(64*esc)},{bgr(COLOR)},{bgr(COLOR)},{bgr(BORDE)},&H8C000000,0,0,0,0,100,100,2,0,1,5,3,8,60,60,{int(H*0.125)},1",
       f"Style: TitB,Anton,{int(150*esc)},{bgr(COLOR)},{bgr(COLOR)},{bgr(BORDE)},&H8C000000,0,0,0,0,100,100,4,0,1,8,5,8,60,60,{int(H*0.167)},1",
       "", "[Events]", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]
ws = json.load(open(PAL, encoding="utf-8"))  # [[palabra, inicio, fin], ...]
if "--sin_subs" not in sys.argv:
    for i, (txt, a, b) in enumerate(ws):
        sig = ws[i + 1][1] if i + 1 < len(ws) else b + 0.3
        fin = min(max(b + 0.06, a + 0.18), sig) if sig - a > 0.05 else sig
        if fin - a < 0.04:
            continue
        p = re.sub(r"[.,:;!?¡¿\"]", "", txt).upper().strip()
        if p:
            ass.append(f"Dialogue: 1,{ts(a)},{ts(fin)},Sub,,0,0,0,,{{\\fscx86\\fscy86\\t(0,80,\\fscx100\\fscy100)}}{p}")
if TITULO:
    t1, _, t2 = TITULO.partition("|")
    ass.append(f"Dialogue: 3,{ts(0)},{ts(3.0)},TitA,,0,0,0,,{{\\fad(120,220)}}{t1.strip()}")
    if t2:
        ass.append(f"Dialogue: 3,{ts(0.2)},{ts(3.0)},TitB,,0,0,0,,{{\\fad(150,220)\\fscx125\\fscy125\\t(0,300,\\fscx100\\fscy100)}}{t2.strip()}")
TMP = os.path.join(D, "_basico"); os.makedirs(TMP, exist_ok=True)
open(os.path.join(TMP, "subs.ass"), "w", encoding="utf-8").write("\n".join(ass) + "\n")
os.makedirs(os.path.join(TMP, "fuentes"), exist_ok=True)
for f in os.listdir(FUENTES):
    if f.lower().endswith((".ttf", ".otf")):
        shutil.copy(os.path.join(FUENTES, f), os.path.join(TMP, "fuentes", f))

# ---------- render (rutas relativas: evita los problemas de "C:\" dentro de los filtros en Windows) ----------
ins = ["-i", BR]
fc = "[0:v]ass=subs.ass:fontsdir=fuentes[v]"
if MUSICA:
    if not os.path.exists(MUSICA):
        sys.exit(f"No encuentro la musica: {MUSICA}")
    sube = VOL * 1.35
    s = SUBIDA if SUBIDA >= 0 else DUR + 1
    ins += ["-stream_loop", "-1", "-i", os.path.abspath(MUSICA)]
    fc += (f";[1:a]atrim=0:{DUR:.2f},asetpts=PTS-STARTPTS,afade=t=in:d=0.6,"
           f"volume='if(gte(t,{s:.2f}),{sube:.3f},{VOL:.3f})':eval=frame,afade=t=out:st={max(0, DUR-2.6):.2f}:d=2.6[mus];"
           "[0:a]asplit[voz][vk];[mus][vk]sidechaincompress=threshold=0.06:ratio=3.5:attack=30:release=500:makeup=1[musd];"
           "[voz][musd]amix=inputs=2:normalize=0:duration=first,loudnorm=I=-14:TP=-1.5:LRA=11[a]")
    mapa = ["-map", "[v]", "-map", "[a]"]
else:
    mapa = ["-map", "[v]", "-map", "0:a"]
SAL = os.path.join(D, "final.mp4")
sh("ffmpeg", "-y", "-v", "error", *ins, "-filter_complex", fc, *mapa, "-t", f"{DUR:.2f}",
   "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
   "-movflags", "+faststart", SAL, cwd=TMP)
print(f"LISTO: {SAL} ({DUR:.1f} s, {'vertical' if VERTICAL else 'horizontal'} {W}x{H})")

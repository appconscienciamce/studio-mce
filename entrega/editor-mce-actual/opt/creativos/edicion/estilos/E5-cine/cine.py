"""cine.py — FORMATO CINE para shorts (ref. reel DfqglNzDtuE, 2026-11-19).
Ventana 4:3 en el medio con franjas negras, gancho fijo blanco en 2 renglones arriba de la ventana, subtitulos de 1-2
palabras en letra redondeada gruesa que entran con un leve desenfoque, placa final opcional.
Uso: python cine.py <video 9:16 o 16:9> <salida.mp4> "<gancho renglon 1|renglon 2>" [--palabras p.json] [--cierre img.png] [--cierre-seg 3]
Si no se pasa --palabras, transcribe con faster-whisper medium (es)."""
import json, os, re, subprocess, sys, unicodedata
import numpy as np

a = sys.argv[1:]
V, OUT, GANCHO = a[0], a[1], a[2]
op = lambda k, d=None: a[a.index(k) + 1] if k in a else d
PAL, CIERRE, CSEG = op("--palabras"), op("--cierre"), float(op("--cierre-seg", 3))
FOCO = float(op("--foco", 0.64)); AIRE = float(op("--aire", 0.8)); BROLL = json.load(open(op("--broll"), encoding="utf-8")) if op("--broll") else []
W, H, BH = 1080, 1920, 810          # ventana 4:3
BY = (H - BH) // 2                  # 555
import studio_home as _home
FONTS = _home.ffpath(_home.FUENTES)

def probe(f, e):
    return subprocess.run(["ffprobe", "-v", "error", "-protocol_whitelist", "file", "-select_streams", "v:0", "-show_entries", e, "-of", "csv=p=0", f],
                          capture_output=True, text=True).stdout.strip()
dur = float(subprocess.run(["ffprobe", "-v", "error", "-protocol_whitelist", "file", "-show_entries", "format=duration", "-of", "csv=p=0", V],
                           capture_output=True, text=True).stdout)

# 1) palabras
if PAL:
    words = json.load(open(PAL, encoding="utf-8"))
else:
    from faster_whisper import WhisperModel
    raw = subprocess.run(["ffmpeg", "-v", "error", "-protocol_whitelist", "file", "-i", V, "-ac", "1", "-ar", "16000", "-f", "s16le", "-"], capture_output=True).stdout
    m = WhisperModel("medium", device="cpu", compute_type="int8", cpu_threads=4)
    seg, _ = m.transcribe(np.frombuffer(raw, np.int16).astype(np.float32) / 32768, language="es", word_timestamps=True)
    words = [[w.word.strip(), w.start, w.end] for s in seg for w in s.words if w.word.strip()]

# 2) encuadre: centro de la cara (mediana de varios cuadros) -> ventana 4:3 a todo el ancho
def cara_y():
    try:
        import mediapipe as mp
        from mediapipe.tasks.python import vision, BaseOptions
        det = vision.FaceLandmarker.create_from_options(vision.FaceLandmarkerOptions(
            base_options=BaseOptions(model_asset_path=str(_home.MOTOR / "modelos" / "face_landmarker.task"))))
        ys = []
        for t in np.linspace(1, max(1.5, dur - 1), 9):
            r = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.2f}", "-protocol_whitelist", "file", "-i", V, "-frames:v", "1", "-vf",
                                f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                               capture_output=True).stdout
            if len(r) != W * H * 3: continue
            res = det.detect(mp.Image(image_format=mp.ImageFormat.SRGB, data=np.frombuffer(r, np.uint8).reshape(H, W, 3).copy()))
            if res.face_landmarks:
                ys.append(np.mean([p.y for p in res.face_landmarks[0]]) * H)
        return float(np.median(ys)) if ys else H * 0.42
    except Exception as e:
        print("sin deteccion de cara:", e); return H * 0.42
cy = cara_y()
CH = min(H, int(BH / AIRE))   # alto del recorte: más grande que la ventana = plano más abierto
top = int(min(max(cy - CH * FOCO, 0), H - CH))
print("cara y", round(cy), "-> recorte desde", top)

# 3) subtitulos (ASS)
def ts(s): return f"{int(s // 3600)}:{int(s % 3600 // 60):02d}:{s % 60:05.2f}"
grupos, cur = [], []
for w in words:
    cur.append(w)
    corta = re.search(r"[.,;:?!…]$", w[0]) or len(cur) >= 2 or len(" ".join(x[0] for x in cur)) > 11
    if corta: grupos.append(cur); cur = []
if cur: grupos.append(cur)
ev = []
for i, g in enumerate(grupos):
    a0 = g[0][1]; nx = grupos[i + 1][0][1] if i + 1 < len(grupos) else dur
    b0 = min(max(g[-1][2] + 0.15, a0 + 0.25), nx)
    txt = " ".join(x[0] for x in g)
    ev.append(f"Dialogue: 0,{ts(a0)},{ts(b0)},Sub,,0,0,0,,{{\\pos(540,{BY + int(BH * 0.80)})\\fad(70,0)\\blur7\\t(0,140,\\blur0.6)}}{txt}")
l = GANCHO.split("|")
for k, ln in enumerate(l):
    y = BY - 16 - (len(l) - 1 - k) * 54
    ev.append(f"Dialogue: 1,0:00:00.00,{ts(dur)},Gancho,,0,0,0,,{{\\an2\\pos(540,{y})}}{ln}")
ass = os.path.splitext(OUT)[0] + ".ass"
open(ass, "w", encoding="utf-8").write(
    "[Script Info]\nScriptType: v4.00+\nPlayResX: 1080\nPlayResY: 1920\nWrapStyle: 2\n\n[V4+ Styles]\n"
    "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, "
    "StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding\n"
    "Style: Gancho,TikTok Sans ExtraBold,75,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,0,0,2,40,40,0,1\n"
    "Style: Sub,Nunito ExtraLight Black,68,&H00FFFFFF,&H00FFFFFF,&H64000000,&H96000000,0,0,0,0,100,100,0,0,1,1.2,3,5,60,60,0,1\n\n"
    "[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n" + "\n".join(ev) + "\n")

# 4) montaje: ventana 4:3 sobre negro (+ b-roll dentro de la ventana) + subtitulos (+ placa final)
ins = ["-i", V]
vf = (f"[0:v]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},crop={W}:{CH}:0:{top},split[c1][c2];"
      f"[c1]scale={W}:{BH},boxblur=24:2,eq=brightness=-0.12[fondo];[c2]scale=-2:{BH}[fr];"
      f"[fondo][fr]overlay=(W-w)/2:0,setsar=1,fps=30[cam]")
ult = "cam"
for k, item in enumerate(BROLL):   # [de, a, imagen_o_mp4, (opcional) segundo de arranque del mp4] (mp4: 2026-12-10)
    de, a, img = float(item[0]), float(item[1]), item[2]; ss = float(item[3]) if len(item) > 3 and item[3] else 0.0
    d = a - de; n = int(d * 30) + 2
    if str(img).lower().endswith(".mp4"):   # video propio: recortado a la ventana, sin audio, sin zoom
        ins += (["-ss", f"{ss:.2f}"] if ss else []) + ["-stream_loop", "-1", "-t", f"{d + 0.3:.2f}", "-i", img]
        mov = f"scale={W}:{BH}:force_original_aspect_ratio=increase,crop={W}:{BH},fps=30,format=yuva420p,"
    else:
        ins += ["-loop", "1", "-framerate", "30", "-t", f"{d + 0.3:.2f}", "-i", img]
        mov = (f"scale={int(W * 1.1)}:{int(BH * 1.1)}:force_original_aspect_ratio=increase,crop={int(W * 1.1)}:{int(BH * 1.1)},"
               f"zoompan=z='1+0.0012*on':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={n}:s={W}x{BH}:fps=30,format=yuva420p,")
    vf += (f";[{k + 1}:v]{mov}"
           f"fade=t=in:st=0:d=0.18:alpha=1,fade=t=out:st={max(0, d - 0.18):.2f}:d=0.18:alpha=1,setpts=PTS-STARTPTS+{de:.2f}/TB[b{k}];"
           f"[{ult}][b{k}]overlay=0:0:eof_action=pass[o{k}]")
    ult = f"o{k}"
vf += f";[{ult}]pad={W}:{H}:0:{BY}:black,subtitles='{ass}':fontsdir='{FONTS}'[v]"
mapv = "[v]"
if CIERRE:
    ci = len(BROLL) + 1
    ins += ["-loop", "1", "-t", f"{CSEG}", "-i", CIERRE]
    vf += (f";[{ci}:v]scale={W}:{H}:force_original_aspect_ratio=decrease,pad={W}:{H}:(ow-iw)/2:(oh-ih)/2:black,setsar=1,fps=30[c];"
           f"[v][c]concat=n=2:v=1:a=0[vv];[0:a]apad=pad_dur={CSEG}[a]")
    mapv = "[vv]"
cmd = ["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", vf, "-map", mapv, "-map", "[a]" if CIERRE else "0:a",
       "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", OUT]
subprocess.run(cmd, check=True)
print("ok", OUT, f"{len(grupos)} subtitulos")

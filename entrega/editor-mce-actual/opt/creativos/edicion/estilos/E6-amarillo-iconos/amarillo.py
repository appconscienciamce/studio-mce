"""amarillo.py — FORMATO AMARILLO CON ICONOS (ref. reel Ddewmw8PGtf, 2026-11-20).
Subtitulos blancos de 2-3 palabras; la palabra CLAVE en amarillo, mayuscula, italica y gruesa (si va con otras palabras:
renglon chico blanco arriba + clave grande amarilla abajo). Zoom de golpe en las claves. Iconos 3D amarillos en cajitas
de borde punteado que se suman arriba a la izquierda. Numeros grandes amarillos para listas. Tarjeta "Seguir" al cierre.
Uso: python amarillo.py config.json
config: {video, palabras(json [[w,ini,fin]]), salida, claves[], iconos:[{palabra, png}], numeros:[{palabra, n}],
         zoom:1.18, sub_y:1120, cierre:{nombre, usuario, seg:2.5}}"""
import json, os, re, subprocess, sys, unicodedata
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

c = json.load(open(sys.argv[1], encoding="utf-8"))
V, OUT = c["video"], c["salida"]
W, H = 1080, 1920
import studio_home as _home
FD = str(_home.FUENTES)
TMP = os.path.splitext(OUT)[0] + "_tmp"; os.makedirs(TMP, exist_ok=True)
nrm = lambda s: unicodedata.normalize("NFD", s.lower()).encode("ascii", "ignore").decode().strip(".,:;!?¡¿…\"'")
dur = float(subprocess.run(["ffprobe", "-v", "error", "-protocol_whitelist", "file", "-show_entries", "format=duration", "-of", "csv=p=0", V], capture_output=True, text=True).stdout)
words = json.load(open(c["palabras"], encoding="utf-8"))
CL = {nrm(x) for x in c.get("claves", [])}
NUM = {nrm(x["palabra"]): x["n"] for x in c.get("numeros", [])}
SY = c.get("sub_y", 1120)
def ts(s): return f"{int(s // 3600)}:{int(s % 3600 // 60):02d}:{s % 60:05.2f}"

# 1) grupos de 2-3 palabras; una clave cierra el grupo (queda como remate)
grupos, cur = [], []
for w in words:
    cur.append(w)
    if nrm(w[0]) in CL or nrm(w[0]) in NUM or re.search(r"[.,;:?!…]$", w[0]) or len(cur) >= 3:
        grupos.append(cur); cur = []
if cur: grupos.append(cur)

ev, zonas = [], []
AM = "&H001FD2FF&"   # #FFD21F
for i, g in enumerate(grupos):
    a = g[0][1]; nx = grupos[i + 1][0][1] if i + 1 < len(grupos) else dur
    b = min(max(g[-1][2] + 0.12, a + 0.3), nx)
    claves = [x for x in g if nrm(x[0]) in CL or nrm(x[0]) in NUM]
    limpia = lambda s: re.sub(r"[.,;:…]$", "", s)
    pop = r"\fscx70\fscy70\t(0,90,\fscx100\fscy100)"
    if claves:
        k = claves[-1]; kt = limpia(k[0]).upper()
        resto = " ".join(limpia(x[0]) for x in g if x is not k)
        if nrm(k[0]) in NUM:
            txt = (r"{\fnMontserrat Black\i1\fs150\c" + AM + "}" + str(NUM[nrm(k[0])]) + r"  {\fs86\c&H00FFFFFF&}" + kt)
            ev.append(f"Dialogue: 1,{ts(a)},{ts(b)},Base,,0,0,0,,{{\\pos(540,{SY}){pop}}}{txt}")
        else:
            if resto:
                ev.append(f"Dialogue: 0,{ts(a)},{ts(b)},Base,,0,0,0,,{{\\pos(540,{SY - 74})\\fs78}}{resto}")
            ev.append(f"Dialogue: 1,{ts(k[1])},{ts(b)},Clave,,0,0,0,,{{\\pos(540,{SY + (30 if resto else 0)}){pop}}}{kt}")
        zonas.append((round(k[1], 2), round(min(b + 0.6, nx + 0.6, dur), 2)))   # zoom de golpe en la clave
    else:
        ev.append(f"Dialogue: 0,{ts(a)},{ts(b)},Base,,0,0,0,,{{\\pos(540,{SY})}}" + " ".join(limpia(x[0]) for x in g))
ass = os.path.join(TMP, "subs.ass")
open(ass, "w", encoding="utf-8").write(
    "[Script Info]\nScriptType: v4.00+\nPlayResX: 1080\nPlayResY: 1920\nWrapStyle: 2\n\n[V4+ Styles]\n"
    "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, "
    "StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding\n"
    "Style: Base,Poppins SemiBold,92,&H00FFFFFF,&H00FFFFFF,&H00000000,&H78000000,0,0,0,0,100,100,0,0,1,0,4,5,50,50,0,1\n"
    f"Style: Clave,Montserrat Black,138,{AM[:-1]},&H00FFFFFF,&H00000000,&H78000000,0,1,0,0,100,100,0,0,1,0,5,5,40,40,0,1\n\n"
    "[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n" + "\n".join(ev) + "\n")

# 2) iconos en cajitas punteadas (se suman arriba a la izquierda)
def caja(png, out, S=150):
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((3, 3, S - 4, S - 4), 16, fill=(10, 10, 10, 150))
    for x in range(10, S - 10, 18):           # borde punteado amarillo
        for (p, q) in (((x, 3), (x + 9, 3)), ((x, S - 4), (x + 9, S - 4)), ((3, x), (3, x + 9)), ((S - 4, x), (S - 4, x + 9))):
            d.line((p, q), fill=(255, 210, 31, 255), width=4)
    ic = Image.open(png).convert("RGBA")
    bb = ic.getbbox() or (0, 0, ic.width, ic.height); ic = ic.crop(bb); ic.thumbnail((S - 34, S - 34))
    im.alpha_composite(ic, ((S - ic.width) // 2, (S - ic.height) // 2)); im.save(out)
iconos = []
for k, it in enumerate(c.get("iconos", [])):
    t0 = next((w[1] for w in words if nrm(w[0]) == nrm(it["palabra"])), None)
    if t0 is None or not os.path.exists(it["png"]): print("icono sin palabra/archivo:", it); continue
    out = os.path.join(TMP, f"ic{k}.png"); caja(it["png"], out); iconos.append((round(t0, 2), out))

# 3) tarjeta "Seguir" al cierre
cierre = c.get("cierre")
if cierre:
    cs = cierre.get("seg", 2.5)
    fr = subprocess.run(["ffmpeg", "-v", "error", "-ss", "1", "-protocol_whitelist", "file", "-i", V, "-frames:v", "1", "-vf", "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920",
                         "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
    av = Image.frombytes("RGB", (W, H), fr).crop((340, 300, 740, 700)).resize((96, 96))
    m = Image.new("L", (96, 96), 0); ImageDraw.Draw(m).ellipse((0, 0, 95, 95), fill=255)
    tj = Image.new("RGBA", (760, 132), (0, 0, 0, 0)); d = ImageDraw.Draw(tj)
    d.rounded_rectangle((0, 0, 759, 131), 66, fill=(255, 255, 255, 245))
    tj.paste(av, (18, 18), m)
    f1 = ImageFont.truetype(f"{FD}/Poppins-SemiBold.ttf", 38); f2 = ImageFont.truetype(f"{FD}/Poppins-Medium.ttf", 26)
    d.text((134, 24), cierre["nombre"], font=f1, fill=(15, 15, 15)); d.text((134, 72), cierre.get("usuario", ""), font=f2, fill=(110, 110, 110))
    d.rounded_rectangle((560, 30, 740, 102), 36, fill=(255, 210, 31)); fb = ImageFont.truetype(f"{FD}/Poppins-SemiBold.ttf", 32)
    d.text((650 - d.textlength("Seguir", font=fb) / 2, 46), "Seguir", font=fb, fill=(15, 15, 15))
    tjp = os.path.join(TMP, "seguir.png"); tj.save(tjp)

# 4) montaje: zoom de golpe -> subtitulos -> iconos -> tarjeta
Z = c.get("zoom", 1.18)
cond = "+".join(f"between(t,{a},{b})" for a, b in zonas) or "0"
f = [f"[0:v]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,"
     f"scale=w='1080*if({cond},{Z},1)':h='1920*if({cond},{Z},1)':eval=frame,crop=1080:1920:(iw-1080)/2:(ih-1920)*0.35,"
     f"setsar=1,fps=30,subtitles='{ass}':fontsdir='{FD}'[v0]"]
ins = ["-i", V]; last = "v0"
for k, (t0, png) in enumerate(iconos):
    ins += ["-loop", "1", "-t", f"{dur:.2f}", "-i", png]; n = len(ins) // 2 - 1 if False else None
idx = 1
for k, (t0, png) in enumerate(iconos):
    x = 36 + k * 162
    f.append(f"[{idx}:v]format=rgba,fade=t=in:st={t0}:d=0.15:alpha=1[i{k}];"
             f"[{last}][i{k}]overlay=x={x}:y='150-max(0,{t0}+0.15-t)*200':enable='gte(t,{t0})'[v{k+1}]")
    last = f"v{k+1}"; idx += 1
if cierre:
    ins += ["-loop", "1", "-t", f"{dur:.2f}", "-i", tjp]; t0 = max(0, dur - cs)
    f.append(f"[{idx}:v]format=rgba,fade=t=in:st={t0:.2f}:d=0.25:alpha=1[tj];"
             f"[{last}][tj]overlay=x=(W-w)/2:y='1520+max(0,{t0:.2f}+0.25-t)*240':enable='gte(t,{t0:.2f})'[vf]")
    last = "vf"
subprocess.run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", ";".join(f), "-map", f"[{last}]", "-map", "0:a",
                "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
                "-movflags", "+faststart", "-shortest", OUT], check=True)
print("ok", OUT, len(grupos), "subtitulos,", len(zonas), "zooms,", len(iconos), "iconos")

"""EDICION COMPLETA · estilo E1 (tarjetas neon). Corre despues de corte_bruto.py, sobre el corte APROBADO.
Uso: python terminar_completo.py <carpeta>      (lee <carpeta>/plan_completo.json)
plan_completo.json (todos los tiempos en segundos del CORTE, o sea de recepcion/palabras_bruto.json):
{
  "estilo": "E1",
  "claves":   ["egipto", "conciencia"],        # palabras que salen ENORMES (se compara el comienzo de la palabra)
  "medianas": [[4.7, 7.0]],                    # tramos de enfasis: letra redondeada gruesa
  "blancas":  [[40.6, 43.9]],                  # pantalla blanca con texto negro (frase fuerte); maximo 1 o 2
  "tarjetas": [{"img": "01-egipto.png", "de": 13.5, "a": 17.6, "cx": 540, "abajo": 560, "w": 350}],
  "musica": "musica-1.mp3", "volumen": 0.34, "subida": 38.0,
  "color": "FFC45C", "color2": "AA5AFF",       # neon de las tarjetas (de su marca)
  "titulo": "linea chica|LINEA GRANDE",        # opcional
  "sfx": [["whoosh", 13.4, 0.18]]              # opcional: SOLO sonidos propios en EstudioEdicion/sfx/<nombre>.mp3
}
Tarjetas: imagen chica con borde neon que flota ARRIBA DE LA CABEZA (abajo ~ 560 en vertical) o donde APUNTA el dedo.
Nunca tapar la cara. cx = centro horizontal; abajo = borde inferior de la tarjeta (en pixeles del video).
Salida: <carpeta>/final_completo.mp4"""
import json
import os
import shutil
import subprocess
import sys
import time

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import subs_bold_center  # noqa: E402
from tarjetas_neon import render_tarjeta  # noqa: E402

T0 = time.time()
D = os.path.abspath(sys.argv[1])
R = os.path.join(D, "recepcion")
BR, PAL = os.path.join(R, "bruto.mp4"), os.path.join(R, "palabras_bruto.json")
plan = json.load(open(os.path.join(D, "plan_completo.json"), encoding="utf-8"))
SFX = os.path.join(AQUI, "..", "sfx")
FUENTES = os.path.join(AQUI, "..", "fuentes")


def sh(*a, cwd=None):
    r = subprocess.run(a, capture_output=True, text=True, cwd=cwd)
    if r.returncode:
        print(r.stderr[-2500:]); sys.exit(1)
    return r


def hexrgb(h):
    h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def ts(t):
    t = max(0, t); return f"{int(t // 3600)}:{int(t % 3600 // 60):02d}:{t % 60:05.2f}"


info = json.loads(sh("ffprobe", "-v", "error", "-protocol_whitelist", "file", "-select_streams", "v:0", "-show_entries", "stream=width,height:format=duration",
                     "-of", "json", BR).stdout)
W, H = info["streams"][0]["width"], info["streams"][0]["height"]
DUR = float(info["format"]["duration"])
ws = json.load(open(PAL, encoding="utf-8"))
TMP = os.path.join(D, "_completo"); os.makedirs(os.path.join(TMP, "fuentes"), exist_ok=True)
for f in os.listdir(FUENTES):
    if f.lower().endswith((".ttf", ".otf")):
        shutil.copy(os.path.join(FUENTES, f), os.path.join(TMP, "fuentes", f))

# ---------- subtitulos estilo bold_center ----------
blancas = [tuple(b[:2]) for b in plan.get("blancas", [])]
tarj_t = [(t["de"], t["a"]) for t in plan.get("tarjetas", [])]
ass = ["[Script Info]", "ScriptType: v4.00+", f"PlayResX: {W}", f"PlayResY: {H}", "WrapStyle: 2", "",
       "[V4+ Styles]",
       "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, "
       "StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
       "Style: K,Inter Regular,58,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,0,0,5,0,0,0,1",
       "Style: TitA,Anton,64,&H00FFFFFF,&H00FFFFFF,&H00000000,&H8C000000,0,0,0,0,100,100,2,0,1,5,3,8,60,60,240,1",
       "Style: TitB,Anton,150,&H00FFFFFF,&H00FFFFFF,&H00000000,&H8C000000,0,0,0,0,100,100,4,0,1,8,5,8,60,60,320,1",
       "", "[Events]", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]
claves = [c.lower() for c in plan.get("claves", [])]
ass += subs_bold_center.build(ws, claves, [tuple(m) for m in plan.get("medianas", [])], [], blancas, W, H,
                           Y0=plan.get("y_subs", int(H * 0.656)))
if plan.get("titulo"):
    t1, _, t2 = plan["titulo"].partition("|")
    ass.append(f"Dialogue: 3,{ts(0)},{ts(3.0)},TitA,,0,0,0,,{{\\fad(120,220)}}{t1.strip()}")
    if t2:
        ass.append(f"Dialogue: 3,{ts(0.2)},{ts(3.0)},TitB,,0,0,0,,{{\\fad(150,220)\\fscx125\\fscy125\\t(0,300,\\fscx100\\fscy100)}}{t2.strip()}")
open(os.path.join(TMP, "subs.ass"), "w", encoding="utf-8").write("\n".join(ass) + "\n")

# ---------- tarjetas neon (sprites con transparencia) ----------
c1, c2 = hexrgb(plan.get("color", "FFC45C")), hexrgb(plan.get("color2", "AA5AFF"))
sprites = []
for j, tj in enumerate(plan.get("tarjetas", [])):
    a, b = tj["de"], tj["a"]
    if b - a < 0.6:
        continue
    img = os.path.join(D, "imagenes", tj["img"])
    if not os.path.exists(img):
        sys.exit(f"Falta la imagen {img} (la generación de imágenes con IA no está en la instalación local)")
    f = os.path.join(TMP, f"c{j:02d}.mov")
    CW, CH, M, hh = render_tarjeta(img, b - a, f, w=tj.get("w", 340), color=c1, color2=c2, semilla=j + 1)
    sprites.append((f, a, b, int(tj["cx"] - CW / 2), int(tj["abajo"] - hh - M)))
print(f"tarjetas: {len(sprites)} en {time.time() - T0:.0f}s")

# ---------- render ----------
ins, fc = ["-i", BR], ["[0:v]eq=contrast=1.07:saturation=0.88:gamma=0.97,colorbalance=rs=0.04:gs=0.0:bs=-0.03:rh=0.03:bh=-0.04[base];"]
last = "base"
for j, (f, a, b, x, y) in enumerate(sprites):
    idx = sum(1 for v in ins if v == "-i"); ins += ["-itsoffset", f"{a:.3f}", "-i", f]
    fc.append(f"[{last}][{idx}:v]overlay={x}:{y}:eof_action=pass:enable='between(t,{a:.2f},{b:.2f})'[sp{j}];"); last = f"sp{j}"
cadena = "vignette=angle=PI/4.2"
for a, b in blancas:
    cadena += f",drawbox=x=0:y=0:w=iw:h=ih:color=0xF3F1EC@1:t=fill:enable='between(t,{a:.3f},{b:.3f})'"
for a, b in blancas:
    cadena += f",dblur=angle=90:radius=40:enable='between(t,{a-0.07:.3f},{a+0.1:.3f})+between(t,{b-0.1:.3f},{b+0.06:.3f})'"
fc.append(f"[{last}]{cadena},noise=alls=6:allf=t,ass=subs.ass:fontsdir=fuentes[vout];")
mix = ["[voz]"]
fc.append("[0:a]asplit[voz][vk];")
mus = plan.get("musica")
if mus:
    mus = mus if os.path.isabs(mus) else os.path.join(D, mus)
    if not os.path.exists(mus):
        sys.exit(f"No encuentro la musica: {mus}")
    vol = plan.get("volumen", 0.34); s = plan.get("subida", DUR + 1)
    mi = sum(1 for v in ins if v == "-i"); ins += ["-stream_loop", "-1", "-i", mus]
    fc.append(f"[{mi}:a]atrim=0:{DUR:.2f},asetpts=PTS-STARTPTS,afade=t=in:d=0.6,volume='if(gte(t,{s:.2f}),{vol*1.35:.3f},{vol:.3f})':eval=frame,"
              f"afade=t=out:st={max(0, DUR-2.6):.2f}:d=2.6[mus];[mus][vk]sidechaincompress=threshold=0.06:ratio=3.5:attack=30:release=500:makeup=1[musd];")
    mix.append("[musd]")
else:
    fc.append("[vk]anullsink;")
for k, (nombre, t, v) in enumerate(plan.get("sfx", [])):
    f = os.path.join(SFX, f"{nombre}.mp3")
    if not os.path.exists(f):
        print(f"(sin sonido '{nombre}': se saltea; los sonidos van en EstudioEdicion/sfx/)"); continue
    idx = sum(1 for x in ins if x == "-i"); ins += ["-i", f]
    fc.append(f"[{idx}:a]volume={v},adelay={int(max(0, t) * 1000)}:all=1[sx{k}];"); mix.append(f"[sx{k}]")
fc.append("".join(mix) + f"amix=inputs={len(mix)}:normalize=0:duration=first,loudnorm=I=-14:TP=-1.5:LRA=11[aout]")
SAL = os.path.join(D, "final_completo.mp4")
sh("ffmpeg", "-y", "-v", "error", *ins, "-filter_complex", "".join(fc), "-map", "[vout]", "-map", "[aout]", "-t", f"{DUR:.2f}",
   "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
   "-movflags", "+faststart", SAL, cwd=TMP)
print(f"LISTO: {SAL} ({DUR:.1f} s) en {time.time() - T0:.0f}s")

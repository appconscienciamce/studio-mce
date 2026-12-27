"""Edicion de corto vertical a camara, estilo mistico/estetico. v1 (2026-11-13).
Uso: python editar_corto.py <carpeta>   (en la carpeta: crudo.mp4, palabras.json, plan.json, imagenes/*.png, musica.mp3)
plan.json: {"inicio":1.3,"fin":71.4,"cortes":[[a,b],...],"broll":[{"img":"x.png","de":s,"a":s,"sfx":"whoosh"}],
            "censura":[a,b],"titulo":["linea chica","LINEA GRANDE"],"claves":["egipto",...]}
Tiempos del plan en segundos del CRUDO; el script los traslada al video cortado."""
import json, os, re, subprocess, sys, time

T0 = time.time()
D = sys.argv[1]; os.chdir(D)
import studio_home as _home
SFX = str(_home.CREATIVOS / "anunciante-supremo" / "public" / "sfx")
plan = json.load(open("plan.json", encoding="utf-8"))
words = json.load(open("palabras.json", encoding="utf-8"))
W, H, FPS = plan.get("ancho", 1080), plan.get("alto", 1920), 30
CARA_Y = plan.get("cara_y", 620)

def sh(*a):
    if a and a[0] == "ffmpeg":   # each input reads local files only
        b = []
        for i, x in enumerate(a):
            if x == "-i" and a[i - 1] != "file":
                b += ["-protocol_whitelist", "file"]
            b.append(x)
        a = tuple(b)
    r = subprocess.run(a, capture_output=True, text=True)
    if r.returncode: print(r.stderr[-3000:]); sys.exit(1)
    return r

# ---------- 1. tramos a conservar ----------
# "sin_silencios": true -> el video ya viene cortado (lo corto el editor o la persona): no se le saca nada mas
if plan.get("sin_silencios"):
    sil = []
else:
    out = sh("ffmpeg", "-hide_banner", "-protocol_whitelist", "file", "-i", "crudo.mp4", "-af", "highpass=f=100,silencedetect=n=-36dB:d=0.28", "-f", "null", "-").stderr
    sil = [(float(a), float(b)) for a, b in re.findall(r"silence_start: ([\d.]+).*?silence_end: ([\d.]+)", out, re.S)]
PAD = 0.07
quitar = [(a + PAD, b - PAD) for a, b in sil] + [tuple(c) for c in plan.get("cortes", [])]
quitar.sort()
keep, cur = [], plan["inicio"]
for a, b in quitar:
    if b <= cur or a >= plan["fin"]: continue
    if a > cur: keep.append([cur, a])
    cur = max(cur, b)
if cur < plan["fin"]: keep.append([cur, plan["fin"]])
keep = [k for k in keep if k[1] - k[0] >= 0.12]

def mapa(t):
    """tiempo del crudo -> tiempo del video editado (None si cae en un corte)"""
    acc = 0
    for a, b in keep:
        if a <= t <= b: return acc + t - a
        acc += b - a
    return None
def mapa_cerca(t):
    acc = 0
    for a, b in keep:
        if t < a: return acc
        if t <= b: return acc + t - a
        acc += b - a
    return acc
DUR = sum(b - a for a, b in keep)

# zoom alternado: cambia solo si el tramo dura > 1.1 s (evita saltos nerviosos)
zooms, z = [], 1.0
for i, (a, b) in enumerate(keep):
    if i and (b - a) > 1.1 and plan.get("zoom", True): z = 1.16 if z == 1.0 else 1.0   # "zoom": false -> sin zoom (12-10: tapaba la cara con los subs)
    zooms.append(z)

# ---------- 2. pasada 1: corte + zoom + audio limpio ----------
os.makedirs("_tramos", exist_ok=True)
lista = []
previo = json.load(open("_tramos.json")) if os.path.exists("_tramos.json") else {}
REUSAR = os.path.exists("_p1.mp4") and previo.get("tramos") == keep
if REUSAR: keep_iter = []
else: keep_iter = list(zip(keep, zooms))
for i, ((a, b), z) in enumerate(keep_iter):
    cw, ch = int(W / z) // 2 * 2, int(H / z) // 2 * 2
    cx, cy = (W - cw) // 2, max(0, min(H - ch, int(CARA_Y - ch * 0.33)))
    f = f"_tramos/t{i:03d}.mkv"
    sh("ffmpeg", "-y", "-v", "error", "-ss", f"{a:.3f}", "-protocol_whitelist", "file", "-i", "crudo.mp4", "-t", f"{b-a:.3f}",
       "-vf", f"scale={W}:{H},crop={cw}:{ch}:{cx}:{cy},scale={W}:{H},fps={FPS},setsar=1",
       "-af", f"afade=t=in:d=0.012,afade=t=out:st={b-a-0.012:.3f}:d=0.012",
       "-c:v", "libx264", "-preset", "veryfast", "-crf", "15", "-c:a", "pcm_s16le", "-ar", "48000", f)
    lista.append(f"file '{os.path.basename(f)}'")
if not REUSAR:
    open("_tramos/lista.txt", "w").write("\n".join(lista) + "\n")
    sh("ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", "_tramos/lista.txt",
       "-af", "anull" if plan.get("audio_listo") else   # el editor ya lo limpio: limpiar dos veces suena a lata
              "highpass=f=80,afftdn=nf=-28,acompressor=threshold=-20dB:ratio=3:attack=5:release=80:makeup=3,"
              "equalizer=f=3500:t=q:w=1.2:g=2,loudnorm=I=-15:TP=-1.5:LRA=9",
       "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "_p1.mp4")
DUR = float(sh("ffprobe", "-v", "error", "-protocol_whitelist", "file", "-show_entries", "format=duration", "-of", "csv=p=0", "_p1.mp4").stdout)
print(f"pasada 1: {len(keep)} tramos, {DUR:.1f}s (crudo {plan['fin']-plan['inicio']:.1f}s) en {time.time()-T0:.0f}s")
if plan.get("solo_p1"):
    json.dump({"tramos": keep, "dur": DUR}, open("_tramos.json", "w")); sys.exit(0)

# ---------- 3. subtitulos ASS palabra a palabra ----------
def _clave(c):
    if isinstance(c, dict): c = c.get("palabra") or c.get("texto") or c.get("clave") or ""
    return str(c).lower().strip(" .,!?")
claves = [k for k in (_clave(c) for c in plan.get("claves", [])) if k]
ws = []
for txt, a, b in words:
    ma = mapa(a + 0.03) if mapa(a + 0.03) is not None else mapa(min(b - 0.02, a + 0.15))
    if ma is None: continue
    ws.append([txt, ma, mapa_cerca(b)])
grupos, g = [], []
for w in ws:
    if any(w[0].lower().strip(".,").startswith(c) for c in claves):
        if g: grupos.append(g)
        grupos.append([w]); g = []; continue
    g.append(w)
    if len(g) == 3 or re.search(r"[.,!?]$", w[0]):
        grupos.append(g); g = []
if g: grupos.append(g)
def ts(t): t = max(0, t); return f"{int(t//3600)}:{int(t%3600//60):02d}:{t%60:05.2f}"
def limpio(x): return x.strip(".,").upper()
ass = ["[Script Info]", "ScriptType: v4.00+", f"PlayResX: {W}", f"PlayResY: {H}", "WrapStyle: 2", "",
       "[V4+ Styles]", "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
       "Style: Sub,Montserrat ExtraBold,74,&H00FFFFFF,&H00FFFFFF,&H00101010,&H64000000,0,0,0,0,100,100,1,0,1,5,2,2,60,60,560,1",
       "Style: Clave,Cinzel Black,104,&H007AC7E8,&H007AC7E8,&H00101010,&H64000000,0,0,0,0,100,100,3,0,1,5,3,2,60,60,560,1",
       "Style: TitChico,Montserrat ExtraBold,52,&H00FFFFFF,&H00FFFFFF,&H00101010,&H64000000,0,0,0,0,100,100,6,0,1,4,0,8,60,60,250,1",
       "Style: TitGrande,Cinzel Black,128,&H007AC7E8,&H007AC7E8,&H00101010,&H64000000,0,0,0,0,100,100,8,0,1,6,3,8,60,60,330,1",
       "Style: Censura,Cinzel Black,120,&H003030FF,&H003030FF,&H00000000,&H96000000,0,0,0,0,100,100,10,0,1,6,0,5,60,60,0,1", "",
       "[Events]", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]
for gi, g in enumerate(grupos):
    fin_g = min(grupos[gi + 1][0][1] if gi + 1 < len(grupos) else g[-1][2] + 0.4, g[-1][2] + 0.5)
    es_clave = len(g) == 1 and any(g[0][0].lower().strip(".,").startswith(c) for c in claves) or \
        any(w[0].lower().strip(".,").startswith(c) for c in claves for w in g[-1:]) and len(g) == 1
    for wi, w in enumerate(g):
        ini = w[1]; fin = g[wi + 1][1] if wi + 1 < len(g) else fin_g
        if fin - ini < 0.04: continue
        if any(x[0].lower().strip(".,").startswith(c) for c in claves for x in [w]) and len(g) == 1:
            txt = "{\\fscx80\\fscy80\\t(0,120,\\fscx100\\fscy100)}" + limpio(w[0])
            ass.append(f"Dialogue: 2,{ts(ini)},{ts(fin)},Clave,,0,0,0,,{txt}")
            continue
        partes = []
        for wj, x in enumerate(g):
            p = limpio(x[0])
            partes.append("{\\c&H007AC7E8&}" + p + "{\\c&H00FFFFFF&}" if wj == wi else p)
        pop = "{\\fscx92\\fscy92\\t(0,90,\\fscx100\\fscy100)}" if wi == 0 else ""
        ass.append(f"Dialogue: 1,{ts(ini)},{ts(fin)},Sub,,0,0,0,,{pop}{' '.join(partes)}")
if plan.get("titulo"):
    a, b = plan["titulo"]
    ass.append(f"Dialogue: 3,{ts(0)},{ts(3.2)},TitChico,,0,0,0,,{{\\fad(150,250)}}{a}")
    ass.append(f"Dialogue: 3,{ts(0.25)},{ts(3.2)},TitGrande,,0,0,0,,{{\\fad(200,250)\\fscx120\\fscy120\\t(0,400,\\fscx100\\fscy100)}}{b}")
cen = None
if plan.get("censura"):
    cen = (mapa_cerca(plan["censura"][0]), mapa_cerca(plan["censura"][1]))
    ass.append(f"Dialogue: 4,{ts(cen[0])},{ts(cen[1])},Censura,,0,0,0,,{{\\frz-6\\fscx130\\fscy130\\t(0,150,\\fscx100\\fscy100)}}CENSURADO")
if plan.get("subs") == "anton":
    # estilo TVO (Anton, una palabra por vez, borde negro) pero TODO BLANCO (2026-11-13: sin amarillo)
    ass = ass[:8] + [
        "Style: Anton,Anton,118,&H00FFFFFF,&H00FFFFFF,&H00000000,&H8C000000,0,0,0,0,100,100,1,0,1,7,5,2,60,60,520,1",
        "Style: TitA,Anton,64,&H00FFFFFF,&H00FFFFFF,&H00000000,&H8C000000,0,0,0,0,100,100,2,0,1,5,3,8,60,60,240,1",
        "Style: TitB,Anton,150,&H00FFFFFF,&H00FFFFFF,&H00000000,&H8C000000,0,0,0,0,100,100,4,0,1,8,5,8,60,60,320,1",
        "", "[Events]", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]
    for i, (txt, a, b) in enumerate(ws):
        sig = ws[i + 1][1] if i + 1 < len(ws) else b + 0.3
        fin = min(max(b + 0.06, a + 0.18), sig) if sig - a > 0.05 else sig
        if fin - a < 0.04: continue
        p = re.sub(r"[.,:;]", "", txt).upper()
        ass.append(f"Dialogue: 1,{ts(a)},{ts(fin)},Anton,,0,0,0,,{{\\fscx86\\fscy86\\t(0,80,\\fscx100\\fscy100)}}{p}")
    if plan.get("titulo"):
        t1, t2 = plan["titulo"]
        ass.append(f"Dialogue: 3,{ts(0)},{ts(3.0)},TitA,,0,0,0,,{{\\fad(120,220)}}{t1}")
        ass.append(f"Dialogue: 3,{ts(0.2)},{ts(3.0)},TitB,,0,0,0,,{{\\fad(150,220)\\fscx125\\fscy125\\t(0,300,\\fscx100\\fscy100)}}{t2}")
BROLL_W = [(mapa_cerca(b["de"]), mapa_cerca(b["a"])) for b in plan.get("broll", [])]
BLANCAS_W = [(mapa_cerca(a), mapa_cerca(b)) for a, b in plan.get("blancas", [])]
if plan.get("subs") == "kinetico":
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import kinetico
    ass = ass[:8] + ["Style: K,Poppins Medium,54,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,0,0,5,0,0,0,1",
                     "", "[Events]", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]
    ass += kinetico.build(ws, claves, BROLL_W, BLANCAS_W, W, H, Y0=plan.get("y_subs"))
if plan.get("subs") == "bold_center":
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import subs_bold_center
    MED_W = [(mapa_cerca(a), mapa_cerca(b)) for a, b in plan.get("medianas", [])]
    ass = ass[:8] + ["Style: K,Inter Regular,58,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,0,0,5,0,0,0,1",
                     "", "[Events]", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]
    ass += subs_bold_center.build(ws, claves, MED_W, BROLL_W, BLANCAS_W, W, H, Y0=plan.get("y_subs", 1250))
open("subs.ass", "w", encoding="utf-8").write("\n".join(ass) + "\n")

# ---------- 3b. tarjetas neon (imagen chica flotando dentro del video) ----------
sprites = []
if plan.get("tarjetas"):
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from tarjetas_neon import render_tarjeta
    os.makedirs("_tarjetas", exist_ok=True)
    for j, tj in enumerate(plan["tarjetas"]):
        a, b = mapa_cerca(tj["de"]), mapa_cerca(tj["a"])
        if b - a < 0.6: continue
        f = f"_tarjetas/c{j:02d}.mov"
        CW, CH, M, hh = render_tarjeta(None if tj.get("censura") else f"imagenes/{tj['img']}", b - a, f, w=tj.get("w", 340),
                                       censura=tj.get("censura", False), semilla=j + 1)
        x = int(tj["cx"] - CW / 2); y = int(tj["abajo"] - hh - M)   # "abajo" = borde inferior de la tarjeta
        sprites.append((f, a, b, x, y))
        tj["_a"] = a
    print(f"tarjetas: {len(sprites)} en {time.time()-T0:.0f}s")

# ---------- 4. pasada 2: b-roll + grade + subs + musica + sfx ----------
ins, fc, sfx_in = ["-i", "_p1.mp4"], [], []
fc.append("[0:v]eq=contrast=1.07:saturation=0.88:gamma=0.97,colorbalance=rs=0.04:gs=0.0:bs=-0.03:rh=0.03:bh=-0.04[base];")
last = "base"
if plan.get("tarjetas"): cen = None   # la censura va dentro de una tarjeta
for j, (f, a, b, x, y) in enumerate(sprites):
    idx = sum(1 for x_ in ins if x_ == "-i"); ins += ["-itsoffset", f"{a:.3f}", "-i", f]
    fc.append(f"[{last}][{idx}:v]overlay={x}:{y}:eof_action=pass:enable='between(t,{a:.2f},{b:.2f})'[sp{j}];")
    last = f"sp{j}"
for nm, tsrc, vol in plan.get("sfx_extra", []): sfx_in.append((nm, mapa_cerca(tsrc), vol))
for tj in plan.get("tarjetas", []):
    if tj.get("sfx") and "_a" in tj: sfx_in.append((tj["sfx"], tj["_a"] - 0.05, tj.get("vol", 0.2)))
if cen:
    fc.append(f"[{last}]split[cs1][cs2];[cs2]boxblur=28:3,eq=brightness=-0.15[cbl];[cs1][cbl]overlay=enable='between(t,{cen[0]:.2f},{cen[1]:.2f})'[cz];")
    last = "cz"
for j, br in enumerate(plan.get("broll", [])):
    a, b = mapa_cerca(br["de"]), mapa_cerca(br["a"])
    d = b - a
    if d < 0.4: continue
    ins += ["-loop", "1", "-t", f"{d + 0.1:.2f}", "-i", f"imagenes/{br['img']}"]
    k = len(ins) // 2 - 1 if False else None
    idx = sum(1 for x in ins if x == "-i") - 1
    nfr = int((d + 0.1) * FPS)
    fc.append(f"[{idx}:v]scale=-2:2488,crop=1400:2488,zoompan=z='1+0.10*on/{nfr}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s={W}x{H}:fps={FPS},"
              f"eq=contrast=1.05:saturation=0.95,format=yuva420p,fade=t=in:st=0:d=0.18:alpha=1,fade=t=out:st={d-0.2:.2f}:d=0.2:alpha=1,"
              f"setpts=PTS-STARTPTS+{a:.3f}/TB[br{j}];")
    fc.append(f"[{last}][br{j}]overlay=0:0:eof_action=pass:enable='between(t,{a:.2f},{b:.2f})'[ov{j}];")
    last = f"ov{j}"
    if br.get("sfx"): sfx_in.append((br["sfx"], a - 0.12, br.get("vol", 0.22)))
if cen: sfx_in.append(("glitch", cen[0] - 0.05, 0.25))
cadena = "vignette=angle=PI/4.2"
for a, b in BLANCAS_W:
    cadena += f",drawbox=x=0:y=0:w=iw:h=ih:color=0xF3F1EC@1:t=fill:enable='between(t,{a:.3f},{b:.3f})'"
for a, b in BROLL_W + BLANCAS_W:   # barrido (whip) al entrar y salir
    cadena += f",dblur=angle=90:radius=40:enable='between(t,{a-0.07:.3f},{a+0.1:.3f})+between(t,{b-0.1:.3f},{b+0.06:.3f})'"
fc.append(f"[{last}]{cadena},noise=alls=6:allf=t,ass=subs.ass[vout];")
mi = sum(1 for x in ins if x == "-i"); ins += ["-stream_loop", "-1", "-i", "musica.mp3"]
fc.append(f"[{mi}:a]atrim=0:{DUR:.2f},asetpts=PTS-STARTPTS,volume=0.16,afade=t=in:d=1.2,afade=t=out:st={DUR-1.5:.2f}:d=1.5[mus];")
fc.append("[0:a]asplit[voz][vozk];[mus][vozk]sidechaincompress=threshold=0.04:ratio=6:attack=20:release=350[musd];")
mix = ["[voz]", "[musd]"]
for s, (nombre, t, vol) in enumerate(sfx_in):
    k = sum(1 for x in ins if x == "-i"); ins += ["-i", f"{SFX}/{nombre}.mp3"]
    fc.append(f"[{k}:a]volume={vol},adelay={int(max(0,t)*1000)}:all=1[sx{s}];"); mix.append(f"[sx{s}]")
fc.append("".join(mix) + f"amix=inputs={len(mix)}:normalize=0:duration=first,alimiter=limit=0.95[aout]")
nombre = plan.get("salida", "final_9x16.mp4")
sh("ffmpeg", "-y", "-v", "error", *ins, "-filter_complex", "".join(fc), "-map", "[vout]", "-map", "[aout]", "-t", f"{DUR:.2f}",
   "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", nombre)
json.dump({"tramos": keep, "dur": DUR}, open("_tramos.json", "w"))
print(f"listo {nombre}: {DUR:.1f}s, total {time.time()-T0:.0f}s")

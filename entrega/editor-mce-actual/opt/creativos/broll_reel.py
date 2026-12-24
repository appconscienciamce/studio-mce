"""B-roll de fotos sobre palabras exactas (2026-11-16): la foto entra a pantalla completa con zoom lento entre dos
palabras del guion; despues se subtitula estilo reel encima. Uso: broll_reel.py config.json
config: {video, props, broll:[[desde_palabra, hasta_palabra, ruta_imagen_o_mp4, (opcional) segundo_de_arranque_del_mp4]], salida,
         (opcional) encajar_horizontales: true -> lo horizontal entra entero sobre un fondo desenfocado de si mismo en vez de recortarse}
2026-12-10: 4to valor opcional + encajar_horizontales (fotos y videos propios de Tu Editor Consciente). Sin eso, igual que antes."""
import json, subprocess, sys, unicodedata
c = json.load(open(sys.argv[1], encoding="utf-8"))
nrm = lambda s: unicodedata.normalize("NFD", s.lower()).encode("ascii", "ignore").decode().strip(".,:;!?¡¿…\"'")
W = json.load(open(c["props"], encoding="utf-8"))["palabras"]
def busca(p, desde_i):
    for i in range(desde_i, len(W)):
        if nrm(W[i]["w"]).startswith(nrm(p)): return i
    sys.exit(f"no encuentro '{p}'")
ENC = bool(c.get("encajar_horizontales"))
def horizontal(f):
    try:
        w, h = map(int, subprocess.run(["ffprobe", "-v", "error", "-protocol_whitelist", "file", "-select_streams", "v:0", "-show_entries", "stream=width,height",
                                        "-of", "csv=p=0", f], capture_output=True, text=True).stdout.strip().split(",")[:2])
        return w > h * 1.05
    except Exception:
        return False
tramos, i0 = [], 0
for item in c["broll"]:
    d, h, img = item[:3]; ss = float(item[3]) if len(item) > 3 and item[3] else 0.0
    a = busca(d, i0); b = busca(h, a); i0 = b + 1
    tramos.append((W[a]["ini"] - 0.05, W[b]["fin"] + 0.1, img, ss))
ins, f = ["-i", c["video"]], []
last = "0:v"
for k, (a, b, img, ss) in enumerate(tramos):
    dur = b - a; n = int(dur * 30) + 2
    enc = ENC and horizontal(img)
    if img.lower().endswith(".mp4"):   # clip de video (Veo o propio): recortado a la duracion, sin audio
        ins += (["-ss", f"{ss:.2f}"] if ss else []) + ["-stream_loop", "-1", "-t", f"{dur + 0.5:.2f}", "-i", img]
        if enc:   # horizontal entero, centrado, sobre su propio fondo desenfocado
            f.append(f"[{k+1}:v]fps=30,split[f{k}][g{k}];[f{k}]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=30:2,eq=brightness=-0.15[fb{k}];"
                     f"[g{k}]scale=1080:-2[gg{k}];[fb{k}][gg{k}]overlay=0:(H-h)/2,"
                     f"format=yuva420p,fade=t=in:st=0:d=0.12:alpha=1,fade=t=out:st={max(0, dur - 0.12):.2f}:d=0.12:alpha=1,"
                     f"setpts=PTS-STARTPTS+{a:.2f}/TB[b{k}]")
        else:
            f.append(f"[{k+1}:v]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,fps=30,"
                 f"format=yuva420p,fade=t=in:st=0:d=0.12:alpha=1,fade=t=out:st={max(0, dur - 0.12):.2f}:d=0.12:alpha=1,"
                 f"setpts=PTS-STARTPTS+{a:.2f}/TB[b{k}]")
    elif enc:   # foto horizontal: entera con zoom lento, sobre su propio fondo desenfocado
        ins += ["-loop", "1", "-framerate", "30", "-t", f"{dur + 0.5:.2f}", "-i", img]
        f.append(f"[{k+1}:v]split[f{k}][g{k}];[f{k}]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=30:2,eq=brightness=-0.15,fps=30[fb{k}];"
                 f"[g{k}]scale=1296:864:force_original_aspect_ratio=increase,crop=1296:864,zoompan=z='1+0.0016*on':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={n}:s=1080x720:fps=30[gg{k}];"
                 f"[fb{k}][gg{k}]overlay=0:(H-h)/2,format=yuva420p,fade=t=in:st=0:d=0.12:alpha=1,fade=t=out:st={max(0, dur - 0.12):.2f}:d=0.12:alpha=1,"
                 f"setpts=PTS-STARTPTS+{a:.2f}/TB[b{k}]")
    else:
        ins += ["-loop", "1", "-framerate", "30", "-t", f"{dur + 0.5:.2f}", "-i", img]
        f.append(f"[{k+1}:v]scale=1188:2112:force_original_aspect_ratio=increase,crop=1188:2112,"
                 f"zoompan=z='1+0.0016*on':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={n}:s=1080x1920:fps=30,"
                 f"format=yuva420p,fade=t=in:st=0:d=0.12:alpha=1,fade=t=out:st={max(0, dur - 0.12):.2f}:d=0.12:alpha=1,"
                 f"setpts=PTS-STARTPTS+{a:.2f}/TB[b{k}]")
    f.append(f"[{last}][b{k}]overlay=0:0:enable='between(t,{a:.2f},{b:.2f})':eof_action=pass[v{k}]")
    last = f"v{k}"
subprocess.run(["ffmpeg", "-v", "error", "-y"] + ins + ["-filter_complex", ";".join(f), "-map", f"[{last}]", "-map", "0:a",
                "-c:v", "libx264", "-preset", c.get("preset", "medium"), "-crf", str(c.get("crf", 18)), "-pix_fmt", "yuv420p", "-r", "30", "-c:a", "copy", c["salida"]], check=True)
print("ok", c["salida"], [(round(a, 2), round(b, 2), img.split("/")[-1]) for a, b, img, _ in tramos])

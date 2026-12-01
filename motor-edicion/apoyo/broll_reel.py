"""B-roll de fotos sobre palabras exactas (Alex 2026-11-16): la foto entra a pantalla completa con zoom lento entre dos
palabras del guion; despues se subtitula estilo reel encima. Uso: broll_reel.py config.json
config: {video, props, broll:[[desde_palabra, hasta_palabra, ruta_imagen]], salida}"""
import json, subprocess, sys, unicodedata
c = json.load(open(sys.argv[1], encoding="utf-8"))
nrm = lambda s: unicodedata.normalize("NFD", s.lower()).encode("ascii", "ignore").decode().strip(".,:;!?¡¿…\"'")
W = json.load(open(c["props"], encoding="utf-8"))["palabras"]
def busca(p, desde_i):
    for i in range(desde_i, len(W)):
        if nrm(W[i]["w"]).startswith(nrm(p)): return i
    sys.exit(f"no encuentro '{p}'")
tramos, i0 = [], 0
for d, h, img in c["broll"]:
    a = busca(d, i0); b = busca(h, a); i0 = b + 1
    tramos.append((W[a]["ini"] - 0.05, W[b]["fin"] + 0.1, img))
ins, f = ["-i", c["video"]], []
last = "0:v"
for k, (a, b, img) in enumerate(tramos):
    dur = b - a; n = int(dur * 30) + 2
    if img.lower().endswith(".mp4"):   # clip de video (Veo): se usa tal cual, recortado a la duracion, sin audio
        ins += ["-stream_loop", "-1", "-t", f"{dur + 0.5:.2f}", "-i", img]
        f.append(f"[{k+1}:v]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,fps=30,"
                 f"format=yuva420p,fade=t=in:st=0:d=0.12:alpha=1,fade=t=out:st={max(0, dur - 0.12):.2f}:d=0.12:alpha=1,"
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
print("ok", c["salida"], [(round(a, 2), round(b, 2), img.split("/")[-1]) for a, b, img in tramos])

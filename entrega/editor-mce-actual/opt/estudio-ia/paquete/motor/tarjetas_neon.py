"""Tarjetas flotantes con borde neon (imagen chica DENTRO del video, no B-roll a pantalla completa).
Genera un sprite animado con transparencia (.mov qtrle) por tarjeta: entra con rebote, flota, el neon late,
la imagen de adentro hace un zoom lento, chispas suben alrededor y sale achicandose.
Uso: from tarjetas_neon import render_tarjeta; render_tarjeta(img_o_None, dur, salida, w=340, color=(...), censura=False)"""
import math, os, random, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

FPS = 30
ANTON = os.path.join(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "fuentes"), "Anton-Regular.ttf")

def _ease_back(x, s=1.9):
    x -= 1; return x * x * ((s + 1) * x + s) + 1

def _redondear(im, r):
    m = Image.new("L", im.size, 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, im.size[0] - 1, im.size[1] - 1], r, fill=255)
    im.putalpha(m); return im

def _interior_censura(w, h):
    rng = np.random.default_rng(7)
    base = Image.new("RGB", (w, h), (60, 10, 40))
    d = ImageDraw.Draw(base)
    for _ in range(14):
        x, y, r = rng.integers(0, w), rng.integers(0, h), rng.integers(40, 140)
        d.ellipse([x - r, y - r, x + r, y + r], fill=tuple(int(c) for c in rng.integers([150, 40, 90], [255, 120, 180])))
    base = base.filter(ImageFilter.GaussianBlur(28))
    f = ImageFont.truetype(ANTON, int(w * 0.2))
    txt = Image.new("RGBA", (w * 2, h), (0, 0, 0, 0)); dt = ImageDraw.Draw(txt)
    tw = dt.textlength("CENSURADO", font=f)
    dt.rectangle([w - tw / 2 - 18, h / 2 - w * 0.13, w + tw / 2 + 18, h / 2 + w * 0.15], fill=(220, 20, 40, 235))
    dt.text((w - tw / 2, h / 2 - w * 0.125), "CENSURADO", font=f, fill=(255, 255, 255, 255))
    txt = txt.rotate(-14, resample=Image.BICUBIC).crop((w // 2, 0, w // 2 + w, h))
    base = base.convert("RGBA"); base.alpha_composite(txt); return base

def render_tarjeta(img_path, dur, salida, w=340, color=(255, 196, 92), color2=(170, 90, 255), censura=False, semilla=1):
    h = int(w * 4 / 3); borde = 8; rad = 26
    M = 150                                   # margen para brillo, flote y rotacion
    CW, CH = w + 2 * M, h + 2 * M
    if censura:
        fuente = _interior_censura(w * 2, h * 2); color, color2 = (255, 60, 90), (255, 20, 140)
    else:
        src = Image.open(img_path).convert("RGB")
        sw, sh = src.size; ch = int(sw * 4 / 3)
        top = max(0, min(sh - ch, int((sh - ch) * 0.35)))
        fuente = src.crop((0, top, sw, top + ch)).resize((w * 2, h * 2), Image.LANCZOS).convert("RGBA")
    # borde degradado (color -> color2 en diagonal)
    gx = np.linspace(0, 1, w + 2 * borde)[None, :, None]; gy = np.linspace(0, 1, h + 2 * borde)[:, None, None]
    t = np.clip((gx + gy) / 2, 0, 1)
    grad = (np.array(color)[None, None] * (1 - t) + np.array(color2)[None, None] * t).astype(np.uint8)
    marco = Image.fromarray(grad, "RGB").convert("RGBA")
    marco = _redondear(marco, rad + borde)
    # linea de luz interna (nucleo blanco del neon)
    dm = ImageDraw.Draw(marco)
    dm.rounded_rectangle([3, 3, marco.size[0] - 4, marco.size[1] - 4], rad + borde - 3, outline=(255, 250, 235, 230), width=2)
    # brillo: el marco desenfocado en dos radios
    capa = Image.new("RGBA", (CW, CH), (0, 0, 0, 0)); capa.alpha_composite(marco, (M - borde, M - borde))
    glow1 = capa.filter(ImageFilter.GaussianBlur(14)); glow2 = capa.filter(ImageFilter.GaussianBlur(42))
    g1 = np.asarray(glow1).astype(np.float32); g2 = np.asarray(glow2).astype(np.float32)
    g1[..., 3] = np.clip(g1[..., 3] * 2.6, 0, 255); g2[..., 3] = np.clip(g2[..., 3] * 2.2, 0, 255)
    rnd = random.Random(semilla)
    chispas = [dict(x=rnd.uniform(-0.15, 1.15), y0=rnd.uniform(0.2, 1.1), v=rnd.uniform(0.08, 0.22), r=rnd.uniform(2, 4.5),
                    f=rnd.uniform(0, 6.28), c=color if rnd.random() < 0.6 else color2) for _ in range(16)]
    N = int(round(dur * FPS))
    p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{CW}x{CH}", "-r", str(FPS),
                          "-i", "-", "-c:v", "qtrle", salida], stdin=subprocess.PIPE)
    for n in range(N):
        tt = n / FPS
        ent = min(1, tt / 0.45); sal = max(0, (tt - (dur - 0.32)) / 0.32)
        esc = (0.35 + 0.65 * _ease_back(ent)) * (1 - 0.35 * sal)
        alfa = min(1, tt / 0.18) * (1 - sal)
        pulso = 0.78 + 0.22 * math.sin(tt * 2 * math.pi / 1.6)
        rot = (-9 * (1 - _ease_back(ent))) + 1.6 * math.sin(tt * 2 * math.pi / 3.4)
        dy = 9 * math.sin(tt * 2 * math.pi / 2.6) - 40 * sal
        # interior con zoom lento
        z = 1 + 0.10 * tt / max(dur, 0.1)
        fw, fh = fuente.size; cw_, ch_ = int(fw / z), int(fh / z)
        inner = fuente.crop(((fw - cw_) // 2, (fh - ch_) // 2, (fw + cw_) // 2, (fh + ch_) // 2)).resize((w, h), Image.BILINEAR)
        inner = _redondear(inner.convert("RGB").convert("RGBA"), rad)
        cuadro = np.zeros((CH, CW, 4), np.float32)
        cuadro = g2 * (0.75 + 0.25 * pulso)
        a1 = g1[..., 3:4] / 255 * (0.8 + 0.2 * pulso)
        cuadro[..., :3] = g1[..., :3] * a1 + cuadro[..., :3] * (1 - a1)
        cuadro[..., 3:4] = np.maximum(cuadro[..., 3:4] * (0.75 + 0.25 * pulso), g1[..., 3:4] * (0.8 + 0.2 * pulso))
        cuadro = Image.fromarray(np.clip(cuadro, 0, 255).astype(np.uint8), "RGBA")
        cuadro.alpha_composite(marco, (M - borde, M - borde)); cuadro.alpha_composite(inner, (M, M))
        # brillo que cruza la tarjeta una vez al entrar
        if 0.25 < tt < 1.05:
            k = (tt - 0.25) / 0.8; lx = int(M - 120 + k * (w + 240))
            luz = Image.new("RGBA", (CW, CH), (0, 0, 0, 0)); dl = ImageDraw.Draw(luz)
            dl.polygon([(lx, M), (lx + 50, M), (lx - 40, M + h), (lx - 90, M + h)], fill=(255, 255, 255, 70))
            luz = luz.filter(ImageFilter.GaussianBlur(10))
            mask = Image.new("L", (CW, CH), 0); mask.paste(inner.split()[3], (M, M))
            luz.putalpha(Image.fromarray(np.minimum(np.asarray(luz.split()[3]), np.asarray(mask))))
            cuadro.alpha_composite(luz)
        d = ImageDraw.Draw(cuadro)
        for c in chispas:
            y = c["y0"] - c["v"] * tt
            if y < -0.2: continue
            px, py = M + c["x"] * w, M + y * h; a = int(200 * (0.5 + 0.5 * math.sin(tt * 5 + c["f"])) * min(1, tt / 0.6))
            d.ellipse([px - c["r"], py - c["r"], px + c["r"], py + c["r"]], fill=c["c"] + (a,))
        cuadro = cuadro.rotate(rot, resample=Image.BICUBIC, center=(CW / 2, CH / 2))
        sw_, sh_ = max(2, int(CW * esc)), max(2, int(CH * esc))
        cuadro = cuadro.resize((sw_, sh_), Image.BILINEAR)
        lienzo = Image.new("RGBA", (CW, CH), (0, 0, 0, 0))
        lienzo.alpha_composite(cuadro, ((CW - sw_) // 2, int((CH - sh_) // 2 + dy)) if 0 <= int((CH - sh_) // 2 + dy) else ((CW - sw_) // 2, 0))
        arr = np.asarray(lienzo).copy(); arr[..., 3] = (arr[..., 3] * alfa).astype(np.uint8)
        p.stdin.write(arr.tobytes())
    p.stdin.close(); p.wait()
    return CW, CH, M, h

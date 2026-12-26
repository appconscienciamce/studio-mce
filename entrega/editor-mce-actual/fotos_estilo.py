"""Local treatments of the person's own photos for the Neon and Dots styles (Pillow only, no network, no model).

  recortar(src, dst, w, h)        crop to the w:h shape around the centre (EXIF rotation applied)
  puntos(src, dst, fondo="negro") grey, contrast, and a white dot screen over black (or sepia), 1080x1920 (9:16)
"""
from PIL import Image, ImageDraw, ImageEnhance, ImageOps

FONDOS = {"negro": (0, 0, 0), "sepia": (43, 30, 18)}
TINTA = {"negro": (255, 255, 255), "sepia": (246, 232, 206)}


def abrir(src):
    im = Image.open(src)
    im = ImageOps.exif_transpose(im)
    return im.convert("RGB")


def recortar(src, dst, w=600, h=800):
    """Same shape as the card (3:4 by default), centred; the person's photo is never stretched."""
    ImageOps.fit(abrir(src), (w, h), Image.Resampling.LANCZOS, centering=(0.5, 0.42)).save(dst, "PNG")
    return dst


def puntos(src, dst, fondo="negro", w=1080, h=1920, celda=14):
    """Halftone: one dot per cell, its size follows the brightness of that cell. A big cell keeps it legible on a phone."""
    if fondo not in FONDOS:
        fondo = "negro"
    gris = ImageOps.fit(abrir(src), (w, h), Image.Resampling.LANCZOS, centering=(0.5, 0.42)).convert("L")
    gris = ImageOps.autocontrast(gris, cutoff=2)
    gris = ImageEnhance.Contrast(gris).enhance(1.35)
    chico = gris.resize((w // celda, h // celda), Image.Resampling.BOX)
    out = Image.new("RGB", (w, h), FONDOS[fondo])
    dib = ImageDraw.Draw(out)
    px = chico.load()
    radio_max = celda * 0.62
    for j in range(chico.height):
        for i in range(chico.width):
            v = px[i, j] / 255.0
            r = radio_max * (v ** 1.1)
            if r < 0.6:
                continue
            cx, cy = i * celda + celda / 2, j * celda + celda / 2
            dib.ellipse((cx - r, cy - r, cx + r, cy + r), fill=TINTA[fondo])
    out.save(dst, "PNG")
    return dst

"""SUBTÍTULOS CONFIGURABLES de Tu Editor Consciente (2026-12-20, pedido de MCE llevado a la base).
La persona elige en «Opciones avanzadas»: letra, máximo de palabras por renglón, tamaño, color del resaltado y cómo se
resalta la palabra que se está diciendo (color de letra, subrayado o fondo detrás). Lo usan charla.py (Corte limpio /
Charla limpia) y subtitular_reel.py (Básico / Básico con fotos). Sin opciones esos scripts quedan EXACTAMENTE como antes.

opciones = {"fuente": "poppins", "palabras": 3, "tam": "media", "color": "#F2C94C", "resalte": "color"}
  fuente:   un id de FUENTES (todas con licencia OFL; tiktok = «Redes»). Lo desconocido va a poppins.
  palabras: 1 a 5 por renglón (3 recomendado)
  tam:      chica | media | grande
  resalte:  color | subrayado | fondo | ninguno
"""
import re

FUENTES = {   # nombre en la app -> (familia ASS, negrita, mayúsculas, tamaño base). Todas en extras/fuentes (OFL)
    "poppins": ("Poppins SemiBold", 0, False, 84),
    "montserrat": ("Montserrat ExtraBold", 0, True, 78),
    "anton": ("Anton", 0, True, 104),
    "bebas": ("Bebas Neue", 0, True, 118),
    "tiktok": ("TikTok Sans ExtraBold", 0, False, 84),     # official TikTok Sans 4.000 (OFL-1.1), extras/fuentes/OFL-TikTokSans.txt
    "playfair": ("Playfair Display", 1, False, 88),
    # (2026-12-26, v1.1.1) Más letras. Tamaño base parejo con las de arriba: el que da el mismo tamaño visual (media
    # geométrica del ancho de una frase y del alto de la mayúscula) que la mediana de las seis primeras, a tam «media»
    # en 1080x1920. Cada una se probó con libass (render de 3 s, que la encuentre por su nombre). DECISIONS S-061.
    "cinzel": ("Cinzel", 0, True, 74),
    "dmserif": ("DM Serif Display", 0, False, 91),            # solo la cursiva (CURSIVA)
    "instrument": ("Instrument Serif", 0, False, 91),         # solo la cursiva (CURSIVA)
    "nunito": ("Nunito ExtraLight Black", 0, False, 81),   # así se llama por dentro (como en cine.py y subs_bold_center)
    "inter": ("Inter", 1, False, 85),                         # solo la Regular: la negrita la hace libass
    "oswald": ("Oswald", 1, True, 97),
    "archivo": ("Archivo Black", 0, True, 70),
    "bangers": ("Bangers", 0, True, 119),
    "lilita": ("Lilita One", 0, False, 74),
    "rubik": ("Rubik", 1, False, 74),
    "outfit": ("Outfit", 1, False, 77),
}
CURSIVA = {"dmserif", "instrument"}       # letras que solo vienen en cursiva: el estilo ASS la pide para no simularla
# Para la app (GET /api/sesion -> subtitulos.fuentes): id -> (nombre en pantalla, familia CSS de /fuentes/, peso CSS).
CATALOGO = {
    "poppins": ("Clásica", "Poppins", 600), "montserrat": ("Fuerte", "Montserrat", 800),
    "anton": ("Impacto", "Anton", 400), "bebas": ("Titular", "Bebas Neue", 400),
    "tiktok": ("Redes", "TikTok Sans", 800), "playfair": ("Elegante", "Playfair Display", 700),
    "cinzel": ("Romana", "Cinzel", 400), "dmserif": ("Revista", "DM Serif Display", 400),
    "instrument": ("Editorial", "Instrument Serif", 400), "nunito": ("Redondeada", "Nunito", 900),
    "inter": ("Simple", "Inter", 400), "oswald": ("Angosta", "Oswald", 700),
    "archivo": ("Bloque", "Archivo Black", 400), "bangers": ("Historieta", "Bangers", 400),
    "lilita": ("Divertida", "Lilita One", 400), "rubik": ("Moderna", "Rubik", 700),
    "outfit": ("Geométrica", "Outfit", 700),
}


def catalogo():
    """[{"id","nombre","familia","peso","mayusculas","cursiva"}] en el orden de FUENTES (lo que muestra la app)"""
    return [{"id": k, "nombre": CATALOGO[k][0], "familia": CATALOGO[k][1], "peso": CATALOGO[k][2],
             "mayusculas": FUENTES[k][2], "cursiva": k in CURSIVA} for k in FUENTES]
TAMS = {"chica": 0.8, "media": 1.0, "grande": 1.22}
RESALTES = ("color", "subrayado", "fondo", "ninguno")


def limpiar(op):
    """valida lo que llega de la app; None si no hay nada que cambiar"""
    if not isinstance(op, dict) or not op:
        return None
    col = str(op.get("color") or "#F2C94C").strip().lstrip("#")
    if not re.fullmatch(r"[0-9A-Fa-f]{6}", col):
        col = "F2C94C"
    try:
        n = max(1, min(5, int(op.get("palabras") or 3)))
    except (TypeError, ValueError):
        n = 3
    return {"fuente": op.get("fuente") if op.get("fuente") in FUENTES else "poppins", "palabras": n,
            "tam": op.get("tam") if op.get("tam") in TAMS else "media", "color": "#" + col.upper(),
            "resalte": op.get("resalte") if op.get("resalte") in RESALTES else "color"}


def _bgr(hexcol):
    h = hexcol.lstrip("#")
    return f"&H{h[4:6]}{h[2:4]}{h[0:2]}&".upper()


def _tinta(hexcol):
    """letra negra o blanca sobre el color de fondo"""
    h = hexcol.lstrip("#"); r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
    return "&H000000&" if (0.299 * r + 0.587 * g + 0.114 * b) > 150 else "&HFFFFFF&"


def _ts(s):
    s = max(0.0, s)
    return f"{int(s // 3600)}:{int(s % 3600 // 60):02d}:{s % 60:05.2f}"


def estilo(op):
    """línea Style: SubOp para el [V4+ Styles]"""
    fam, bold, _, base = FUENTES[op["fuente"]]
    tam = round(base * TAMS[op["tam"]])
    cur = 1 if op["fuente"] in CURSIVA else 0
    return (f"Style: SubOp,{fam},{tam},&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,{bold},{cur},0,0,100,100,0,0,1,5,2,5,60,60,0,1")


def grupos(words, n):
    """[[txt, ini, fin], ...] -> grupos de hasta n palabras; corta en puntuación"""
    out, cur = [], []
    for w in words:
        cur.append(w)
        if len(cur) >= n or re.search(r"[.?!:…,;]$", str(w[0])):
            out.append(cur); cur = []
    if cur:
        out.append(cur)
    return out


ARCHIVOS = {"poppins": "Poppins-SemiBold.ttf", "montserrat": "Montserrat-ExtraBold.ttf", "anton": "Anton-Regular.ttf",
            "bebas": "BebasNeue-Regular.ttf", "tiktok": "TikTokSans36pt-ExtraBold.ttf", "playfair": "PlayfairDisplay-Bold.ttf",
            "cinzel": "Cinzel.ttf", "dmserif": "DMSerifDisplay-Italic.ttf", "instrument": "InstrumentSerif-Italic.ttf",
            "nunito": "Nunito-Black.ttf", "inter": "Inter-Regular.ttf", "oswald": "Oswald-Bold.ttf",
            "archivo": "ArchivoBlack-Regular.ttf", "bangers": "Bangers-Regular.ttf", "lilita": "LilitaOne-Regular.ttf",
            "rubik": "Rubik-Bold.ttf", "outfit": "Outfit-Bold.ttf"}
import studio_home as _home
DIR_FUENTES = str(_home.FUENTES)
ANCHO_UTIL = 960            # 1080 menos los márgenes: un renglón más ancho se achica para que no se salga


def _metricas_os2(ruta):
    """(unitsPerEm, usWinAscent, usWinDescent) leídos de las tablas head y OS/2 del archivo de la letra"""
    import struct
    b = open(ruta, "rb").read()
    n = struct.unpack(">H", b[4:6])[0]; tabla = {}
    for i in range(n):
        tag, _, off, _ = struct.unpack(">4sIII", b[12 + 16 * i:28 + 16 * i]); tabla[tag] = off
    upm = struct.unpack(">H", b[tabla[b"head"] + 18:tabla[b"head"] + 20])[0]
    o = tabla[b"OS/2"]
    return upm, struct.unpack(">H", b[o + 74:o + 76])[0], struct.unpack(">H", b[o + 76:o + 78])[0]


def _regla(op):
    """mide el texto con la letra real. En ASS el tamaño = alto de la línea (ascendente + descendente).
    Devuelve (ancho(texto), alto_sobre_linea_base) en píxeles del lienzo, o None si no está la letra."""
    try:
        from PIL import ImageFont
        import os
        fs = round(FUENTES[op["fuente"]][3] * TAMS[op["tam"]])
        ruta = os.path.join(DIR_FUENTES, ARCHIVOS[op["fuente"]])
        upm, wa, wd = _metricas_os2(ruta)       # libass escala igual que VSFilter: usWinAscent + usWinDescent = tamaño
        f = ImageFont.truetype(ruta, 200)
        k = fs * upm / (wa + wd) / 200           # PIL a 200 px por em -> px reales del lienzo
        return (lambda t: f.getlength(t) * k), fs * wa / (wa + wd), fs
    except Exception:
        return None


def eventos(words, op, y, dur, capa=0):
    """Dialogue de los subtítulos con la palabra que se dice resaltada. words = [[txt, ini, fin], ...] en orden.
    color: la palabra cambia de color · subrayado: barra del color debajo · fondo: caja del color detrás (letra negra o blanca)."""
    fam, _, mayus, _ = FUENTES[op["fuente"]]
    col, res = _bgr(op["color"]), op["resalte"]
    regla = _regla(op)
    limpia = lambda p: (re.sub(r"[.,:;…]+$", "", str(p)).upper() if mayus else re.sub(r"[.,:;…]+$", "", str(p)))
    gs = grupos([w for w in words if str(w[0]).strip()], op["palabras"])
    ev = []
    for k, g in enumerate(gs):
        sig = gs[k + 1][0][1] if k + 1 < len(gs) else dur
        fin_g = min(max(g[-1][2] + 0.25, g[0][1] + 0.3), sig)
        txts = [limpia(w[0]) for w in g]
        esc = 1.0
        if regla:
            ancho = regla[0](" ".join(txts))
            esc = min(1.0, ANCHO_UTIL / ancho) if ancho else 1.0
        z = "" if esc >= 0.999 else f"\\fscx{esc * 100:.0f}\\fscy{esc * 100:.0f}"
        pos = f"{{\\pos(540,{int(y)}){z}}}"
        if res == "ninguno":
            ev.append(f"Dialogue: {capa + 1},{_ts(g[0][1])},{_ts(fin_g)},SubOp,,0,0,0,,{pos}{' '.join(txts)}")
            continue
        for i, w in enumerate(g):
            a = w[1]; b = g[i + 1][1] if i + 1 < len(g) else fin_g
            if b - a < 0.04:
                continue
            if res == "color":
                arriba = " ".join(f"{{\\c{col}}}{t}{{\\c&HFFFFFF&}}" if j == i else t for j, t in enumerate(txts))
                ev.append(f"Dialogue: {capa + 1},{_ts(a)},{_ts(b)},SubOp,,0,0,0,,{pos}{arriba}")
                continue
            if res == "subrayado":
                if regla:   # barra dibujada debajo de la palabra (la raya del subrayado de ASS queda tapada por el borde)
                    ancho_de, asc, fs = regla
                    total = ancho_de(" ".join(txts)) * esc
                    x0 = 540 - total / 2 + (ancho_de(" ".join(txts[:i]) + " ") * esc if i else 0)
                    x1 = x0 + ancho_de(txts[i]) * esc
                    base = y - fs * esc / 2 + asc * esc
                    y0 = base + fs * esc * 0.07; y1 = y0 + max(6, fs * esc * 0.10)
                    ev.append(f"Dialogue: {capa},{_ts(a)},{_ts(b)},SubOp,,0,0,0,,{{\\an7\\pos(0,0)\\p1\\bord2\\shad0\\1c{col}\\3c&H000000&}}"
                              f"m {x0:.0f} {y0:.0f} l {x1:.0f} {y0:.0f} l {x1:.0f} {y1:.0f} l {x0:.0f} {y1:.0f}{{\\p0}}")
                else:
                    arriba = " ".join(f"{{\\u1\\c{col}}}{t}{{\\u0\\c&HFFFFFF&}}" if j == i else t for j, t in enumerate(txts))
                    ev.append(f"Dialogue: {capa + 1},{_ts(a)},{_ts(b)},SubOp,,0,0,0,,{pos}{arriba}")
                    continue
                ev.append(f"Dialogue: {capa + 1},{_ts(a)},{_ts(b)},SubOp,,0,0,0,,{pos}{' '.join(txts)}")
                continue
            # fondo: dos capas con el MISMO texto (mismas posiciones). Abajo solo la palabra dicha con un borde grueso del
            # color (hace de caja); arriba el texto normal y esa palabra en negro o blanco según el color.
            marca = f"\\3c{col}\\bord16\\shad0\\blur1"
            abajo = " ".join(f"{{\\alpha&H00&\\c{col}{marca}}}{t}{{\\alpha&HFF&}}" if j == i else t for j, t in enumerate(txts))
            ev.append(f"Dialogue: {capa},{_ts(a)},{_ts(b)},SubOp,,0,0,0,,{pos}{{\\alpha&HFF&}}{abajo}")
            tinta = f"{{\\c{_tinta(op['color'])}\\bord0\\shad0}}"
            arriba = " ".join(f"{tinta}{t}{{\\r{z}}}" if j == i else t for j, t in enumerate(txts))
            ev.append(f"Dialogue: {capa + 1},{_ts(a)},{_ts(b)},SubOp,,0,0,0,,{pos}{arriba}")
    return ev

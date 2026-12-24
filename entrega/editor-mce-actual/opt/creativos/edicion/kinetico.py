"""Subtitulos cineticos estilo reel 'consciencia' (ref: Santiago Gomez, DfF2bkfqnak):
palabras chicas que se van sumando en la frase + la palabra CLAVE enorme en el centro, entrando con desenfoque.
Sobre una imagen a pantalla completa la clave entra letra por letra (glitch). Sobre tarjeta blanca, todo en negro.
build(ws, claves, ventanas_broll, ventanas_blancas, W, H) -> lista de lineas Dialogue (ASS)."""
import random, re
from PIL import ImageFont

import studio_home as _home
FD = str(_home.FUENTES).replace("\\", "/") + "/"
CHICA = ("Poppins Medium", FD + "Poppins-Medium.ttf", 66)
GRANDE = ("Anton", FD + "Anton-Regular.ttf", 190)
_f = {}
def _font(path, size):
    k = (path, size)
    if k not in _f: _f[k] = ImageFont.truetype(path, size)
    return _f[k]
def ancho(txt, fuente, size):
    """libass escala la fuente para que ascent+descent = size; PIL usa el em. Corrijo con ese factor."""
    f = _font(fuente[1], 200); a, d = f.getmetrics()
    return f.getlength(txt) * size / (a + d)

def ts(t): t = max(0, t); return f"{int(t//3600)}:{int(t%3600//60):02d}:{t%60:05.2f}"
def limpia(x): return re.sub(r"[.,:;¿?¡!]", "", x)
def en(t, vs): return any(a - 0.05 <= t <= b for a, b in vs)

def es_clave(w, claves):
    x = limpia(w).lower()
    return any(x.startswith(c) for c in claves)

def build(ws, claves, broll=(), blancas=(), W=1080, H=1920, Y0=None, semilla=3):
    rnd = random.Random(semilla)
    Y0 = Y0 or int(H * 0.60)
    # 1. trozos: frase hasta puntuacion; corta despues de clave + 2 chicas, o a las 4 chicas sin clave
    trozos, cur = [], []
    for w in ws:
        k = es_clave(w[0], claves)
        if k and any(es_clave(x[0], claves) for x in cur):
            trozos.append(cur); cur = []
        cur.append(w)
        tiene = any(es_clave(x[0], claves) for x in cur)
        post = 0
        if tiene:
            i = max(i for i, x in enumerate(cur) if es_clave(x[0], claves)); post = len(cur) - 1 - i
        if re.search(r"[.,!?]$", w[0]) or (tiene and post >= 2) or (not tiene and len(cur) >= 4):
            trozos.append(cur); cur = []
    if cur: trozos.append(cur)
    ev = []
    for ti, tr in enumerate(trozos):
        fin = trozos[ti + 1][0][1] - 0.02 if ti + 1 < len(trozos) else tr[-1][2] + 0.5
        fin = min(fin, tr[-1][2] + 0.7)
        ki = next((i for i, x in enumerate(tr) if es_clave(x[0], claves)), None)
        blanco = en(tr[0][1], blancas)
        col = "\\c&H101010&\\bord0\\shad0" if blanco else "\\c&HFFFFFF&\\3c&H000000&\\3a&H80&\\bord2\\blur3\\shad0"
        lineas = []   # (palabras, fuente, size, y)
        if ki is None:
            lineas.append((tr, CHICA, CHICA[2], Y0))
        else:
            kw = limpia(tr[ki][0]).upper()
            size = GRANDE[2]
            while ancho(kw, GRANDE, size) > W - 120 and size > 70: size -= 6
            pre, post = tr[:ki], tr[ki + 1:]
            if pre: lineas.append((pre, CHICA, CHICA[2], Y0 - int(size * 0.62)))
            lineas.append(([tr[ki]], GRANDE, size, Y0))
            if post: lineas.append((post, CHICA, CHICA[2], Y0 + int(size * 0.58)))
        for pals, fuente, size, y in lineas:
            textos = [limpia(p[0]).upper() if fuente is GRANDE else limpia(p[0]).lower() for p in pals]
            esp = ancho(" ", fuente, size)
            total = sum(ancho(t, fuente, size) for t in textos) + esp * (len(textos) - 1)
            x = (W - total) / 2
            for p, t in zip(pals, textos):
                wd = ancho(t, fuente, size); cx = x + wd / 2; x += wd + esp
                a = p[1]
                if a >= fin: continue
                if fuente is CHICA:
                    ev.append(f"Dialogue: 1,{ts(a)},{ts(fin)},K,,0,0,0,,{{\\an5\\fn{CHICA[0]}\\fs{size}{col}\\fad(90,0)"
                              f"\\move({cx:.0f},{y+12},{cx:.0f},{y},0,130)}}{t}")
                elif en(a, broll):   # glitch: letras que aparecen desordenadas
                    lx = cx - wd / 2
                    for ch in t:
                        cw = ancho(ch, fuente, size); d = rnd.randint(0, 260)
                        ev.append(f"Dialogue: 2,{ts(a)},{ts(fin)},K,,0,0,0,,{{\\an5\\fn{GRANDE[0]}\\fs{size}{col}\\fsp0"
                                  f"\\pos({lx + cw/2:.0f},{y})\\alpha&HFF&\\t({d},{d+1},\\alpha&H00&)"
                                  f"\\t({d+60},{d+61},\\alpha&H90&)\\t({d+110},{d+111},\\alpha&H00&)}}{ch}")
                        lx += cw
                else:
                    ev.append(f"Dialogue: 2,{ts(a)},{ts(fin)},K,,0,0,0,,{{\\an5\\fn{GRANDE[0]}\\fs{size}{col}\\pos({cx:.0f},{y})"
                              f"\\fad(140,0)\\blur12\\t(0,230,\\blur{0 if blanco else 3})\\fscx112\\fscy112\\t(0,230,\\fscx100\\fscy100)}}{t}")
    return ev

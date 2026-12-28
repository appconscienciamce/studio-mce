"""Subtitulos formato 'bold_center' (estilo tomado de un reel de referencia, 2026-11-13).
Tres niveles:
  chica   - Inter en negrita con borde oscuro suave, blanca, palabras bien separadas y con alturas apenas desparejas, entran de a una.
  mediana - Nunito Black (redondeada gruesa) con sombra, cada palabra un poco torcida/desplazada (frases de enfasis).
  clave   - Nunito Black enorme al centro, entra desde gris a blanco; las palabras chicas de antes quedan encima.
Respeta mayusculas/minusculas tal como se habla (sin mayusculas forzadas). Sobre tarjeta blanca: texto negro sin sombra.
build(ws, claves, medianas, ventanas_cambio, blancas, W, H, Y0) -> lista Dialogue ASS (estilo base 'K')."""
import random, re
from PIL import ImageFont

import studio_home as _home
FD = str(_home.FUENTES).replace("\\", "/") + "/"
CHICA = ("Inter Regular", FD + "Inter-Regular.ttf", 66)
GORDA = ("Nunito ExtraLight Black", FD + "Nunito-Black.ttf", 88)
CLAVE_SIZE = 190
_f = {}
def ancho(txt, fuente, size):
    if fuente[1] not in _f: _f[fuente[1]] = ImageFont.truetype(fuente[1], 200)
    f = _f[fuente[1]]; a, d = f.getmetrics()
    return f.getlength(txt) * size / (a + d)
def ts(t): t = max(0, t); return f"{int(t//3600)}:{int(t%3600//60):02d}:{t%60:05.2f}"
def limpia(x): return re.sub(r"[.,:;¿?¡!]", "", x)
def en(t, vs): return any(a - 0.05 <= t <= b for a, b in vs)
def es_clave(w, claves): return any(limpia(w).lower().startswith(c) for c in claves)

def build(ws, claves, medianas=(), cambios=(), blancas=(), W=1080, H=1920, Y0=1250, semilla=5):
    rnd = random.Random(semilla)
    trozos, cur = [], []
    for w in ws:
        k = es_clave(w[0], claves)
        if k and any(es_clave(x[0], claves) for x in cur): trozos.append(cur); cur = []
        if cur and en(w[1], medianas) != en(cur[0][1], medianas) and not k: trozos.append(cur); cur = []
        cur.append(w)
        tiene = any(es_clave(x[0], claves) for x in cur)
        post = len(cur) - 1 - max(i for i, x in enumerate(cur) if es_clave(x[0], claves)) if tiene else 0
        if re.search(r"[.,!?]$", w[0]) or (tiene and post >= 1) or (not tiene and len(cur) >= 4):
            trozos.append(cur); cur = []
    if cur: trozos.append(cur)
    ev = []
    for ti, tr in enumerate(trozos):
        fin = trozos[ti + 1][0][1] - 0.02 if ti + 1 < len(trozos) else tr[-1][2] + 0.5
        fin = min(fin, tr[-1][2] + 0.6)
        for a_, b_ in list(blancas) + list(cambios):     # nada queda colgado al cambiar de fondo
            if tr[0][1] < a_ - 0.05 < fin: fin = a_ - 0.03
            if a_ - 0.05 <= tr[0][1] <= b_ and fin > b_: fin = b_
        blanco = en(tr[0][1], blancas)
        sombra_c = "\\c&H151515&\\bord0\\shad0" if blanco else "\\b1\\c&HFFFFFF&\\3c&H000000&\\3a&H30&\\bord3\\blur2\\shad2\\4c&H000000&\\4a&H60&"
        sombra_g = "\\c&H151515&\\bord0\\shad0" if blanco else "\\c&HFFFFFF&\\3c&H000000&\\3a&H50&\\bord3\\blur5\\shad4\\4c&H000000&\\4a&H60&"
        ki = next((i for i, x in enumerate(tr) if es_clave(x[0], claves)), None)
        med = ki is None and en(tr[0][1], medianas)

        def linea(pals, fuente, size, y, gap, jit, gorda):
            txts = [limpia(p[0]) for p in pals]
            esp = ancho(" ", fuente, size) * gap
            total = sum(ancho(t, fuente, size) for t in txts) + esp * (len(txts) - 1)
            if total > W - 100:                       # partir en dos renglones si no entra
                m = len(pals) // 2
                linea(pals[:m], fuente, size, y - int(size * 0.62), gap, jit, gorda)
                linea(pals[m:], fuente, size, y + int(size * 0.62), gap, jit, gorda); return
            x = (W - total) / 2
            for p, t in zip(pals, txts):
                wd = ancho(t, fuente, size); cx = x + wd / 2; x += wd + esp
                if p[1] >= fin: continue
                dy = rnd.randint(-jit, jit)
                if gorda:
                    s = rnd.randint(94, 108); rot = rnd.uniform(-3.5, 3.5)
                    ev.append(f"Dialogue: 2,{ts(p[1])},{ts(fin)},K,,0,0,0,,{{\\an5\\fn{fuente[0]}\\fs{size}{sombra_g}\\pos({cx:.0f},{y+dy})"
                              f"\\frz{rot:.1f}\\fscx{s-14}\\fscy{s-14}\\t(0,110,\\fscx{s}\\fscy{s})\\fad(60,0)}}{t}")
                else:
                    ev.append(f"Dialogue: 1,{ts(p[1])},{ts(fin)},K,,0,0,0,,{{\\an5\\fn{fuente[0]}\\fs{size}{sombra_c}\\pos({cx:.0f},{y+dy})\\fad(90,0)}}{t}")

        if ki is not None:
            kw = limpia(tr[ki][0]); size = CLAVE_SIZE
            while ancho(kw, GORDA, size) > W - 110 and size > 80: size -= 6
            wk = ancho(kw, GORDA, size)
            pre, post = tr[:ki], tr[ki + 1:]
            if pre:   # chicas encima, arrancando cerca del borde izquierdo de la clave (como "tengo" sobre "24 años")
                txts = [limpia(p[0]) for p in pre]; esp = ancho(" ", CHICA, CHICA[2]) * 1.6
                tot = sum(ancho(t, CHICA, CHICA[2]) for t in txts) + esp * (len(txts) - 1)
                x = max(50, min((W - wk) / 2 + wk * 0.18, W - 50 - tot)); y = Y0 - int(size * 0.5)
                for p, t in zip(pre, txts):
                    wd = ancho(t, CHICA, CHICA[2])
                    if p[1] < fin:
                        ev.append(f"Dialogue: 3,{ts(p[1])},{ts(fin)},K,,0,0,0,,{{\\an5\\fn{CHICA[0]}\\fs{CHICA[2]}{sombra_c}"
                                  f"\\pos({x + wd/2:.0f},{y + rnd.randint(-6, 6)})\\fad(90,0)}}{t}")
                    x += wd + esp
            a = tr[ki][1]
            if a < fin:
                gris = "" if blanco else "\\c&H8A8A8A&\\t(0,260,\\c&HFFFFFF&)"
                ev.append(f"Dialogue: 2,{ts(a)},{ts(fin)},K,,0,0,0,,{{\\an5\\fn{GORDA[0]}\\fs{size}{sombra_g}{gris}\\pos({W/2:.0f},{Y0})"
                          f"\\fscx106\\fscy106\\t(0,260,\\fscx100\\fscy100)\\fad(120,0)}}{kw}")
            if post: linea(post, CHICA, CHICA[2], Y0 + int(size * 0.55), 1.6, 6, False)
        elif med:
            linea(tr, GORDA, GORDA[2], Y0, 0.95, 12, True)   # 0.55 dejaba palabras pegadas (2026-11-17)
        else:
            linea(tr, CHICA, CHICA[2], Y0, 1.6, 9, False)
    return ev

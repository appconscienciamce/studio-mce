"""Traduce tiempos de un corte viejo a uno nuevo emparejando las mismas palabras (para reusar un plan de efectos).
Uso: from mapa_tiempos import mapa; M = mapa(viejo.json, nuevo.json); M(12.3) -> tiempo en el corte nuevo"""
import json, re, unicodedata, bisect
from difflib import SequenceMatcher
def _n(w):
    w = unicodedata.normalize("NFD", w.lower()); w = "".join(c for c in w if unicodedata.category(c) != "Mn")
    return re.sub(r"[^\w]", "", w)
def mapa(viejo, nuevo):
    V = [(x[0], x[1]) for x in json.load(open(viejo, encoding="utf-8"))]
    N = [(x[0], x[1]) for x in json.load(open(nuevo, encoding="utf-8"))]
    sm = SequenceMatcher(None, [_n(w) for w, _ in V], [_n(w) for w, _ in N], autojunk=False)
    pares = [(V[b.a + k][1], N[b.b + k][1]) for b in sm.get_matching_blocks() for k in range(b.size)]
    pares.sort(); xs = [p[0] for p in pares]; ys = [p[1] for p in pares]
    def M(t):
        i = bisect.bisect_left(xs, t)
        if i <= 0: return round(max(0, ys[0] + (t - xs[0])), 2)
        if i >= len(xs): return round(ys[-1] + (t - xs[-1]), 2)
        x0, x1, y0, y1 = xs[i - 1], xs[i], ys[i - 1], ys[i]
        return round(y0 + (t - x0) * (y1 - y0) / max(1e-6, x1 - x0), 2)
    return M

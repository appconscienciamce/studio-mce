"""amarillo_hf.py — FORMATO AMARILLO (estilo Wolf, ref. reel Ddewmw8PGtf) en HyperFrames. Creador 2026-11-20.
Genera <dir>/index.html. Uso: python amarillo_hf.py plan.json <dir_proyecto>
plan: {video (en assets/), dur, palabras [[w,ini,fin]], sub_y,
       remates: [palabra...]            -> renglon blanco chico + REMATE amarillo italico debajo (+ zoom)
       lista: [{palabra, icono}]        -> palabra en blanco MAYUS italica + icono plateado en cajita punteada (se suman)
       lista_fin: seg                   -> se van todas juntas
       barra: [{palabra, texto}]        -> barra oscura arriba con texto amarillo brillante que cae letra por letra
       fantasma: [{palabra, texto, dur}]-> simbolo blanco gigante translucido arriba
       circulos: [{palabra, n}]         -> circulos 1..n con borde punteado que aparecen de a uno
       cierre: {nombre, usuario, foto}}"""
import html, json, os, re, sys, unicodedata
P = json.load(open(sys.argv[1], encoding="utf-8")); D = sys.argv[2]
W, H = 1080, 1920
AM = "#FFD21F"
nrm = lambda s: unicodedata.normalize("NFD", s.lower()).encode("ascii", "ignore").decode().strip(".,:;!?¡¿…\"'")
words = P["palabras"]; DUR = P["dur"]; SY = P.get("sub_y", 1380)
def t_de(p, desde=0):
    return next((w[1] for w in words if nrm(w[0]) == nrm(p) and w[1] >= desde), None)
REM = {nrm(x) for x in P.get("remates", [])}
LIS = {nrm(x["palabra"]): x for x in P.get("lista", [])}

# ---------- subtitulos ----------
grupos, cur = [], []
for w in words:
    k = nrm(w[0])
    if k in LIS:                       # la palabra de lista va sola
        if cur: grupos.append(cur); cur = []
        grupos.append([w]); continue
    cur.append(w)
    if k in REM or re.search(r"[.,;:?!…]$", w[0]) or len(cur) >= 3:
        grupos.append(cur); cur = []
if cur: grupos.append(cur)
limpia = lambda s: html.escape(re.sub(r"[.,;:…]$", "", s))
hh, js, zoom = [], [], []
for i, g in enumerate(grupos):
    a = g[0][1]; b = grupos[i + 1][0][1] if i + 1 < len(grupos) else DUR
    last = g[-1]; kl = nrm(last[0])
    if kl in LIS and len(g) == 1:
        hh.append(f'<div id="g{i}" class="cap lis">{limpia(last[0]).upper()}</div>')
        js.append(f'tl.fromTo("#g{i}",{{opacity:0,scale:1.35,filter:"blur(8px)"}},{{opacity:1,scale:1,filter:"blur(0px)",duration:.18,ease:"back.out(2)"}},{a:.2f});')
    elif kl in REM:
        resto = " ".join(limpia(x[0]) for x in g[:-1])
        hh.append(f'<div id="g{i}" class="cap"><div class="b">{resto}</div><div id="r{i}" class="rem">{limpia(last[0]).upper()}</div></div>')
        js.append(f'tl.fromTo("#g{i}",{{opacity:0}},{{opacity:1,duration:.08}},{a:.2f});')
        js.append(f'tl.fromTo("#r{i}",{{opacity:0,scale:1.6,y:-10,filter:"blur(10px)"}},{{opacity:1,scale:1,y:0,filter:"blur(0px)",duration:.22,ease:"back.out(2.2)"}},{last[1]:.2f});')
        zoom.append((last[1], b))
    else:
        hh.append(f'<div id="g{i}" class="cap"><div class="b">{" ".join(limpia(x[0]) for x in g)}</div></div>')
        js.append(f'tl.fromTo("#g{i}",{{opacity:0,y:8}},{{opacity:1,y:0,duration:.1,ease:"power2.out"}},{a:.2f});')
    js.append(f'tl.to("#g{i}",{{opacity:0,duration:.06}},{max(a + .1, b - .04):.2f});')

# ---------- zoom de empuje en los remates ----------
for a, b in zoom:
    js.append(f'tl.to("#cam",{{scale:1.09,duration:.28,ease:"power2.out"}},{a:.2f});')
    js.append(f'tl.to("#cam",{{scale:1,duration:.35,ease:"power2.inOut"}},{min(b + .4, DUR - .4):.2f});')

# ---------- iconos de lista (plateados, cajitas punteadas, se suman) ----------
li = [x for x in P.get("lista", []) if t_de(x["palabra"]) is not None]
for k, x in enumerate(li):
    t0 = t_de(x["palabra"]); X = 40 + k * 112; Y = 170 + (k % 2) * 26
    hh.append(f'<div id="ic{k}" class="ic" style="left:{X}px;top:{Y}px"><img src="assets/{x["icono"]}"></div>')
    js.append(f'tl.fromTo("#ic{k}",{{opacity:0,scale:.3,y:-40,rotation:-12}},{{opacity:1,scale:1,y:0,rotation:0,duration:.32,ease:"back.out(2.4)"}},{t0:.2f});')
if li:
    fin = P.get("lista_fin", t_de(li[-1]["palabra"]) + 2.5)
    js.append(f'tl.to(".ic",{{opacity:0,y:-30,filter:"blur(8px)",duration:.35,stagger:.04,ease:"power2.in"}},{fin:.2f});')

# ---------- barra arriba con texto amarillo brillante ----------
for k, x in enumerate(P.get("barra", [])):
    t0 = t_de(x["palabra"]);
    if t0 is None: continue
    letras = "".join(f'<span class="bl">{html.escape(ch)}</span>' for ch in x["texto"])
    hh.append(f'<div id="bar{k}" class="bar"><div class="bt">{letras}</div></div>')
    js.append(f'tl.fromTo("#bar{k}",{{opacity:0,scaleX:.6}},{{opacity:1,scaleX:1,duration:.25,ease:"power3.out"}},{t0:.2f});')
    js.append(f'tl.fromTo("#bar{k} .bl",{{opacity:0,y:-90,rotation:-25,filter:"blur(6px)"}},{{opacity:1,y:0,rotation:0,filter:"blur(0px)",duration:.35,stagger:.08,ease:"back.out(2)"}},{t0 + .05:.2f});')
    js.append(f'tl.to("#bar{k}",{{opacity:0,y:-30,duration:.3}},{t0 + x.get("dur", 3.2):.2f});')

# ---------- simbolo fantasma gigante ----------
for k, x in enumerate(P.get("fantasma", [])):
    t0 = t_de(x["palabra"])
    if t0 is None: continue
    hh.append(f'<div id="fa{k}" class="fa">{html.escape(x["texto"])}</div>')
    js.append(f'tl.fromTo("#fa{k}",{{opacity:0,scale:.7,filter:"blur(20px)"}},{{opacity:.42,scale:1,filter:"blur(1px)",duration:.4,ease:"power3.out"}},{t0:.2f});')
    js.append(f'tl.to("#fa{k}",{{opacity:.22,duration:.06,yoyo:true,repeat:5}},{t0 + .5:.2f});')
    js.append(f'tl.to("#fa{k}",{{opacity:0,scale:1.15,filter:"blur(16px)",duration:.4}},{t0 + x.get("dur", 2.8):.2f});')

# ---------- circulos 1..n ----------
for k, x in enumerate(P.get("circulos", [])):
    t0 = t_de(x["palabra"])
    if t0 is None: continue
    n = x["n"]; X0 = 540 - (n * 150 + (n - 1) * 24) // 2
    for j in range(n):
        hh.append(f'<div id="ci{k}_{j}" class="ci" style="left:{X0 + j * 174}px">{j + 1}</div>')
        js.append(f'tl.fromTo("#ci{k}_{j}",{{opacity:0,scale:.2,rotation:-90}},{{opacity:1,scale:1,rotation:0,duration:.3,ease:"back.out(2.5)"}},{t0 + j * .18:.2f});')
    js.append(f'tl.to(".ci",{{opacity:0,y:-30,duration:.3}},{t0 + x.get("dur", 3):.2f});')

# ---------- tarjeta seguir ----------
c = P.get("cierre")
if c:
    t0 = DUR - c.get("seg", 2.6)
    hh.append(f'<div id="seg" class="seg"><img src="assets/{c["foto"]}"><div><b>{html.escape(c["nombre"])}</b><span>{html.escape(c.get("usuario",""))}</span></div><i>Seguir</i></div>')
    js.append(f'tl.fromTo("#seg",{{opacity:0,y:80,scale:.9}},{{opacity:1,y:0,scale:1,duration:.4,ease:"back.out(1.8)"}},{t0:.2f});')

sfx = "".join(f'<audio id="sx{i}" src="assets/{n}" data-start="{t:.2f}" data-volume="{v}"></audio>' for i, (n, t, v) in enumerate(P.get("sfx", [])))
open(os.path.join(D, "index.html"), "w", encoding="utf-8").write(f"""<!doctype html>
<html><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Poppins:ital,wght@0,600;0,800;0,900;1,800;1,900&display=swap" rel="stylesheet">
<script src="https://cdn.jsdelivr.net/npm/gsap@3.12.5/dist/gsap.min.js"></script>
<style>
body{{margin:0;background:#000}}
#cam{{position:absolute;inset:0;overflow:hidden;z-index:1;transform-origin:50% 42%}}
#cam video{{width:100%;height:100%;object-fit:cover}}
.cap{{position:absolute;left:40px;right:40px;top:{SY}px;text-align:center;z-index:5;opacity:0;font-family:Poppins}}
.cap .b{{font-weight:600;font-size:50px;color:#fff;text-shadow:0 3px 10px rgba(0,0,0,.75),0 0 2px rgba(0,0,0,.6)}}
.cap .rem{{font-weight:900;font-style:italic;font-size:76px;line-height:.95;color:{AM};text-transform:uppercase;margin-top:-4px;
  text-shadow:0 4px 0 rgba(120,80,0,.55),0 6px 18px rgba(0,0,0,.6),0 0 26px rgba(255,210,31,.35)}}
.cap.lis{{font-weight:900;font-style:italic;font-size:80px;color:#fff;letter-spacing:.01em;
  text-shadow:0 4px 0 rgba(0,0,0,.35),0 6px 20px rgba(0,0,0,.7)}}
.ic{{position:absolute;width:132px;height:132px;z-index:6;opacity:0;border-radius:12px;background:rgba(10,10,10,.6);
  border:3px dashed {AM};box-shadow:0 8px 24px rgba(0,0,0,.5);display:flex;align-items:center;justify-content:center}}
.ic img{{width:104px;height:104px;object-fit:contain;filter:drop-shadow(0 3px 6px rgba(0,0,0,.6))}}
.bar{{position:absolute;left:250px;right:250px;top:150px;height:170px;z-index:6;opacity:0;border-radius:10px;
  background:linear-gradient(90deg,rgba(0,0,0,.25),rgba(0,0,0,.7),rgba(0,0,0,.25));display:flex;align-items:center;justify-content:center}}
.bt{{font-family:Poppins;font-weight:900;font-size:150px;color:{AM};letter-spacing:-.02em;
  text-shadow:0 0 18px rgba(255,210,31,.85),0 0 48px rgba(255,190,0,.5),0 6px 0 rgba(120,80,0,.6)}}
.bl{{display:inline-block}}
.fa{{position:absolute;left:0;right:0;top:120px;text-align:center;z-index:3;opacity:0;font-family:Poppins;font-weight:900;font-size:520px;
  color:#fff;text-shadow:0 0 40px rgba(255,255,255,.8)}}
.ci{{position:absolute;top:170px;width:150px;height:150px;border-radius:50%;z-index:6;opacity:0;background:radial-gradient(circle,#2a2a2a,#0c0c0c);
  border:4px dashed {AM};display:flex;align-items:center;justify-content:center;font-family:Poppins;font-weight:900;font-style:italic;font-size:92px;color:#fff;
  box-shadow:0 8px 24px rgba(0,0,0,.6)}}
.seg{{position:absolute;left:150px;right:150px;top:1560px;height:130px;z-index:7;opacity:0;border-radius:70px;background:#fff;display:flex;align-items:center;
  gap:22px;padding:0 18px;font-family:Poppins;box-shadow:0 10px 30px rgba(0,0,0,.45)}}
.seg img{{width:96px;height:96px;border-radius:50%;object-fit:cover}}
.seg div{{flex:1;display:flex;flex-direction:column}} .seg b{{font-size:36px;color:#111}} .seg span{{font-size:24px;color:#777}}
.seg i{{font-style:normal;font-weight:800;font-size:30px;background:{AM};color:#111;border-radius:40px;padding:18px 34px}}
</style></head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{DUR}" data-width="{W}" data-height="{H}">
  <div id="cam"><video id="camv" class="clip" src="assets/{P['video']}" data-start="0" data-duration="{DUR}" data-has-audio="true"></video></div>
  {''.join(hh)}
  {sfx}
</div>
<script>
const tl = gsap.timeline({{ paused: true }});
{chr(10).join(js)}
window.__timelines["main"] = tl;
</script>
</body></html>""")
print("ok", len(grupos), "subtitulos,", len(zoom), "zooms,", len(li), "iconos")

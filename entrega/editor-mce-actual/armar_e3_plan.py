"""Genera el proyecto HyperFrames del estilo E3 (Motion UI con presentador) con una marca de ejemplo.
Uso: python armar_e3.py <dir_proyecto> <palabras_out.json>
Assets esperados en <dir>/assets: cam.mp4 (presentador ya cortado y con color), cut_egipto.webm, cut_inic.webm,
img/*.png, musica.mp3, sfx/*.mp3"""
import json, os, sys, html

D, PAL = sys.argv[1], sys.argv[2]
W, H = 1080, 1920
PLAN = json.load(open(sys.argv[3], encoding='utf-8'))
VID = float(PLAN['dur']); DUR = VID
def dorar(t, d):
    return ' '.join(f'<em style="color:#F2C879">{html.escape(x)}</em>' if d and x.lower().strip('¿?¡!.,') == d.lower().strip('¿?¡!.,') else html.escape(x) for x in t.split())
CH, IM, FR = PLAN['chat'], PLAN['imagenes'], PLAN['frase']
CIRC = PLAN.get('circulos', [])[:2]
DC, DI, DF = CH['a'] - CH['de'], IM['a'] - IM['de'], FR['a'] - FR['de']
NEGRO, HUESO, ORO, ORO2 = "#0B0B0D", "#EDE6D8", "#D9A441", "#F2C879"
os.makedirs(f"{D}/compositions", exist_ok=True)
words = json.load(open(PAL, encoding="utf-8"))

# ventanas (segundos del video ya cortado)
MARCOS = [(CH['de'], CH['a']), (IM['de'], IM['a']), (FR['de'], FR['a'])]
LETTER = []

def scene(cid, body, css, js, extra_html_attr=""):
    open(f"{D}/compositions/{cid}.html", "w", encoding="utf-8").write(f"""<template>
<style>
#root{{position:absolute;inset:0;}}
{css}
</style>
<div id="root" data-composition-id="{cid}" data-width="{W}" data-height="{H}" {extra_html_attr}>
{body}
</div>
<script>
const tl = gsap.timeline({{ paused: true }});
{js}
window.__timelines["{cid}"] = tl;
</script>
</template>""")

PANEL_CSS = f"""
.panel{{position:absolute;left:60px;right:60px;top:150px;border-radius:34px;padding:44px 48px;
  background:linear-gradient(160deg,rgba(38,30,20,.92),rgba(14,12,10,.94));border:1.5px solid rgba(217,164,65,.45);
  box-shadow:0 0 60px rgba(217,164,65,.18),0 30px 80px rgba(0,0,0,.6);color:{HUESO};font-family:Inter;}}
.over{{font-family:Montserrat;font-weight:700;letter-spacing:.32em;font-size:28px;color:{ORO};text-transform:uppercase;}}
.tit{{font-family:'Playfair Display';font-weight:700;font-size:64px;line-height:1.08;color:{HUESO};margin-top:14px;}}
.tit em{{color:{ORO2};font-style:italic;}}
"""

# ---------- escena: título de entrada ----------
scene("titulo", f"""
<div id="t-box" style="position:absolute;top:200px;left:0;right:0;text-align:center;">
  <div id="t-over" class="over" style="font-family:Montserrat;font-weight:700;letter-spacing:.42em;font-size:30px;color:{HUESO};opacity:.85">{html.escape(PLAN["titulo"]["over"])}</div>
  <div id="t-big" style="font-family:'Playfair Display';font-weight:700;font-size:118px;color:{HUESO};line-height:1.05;margin-top:10px;
     text-shadow:0 6px 30px rgba(0,0,0,.7)">{dorar(PLAN["titulo"]["texto"], PLAN["titulo"].get("dorada",""))}</div>
  <div id="t-line" style="width:340px;height:3px;margin:26px auto 0;background:linear-gradient(90deg,transparent,{ORO},transparent);transform-origin:center"></div>
</div>""", "", """
tl.fromTo("#t-over",{opacity:0,y:-14},{opacity:.85,y:0,duration:.4,ease:"power3.out"},0.05);
tl.fromTo("#t-big",{opacity:0,y:30,filter:"blur(10px)"},{opacity:1,y:0,filter:"blur(0px)",duration:.55,ease:"power3.out"},0.2);
tl.fromTo("#t-line",{scaleX:0},{scaleX:1,duration:.6,ease:"power2.out"},0.55);
tl.to("#t-box",{opacity:0,y:-20,duration:.35,ease:"power2.in"},2.75);
""")

# ---------- escena: chat (marco 1, parte a) ----------
prompt = CH["pedido"]
_k = [0]
def _w(word):
    out = ""
    for c in word:
        out += f'<span class="ch" id="c-ch{_k[0]}">{html.escape(c)}</span>'; _k[0] += 1
    return f'<span style="white-space:nowrap">{out}</span>'
chars = " ".join(_w(x) for x in prompt.split(" "))
items = [(t, round(DC * f, 2)) for t, f in zip(CH['items'][:3], (0.22, 0.42, 0.62))]
rows = "".join(f'''<div class="row" id="c-row{i}"><span class="chk" id="c-chk{i}">✓</span><span>{t}</span></div>''' for i, (t, _) in enumerate(items))
scene("chat", f"""
<div class="panel" id="c-panel">
  <div style="display:flex;align-items:center;gap:14px;font-size:26px;font-weight:700">
    <span style="width:16px;height:16px;border-radius:50%;background:{ORO};box-shadow:0 0 14px {ORO}"></span>Claude · edición
    <span style="margin-left:auto;font-size:28px;color:{ORO};letter-spacing:.2em;font-weight:700">EN VIVO</span></div>
  <div id="c-bubble" style="margin-top:30px;padding:26px 30px;border-radius:22px;background:rgba(237,230,216,.07);
     border:1px solid rgba(237,230,216,.14);font-size:36px;line-height:1.35;min-height:150px">{chars}</div>
  <div style="margin-top:26px">{rows}</div>
</div>""", PANEL_CSS + f"""
.row{{display:flex;align-items:center;gap:20px;font-size:34px;padding:14px 0;border-bottom:1px solid rgba(237,230,216,.08)}}
.chk{{width:44px;height:44px;border-radius:50%;display:inline-flex;align-items:center;justify-content:center;font-size:26px;
  background:{ORO};color:{NEGRO};font-weight:900}}
""", f"""
tl.fromTo("#c-panel",{{opacity:0,y:-40,scale:.96}},{{opacity:1,y:0,scale:1,duration:.5,ease:"power3.out"}},0.15);
tl.fromTo(".ch",{{opacity:0}},{{opacity:1,duration:.01,stagger:1.25/{len(prompt)}}},0.55);
""" + "".join(f"""
tl.fromTo("#c-row{i}",{{opacity:0,x:-20}},{{opacity:1,x:0,duration:.3,ease:"power2.out"}},{t-0.25});
tl.fromTo("#c-chk{i}",{{scale:0}},{{scale:1,duration:.35,ease:"back.out(2.5)"}},{t});""" for i, (_, t) in enumerate(items)) + """
tl.to("#c-panel",{opacity:0,y:-30,duration:.3,ease:"power2.in"},""" + f"{DC - 0.35:.2f}" + """);
""")

# ---------- escena: imágenes en capas (marco 1, parte b) ----------
cards = [(f'i{k}.png', dx) for k, dx in zip(range(3), (-240, 0, 240)) if os.path.exists(f'{D}/assets/img/i{k}.png')]
cb = "".join(f'<div class="card" id="i-card{i}" style="left:{540 + dx - 150}px"><img src="assets/img/{f}"></div>' for i, (f, dx) in enumerate(cards))
scene("imagenes", f"""
<div style="position:absolute;top:150px;left:0;right:0;text-align:center">
  <div class="over" id="i-over">{html.escape(IM["over"])}</div>
  <div class="tit" id="i-tit">{dorar(IM["titulo"], IM.get("dorada",""))}</div></div>
<div id="i-stage" style="position:absolute;left:0;right:0;top:380px;height:560px;perspective:1400px">{cb}</div>
""", PANEL_CSS + f"""
.card{{position:absolute;top:40px;width:300px;height:420px;border-radius:26px;overflow:hidden;
  border:2px solid rgba(217,164,65,.7);box-shadow:0 0 40px rgba(217,164,65,.28),0 24px 60px rgba(0,0,0,.6)}}
.card img{{width:100%;height:100%;object-fit:cover}}
""", """
tl.fromTo("#i-over",{opacity:0},{opacity:1,duration:.3},0.05);
tl.fromTo("#i-tit",{opacity:0,y:20},{opacity:1,y:0,duration:.45,ease:"power3.out"},0.12);
""" + "".join(f"""
tl.fromTo("#i-card{i}",{{opacity:0,rotationY:{-35 + i*35},z:-400,y:60}},{{opacity:1,rotationY:{-18 + i*18},z:0,y:{abs(i-1)*30},duration:.7,ease:"power3.out"}},{0.35 + i*0.32});""" for i in range(len(cards))) + """
tl.to("#i-stage",{y:-12,duration:2.2,ease:"sine.inOut"},1.1);
tl.to(["#i-tit","#i-over","#i-stage"],{opacity:0,duration:.3},""" + f"{DI - 0.35:.2f}" + """);
""")

# ---------- escena: ruta (marco 2) ----------
stops = [("Pirámides", 0.5), ("Templos", 1.4), ("Desierto", 2.3), ("Iniciación", 3.3)]
sb = "".join(f'<div class="stop" id="r-s{i}" style="top:{i*118}px"><span class="dot" id="r-d{i}"></span>{t}</div>' for i, (t, _) in enumerate(stops))
scene("ruta", f"""
<div class="panel" id="r-panel">
  <div class="over">RECORRIDO · EGIPTO</div>
  <div class="tit" style="font-size:58px">Un viaje de <em>iniciación</em></div>
  <div style="position:relative;height:460px;margin-top:34px">
    <div id="r-line" style="position:absolute;left:21px;top:22px;width:3px;height:360px;background:{ORO};transform-origin:top"></div>
    {sb}</div>
</div>""", PANEL_CSS + f"""
.stop{{position:absolute;left:0;display:flex;align-items:center;gap:30px;font-size:40px;font-weight:700}}
.dot{{width:46px;height:46px;border-radius:50%;background:{NEGRO};border:3px solid {ORO};box-shadow:0 0 18px rgba(217,164,65,.6)}}
""", """
tl.fromTo("#r-panel",{opacity:0,y:-40},{opacity:1,y:0,duration:.45,ease:"power3.out"},0.1);
tl.fromTo("#r-line",{scaleY:0},{scaleY:1,duration:3.0,ease:"none"},0.5);
""" + "".join(f"""
tl.fromTo("#r-s{i}",{{opacity:0,x:-24}},{{opacity:1,x:0,duration:.35,ease:"power2.out"}},{t});
tl.fromTo("#r-d{i}",{{backgroundColor:"{NEGRO}"}},{{backgroundColor:"{ORO}",duration:.25}},{t+0.15});""" for i, (_, t) in enumerate(stops)) + """
tl.to("#r-panel",{opacity:0,y:-30,duration:.3,ease:"power2.in"},4.45);
""")

# ---------- escena: meta del viaje (presentador completo) ----------
scene("meta", f"""
<div id="m-card" style="position:absolute;left:150px;right:150px;top:170px;border-radius:28px;padding:30px 36px;
  background:rgba(14,12,10,.86);border:1.5px solid rgba(217,164,65,.45);box-shadow:0 0 40px rgba(217,164,65,.15);font-family:Inter;color:{HUESO}">
  <div style="display:flex;justify-content:space-between;font-size:28px;font-weight:700"><span>Meta · viaje a Egipto</span><span id="m-pct" style="color:{ORO}">en camino</span></div>
  <div style="margin-top:22px;height:16px;border-radius:10px;background:rgba(237,230,216,.12);overflow:hidden">
    <div id="m-bar" style="width:100%;height:100%;background:linear-gradient(90deg,{ORO},{ORO2});transform-origin:left"></div></div>
</div>""", "", """
tl.fromTo("#m-card",{opacity:0,y:-30},{opacity:1,y:0,duration:.4,ease:"power3.out"},0.1);
tl.fromTo("#m-bar",{scaleX:0.05},{scaleX:0.72,duration:2.6,ease:"power2.inOut"},0.5);
tl.to("#m-card",{opacity:0,y:-20,duration:.3},3.85);
""")

# ---------- escena: ya está hecho (marco 3) ----------
scene("hecho", f"""
<div style="position:absolute;top:230px;left:0;right:0;text-align:center">
  <div class="over" id="h-over">{html.escape(FR["over"])}</div>
  <div id="h-big" style="font-family:'Playfair Display';font-weight:700;font-size:138px;color:{HUESO};line-height:1.05;margin-top:18px">
    {dorar(FR["texto"], FR.get("dorada",""))}</div>
  <div id="h-line" style="width:520px;height:4px;margin:30px auto 0;background:{ORO};transform-origin:left;box-shadow:0 0 16px {ORO}"></div>
</div>""", PANEL_CSS, """
tl.fromTo("#h-over",{opacity:0,scale:1.12},{opacity:1,scale:1,duration:.5},0.15);
tl.fromTo("#h-big",{opacity:0,scale:1.08,filter:"blur(10px)"},{opacity:1,scale:1,filter:"blur(0px)",duration:.5,ease:"power3.out"},0.45);
tl.fromTo("#h-line",{scaleX:0},{scaleX:1,duration:.5,ease:"power2.out"},0.85);
tl.to(["#h-over","#h-big","#h-line"],{opacity:0,duration:.25},""" + f"{DF - 0.3:.2f}" + """);
""")

# ---------- escena: lettering detrás de la persona ----------
for i, (txt, a, b, _) in enumerate(LETTER):
    size = 230 if len(txt) <= 6 else 158
    scene(f"letra{i}", f"""
<div id="l{i}-txt" style="position:absolute;top:{390 if len(txt) <= 6 else 450}px;left:0;right:0;text-align:center;font-family:'Playfair Display';font-weight:900;
  font-size:{size}px;letter-spacing:.04em;background:linear-gradient(180deg,{ORO2},{ORO} 55%,#8a5f1e);-webkit-background-clip:text;
  background-clip:text;color:transparent;filter:drop-shadow(0 0 30px rgba(217,164,65,.35))">{txt}</div>""", "", f"""
tl.fromTo("#l{i}-txt",{{opacity:0,y:60,scale:1.12}},{{opacity:1,y:0,scale:1,duration:.6,ease:"power3.out"}},0.05);
tl.to("#l{i}-txt",{{scale:1.04,duration:{b-a-1.0:.2f},ease:"none"}},0.66);
tl.to("#l{i}-txt",{{opacity:0,duration:.25}},{b-a-0.3:.2f});
""")

# ---------- escena: tarjetas de gestos ----------
GEST = [(f'g{k}.png', c.get('etiqueta', ''), c['de'], c['a'], 880 if k % 2 == 0 else 200, 620) for k, c in enumerate(CIRC) if os.path.exists(f'{D}/assets/img/g{k}.png')]
for i, (img, lab, a, b, cx, bot) in enumerate(GEST):
    wC, hC = 300, 300
    inner = f'<img src="assets/img/{img}" style="width:100%;height:100%;object-fit:cover">' if img else \
        f'<div style="width:100%;height:100%;background:radial-gradient(circle at 30% 30%,#c0392b,#5a1630 60%,#1a0d10);filter:blur(0px)"></div>' \
        f'<div style="position:absolute;inset:0;display:flex;align-items:center;justify-content:center"><span style="transform:rotate(-12deg);' \
        f'background:{ORO};color:{NEGRO};font-family:Montserrat;font-weight:900;font-size:44px;padding:10px 22px;letter-spacing:.08em">CENSURADO</span></div>'
    scene(f"gesto{i}", f"""
<div id="g{i}-w" style="position:absolute;left:{cx - wC//2}px;top:{bot - hC}px;width:{wC}px">
 <div id="g{i}-card" style="position:relative;width:{wC}px;height:{hC}px;border-radius:50%;overflow:hidden;border:4px solid {ORO};
   box-shadow:0 0 34px rgba(217,164,65,.55),0 0 90px rgba(217,164,65,.25),0 20px 50px rgba(0,0,0,.6)">{inner}</div>
 <div id="g{i}-lab" style="margin:16px auto 0;width:max-content;padding:10px 26px;border-radius:40px;background:rgba(11,11,13,.85);
   border:1px solid {ORO};color:{HUESO};font-family:Inter;font-weight:700;font-size:28px">{lab}</div>
</div>""", "", f"""
tl.fromTo("#g{i}-w",{{opacity:0,scale:.4,rotation:-10,y:40}},{{opacity:1,scale:1,rotation:-2,y:0,duration:.5,ease:"back.out(1.8)"}},0.05);
tl.to("#g{i}-w",{{y:-14,rotation:1.5,duration:{(b-a-1.0)/2:.2f},ease:"sine.inOut",yoyo:true,repeat:1}},0.55);
tl.fromTo("#g{i}-lab",{{opacity:0,y:10}},{{opacity:1,y:0,duration:.3}},0.35);
tl.to("#g{i}-w",{{opacity:0,scale:.7,y:-40,duration:.28,ease:"power2.in"}},{b-a-0.32:.2f});
""")

# ---------- escena: placa final ----------
scene("final", f"""
<div id="f-bg" style="position:absolute;inset:0;background:radial-gradient(circle at 50% 45%,rgba(42,31,20,.92),rgba(11,11,13,.98) 70%)"></div>
<div id="f-box" style="position:absolute;top:720px;left:0;right:0;text-align:center">
  <div id="f-name" style="font-family:Montserrat;font-weight:800;font-size:64px;letter-spacing:.3em;color:{HUESO}">TU NOMBRE</div>
  <div id="f-sub" style="font-family:'Playfair Display';font-style:italic;font-size:76px;color:{ORO2};margin-top:12px">luz y sombra</div>
  <div id="f-btn" style="display:inline-block;margin-top:70px;padding:24px 54px;border-radius:60px;background:{ORO};color:{NEGRO};
    font-family:Inter;font-weight:900;font-size:36px;box-shadow:0 0 40px rgba(217,164,65,.5)">Seguime para ver más</div>
</div>""", "", """
tl.fromTo("#f-bg",{opacity:0},{opacity:1,duration:.6},0);
tl.fromTo("#f-name",{opacity:0,scale:1.15},{opacity:1,scale:1,duration:.7,ease:"power3.out"},0.3);
tl.fromTo("#f-sub",{opacity:0,y:20},{opacity:1,y:0,duration:.5},0.7);
tl.fromTo("#f-btn",{opacity:0,scale:.8},{opacity:1,scale:1,duration:.45,ease:"back.out(2)"},1.1);
""")

# ---------- escena: subtítulos ----------
CLAVES = [c.lower()[:8] for c in PLAN.get('claves', [])]
def es_clave(w): return any(w.lower().strip(".,").startswith(c) for c in CLAVES)
def en_marco(t): return any(a <= t < b for a, b in MARCOS)
chunks, cur = [], []
for w, t in words:
    cur.append((w, t))
    if len(cur) == 3 or w.endswith((".", ",")) or es_clave(w): chunks.append(cur); cur = []
if cur: chunks.append(cur)
cap_html, cap_js = [], []
for i, ch in enumerate(chunks):
    a = ch[0][1]; nxt = chunks[i + 1][0][1] if i + 1 < len(chunks) else VID
    dur = max(0.25, min(nxt - a, max(1.8, ch[-1][1] - a + 0.8)))   # never gone before its last word
    if a >= VID - 0.1: continue
    marco = en_marco(a); top = 1640 if marco else 1180
    spans = "".join(f'<span id="w{i}_{j}" style="color:{ORO2 if es_clave(w) else HUESO}">{html.escape(w.strip(".,"))}</span> ' for j, (w, _) in enumerate(ch))
    cap_html.append(f'<div id="cap{i}" class="clip cap{" marco" if marco else ""}" data-start="{a:.2f}" data-duration="{dur:.2f}" style="top:{top}px">{spans}</div>')
    for j, (w, t) in enumerate(ch):
        cap_js.append(f'tl.fromTo("#w{i}_{j}",{{opacity:0,y:12}},{{opacity:1,y:0,duration:.14,ease:"power2.out"}},{t:.2f});')
scene("subs", "\n".join(cap_html), f"""
.cap{{position:absolute;left:60px;right:60px;text-align:center;font-family:Inter;font-weight:700;font-size:56px;
  color:{HUESO};text-shadow:0 3px 14px rgba(0,0,0,.85),0 0 2px rgba(0,0,0,.9)}}
.cap.marco{{left:257px;right:257px;font-size:46px;line-height:1.15}}   /* inside the 626 px camera frame */
.cap span{{display:inline-block}}""", "\n".join(cap_js), 'data-track-kind="captions"')

# ---------- raíz ----------
def host(cid, a, b, z):
    return (f'<div id="{cid}" data-composition-id="{cid}" data-composition-src="compositions/{cid}.html" data-start="{a:.2f}" '
            f'data-duration="{b-a:.2f}" data-track-index="{z}" data-track-kind="graphics" data-width="{W}" data-height="{H}" style="z-index:{z}"></div>')
hosts = [host('titulo', 0.05, 3.0, 6), host('chat', CH['de'], CH['a'], 6), host('imagenes', IM['de'], IM['a'], 6), host('hecho', FR['de'], FR['a'], 6)]
for i, (_, a, b, _) in enumerate(LETTER): hosts.append(host(f"letra{i}", a, b, 3))
for i, g in enumerate(GEST): hosts.append(host(f"gesto{i}", g[2], g[3], 6))
cuts = "".join(f'<video id="cut{i}" class="clip" src="assets/{f}" data-start="{a:.2f}" data-duration="{b-a:.2f}" data-media-start="0" '
               f'muted data-layout-allow-occlusion style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover;z-index:4"></video>'
               for i, (_, a, b, f) in enumerate(LETTER))
sfx = [('whoosh', max(0, CH['de'] - 0.1), .25), ('whoosh', max(0, IM['de'] - 0.1), .22), ('whoosh', max(0, FR['de'] - 0.1), .22)] + [('crystal-bell', c[2], .18) for c in GEST]
auds = "".join(f'<audio id="sfx{i}" src="assets/sfx/{n}.mp3" data-start="{t:.2f}" data-volume="{v}"></audio>' for i, (n, t, v) in enumerate(sfx))
cam_js = []
for a, b in MARCOS:
    cam_js.append(f'tl.to("#cam",{{scale:.58,y:330,borderRadius:"48px",duration:.5,ease:"power3.inOut"}},{a:.2f});')
    cam_js.append(f'tl.to("#cam-frame",{{opacity:1,duration:.4}},{a+0.15:.2f});')
    cam_js.append(f'tl.to("#cam",{{scale:1,y:0,borderRadius:"0px",duration:.5,ease:"power3.inOut"}},{b-0.25:.2f});')
    cam_js.append(f'tl.to("#cam-frame",{{opacity:0,duration:.25}},{b-0.3:.2f});')
import studio_home as _home
_home.copy_gsap(D)
_home.copy_fonts(D)      # bundled fonts only: nothing comes from a font CDN
open(f"{D}/index.html", "w", encoding="utf-8").write(f"""<!doctype html>
<html><head><meta charset="utf-8"><link rel="stylesheet" href="fuentes.css"><script src="gsap.min.js"></script></head>
<body style="margin:0;background:{NEGRO}">
<div id="root" data-composition-id="main" data-start="0" data-duration="{DUR}" data-width="{W}" data-height="{H}">
  <div id="bg" style="position:absolute;inset:0;background:radial-gradient(circle at 50% 30%,#2a1f14 0%,{NEGRO} 65%);z-index:0"></div>
  <div id="cam" style="position:absolute;inset:0;overflow:hidden;z-index:2;transform-origin:50% 50%">
    <video id="camv" class="clip" src="assets/cam.mp4" data-start="0" data-duration="{VID}" data-has-audio="true"
      style="width:100%;height:100%;object-fit:cover"></video>
    <div id="cam-frame" style="position:absolute;inset:0;border:4px solid {ORO};border-radius:48px;opacity:0;box-shadow:inset 0 0 40px rgba(217,164,65,.25)"></div>
  </div>
  {cuts}
  {''.join(hosts)}
  <div id="subs" data-composition-id="subs" data-composition-src="compositions/subs.html" data-start="0" data-duration="{VID}"
    data-track-index="8" data-track-kind="captions" data-width="{W}" data-height="{H}" style="z-index:8"></div>
  <audio id="mus" src="assets/musica.mp3" data-start="0" data-duration="{DUR}" data-volume="0.12" data-fade-in="1.2" data-fade-out="2"></audio>
  {auds}
</div>
<script>
const tl = gsap.timeline({{ paused: true }});
{chr(10).join(cam_js)}
window.__timelines["main"] = tl;
</script>
</body></html>""")
print("ok", len(chunks), "bloques de subtítulos")

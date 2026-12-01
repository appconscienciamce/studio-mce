"""Clase 2 del tutorial: 'La instalacion'. Recorrido animado de pantalla sincronizado con la voz de Alex (bloque b06).
Uso (VPS): python armar_clase2.py <carpeta_con_voz.wav_y_palabras.json>  -> arma <carpeta>/proy (HyperFrames)"""
import html, json, os, re, shutil, sys

D = sys.argv[1]; P = os.path.join(D, "proy"); os.makedirs(os.path.join(P, "assets"), exist_ok=True)
shutil.copy(os.path.join(D, "voz.wav"), os.path.join(P, "assets", "voz.wav"))
W = json.load(open(os.path.join(D, "palabras.json"), encoding="utf-8"))
DUR = 33.5
AC, AC2, NEG, TX = "#D9A441", "#F2C879", "#0B0B0D", "#EDE6D8"
FIX = {"cloud": "Claude", "4": "cuatro", "5": "cinco", "20": "veinte", "sabes": "sabés", "compute": "compu te", "dice": "dice:"}
CLAVE = ("claude", "motor", "sí", "computadora", "servidor", "solo", "minutos", "vez", "permiso", "aceptá", "chequeo", "listo")

def fx(w):
    core = re.sub(r"[.,:;!?]+$", "", w); tail = w[len(core):]
    r = FIX.get(core.lower(), core)
    return r if r.endswith(":") and tail.startswith(",") else r + tail

def t(palabra, desde=0.0):
    """inicio de la primera palabra que coincide, despues de 'desde'"""
    for w, a, _ in W:
        if a >= desde and re.sub(r"[^\wáéíóúñ]", "", w.lower()) == palabra: return a
    raise SystemExit(f"no encontre '{palabra}' despues de {desde}")

# ---------- subtitulos ----------
chunks, cur = [], []
for w, a, b in W:
    cur.append((fx(w), a, b))
    if len(cur) >= 6 or re.search(r"[.,:?!]$", w): chunks.append(cur); cur = []
if cur: chunks.append(cur)
subs, sjs = [], []
for i, ch in enumerate(chunks):
    a = ch[0][1]; fin = min((chunks[i + 1][0][1] if i + 1 < len(chunks) else ch[-1][2] + .4), ch[-1][2] + .6)
    sp = "".join(f'<span id="s{i}_{j}" style="color:{AC2 if re.sub(r"[^a-záéíóúñ]", "", w.lower()) in CLAVE else TX}">{html.escape(w)}</span> '
                 for j, (w, _, _) in enumerate(ch))
    subs.append(f'<div class="sub" id="sb{i}">{sp}</div>')
    sjs.append(f'tl.set("#sb{i}",{{opacity:1}},{a:.2f});tl.set("#sb{i}",{{opacity:0}},{fin:.2f});')
    sjs += [f'tl.fromTo("#s{i}_{j}",{{opacity:.25}},{{opacity:1,duration:.12}},{tt:.2f});' for j, (_, tt, _) in enumerate(ch)]

CSS = f"""
*{{box-sizing:border-box}} body{{margin:0;background:{NEG}}}
#root{{position:relative;width:1920px;height:1080px;overflow:hidden;font-family:Inter,sans-serif;color:{TX};
  background:radial-gradient(circle at 25% 20%,#2a1f14 0%,{NEG} 60%)}}
.esc{{position:absolute;inset:0;opacity:0}}
.over{{font-family:Montserrat;font-weight:800;letter-spacing:.32em;font-size:26px;color:{AC};text-transform:uppercase}}
.tit{{font-family:'Playfair Display';font-weight:700;font-size:92px;line-height:1.05}} .tit em{{color:{AC2}}}
.sub{{position:absolute;left:0;right:0;bottom:40px;text-align:center;font-weight:800;font-size:46px;opacity:0;
  text-shadow:0 3px 16px rgba(0,0,0,.9);padding:0 160px;z-index:60}}
.card{{position:absolute;border-radius:28px;background:linear-gradient(160deg,rgba(38,30,20,.95),rgba(14,12,10,.97));
  border:1.5px solid rgba(217,164,65,.45);box-shadow:0 0 50px rgba(217,164,65,.15),0 30px 70px rgba(0,0,0,.6)}}
.win{{position:absolute;border-radius:18px;background:#1b1b1f;border:1px solid #33333a;box-shadow:0 40px 100px rgba(0,0,0,.7);overflow:hidden}}
.bar{{height:52px;background:#26262c;display:flex;align-items:center;gap:10px;padding:0 20px;font-size:22px;color:#a9a9b3}}
.dot{{width:14px;height:14px;border-radius:50%;background:#55555e}}
.btn{{display:inline-block;padding:18px 34px;border-radius:14px;background:{AC};color:{NEG};font-weight:900;font-size:28px}}
.chip{{display:inline-block;padding:12px 26px;border-radius:40px;border:2px solid {AC};color:{AC2};font-weight:800;font-size:28px;background:rgba(11,11,13,.9)}}
.ok{{width:46px;height:46px;border-radius:50%;background:{AC};color:{NEG};display:inline-flex;align-items:center;justify-content:center;font-weight:900;font-size:26px}}
.pend{{width:46px;height:46px;border-radius:50%;border:3px solid #4a4a52;display:inline-flex}}
.it{{display:flex;align-items:center;gap:22px;font-size:34px;font-weight:700;margin:20px 0;color:#8a8a93}}
.msg{{font-size:31px;line-height:1.5;opacity:0}}
.yo{{text-align:right;opacity:0;margin:26px 0}} .yo span{{background:#33333b;padding:14px 28px;border-radius:20px;display:inline-block;font-size:31px}}
.opt{{position:absolute;width:440px;height:150px;border-radius:20px;border:2px solid #3a3a42;background:#232328;padding:26px 30px;opacity:0}}
.opt b{{display:block;font-size:34px;margin-bottom:6px}} .opt span{{font-size:24px;color:#9a9aa5}}
#cursor{{position:absolute;left:0;top:0;width:44px;height:44px;z-index:70;opacity:0;filter:drop-shadow(0 4px 8px rgba(0,0,0,.8))}}
.ripple{{position:absolute;width:90px;height:90px;margin:-45px 0 0 -45px;border-radius:50%;border:5px solid {AC2};z-index:69;opacity:0}}
#pasos{{position:absolute;top:22px;left:50%;transform:translateX(-50%);z-index:55;opacity:0;white-space:nowrap;
  background:rgba(11,11,13,.94);padding:10px 14px;border-radius:50px;box-shadow:0 10px 30px rgba(0,0,0,.6)}}
.pz{{display:inline-block;margin:0 6px;padding:9px 24px;border-radius:40px;font-weight:800;font-size:22px;letter-spacing:.12em;
  border:2px solid #3a3a40;color:#77777f}}
.pz.hecho{{border-color:#5a4a2a;color:{AC}}} .pz.on{{border-color:{AC};color:{NEG};background:{AC}}}
.hl{{position:absolute;border:5px solid {AC2};border-radius:22px;box-shadow:0 0 30px rgba(242,200,121,.7);opacity:0;z-index:30}}
#acel{{position:absolute;right:300px;top:178px;z-index:36;opacity:0;font-size:24px}}
"""
J = []
def T(s): J.append(s)
def mover(x, y, tt, d=.7): T(f'tl.to("#cursor",{{x:{x},y:{y},duration:{d},ease:"power2.inOut"}},{tt:.2f});')
rip = [0]; ripxy = []
def click(x, y, tt):
    mover(x, y, tt - .75)
    rip[0] += 1; i = rip[0]; ripxy.append((x + 6, y + 6))
    T(f'tl.fromTo("#rp{i}",{{opacity:1,scale:.3}},{{opacity:0,scale:1.4,duration:.55,ease:"power2.out",immediateRender:false}},{tt:.2f});')
    T(f'tl.fromTo("#cursor",{{scale:1}},{{scale:.82,duration:.08,yoyo:true,repeat:1,immediateRender:false}},{tt - .04:.2f});')
def escena(id_, a, b):
    T(f'tl.fromTo("#{id_}",{{opacity:0}},{{opacity:1,duration:.4}},{a:.2f});tl.to("#{id_}",{{opacity:0,duration:.3}},{b - .3:.2f});')
def entra(sel, tt, desde="y:24"):
    prop = desde.split(":")[0]; fin = 1 if prop == "scale" else 0
    T(f'tl.fromTo("{sel}",{{opacity:0,{desde}}},{{opacity:1,{prop}:{fin},duration:.4,ease:"power3.out"}},{tt:.2f});')
def zoom(sel, a, b, s, ox, oy):
    T(f'tl.to("{sel}",{{scale:{s},transformOrigin:"{ox}px {oy}px",duration:.7,ease:"power2.inOut"}},{a:.2f});'
      f'tl.to("{sel}",{{scale:1,duration:.6,ease:"power2.inOut"}},{b:.2f});')
def tipear(sel, texto, tt, d=.5):
    T(f'(()=>{{const o={{n:0}};tl.to(o,{{n:{len(texto)},duration:{d},ease:"none",onUpdate:()=>{{document.querySelector("{sel}").textContent='
      f'"{texto}".slice(0,Math.round(o.n))}}}},{tt:.2f});}})();')

def ventana(id_, titulo, cuerpo):
    """ventana de Claude Code: barra + lateral + area principal (x 560..1660, y 202..940) con caja de escribir"""
    return f"""<div class="win" id="{id_}" style="left:260px;top:150px;width:1400px;height:790px">
  <div class="bar"><span class="dot"></span><span class="dot"></span><span class="dot"></span><span style="margin-left:20px">{titulo}</span></div>
  <div style="display:flex;height:738px"><div style="width:300px;background:#151518;padding:30px 24px;font-size:26px;color:#a9a9b3">
    <div style="display:flex;gap:8px;background:#26262c;border-radius:12px;padding:6px"><span style="flex:1;text-align:center;padding:12px">Chat</span>
    <span style="flex:1;text-align:center;padding:12px;border-radius:9px;background:{AC};color:{NEG}">Code</span></div>
    <div style="margin-top:36px;color:{AC2}">📁 EstudioEdicion</div></div>
   <div style="flex:1;position:relative">{cuerpo}</div></div></div>"""

# ===== A · titulo (0 - 2.75) =====
escena("A", 0, 2.75)
entra("#a-tit", .2)
A = f"""<div class="esc" id="A"><div id="a-tit" style="position:absolute;left:0;right:0;top:360px;text-align:center">
 <div class="over">Clase 2 · Estudio de edición</div><div class="tit" style="margin-top:16px">La <em>instalación</em></div>
 <div style="margin-top:40px"><span class="chip">Una sola vez · la hace Claude</span></div></div></div>"""

def pasos(tt):
    T(f'tl.to("#pasos",{{opacity:1,duration:.3}},{tt:.2f});')
pasos(2.75)

# ===== B · Claude ofrece instalar (2.75 - 9.05) =====
tB0, tB1 = 2.75, t("te", 8.6) - .15
escena("B", tB0, tB1)
B = f"""<div class="esc" id="B"><div id="b-zoom" style="position:absolute;inset:0">
 {ventana("b-win", "Claude · Code", f'''
  <div style="position:absolute;left:50px;right:50px;top:40px">
   <div class="yo" id="b-hola" style="opacity:1"><span>hola</span></div>
   <div class="msg" id="b-m0" style="opacity:1">Hola 👋 <b>Tu acceso al Estudio está activo</b> ✅</div>
   <div class="msg" id="b-m1" style="margin-top:24px;padding:24px 30px;border-radius:18px;background:rgba(217,164,65,.12);border:2px solid rgba(217,164,65,.5)">
    🛠 El <b style="color:{AC2}">motor de edición</b> todavía no está instalado en esta computadora.<br><b>¿Lo instalo ahora?</b></div>
   <div class="yo" id="b-yo"><span>sí</span></div></div>
  <div style="position:absolute;left:40px;right:40px;bottom:36px;height:84px;border-radius:18px;background:#26262c;display:flex;align-items:center;padding:0 30px;font-size:32px;color:#d9d9e0">
   <span id="b-tipeo"></span><span style="color:{AC2}">|</span></div>''')}
</div></div>"""
entra("#b-win", tB0, "scale:.96")
entra("#b-m1", t("ofrecer") - .2, "y:16")
zoom("#b-zoom", t("instalar") - .3, t("decile") + .9, 1.3, 1100, 420)
mover(1000, 862, t("decile") - .2, .6)
tipear("#b-tipeo", "sí", t("decile") + .1, .3)
T(f'tl.set("#b-tipeo",{{opacity:0}},{t("que", 8) + .15:.2f});')
entra("#b-yo", t("que", 8) + .15, "y:10")

# ===== C · donde vas a editar (9.05 - 16.15) =====
tC1 = t("la", 15.5) - .1
escena("C", tB1, tC1)
C = f"""<div class="esc" id="C"><div id="c-zoom" style="position:absolute;inset:0">
 {ventana("c-win", "Claude · Code", f'''
  <div style="position:absolute;left:50px;right:50px;top:40px">
   <div class="msg" id="c-q" style="font-size:36px">¿Dónde vas a editar tus videos?</div></div>
  <div class="opt" id="c-o0" style="left:70px;top:200px"><b>💻 En esta computadora</b><span>Lo más simple · recomendado</span></div>
  <div class="opt" id="c-o1" style="left:560px;top:200px"><b>☁ En un servidor</b><span>Si tu compu es justa</span></div>
  <div class="hl" id="c-h0" style="left:58px;top:188px;width:464px;height:174px"></div>
  <div class="hl" id="c-h1" style="left:548px;top:188px;width:464px;height:174px"></div>
  <div class="msg" id="c-ok" style="position:absolute;left:50px;top:420px">✅ Perfecto: instalo todo <b style="color:{AC2}">en esta computadora</b>.</div>''')}
</div>
 <div id="c-nota" class="card" style="left:1150px;top:860px;padding:18px 30px;font-size:30px;opacity:0;z-index:35">¿No sabés? <b style="color:{AC2}">Elegí esta computadora</b></div></div>"""
entra("#c-win", tB1, "scale:.97")
entra("#c-q", tB1 + .2, "y:14")
entra("#c-o0", t("esta", 10) - .1, "scale:.9"); entra("#c-o1", t("en", 11.9), "scale:.9")
T(f'tl.fromTo("#c-h0",{{opacity:0}},{{opacity:1,duration:.25}},{t("esta", 10):.2f});tl.to("#c-h0",{{opacity:0,duration:.2}},{t("o", 11):.2f});')
T(f'tl.fromTo("#c-h1",{{opacity:0}},{{opacity:1,duration:.25}},{t("un", 12):.2f});tl.to("#c-h1",{{opacity:0,duration:.2}},{t("si", 13):.2f});')
entra("#c-nota", t("si", 13), "y:16")
click(840, 507, t("computadora", 14.5) + .1)
T(f'tl.to("#c-o0",{{borderColor:"{AC}",backgroundColor:"rgba(217,164,65,.22)",duration:.2}},{t("computadora", 14.5) + .1:.2f});')
entra("#c-ok", t("computadora", 14.5) + .55, "y:10")

# ===== D · instalando (16.15 - 26.0) =====
tD1 = t("al", 25.5) - .1
escena("D", tC1, tD1)
items = [("Python", "el lenguaje del motor", t("solo")), ("Programa de video", "para cortar y unir", t("5")),
         ("Motor de edición", "corte, subtítulos y música", t("sola")), ("Transcripción", "escucha cada palabra que decís", t("aceptá") + .75)]
filas = "".join(f'<div class="it" id="d-i{i}"><span class="pend" id="d-p{i}"></span><span class="ok" id="d-k{i}" style="display:none">✓</span>'
                f'<span>{a}<span style="font-size:24px;color:#77777f;font-weight:500;margin-left:16px">{b}</span></span></div>' for i, (a, b, _) in enumerate(items))
Dd = f"""<div class="esc" id="D"><div id="d-zoom" style="position:absolute;inset:0">
 {ventana("d-win", "Claude · Code · instalando", f'''
  <div style="position:absolute;left:60px;right:60px;top:40px">
   <div style="font-size:26px;color:{AC};font-weight:800;letter-spacing:.2em">INSTALANDO EL ESTUDIO</div>
   <div style="margin:18px 0 10px;height:18px;border-radius:9px;background:#2c2c33;overflow:hidden"><div id="d-bar" style="height:100%;width:0;background:{AC}"></div></div>
   {filas}</div>''')}
</div>
 <div id="acel" class="chip">⏩ acelerado</div>
 <div id="d-reloj" class="card" style="left:1080px;top:640px;padding:24px 34px;font-size:34px;font-weight:800;opacity:0;z-index:35">⏱ 5 a 20 minutos</div>
 <div id="d-una" class="card" style="left:1080px;top:760px;padding:24px 34px;font-size:34px;font-weight:800;opacity:0;z-index:35">1️⃣ Una sola vez</div>
 <div id="d-uac" style="position:absolute;inset:0;background:rgba(0,0,0,.55);opacity:0;z-index:45">
  <div style="position:absolute;left:560px;top:280px;width:800px;padding:40px 50px;border-radius:16px;background:#1f3a5f;border:1px solid #3b6aa0;box-shadow:0 40px 100px rgba(0,0,0,.7)">
   <div style="font-size:24px;color:#bcd3ee">Control de cuentas de usuario</div>
   <div style="font-size:36px;font-weight:800;margin:16px 0 14px;color:#fff">¿Querés permitir que esta aplicación haga cambios en el dispositivo?</div>
   <div style="font-size:24px;color:#bcd3ee;margin-bottom:34px">Instalador del Estudio</div>
   <span id="d-si" style="display:inline-block;width:300px;text-align:center;padding:18px;border-radius:10px;background:#4a90e2;color:#fff;font-weight:900;font-size:30px">Sí</span>
   <span style="display:inline-block;width:300px;text-align:center;padding:18px;border-radius:10px;background:#2c4f78;color:#cfe0f3;font-weight:800;font-size:30px;margin-left:40px">No</span></div></div></div>"""
entra("#d-win", tC1, "scale:.97")
T(f'tl.to("#acel",{{opacity:1,duration:.3}},{tC1 + .4:.2f});tl.to("#acel",{{opacity:0,duration:.3}},{tD1 - .4:.2f});')
T(f'tl.fromTo("#d-bar",{{width:"0%"}},{{width:"100%",duration:{tD1 - tC1 - .6:.2f},ease:"none"}},{tC1 + .3:.2f});')
for i, (_, _, tt) in enumerate(items):
    T(f'tl.to("#d-i{i}",{{color:"{TX}",duration:.2}},{tt - .6:.2f});tl.set("#d-p{i}",{{display:"none"}},{tt:.2f});tl.set("#d-k{i}",{{display:"inline-flex"}},{tt:.2f});'
      f'tl.fromTo("#d-k{i}",{{scale:.4}},{{scale:1,duration:.3,ease:"back.out(3)"}},{tt:.2f});')
entra("#d-reloj", t("entre") - .1, "x:30"); entra("#d-una", t("una", 21), "x:30")
tU = t("si", 22.3)
T(f'tl.to("#d-uac",{{opacity:1,duration:.25}},{tU:.2f});tl.to("#d-uac",{{opacity:0,duration:.25}},{t("aceptá") + .5:.2f});')
T(f'tl.fromTo("#d-uac > div",{{scale:.92}},{{scale:1,duration:.3,ease:"back.out(2)"}},{tU:.2f});')
click(860, 636, t("aceptá") + .1)
T(f'tl.to("#d-si",{{backgroundColor:"#7db4f0",duration:.12,yoyo:true,repeat:1}},{t("aceptá") + .1:.2f});')

# ===== E · chequeo (26.0 - 30.5) =====
tE1 = 30.55
escena("E", tD1, tE1)
chk = ["Memoria y espacio", "Programa de video", "Motor de edición", "Transcripción", "Fuentes y estilos"]
lineas = "".join(f'<div class="msg" id="e-l{i}" style="font-size:30px;margin:6px 0">✅ {c}</div>' for i, c in enumerate(chk))
E = f"""<div class="esc" id="E"><div id="e-zoom" style="position:absolute;inset:0">
 {ventana("e-win", "Claude · Code", f'''
  <div style="position:absolute;left:60px;right:60px;top:40px">
   <div class="msg" id="e-t" style="font-size:30px;color:#9a9aa5;margin-bottom:14px">🔎 Corriendo el chequeo final…</div>{lineas}
   <div id="e-listo" style="opacity:0;margin-top:34px;display:inline-block;padding:22px 40px;border-radius:18px;background:{AC};color:{NEG};font-size:46px;font-weight:900">TODO LISTO PARA EDITAR ✅</div></div>''')}
</div></div>"""
entra("#e-win", tD1, "scale:.97")
entra("#e-t", t("corre") - .3, "y:10")
for i in range(len(chk)): entra(f"#e-l{i}", t("chequeo") + .25 * i, "x:-20")
T(f'tl.fromTo("#e-listo",{{opacity:0,scale:.7}},{{opacity:1,scale:1,duration:.45,ease:"back.out(2.5)"}},{t("todo", 28.5):.2f});')
zoom("#e-zoom", t("todo", 28.5) - .2, tE1 + .5, 1.35, 900, 640)

# ===== F · cierre (30.5 - 33.5) =====
escena("F", tE1 - .1, DUR + .4)
F = f"""<div class="esc" id="F"><div style="position:absolute;left:0;right:0;top:330px;text-align:center">
 <div class="over">Listo ✅</div><div class="tit" style="margin-top:16px">El motor ya está <em>instalado</em></div>
 <div style="margin-top:50px"><span class="chip">Próxima clase · tu primer video</span></div></div></div>"""
T(f'tl.to("#pasos",{{opacity:0,duration:.3}},{tE1 - .2:.2f});')
T(f'tl.set("#cursor",{{x:1000,y:700}},0);tl.to("#cursor",{{opacity:1,duration:.3}},3.2);tl.to("#cursor",{{opacity:0,duration:.3}},{tD1:.2f});')

rips = "".join(f'<div class="ripple" id="rp{i}" style="left:{x}px;top:{y}px"></div>' for i, (x, y) in enumerate(ripxy, 1))
pz = "".join(f'<span class="pz {"hecho" if k < 4 else ("on" if k == 4 else "")}">{"✓ " if k < 4 else ""}PASO {k}</span>' for k in range(1, 6))
html_ = f"""<!doctype html><html><head><meta charset="utf-8">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;700;800;900&family=Montserrat:wght@800&family=Playfair+Display:ital,wght@0,700;1,700&display=block">
<script src="https://cdn.jsdelivr.net/npm/gsap@3.12.5/dist/gsap.min.js"></script><style>{CSS}</style></head><body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{DUR}" data-width="1920" data-height="1080">
<audio id="voz" src="assets/voz.wav" data-start="0" data-duration="{DUR}" data-volume="1"></audio>
{A}{B}{C}{Dd}{E}{F}
<div id="pasos">{pz}</div>
<svg id="cursor" viewBox="0 0 24 24"><path d="M3 2l7 19 2.6-7.4L20 11z" fill="#fff" stroke="#000" stroke-width="1.3"/></svg>{rips}
{"".join(subs)}
</div>
<script>
const tl = gsap.timeline({{ paused: true }});
{chr(10).join(J)}
{chr(10).join(sjs)}
window.__timelines["main"] = tl;
</script></body></html>"""
open(os.path.join(P, "index.html"), "w", encoding="utf-8").write(html_)
print("ok", len(chunks), "subtitulos,", rip[0], "clicks")

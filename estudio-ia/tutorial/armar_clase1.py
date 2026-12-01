"""Clase 1 del tutorial: 'Conecta tu Claude al Estudio'. Recorrido animado de pantalla sincronizado con la voz de Alex.
Uso (VPS): python armar_clase1.py <carpeta_con_voz.wav_y_palabras.json>  -> arma <carpeta>/proy (HyperFrames)"""
import html, json, os, re, shutil, sys

D = sys.argv[1]; P = os.path.join(D, "proy"); os.makedirs(os.path.join(P, "assets"), exist_ok=True)
shutil.copy(os.path.join(D, "voz.wav"), os.path.join(P, "assets", "voz.wav"))
W = json.load(open(os.path.join(D, "palabras.json"), encoding="utf-8"))
DUR = 126.5
AC, AC2, NEG, TX = "#D9A441", "#F2C879", "#0B0B0D", "#EDE6D8"
FIX = {"cloud": "Claude", "porta": "Corta", "appymart": "APIMART", "studio": "Estudio", "necesitas": "necesitás", "descarga": "Descargá",
       "entra": "entrá", "descomprimi": "Descomprimí", "confías": "confiás", "3": "Tres", "4": "cuatro", "1": "uno", "2": "dos", "20": "20"}
CLAVE = ("claude", "estudio", "pro", "code", "llave", "hola", "carpeta", "apimart", "servidor")

def fx(w):
    core = re.sub(r"[.,:;!?]+$", "", w); tail = w[len(core):]
    return FIX.get(core.lower(), core) + tail

# ---------- subtitulos (bloques de hasta 6 palabras, cortan en punto/coma) ----------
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
    sjs += [f'tl.fromTo("#s{i}_{j}",{{opacity:.25}},{{opacity:1,duration:.12}},{t:.2f});' for j, (_, t, _) in enumerate(ch)]

CSS = f"""
*{{box-sizing:border-box}} body{{margin:0;background:{NEG}}}
#root{{position:relative;width:1920px;height:1080px;overflow:hidden;font-family:Inter,sans-serif;color:{TX};
  background:radial-gradient(circle at 25% 20%,#2a1f14 0%,{NEG} 60%)}}
.esc{{position:absolute;inset:0;opacity:0}}
.over{{font-family:Montserrat;font-weight:800;letter-spacing:.32em;font-size:26px;color:{AC};text-transform:uppercase}}
.tit{{font-family:'Playfair Display';font-weight:700;font-size:92px;line-height:1.05}} .tit em{{color:{AC2}}}
.sub{{position:absolute;left:0;right:0;bottom:46px;text-align:center;font-weight:800;font-size:46px;opacity:0;
  text-shadow:0 3px 16px rgba(0,0,0,.9);padding:0 160px}}
.card{{position:absolute;border-radius:28px;background:linear-gradient(160deg,rgba(38,30,20,.95),rgba(14,12,10,.97));
  border:1.5px solid rgba(217,164,65,.45);box-shadow:0 0 50px rgba(217,164,65,.15),0 30px 70px rgba(0,0,0,.6)}}
.win{{position:absolute;border-radius:18px;background:#1b1b1f;border:1px solid #33333a;box-shadow:0 40px 100px rgba(0,0,0,.7);overflow:hidden}}
.bar{{height:52px;background:#26262c;display:flex;align-items:center;gap:10px;padding:0 20px;font-size:22px;color:#a9a9b3}}
.dot{{width:14px;height:14px;border-radius:50%;background:#55555e}}
.btn{{display:inline-block;padding:18px 34px;border-radius:14px;background:{AC};color:{NEG};font-weight:900;font-size:28px}}
.chip{{display:inline-block;padding:12px 26px;border-radius:40px;border:2px solid {AC};color:{AC2};font-weight:800;font-size:28px;background:rgba(11,11,13,.85)}}
.row{{display:flex;align-items:center;gap:20px;font-size:38px;font-weight:700;margin:18px 0}}
.ok{{width:46px;height:46px;border-radius:50%;background:{AC};color:{NEG};display:inline-flex;align-items:center;justify-content:center;font-weight:900;font-size:26px}}
.file{{display:flex;align-items:center;gap:18px;font-size:30px;padding:16px 22px;border-radius:12px}}
.ico{{width:54px;height:54px;border-radius:10px;display:inline-flex;align-items:center;justify-content:center;font-size:32px}}
#cursor{{position:absolute;left:0;top:0;width:44px;height:44px;z-index:50;opacity:0;filter:drop-shadow(0 4px 8px rgba(0,0,0,.8))}}
.ripple{{position:absolute;width:90px;height:90px;margin:-45px 0 0 -45px;border-radius:50%;border:5px solid {AC2};z-index:49;opacity:0}}
#pasos{{position:absolute;top:34px;left:0;right:0;text-align:center;z-index:40;opacity:0}}
.pz{{display:inline-block;margin:0 10px;padding:10px 26px;border-radius:40px;font-weight:800;font-size:24px;letter-spacing:.12em;
  border:2px solid #3a3a40;color:#77777f}}
.pz.on{{border-color:{AC};color:{NEG};background:{AC}}}
.hl{{position:absolute;border:5px solid {AC2};border-radius:16px;box-shadow:0 0 30px rgba(242,200,121,.7);opacity:0;z-index:30}}
"""
J = []  # timeline
def T(s): J.append(s)
cur_xy = [960, 600]
def mover(x, y, t, d=.7):
    T(f'tl.to("#cursor",{{x:{x},y:{y},duration:{d},ease:"power2.inOut"}},{t:.2f});'); cur_xy[:] = [x, y]
rip = [0]; ripxy = []
def click(x, y, t):
    mover(x, y, t - .75)
    rip[0] += 1; i = rip[0]; ripxy.append((x + 6, y + 6))
    J.append(f'tl.fromTo("#rp{i}",{{opacity:1,scale:.3}},{{opacity:0,scale:1.4,duration:.55,ease:"power2.out",immediateRender:false}},{t:.2f});')
    J.append(f'tl.fromTo("#cursor",{{scale:1}},{{scale:.82,duration:.08,yoyo:true,repeat:1}},{t - .04:.2f});')
def escena(id_, a, b):
    T(f'tl.fromTo("#{id_}",{{opacity:0}},{{opacity:1,duration:.45}},{a:.2f});tl.to("#{id_}",{{opacity:0,duration:.35}},{b - .35:.2f});')
def entra(sel, t, desde="y:30"):
    prop = desde.split(":")[0]; fin = 1 if prop == "scale" else 0
    T(f'tl.fromTo("{sel}",{{opacity:0,{desde}}},{{opacity:1,{prop}:{fin},duration:.45,ease:"power3.out"}},{t:.2f});')
def resaltar(id_, t, b):
    T(f'tl.fromTo("#{id_}",{{opacity:0,scale:1.15}},{{opacity:1,scale:1,duration:.3}},{t:.2f});tl.to("#{id_}",{{opacity:0,duration:.25}},{b:.2f});')
def zoom(sel, t, b, s, ox, oy):
    T(f'tl.to("{sel}",{{scale:{s},transformOrigin:"{ox}px {oy}px",duration:.7,ease:"power2.inOut"}},{t:.2f});'
      f'tl.to("{sel}",{{scale:1,duration:.6,ease:"power2.inOut"}},{b:.2f});')
def paso(n, t):
    T(f'tl.to("#pasos",{{opacity:1,duration:.3}},{t:.2f});')
    for k in (1, 2, 3):
        T(f'tl.set("#pz{k}",{{className:"pz{" on" if k == n else ""}"}},{t:.2f});')

# ===== A · intro (0 - 27.9) =====
escena("A", 0, 27.95)
entra("#a-tit", .3)
for i, t in enumerate((8.74, 9.8, 10.9)): entra(f"#a-f{i}", t, "x:-40")
for i, t in enumerate((11.62, 14.2, 15.26, 16.94)): entra(f"#a-r{i}", t, "x:-30")
entra("#a-chat", 18.78); entra("#a-c0", 21.1, "scale:.8"); entra("#a-c1", 22.75, "scale:.8")
A = f"""<div class="esc" id="A">
 <div id="a-tit" style="position:absolute;left:150px;top:150px"><div class="over">Clase 1 · Estudio de edición</div>
  <div class="tit" style="margin-top:14px">Conectá tu Claude<br>al <em>Estudio</em></div></div>
 <div style="position:absolute;left:150px;top:520px;display:flex;align-items:center;gap:26px;font-size:40px;font-weight:800">
  <span id="a-f0" class="chip">📱 Vos grabás</span><span style="color:{AC}">→</span><span id="a-f1" class="chip">🤖 Claude edita</span>
  <span style="color:{AC}">→</span><span id="a-f2" class="chip">🎬 Video listo</span></div>
 <div class="card" style="left:1180px;top:150px;width:600px;padding:40px 44px">
  <div class="over" style="margin-bottom:10px">Lo hace solo</div>
  <div class="row" id="a-r0"><span class="ok">✓</span>Corta repeticiones y pausas</div>
  <div class="row" id="a-r1"><span class="ok">✓</span>Subtítulos</div>
  <div class="row" id="a-r2"><span class="ok">✓</span>Música</div>
  <div class="row" id="a-r3"><span class="ok">✓</span>Imágenes y animaciones</div></div>
 <div id="a-chat" class="card" style="left:150px;top:680px;padding:24px 34px;font-size:34px">💬 Vos solo decís: <b style="color:{AC2}">"más música"</b>, <b style="color:{AC2}">"sacá esa parte"</b></div>
 <div style="position:absolute;left:1180px;top:700px;display:flex;gap:20px"><span id="a-c0" class="chip">Sin saber edición</span><span id="a-c1" class="chip">Sin programar</span></div>
</div>"""

# ===== B · que necesitas (28.2 - 68.3) =====
escena("B", 28.2, 68.35)
entra("#b-tit", 28.4)
cards = [("1", "Claude Pro", "USD 20 por mes · lo pagás vos", 31.5, "💳"), ("2", "Tu computadora", "8 GB de memoria · 10 GB libres<br><span style='color:#9a9286'>o un servidor propio</span>", 40.2, "💻"),
         ("3", "Tu carpeta del Estudio", "Adentro está tu llave personal 🔒", 52.85, "📁"), ("4", "APIMART (opcional)", "Solo para la edición completa<br>imágenes y música con IA", 59.1, "✨")]
B = f"""<div class="esc" id="B"><div id="b-tit" style="position:absolute;left:150px;top:120px"><div class="over">Antes de arrancar</div>
 <div class="tit" style="font-size:72px;margin-top:10px">Necesitás <em>4 cosas</em></div></div>"""
for i, (n, t1, t2, t, ic) in enumerate(cards):
    x, y = 150 + (i % 2) * 830, 330 + (i // 2) * 300
    B += (f'<div class="card" id="b-c{i}" style="left:{x}px;top:{y}px;width:780px;height:250px;padding:36px 40px;display:flex;gap:30px">'
          f'<div class="ico" style="width:90px;height:90px;font-size:50px;background:rgba(217,164,65,.15)">{ic}</div><div>'
          f'<div style="font-size:24px;color:{AC};font-weight:800;letter-spacing:.2em">{n}</div><div style="font-size:46px;font-weight:900;margin:4px 0 10px">{t1}</div>'
          f'<div style="font-size:30px;line-height:1.35;color:{TX}">{t2}</div></div></div>')
    entra(f"#b-c{i}", t, "scale:.9")
B += "</div>"
T('tl.to("#b-c1",{boxShadow:"0 0 70px rgba(242,200,121,.55)",duration:.4,yoyo:true,repeat:1},48.8);')

# ===== C · paso 1 (68.3 - 84.3) =====
paso(1, 68.6); escena("C", 68.35, 84.35)
C = f"""<div class="esc" id="C"><div id="c-zoom" style="position:absolute;inset:0">
 <div class="win" id="c-web" style="left:260px;top:140px;width:1400px;height:800px">
  <div class="bar"><span class="dot"></span><span class="dot"></span><span class="dot"></span>
   <span style="margin-left:24px;background:#1b1b1f;padding:8px 26px;border-radius:10px;width:700px">🔒 claude.com/download</span></div>
  <div style="padding:110px;text-align:center"><div style="font-size:70px;font-weight:900">Claude para tu computadora</div>
   <div style="font-size:30px;color:#9a9aa5;margin:20px 0 60px">Windows · Mac</div>
   <span class="btn" id="c-btn">⬇ Descargar para Windows</span>
   <div id="c-dl" style="margin-top:60px;font-size:28px;opacity:0">📦 Claude-Setup.exe · instalando… <span id="c-pg" style="display:inline-block;width:0;height:12px;background:{AC};border-radius:6px;vertical-align:middle"></span></div></div></div>
 <div class="win" id="c-app" style="left:260px;top:140px;width:1400px;height:800px;opacity:0">
  <div class="bar"><span class="dot"></span><span class="dot"></span><span class="dot"></span><span style="margin-left:20px">Claude</span>
   <span style="margin-left:auto;font-size:20px" class="chip">Pro ✓</span></div>
  <div style="display:flex;height:748px"><div style="width:300px;background:#151518;padding:30px 24px;font-size:26px;color:#a9a9b3">
   <div id="c-tabs" style="display:flex;gap:8px;background:#26262c;border-radius:12px;padding:6px">
    <span style="flex:1;text-align:center;padding:12px;border-radius:9px">Chat</span>
    <span id="c-code" style="flex:1;text-align:center;padding:12px;border-radius:9px">Code</span></div>
   <div style="margin-top:40px">Conversaciones</div></div>
   <div style="flex:1;display:flex;align-items:center;justify-content:center;font-size:48px;font-weight:800;color:#c9c9d1">¿En qué te ayudo hoy?</div></div></div>
 <div class="hl" id="c-hl" style="left:438px;top:204px;width:140px;height:62px"></div>
</div>
 <div id="c-note" class="card" style="left:1180px;top:880px;padding:18px 30px;font-size:30px;opacity:0;z-index:35">Code = Claude trabaja con <b style="color:{AC2}">los archivos de tu compu</b></div></div>"""
entra("#c-web", 68.4, "scale:.96")
click(960, 660, 70.3)
T(f'tl.to("#c-dl",{{opacity:1,duration:.3}},70.6);tl.fromTo("#c-pg",{{width:0}},{{width:260,duration:2.2,ease:"none"}},70.7);')
T('tl.to("#c-web",{opacity:0,duration:.35},73.3);tl.fromTo("#c-app",{opacity:0,scale:.96},{opacity:1,scale:1,duration:.45},73.4);')
mover(510, 235, 76.3, .9)
zoom("#c-zoom", 76.0, 82.6, 2.0, 500, 240)
T('tl.to("#c-code",{backgroundColor:"%s",color:"%s",duration:.25},77.6);' % (AC, NEG))
resaltar("c-hl", 77.6, 82.4); click(510, 235, 77.6)
entra("#c-note", 78.8)

# ===== D · paso 2 (84.3 - 101.3) =====
paso(2, 84.5); escena("D", 84.35, 101.35)
D_ = f"""<div class="esc" id="D"><div id="d-zoom" style="position:absolute;inset:0">
 <div class="win" style="left:260px;top:140px;width:1400px;height:800px">
  <div class="bar"><span class="dot"></span><span class="dot"></span><span class="dot"></span><span style="margin-left:20px">📁 Descargas</span>
   <span id="d-ruta" style="margin-left:30px;color:{AC2};opacity:0">→ 📁 Documentos</span></div>
  <div style="display:flex;height:748px"><div style="width:300px;background:#151518;padding:30px;font-size:28px;color:#a9a9b3;line-height:2.1">
    ⬇ Descargas<br><span id="d-docs">📄 Documentos</span><br>🖼 Imágenes</div>
   <div style="flex:1;padding:40px;position:relative">
    <div class="file" id="d-zip"><span class="ico" style="background:#3b3420">🗜</span>EstudioEdicion-TuNombre.zip</div>
    <div id="d-menu" class="card" style="position:absolute;left:420px;top:90px;width:360px;padding:14px;font-size:28px;opacity:0;border-radius:14px">
     <div style="padding:12px 16px">Abrir</div><div id="d-ext" style="padding:12px 16px;border-radius:10px">Extraer todo…</div><div style="padding:12px 16px">Copiar</div></div>
    <div class="file" id="d-dir" style="opacity:0;margin-top:20px"><span class="ico" style="background:#3b3420">📁</span><b>EstudioEdicion</b></div>
    <div id="d-dentro" style="opacity:0;position:absolute;left:40px;top:40px;right:40px">
     <div style="font-size:26px;color:{AC};font-weight:800;letter-spacing:.2em;margin-bottom:16px">DENTRO DE ESTUDIOEDICION</div>
     <div class="file" id="d-mcp" style="border:2px solid transparent"><span class="ico" style="background:#3b2a20">🔑</span>.mcp.json <span style="color:#9a9286;font-size:24px">· tu llave personal</span></div>
     <div class="file"><span class="ico" style="background:#20283b">📝</span>CLAUDE.md</div>
     <div class="file"><span class="ico" style="background:#20283b">📄</span>LEEME.txt</div></div></div></div></div>
</div>
 <div id="d-no" class="card" style="left:1060px;top:860px;padding:20px 34px;font-size:32px;opacity:0;border-color:#b2453a;z-index:35">🔒 Es solo tuya: <b style="color:#ff8c7a">no la compartas</b></div></div>"""
entra("#D .win", 84.5, "scale:.96")
click(720, 330, 85.5)
T('tl.to("#d-menu",{opacity:1,duration:.2},85.6);')
click(800, 488, 86.6)
T('tl.to("#d-ext",{backgroundColor:"rgba(217,164,65,.3)",duration:.15},86.5);tl.to("#d-menu",{opacity:0,duration:.2},86.9);')
entra("#d-dir", 88.5, "scale:.8")
click(720, 430, 90.25)
T('tl.to("#d-dir",{x:-380,y:-40,scale:.6,opacity:.4,duration:.9,ease:"power2.inOut"},91.2);')
mover(430, 335, 91.2, .9)
T(f'tl.to("#d-docs",{{color:"{AC2}",duration:.2}},92.1);tl.to("#d-ruta",{{opacity:1,duration:.3}},92.7);'
  'tl.to(["#d-zip","#d-dir"],{opacity:0,duration:.3},93.6);tl.to("#d-dentro",{opacity:1,duration:.4},93.9);')
T(f'tl.to("#d-mcp",{{borderColor:"{AC2}",boxShadow:"0 0 30px rgba(242,200,121,.6)",duration:.3}},95.2);')
zoom("#d-zoom", 95.0, 99.9, 1.6, 700, 330)
entra("#d-no", 97.8)

# ===== E · paso 3 (101.3 - 123.0) =====
paso(3, 101.5); escena("E", 101.35, 123.1)
E = f"""<div class="esc" id="E"><div id="e-zoom" style="position:absolute;inset:0">
 <div class="win" style="left:260px;top:140px;width:1400px;height:800px">
  <div class="bar"><span class="dot"></span><span class="dot"></span><span class="dot"></span><span style="margin-left:20px">Claude · Code</span>
   <span id="e-carp" style="margin-left:30px;color:{AC2};opacity:0">📁 EstudioEdicion</span></div>
  <div style="display:flex;height:748px"><div style="width:300px;background:#151518;padding:30px 24px;font-size:26px;color:#a9a9b3">
    <div style="display:flex;gap:8px;background:#26262c;border-radius:12px;padding:6px"><span style="flex:1;text-align:center;padding:12px">Chat</span>
    <span id="e-code" style="flex:1;text-align:center;padding:12px;border-radius:9px">Code</span></div></div>
   <div style="flex:1;position:relative">
    <div id="e-elegir" style="position:absolute;left:0;right:0;top:250px;text-align:center"><span class="btn" style="background:#2e2e35;color:{TX}">📁 Elegir carpeta</span></div>
    <div id="e-lista" class="card" style="position:absolute;left:250px;top:150px;width:560px;padding:20px;font-size:30px;opacity:0;border-radius:16px">
     <div style="padding:12px;color:#9a9aa5">📁 Documentos</div><div id="e-est" style="padding:12px 14px;border-radius:10px">📁 EstudioEdicion</div><div style="padding:12px;color:#9a9aa5">📁 Fotos</div></div>
    <div id="e-dlg" class="card" style="position:absolute;left:150px;top:140px;width:800px;padding:40px;opacity:0;z-index:5">
     <div style="font-size:26px;color:{AC};font-weight:800;letter-spacing:.15em">SERVIDOR NUEVO EN ESTA CARPETA</div>
     <div style="font-size:40px;font-weight:900;margin:14px 0 30px">¿Usar el servidor <span style="color:{AC2}">"estudio"</span>?</div>
     <span class="btn" id="e-si">Sí, usar</span><span style="margin-left:24px;font-size:28px;color:#9a9aa5">No</span></div>
    <div id="e-chat" style="position:absolute;left:50px;right:50px;top:40px;opacity:0;font-size:30px;line-height:1.5">
     <div id="e-yo" style="text-align:right;opacity:0"><span style="background:#33333b;padding:14px 26px;border-radius:20px;display:inline-block">hola</span></div>
     <div id="e-r0" style="opacity:0;margin-top:30px">Hola 👋 <b>Tu acceso al Estudio está activo</b> ✅</div>
     <div id="e-r1" style="opacity:0;margin-top:14px">Novedad: ya podés editar con la <b style="color:{AC2}">básica</b> y dos estilos <b style="color:{AC2}">completos</b>.</div>
     <div id="e-r2" style="opacity:0;margin-top:14px">El motor de edición todavía no está instalado. <b>¿Arrancamos con la instalación?</b></div></div>
    <div style="position:absolute;left:40px;right:40px;bottom:36px;height:84px;border-radius:18px;background:#26262c;display:flex;align-items:center;padding:0 30px;font-size:32px;color:#d9d9e0">
     <span id="e-tipeo"></span><span id="e-car" style="color:{AC2}">|</span></div></div></div></div>
 <div class="hl" id="e-hl" style="left:438px;top:204px;width:140px;height:62px"></div></div></div>"""
entra("#E .win", 101.5, "scale:.96")
click(510, 235, 103.6)
T(f'tl.to("#e-code",{{backgroundColor:"{AC}",color:"{NEG}",duration:.2}},103.6);')
resaltar("e-hl", 103.5, 104.8)
click(1110, 457, 105.3)
T('tl.to("#e-lista",{opacity:1,duration:.25},105.5);')
click(830, 395, 106.6)
T(f'tl.to("#e-est",{{backgroundColor:"rgba(217,164,65,.35)",duration:.15}},106.5);tl.to(["#e-lista","#e-elegir"],{{opacity:0,duration:.25}},107.1);'
  'tl.to("#e-carp",{opacity:1,duration:.3},107.2);')
entra("#e-dlg", 108.2, "scale:.92")
zoom("#e-zoom", 108.4, 113.3, 1.35, 1000, 450)
click(705, 470, 112.7)
T('tl.to("#e-dlg",{opacity:0,duration:.25},113.1);tl.to("#e-chat",{opacity:1,duration:.2},113.3);')
mover(1000, 860, 115.0, .8)
T('const o={n:0};tl.to(o,{n:4,duration:.7,ease:"none",onUpdate:()=>{document.querySelector("#e-tipeo").textContent="hola".slice(0,Math.round(o.n))}},116.2);')
T('tl.to("#e-tipeo",{opacity:0,duration:.1},117.4);tl.to("#e-yo",{opacity:1,duration:.25},117.4);')
for i, t in enumerate((118.6, 119.9, 121.0)): entra(f"#e-r{i}", t, "y:14")

# ===== F · cierre (123 - 126.5) =====
escena("F", 122.9, DUR + .4)
F = f"""<div class="esc" id="F"><div style="position:absolute;left:0;right:0;top:330px;text-align:center">
 <div class="over">Listo ✅</div><div class="tit" style="margin-top:16px">Tu Claude ya está <em>conectado</em></div>
 <div style="margin-top:50px"><span class="chip">Próxima clase · la instalación</span></div></div></div>"""
T('tl.to("#pasos",{opacity:0,duration:.3},122.9);')
T('tl.to("#cursor",{opacity:1,duration:.3},68.6);tl.to("#cursor",{opacity:0,duration:.3},122.6);tl.set("#cursor",{x:960,y:600},0);')

rips = "".join(f'<div class="ripple" id="rp{i}" style="left:{x}px;top:{y}px"></div>' for i, (x, y) in enumerate(ripxy, 1))
html_ = f"""<!doctype html><html><head><meta charset="utf-8">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;700;800;900&family=Montserrat:wght@800&family=Playfair+Display:ital,wght@0,700;1,700&display=block">
<script src="https://cdn.jsdelivr.net/npm/gsap@3.12.5/dist/gsap.min.js"></script><style>{CSS}</style></head><body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{DUR}" data-width="1920" data-height="1080">
<audio id="voz" src="assets/voz.wav" data-start="0" data-duration="{DUR}" data-volume="1"></audio>
{A}{B}{C}{D_}{E}{F}
<div id="pasos"><span class="pz" id="pz1">PASO 1</span><span class="pz" id="pz2">PASO 2</span><span class="pz" id="pz3">PASO 3</span></div>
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

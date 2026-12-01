"""Clase 4 del tutorial: 'Tu video terminado'. Recorrido animado sincronizado con la voz de Alex (guion_clase4.md).
Uso (VPS): python armar_clase3.py <carpeta_con_voz.wav_y_palabras.json>  -> arma <carpeta>/proy (HyperFrames)"""
import html, json, os, re, shutil, sys, unicodedata

D = sys.argv[1]; P = os.path.join(D, "proy"); os.makedirs(os.path.join(P, "assets"), exist_ok=True)
shutil.copy(os.path.join(D, "voz.wav"), os.path.join(P, "assets", "voz.wav"))
W = json.load(open(os.path.join(D, "palabras.json"), encoding="utf-8"))
DUR = round(W[-1][2] + 3.0, 2)
AC, AC2, NEG, TX, VERDE = "#D9A441", "#F2C879", "#0B0B0D", "#EDE6D8", "#5BC88A"
FIX = {"cloud": "Claude", "apimar": "APIMART", "apimart": "APIMART", "clod": "Claude", "edítalo": "editalo", "editálo": "editalo", "mirálo": "Miralo", "arrastrálo": "Arrastralo",
       "appymart": "APIMART", "appymart.ai": "apimart.ai", "appy": "APIMART", "mart": "", "hablas": "hablás", "usa": "usá",
       "crea": "creá", "carga": "Cargá", "entra": "Entrá", "copia": "copiá", "decirle": "decile", "neon": "neón", "estudio": "Estudio",
       "5": "cinco"}
TARDE = {"cambia": ("cambiá", 60)}   # palabras que solo se corrigen despues de cierto segundo (antes son correctas)
CLAVE = ("claude", "vertical", "frente", "ruido", "ojos", "cortes", "repetí", "última", "original", "editalo", "básica",
         "solo", "corte", "aprobado", "minutos", "precio", "dejala", "terminado")

def norm(s):
    s = unicodedata.normalize("NFD", s.lower()); s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    s = re.sub(r"[^a-z0-9]", "", s)
    return {"1": "uno", "2": "dos", "3": "tres", "4": "cuatro"}.get(s, s)

def fx(w):
    core = re.sub(r"[.,:;!?]+$", "", w); tail = w[len(core):]
    return FIX.get(core.lower(), core) + tail

def t(palabra, desde=0.0):
    """inicio de la primera palabra que coincide (sin tildes), despues de 'desde'"""
    p = norm(palabra)
    for w, a, _ in W:
        if a >= desde and norm(w) == p: return a
    raise SystemExit(f"no encontre '{palabra}' despues de {desde}")

# ---------- subtitulos ----------
chunks, cur = [], []
for w, a, b in W:
    k = re.sub(r"[.,:;!?]+$", "", w).lower()
    cur.append(((TARDE[k][0] + w[len(k):]) if k in TARDE and a > TARDE[k][1] else fx(w), a, b))
    if len(cur) >= 6 or re.search(r"[.,:?!]$", w): chunks.append(cur); cur = []
if cur: chunks.append(cur)
subs, sjs = [], []
for i, ch in enumerate(chunks):
    a = ch[0][1]; fin = min((chunks[i + 1][0][1] if i + 1 < len(chunks) else ch[-1][2] + .4), ch[-1][2] + .6)
    sp = "".join(f'<span id="s{i}_{j}" style="color:{AC2 if norm(w) in {norm(c) for c in CLAVE} else TX}">{html.escape(w)}</span> '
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
.tit2{{font-family:'Playfair Display';font-weight:700;font-size:68px;line-height:1.1}} .tit2 em{{color:{AC2}}}
.sub{{position:absolute;left:0;right:0;bottom:40px;text-align:center;font-weight:800;font-size:46px;opacity:0;
  text-shadow:0 3px 16px rgba(0,0,0,.9);padding:0 160px;z-index:60}}
.card{{position:absolute;border-radius:28px;background:linear-gradient(160deg,rgba(38,30,20,.95),rgba(14,12,10,.97));
  border:1.5px solid rgba(217,164,65,.45);box-shadow:0 0 50px rgba(217,164,65,.15),0 30px 70px rgba(0,0,0,.6)}}
.regla{{position:absolute;left:860px;width:880px;height:138px;padding:0 36px;display:flex;align-items:center;gap:30px;opacity:0}}
.regla .n{{width:70px;height:70px;border-radius:50%;background:{AC};color:{NEG};font-weight:900;font-size:36px;display:flex;align-items:center;justify-content:center;flex:none}}
.regla b{{display:block;font-size:40px}} .regla span{{font-size:26px;color:#a9a9b3}}
.win{{position:absolute;border-radius:18px;background:#1b1b1f;border:1px solid #33333a;box-shadow:0 40px 100px rgba(0,0,0,.7);overflow:hidden}}
.bar{{height:52px;background:#26262c;display:flex;align-items:center;gap:10px;padding:0 20px;font-size:22px;color:#a9a9b3}}
.dot{{width:14px;height:14px;border-radius:50%;background:#55555e}}
.chip{{display:inline-block;padding:12px 26px;border-radius:40px;border:2px solid {AC};color:{AC2};font-weight:800;font-size:28px;background:rgba(11,11,13,.9)}}
.ok{{width:46px;height:46px;border-radius:50%;background:{AC};color:{NEG};display:inline-flex;align-items:center;justify-content:center;font-weight:900;font-size:26px}}
.pend{{width:46px;height:46px;border-radius:50%;border:3px solid #4a4a52;display:inline-flex}}
.it{{display:flex;align-items:center;gap:22px;font-size:36px;font-weight:700;margin:24px 0;color:#8a8a93}}
.msg{{font-size:31px;line-height:1.5;opacity:0}}
.yo{{text-align:right;opacity:0;margin:22px 0}} .yo span{{background:#33333b;padding:14px 28px;border-radius:20px;display:inline-block;font-size:31px}}
.opt{{position:absolute;width:440px;height:150px;border-radius:20px;border:2px solid #3a3a42;background:#232328;padding:26px 30px;opacity:0}}
.opt b{{display:block;font-size:34px;margin-bottom:6px}} .opt span{{font-size:24px;color:#9a9aa5}}
.toma{{position:absolute;top:470px;width:420px;height:150px;border-radius:20px;background:#232328;border:2px solid #3a3a42;padding:24px 30px;opacity:0}}
.toma b{{display:block;font-size:30px;color:#a9a9b3;margin-bottom:10px}} .toma span{{font-size:28px}}
.tacha{{position:absolute;left:20px;right:20px;top:72px;height:6px;background:#E0605A;border-radius:3px;transform:scaleX(0);transform-origin:left}}
.via{{position:absolute;top:640px;width:400px;height:150px;border-radius:24px;display:flex;flex-direction:column;align-items:center;justify-content:center;opacity:0}}
.via b{{font-size:40px}} .via span{{font-size:24px;color:#a9a9b3;margin-top:6px}}
.paso{{position:absolute;top:420px;width:380px;height:230px;padding:30px;text-align:center;opacity:0}}
.paso .e{{font-size:64px}} .paso b{{display:block;font-size:36px;margin-top:14px}}
#cursor{{position:absolute;left:0;top:0;width:44px;height:44px;z-index:70;opacity:0;filter:drop-shadow(0 4px 8px rgba(0,0,0,.8))}}
.ripple{{position:absolute;width:90px;height:90px;margin:-45px 0 0 -45px;border-radius:50%;border:5px solid {AC2};z-index:69;opacity:0}}
#pasos{{position:absolute;top:22px;left:50%;transform:translateX(-50%);z-index:55;opacity:0;white-space:nowrap;
  background:rgba(11,11,13,.94);padding:10px 14px;border-radius:50px;box-shadow:0 10px 30px rgba(0,0,0,.6)}}
.pz{{display:inline-block;margin:0 6px;padding:9px 24px;border-radius:40px;font-weight:800;font-size:22px;letter-spacing:.12em;
  border:2px solid #3a3a40;color:#77777f}}
.pz.hecho{{border-color:#5a4a2a;color:{AC}}} .pz.on{{border-color:{AC};color:{NEG};background:{AC}}}
.hl{{position:absolute;border:5px solid {AC2};border-radius:22px;box-shadow:0 0 30px rgba(242,200,121,.7);opacity:0;z-index:30}}
.cel{{position:absolute;border-radius:46px;background:#141416;border:6px solid #2e2e34;box-shadow:0 40px 90px rgba(0,0,0,.7);overflow:hidden}}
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
    """ventana de Claude Code: barra + lateral + area principal (x 560..1660, y 202..940)"""
    return f"""<div class="win" id="{id_}" style="left:260px;top:150px;width:1400px;height:790px">
  <div class="bar"><span class="dot"></span><span class="dot"></span><span class="dot"></span><span style="margin-left:20px">{titulo}</span></div>
  <div style="display:flex;height:738px"><div style="width:300px;background:#151518;padding:30px 24px;font-size:26px;color:#a9a9b3">
    <div style="display:flex;gap:8px;background:#26262c;border-radius:12px;padding:6px"><span style="flex:1;text-align:center;padding:12px">Chat</span>
    <span style="flex:1;text-align:center;padding:12px;border-radius:9px;background:{AC};color:{NEG}">Code</span></div>
    <div style="margin-top:36px;color:{AC2}">📁 EstudioEdicion</div></div>
   <div style="flex:1;position:relative">{cuerpo}</div></div></div>"""
def caja(id_tipeo):
    return (f'<div style="position:absolute;left:40px;right:40px;bottom:36px;height:84px;border-radius:18px;background:#26262c;display:flex;'
            f'align-items:center;padding:0 30px;font-size:32px;color:#d9d9e0"><span id="{id_tipeo}"></span><span style="color:{AC2}">|</span></div>')


# anclas de cada escena (en orden)
tB0 = t("con", t("marca")) - .2
tC0 = t("al", t("subir")) - .2
tD0 = t("para", t("pasa", tC0)) - .2
tE0 = t("si", t("pantalla", tD0)) - .2
tF0 = t("y", t("parte", tE0)) - .2
tG0 = t("resumiendo", tF0) - .2

# ===== A · apertura =====
escena("A", 0, tB0)
A = f"""<div class="esc" id="A"><div id="a-tit" style="position:absolute;left:0;right:0;top:250px;text-align:center">
 <div class="over">Clase 4 · Estudio de edición</div><div class="tit" style="margin-top:16px">Tu video <em>terminado</em></div>
 <div style="margin-top:60px;display:flex;gap:30px;justify-content:center">
  <span class="chip" id="a-c0">🎬 Básica o completa</span><span class="chip" id="a-c1">✨ Imágenes con IA</span><span class="chip" id="a-c2">🎨 Tu marca</span></div></div></div>"""
entra("#a-tit", .2)
entra("#a-c0", t("basica") - .1, "y:20"); entra("#a-c1", t("completa") - .1, "y:20"); entra("#a-c2", t("marca") - .3, "y:20")
T(f'tl.to("#pasos",{{opacity:1,duration:.3}},{tB0:.2f});')

# ===== B · video terminado (basica) =====
tTi, tSu, tMu, tBa = t("titulo", tB0), t("subtitulos", tB0), t("musica", tB0), t("baja", tB0)
tTu, tDe, tCa, tLi = t("tuya", tB0), t("derechos", tB0), t("carpeta", tB0), t("subir", tB0)
barras = "".join(f'<div class="bw" style="height:{20 + (i * 37) % 50}px"></div>' for i in range(18))
B = f"""<div class="esc" id="B">
 <div class="cel" id="b-cel" style="left:240px;top:150px;width:400px;height:720px">
  <svg viewBox="0 0 400 720" style="position:absolute;inset:0"><circle cx="200" cy="330" r="90" fill="#3a3a42"/><path d="M60 720 C60 540 340 540 340 720Z" fill="#3a3a42"/></svg>
  <div id="b-ti" style="position:absolute;top:70px;left:20px;right:20px;text-align:center;opacity:0">
   <div style="font-size:18px;letter-spacing:.2em;color:#fff">CÓMO HACER</div><div style="font-size:40px;font-weight:900;color:{AC2}">TU PRIMER REEL</div></div>
  <div id="b-su" style="position:absolute;top:470px;left:0;right:0;text-align:center;font-size:40px;font-weight:900;opacity:0;text-shadow:0 3px 10px #000">
   <span>grabá</span> <span style="color:{AC2}" id="b-sw">sin</span> <span>cortar</span></div>
  <div id="b-mu" style="position:absolute;left:30px;right:30px;bottom:40px;height:80px;display:flex;align-items:flex-end;gap:6px;opacity:0">{barras}</div></div>
 <div class="card" id="b-k0" style="left:780px;top:200px;width:900px;padding:26px 36px;font-size:36px;font-weight:800;opacity:0">🏷️ Título en los primeros segundos</div>
 <div class="card" id="b-k1" style="left:780px;top:330px;width:900px;padding:26px 36px;font-size:36px;font-weight:800;opacity:0">💬 Subtítulos palabra por palabra</div>
 <div class="card" id="b-k2" style="left:780px;top:460px;width:900px;padding:26px 36px;font-size:36px;font-weight:800;opacity:0">🎵 Música que baja cuando hablás</div>
 <div style="position:absolute;left:780px;top:600px;display:flex;gap:20px">
  <span class="chip" id="b-c0" style="opacity:0">✅ Tu música o una libre</span><span class="chip" id="b-c1" style="opacity:0;border-color:#E0605A;color:#F08A84">🚫 Nunca con derechos</span></div>
 <div class="card" id="b-f" style="left:780px;top:720px;width:900px;padding:24px 36px;font-size:34px;font-weight:800;opacity:0">📂 tu carpeta → <span style="color:{AC2}">final.mp4</span> <span class="chip" id="b-ls" style="margin-left:20px;opacity:0;font-size:24px">Listo para subir</span></div></div>"""
CSS += f".bw{{flex:1;background:{AC};border-radius:3px}}"
escena("B", tB0, tC0)
entra("#b-cel", tB0, "scale:.9")
entra("#b-ti", tTi, "y:-20"); entra("#b-k0", tTi - .1, "x:40")
entra("#b-su", tSu, "y:20"); entra("#b-k1", tSu - .1, "x:40")
T(f'tl.fromTo("#b-sw",{{scale:1}},{{scale:1.25,duration:.25,yoyo:true,repeat:3,immediateRender:false}},{tSu + .5:.2f});')
entra("#b-mu", tMu, "y:20"); entra("#b-k2", tMu - .1, "x:40")
T(f'tl.to("#b-mu",{{scaleY:.4,transformOrigin:"50% 100%",duration:.5}},{tBa:.2f});')
entra("#b-c0", tTu - .1, "y:16"); entra("#b-c1", tDe - .3, "y:16")
entra("#b-f", tCa - .1, "y:20"); entra("#b-ls", tLi - .2, "scale:.8")

# ===== C · basica o completa + estilos =====
tCb, tCc = t("basica", tC0), t("completa", tC0)
tNe, tPa, tEx = t("neon", tC0), t("paneles", tC0), t("explicador", tC0)
tGr, tCe, tTo = t("gratis", tC0), t("centavos", tC0), t("tope", tC0)
C = f"""<div class="esc" id="C">
 <div class="card" id="c-b" style="left:300px;top:130px;width:620px;height:230px;padding:30px 40px;opacity:0">
  <div style="font-size:44px;font-weight:900">✂️ BÁSICA</div><div style="font-size:28px;color:#a9a9b3;margin-top:10px">corte + subtítulos + música</div>
  <div class="chip" style="margin-top:18px;font-size:24px">Sin costo extra</div></div>
 <div class="card" id="c-c" style="left:1000px;top:130px;width:620px;height:230px;padding:30px 40px;opacity:0">
  <div style="font-size:44px;font-weight:900">✨ COMPLETA</div><div style="font-size:28px;color:#a9a9b3;margin-top:10px">+ animaciones · imágenes y música con IA</div></div>
 <div class="card" id="c-e0" style="left:200px;top:430px;width:480px;height:260px;padding:30px;text-align:center;opacity:0">
  <div style="font-size:60px">💡</div><div style="font-size:36px;font-weight:900;margin-top:10px">Tarjetas neón</div><div style="font-size:24px;color:#a9a9b3;margin-top:8px">usa APIMART</div></div>
 <div class="card" id="c-e1" style="left:720px;top:430px;width:480px;height:260px;padding:30px;text-align:center;opacity:0">
  <div style="font-size:60px">🧩</div><div style="font-size:36px;font-weight:900;margin-top:10px">Paneles animados</div><div style="font-size:24px;color:#a9a9b3;margin-top:8px">usa APIMART</div></div>
 <div class="card" id="c-e2" style="left:1240px;top:430px;width:480px;height:260px;padding:30px;text-align:center;opacity:0;background:linear-gradient(160deg,#f3ead9,#e6dbc6);color:#1d1a16">
  <div style="font-size:60px">📱</div><div style="font-size:36px;font-weight:900;margin-top:10px">Explicador claro</div><div style="font-size:24px;color:#6b6152;margin-top:8px">fondo crema</div></div>
 <div id="c-gr" style="position:absolute;left:1600px;top:400px;padding:10px 24px;border-radius:30px;background:{VERDE};color:{NEG};font-weight:900;font-size:30px;opacity:0;z-index:5">GRATIS</div>
 <div style="position:absolute;left:0;right:0;top:760px;text-align:center;display:flex;gap:30px;justify-content:center">
  <span class="chip" id="c-ce" style="opacity:0">💵 Unos centavos de dólar por video</span><span class="chip" id="c-to" style="opacity:0">🛑 Tope de gasto: nunca se pasa</span></div></div>"""
escena("C", tC0, tD0)
entra("#c-b", tCb - .1, "y:20"); entra("#c-c", tCc - .1, "y:20")
T(f'tl.to("#c-b",{{borderColor:"{AC}",boxShadow:"0 0 50px rgba(217,164,65,.45)",duration:.3}},{t("costo", tC0):.2f});')
entra("#c-e0", tNe - .3, "y:30"); entra("#c-e1", tPa - .1, "y:30"); entra("#c-e2", tEx - .1, "y:30")
T(f'tl.fromTo("#c-gr",{{opacity:0,scale:.5}},{{opacity:1,scale:1,duration:.4,ease:"back.out(3)"}},{tGr - .2:.2f});')
entra("#c-ce", tCe - .3, "y:16"); entra("#c-to", tTo - .2, "y:16")

# ===== D · APIMART =====
tCu, tSa, tLl, tCo = t("cuenta", tD0), t("saldo", tD0), t("llaves", tD0), t("copia", tD0)
tGu, tPc = t("guarda", tD0), t("computadora", tD0)
pasosA = [("Creá tu cuenta", "apimart.ai", tCu), ("Cargá saldo", "con USD 5 alcanza", tSa), ("Entrá a API Keys", "la sección de llaves", tLl), ("Copiá tu llave", "", tCo)]
filasA = "".join(f'<div class="it" id="d-i{i}" style="opacity:0;color:{TX}"><span class="ok">{i + 1}</span><span>{a}<span style="font-size:24px;color:#8a8a93;font-weight:500;margin-left:14px">{b}</span></span></div>'
                 for i, (a, b, _) in enumerate(pasosA))
D_ = f"""<div class="esc" id="D">
 <div class="win" id="d-web" style="left:140px;top:150px;width:820px;height:640px">
  <div class="bar"><span class="dot"></span><span class="dot"></span><span class="dot"></span><span style="margin-left:20px;background:#1b1b1f;padding:6px 20px;border-radius:8px">🔒 apimart.ai</span></div>
  <div style="padding:30px 50px">{filasA}</div></div>
 <div class="win" id="d-cl" style="left:1020px;top:150px;width:760px;height:640px">
  <div class="bar"><span class="dot"></span><span class="dot"></span><span class="dot"></span><span style="margin-left:20px">Claude · Code</span></div>
  <div style="position:relative;height:588px"><div style="position:absolute;left:40px;right:40px;top:40px">
   <div class="yo" id="d-yo"><span>guardá mi llave de APIMART</span></div>
   <div class="msg" id="d-ok" style="font-size:30px">🔒 Guardada <b style="color:{AC2}">solo en tu computadora</b>.<br><span style="color:#8a8a93;font-size:26px">No se muestra en pantalla.</span></div></div>
   {caja("d-tipeo")}</div></div></div>"""
escena("D", tD0, tE0)
entra("#d-web", tD0, "scale:.97"); entra("#d-cl", tD0 + .3, "scale:.97")
for i, (_, _, tt) in enumerate(pasosA): entra(f"#d-i{i}", tt - .2, "x:-20")
tipear("#d-tipeo", "guardá mi llave de APIMART", tGu - .4, .8)
T(f'tl.set("#d-tipeo",{{opacity:0}},{tGu + .6:.2f});')
entra("#d-yo", tGu + .6, "y:10"); entra("#d-ok", tPc - .3, "y:10")

# ===== E · correcciones =====
tM, tT, tB, tR = t("musica", tE0), t("titulo", tE0), t("blanco", tE0), t("rehace", tE0)
E = f"""<div class="esc" id="E">
 {ventana("e-win", "Claude · Code", f'''
  <div style="position:absolute;left:50px;right:50px;top:40px">
   <div class="yo" id="e-m0"><span>más música</span></div>
   <div class="yo" id="e-m1"><span>cambiá el título</span></div>
   <div class="yo" id="e-m2"><span>los subtítulos en blanco</span></div>
   <div class="msg" id="e-ok" style="margin-top:30px;padding:24px 30px;border-radius:18px;background:rgba(91,200,138,.12);border:2px solid rgba(91,200,138,.5)">
    ✅ Listo: rehice <b style="color:{AC2}">solo esa parte</b>. Te dejo el video nuevo en la carpeta.</div></div>
  {caja("e-tipeo")}''')}</div>"""
escena("E", tE0, tF0)
entra("#e-win", tE0, "scale:.97")
entra("#e-m0", tM - .1, "y:10"); entra("#e-m1", tT - .3, "y:10"); entra("#e-m2", tB - .4, "y:10"); entra("#e-ok", tR - .1, "y:12")

# ===== F · tu marca =====
tAr = t("armemos", tF0)
campos = [("Nombre", "ALEX MORALES", t("nombre", tF0)), ("Frase final", "Seguime para más", t("frase", tF0)),
          ("Color", "", t("color", tF0)), ("Subtítulos", "blancos", t("subtitulos", tF0)),
          ("Música", "piano tranqui", t("musica", tF0)), ("Estilo", "Explicador claro", t("estilo", tF0))]
sw = "".join(f'<span style="display:inline-block;width:46px;height:46px;border-radius:12px;background:{c};margin-right:10px;vertical-align:middle"></span>' for c in ("#7B4FD6", "#9B6DF0", "#C9A2FF"))
filasF = "".join(f'<div id="f-c{i}" style="display:flex;align-items:center;height:76px;border-bottom:1px solid #2e2e34;opacity:0">'
                 f'<span style="width:230px;font-size:26px;color:#8a8a93;font-weight:700">{a}</span><span style="font-size:32px;font-weight:800">{b if a != "Color" else sw}</span></div>'
                 for i, (a, b, _) in enumerate(campos))
tGd, tId, tMe = t("guarda", tF0), t("identidad", tF0), t("menos", tF0)
mini = "".join(f'<div class="cel" style="position:relative;display:inline-block;width:150px;height:266px;margin:0 10px;border-width:4px;border-radius:22px">'
               f'<div style="position:absolute;left:12px;right:12px;bottom:40px;height:30px;border-radius:8px;background:#7B4FD6"></div></div>' for _ in range(3))
F = f"""<div class="esc" id="F">
 <div class="card" id="f-fi" style="left:180px;top:130px;width:860px;padding:30px 44px;opacity:0">
  <div class="over">🎨 Mi marca</div><div style="margin-top:14px">{filasF}</div>
  <div id="f-ok" style="margin-top:20px;display:inline-block;padding:12px 28px;border-radius:30px;background:{VERDE};color:{NEG};font-weight:900;font-size:28px;opacity:0">✓ Guardado</div></div>
 <div id="f-vid" style="position:absolute;left:1130px;top:200px;width:620px;text-align:center;opacity:0">{mini}
  <div style="margin-top:24px;font-size:32px;font-weight:800">Todos tus videos, <span style="color:#C9A2FF">tu identidad</span></div></div>
 <div class="card" id="f-no" style="left:1150px;top:640px;padding:22px 32px;font-size:28px;font-weight:700;opacity:0">📝 "menos música" → <span style="color:{AC2}">lo recuerda</span></div></div>"""
escena("F", tF0, tG0)
entra("#f-fi", tAr - .3, "x:-30")
for i, (_, _, tt) in enumerate(campos): entra(f"#f-c{i}", tt - .1, "x:-16")
T(f'tl.fromTo("#f-ok",{{opacity:0,scale:.6}},{{opacity:1,scale:1,duration:.35,ease:"back.out(3)"}},{tGd:.2f});')
entra("#f-vid", tId - .6, "y:30"); entra("#f-no", tMe - .3, "y:16")

# ===== G · resumen =====
tH0 = tG0
tH = [t("elegis", tG0), t("activas", tG0), t("corregis", tG0), t("armas", tG0)]
tPx = t("ultima", tG0)
pas = [("🎬", "Básica o completa"), ("🔑", "APIMART (si querés)"), ("💬", "Corregí con palabras"), ("🎨", "Tu marca, una vez")]
cards = "".join(f'<div class="card paso" id="h-p{i}" style="left:{140 + i * 420}px"><div class="e">{e}</div><b>{b}</b></div>' for i, (e, b) in enumerate(pas))
G = f"""<div class="esc" id="G">
 <div class="over" id="h-t" style="position:absolute;left:0;right:0;top:250px;text-align:center">Resumiendo</div>
 {cards}
 <div style="position:absolute;left:0;right:0;top:760px;text-align:center"><span class="chip" id="h-px" style="opacity:0">Última clase · si algo falla</span></div></div>"""
escena("G", tG0, DUR + .4)
entra("#h-t", tG0 + .1, "y:14")
for i, tt in enumerate(tH): entra(f"#h-p{i}", tt - .15, "y:30")
entra("#h-px", tPx - .2, "y:16")
T(f'tl.to("#pasos",{{opacity:0,duration:.3}},{tG0:.2f});')
H = ""
D_ = D_
rips = "".join(f'<div class="ripple" id="rp{i}" style="left:{x}px;top:{y}px"></div>' for i, (x, y) in enumerate(ripxy, 1))
pz = "".join(f'<span class="pz hecho">✓ PASO {k}</span>' for k in range(1, 6))
html_ = f"""<!doctype html><html><head><meta charset="utf-8">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;700;800;900&family=Montserrat:wght@800&family=Playfair+Display:ital,wght@0,700;1,700&display=block">
<script src="https://cdn.jsdelivr.net/npm/gsap@3.12.5/dist/gsap.min.js"></script><style>{CSS}</style></head><body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{DUR}" data-width="1920" data-height="1080">
<audio id="voz" src="assets/voz.wav" data-start="0" data-duration="{DUR}" data-volume="1"></audio>
{A}{B}{C}{D_}{E}{F}{G}{H}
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
print("ok", DUR, "s,", len(chunks), "subtitulos,", rip[0], "clicks")

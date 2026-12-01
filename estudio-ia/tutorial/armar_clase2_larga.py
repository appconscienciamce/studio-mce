"""Clase 2 (larga) del tutorial: 'La instalacion'. Recorrido animado sincronizado con la voz de Alex (guion_clase2_larga.md).
Uso (VPS): python armar_clase3.py <carpeta_con_voz.wav_y_palabras.json>  -> arma <carpeta>/proy (HyperFrames)"""
import html, json, os, re, shutil, sys, unicodedata

D = sys.argv[1]; P = os.path.join(D, "proy"); os.makedirs(os.path.join(P, "assets"), exist_ok=True)
shutil.copy(os.path.join(D, "voz.wav"), os.path.join(P, "assets", "voz.wav"))
W = json.load(open(os.path.join(D, "palabras.json"), encoding="utf-8"))
DUR = round(W[-1][2] + 3.0, 2)
AC, AC2, NEG, TX, VERDE = "#D9A441", "#F2C879", "#0B0B0D", "#EDE6D8", "#5BC88A"
FIX = {"cloud": "Claude", "apimar": "APIMART", "apimart": "APIMART", "clod": "Claude", "edítalo": "editalo", "editálo": "editalo", "mirálo": "Miralo", "arrastrálo": "Arrastralo",
       "appymart": "APIMART", "appymart.ai": "apimart.ai", "appy": "APIMART", "mart": "", "hablas": "hablás", "edítalo": "editalo",
       "crea": "creá", "carga": "Cargá", "entra": "Entrá", "copia": "copiá", "decirle": "decile", "neon": "neón", "estudio": "Estudio",
       "5": "cinco"}
TARDE = {}
FIX.update({"sabes": "sabés", "tipeas": "tipeás", "arreglas": "arregla", "queres": "querés", "contratas": "contratás", "guárdalos": "Guardalos", "haces": "hacés", "compu": "compu"})   # (reemplazo, desde, hasta): solo se corrige en ese tramo
FIX.update({"pruebas": "prueba a", "cerra": "cerrá", "conectas": "conectás", "grabas": "grabás", "hola": "hola"})
CLAVE = ("claude", "vertical", "frente", "ruido", "ojos", "cortes", "repetí", "última", "original", "editalo", "básica",
         "solo", "corte", "aprobado", "minutos", "precio", "dejala", "terminado")

def norm(s):
    s = unicodedata.normalize("NFD", s.lower()); s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    s = re.sub(r"[^a-z0-9]", "", s)
    return {"1": "uno", "2": "dos", "3": "tres", "4": "cuatro", "5": "cinco", "6": "seis", "10": "diez", "20": "veinte", "8gb": "ocho", "50gb": "cincuenta"}.get(s, s)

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
    cur.append(((TARDE[k][0] + w[len(k):]) if k in TARDE and TARDE[k][1] < a < TARDE[k][2] else fx(w), a, b))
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
tB0 = t("antes") - .2
tC0 = t("cuando", tB0) - .2
tD0 = t("despues", tC0) - .2
tE0 = t("ahora", tD0) - .2
tF0 = t("en", t("haciendo", tE0)) - .2
tG0 = t("todo", t("acepta", tF0)) - .2
tH0 = t("al", t("volver", tG0)) - .2
tI0 = t("todo", t("avisa", tH0)) - .2
tJ0 = t("listo", t("muevas", tI0)) - .2

def tarjetas(pref, items, top=330, w=480, gap=540, x0=180, h=280):
    return "".join(f'<div class="card paso" id="{pref}{i}" style="left:{x0 + i * gap}px;top:{top}px;width:{w}px;height:{h}px"><div class="e">{e}</div><b>{a}</b>'
                   f'<div style="font-size:26px;color:#a9a9b3;margin-top:12px">{b}</div></div>' for i, (e, a, b) in enumerate(items))

# ===== A =====
escena("A", 0, tB0)
A = f"""<div class="esc" id="A"><div id="a-tit" style="position:absolute;left:0;right:0;top:250px;text-align:center">
 <div class="over">Clase 2 · Estudio de edición</div><div class="tit" style="margin-top:16px">La <em>instalación</em></div>
 <div style="margin-top:60px;display:flex;gap:30px;justify-content:center">
  <span class="chip" id="a-c0">📦 Qué instala</span><span class="chip" id="a-c1">⏱️ Cuánto tarda</span><span class="chip" id="a-c2">⚠️ Los avisos</span></div></div></div>"""
entra("#a-tit", .2)
entra("#a-c0", t("instala") - .1, "y:20"); entra("#a-c1", t("tarda") - .1, "y:20"); entra("#a-c2", t("aviso") - .2, "y:20")
T(f'tl.to("#pasos",{{opacity:1,duration:.3}},{tB0:.2f});')

# ===== B · antes de empezar =====
reqs = [("💾", "10 GB libres", "en el disco", t("diez", tB0)), ("📶", "Buena conexión", "a internet", t("internet", tB0)), ("🔌", "Compu enchufada", "que no se apague", t("enchufada", tB0))]
B = f"""<div class="esc" id="B"><div class="over" style="position:absolute;left:0;right:0;top:200px;text-align:center">Antes de empezar</div>
 {tarjetas("b-k", [(e, a, b) for e, a, b, _ in reqs])}
 <div style="position:absolute;left:0;right:0;top:720px;text-align:center"><span class="chip" id="b-m" style="opacity:0">Que no se corte a la mitad</span></div></div>"""
escena("B", tB0, tC0)
for i, (*_, tt) in enumerate(reqs): entra(f"#b-k{i}", tt - .3, "y:30")
entra("#b-m", t("mitad", tB0) - .4, "y:16")

# ===== C · Claude ofrece =====
C = f"""<div class="esc" id="C">{ventana("c-win", "Claude · Code", f'''
  <div style="position:absolute;left:50px;right:50px;top:40px">
   <div class="yo" id="c-hola"><span>hola</span></div>
   <div class="msg" id="c-m" style="padding:24px 30px;border-radius:18px;background:rgba(217,164,65,.12);border:2px solid rgba(217,164,65,.5)">
    🛠 El <b style="color:{AC2}">motor de edición</b> todavía no está instalado en esta computadora.<br><b>¿Lo instalo ahora?</b></div>
   <div class="yo" id="c-si"><span>sí</span></div></div>
  {caja("c-tipeo")}''')}</div>"""
escena("C", tC0, tD0)
entra("#c-win", tC0, "scale:.97"); entra("#c-hola", t("hola", tC0) - .1, "y:10")
entra("#c-m", t("avisa", tC0) - .1, "y:12")
tipear("#c-tipeo", "sí", t("decile", tC0), .25)
T(f'tl.set("#c-tipeo",{{opacity:0}},{t("decile", tC0) + .5:.2f});'); entra("#c-si", t("decile", tC0) + .5, "y:10")

# ===== D · donde editar =====
tEl = t("elegi", tD0)
D_ = f"""<div class="esc" id="D">{ventana("d-win", "Claude · Code", f'''
  <div style="position:absolute;left:50px;right:50px;top:40px"><div class="msg" id="d-q" style="font-size:36px">¿Dónde vas a editar tus videos?</div></div>
  <div class="opt" id="d-o0" style="left:70px;top:200px"><b>💻 En esta computadora</b><span>Lo más simple · recomendado</span></div>
  <div class="opt" id="d-o1" style="left:560px;top:200px"><b>☁️ En un servidor</b><span>Si tu compu es lenta</span></div>''')}
 <div id="d-n" class="card" style="left:1000px;top:800px;padding:20px 30px;font-size:30px;opacity:0;z-index:35">🐢 Compu lenta o Mac Intel → <b style="color:{AC2}">servidor · clase 6</b></div></div>"""
escena("D", tD0, tE0)
entra("#d-win", tD0, "scale:.97"); entra("#d-q", tD0 + .2, "y:14")
entra("#d-o0", t("esta", tD0) - .1, "scale:.9"); entra("#d-o1", t("servidor", tD0) - .1, "scale:.9")
click(840, 507, tEl + .3)
T(f'tl.to("#d-o0",{{borderColor:"{AC}",backgroundColor:"rgba(217,164,65,.22)",duration:.2}},{tEl + .3:.2f});')
entra("#d-n", t("lenta", tD0) - .2, "y:16")

# ===== E · que instala =====
its = [("Python", "el lenguaje del motor", t("python", tE0)), ("Programa de video", "corta y une", t("programa", tE0)),
       ("Motor de edición", "subtítulos y música", t("motor", t("programa", tE0))), ("Transcriptor", "escucha cada palabra", t("transcriptor", tE0))]
fil = "".join(f'<div class="it" id="e-i{i}"><span class="pend" id="e-p{i}"></span><span class="ok" id="e-k{i}" style="display:none">✓</span>'
              f'<span>{a}<span style="font-size:24px;color:#77777f;font-weight:500;margin-left:16px">{b}</span></span></div>' for i, (a, b, _) in enumerate(its))
E = f"""<div class="esc" id="E">{ventana("e-win", "Claude · Code · instalando", f'''
  <div style="position:absolute;left:60px;right:60px;top:40px">
   <div style="font-size:26px;color:{AC};font-weight:800;letter-spacing:.2em">INSTALANDO EL ESTUDIO</div>
   <div style="margin:18px 0 10px;height:18px;border-radius:9px;background:#2c2c33;overflow:hidden"><div id="e-bar" style="height:100%;width:0;background:{AC}"></div></div>
   {fil}</div>''')}
 <div id="e-n" class="card" style="left:1080px;top:800px;padding:22px 32px;font-size:30px;font-weight:800;opacity:0;z-index:35">⌨️ Vos no escribís <span style="color:{AC2}">ningún comando</span></div></div>"""
escena("E", tE0, tF0)
entra("#e-win", tE0, "scale:.97")
T(f'tl.fromTo("#e-bar",{{width:"0%"}},{{width:"100%",duration:{its[-1][2] + 1.5 - tE0:.2f},ease:"none"}},{tE0 + .2:.2f});')
for i, (_, _, tt) in enumerate(its):
    T(f'tl.to("#e-i{i}",{{color:"{TX}",duration:.2}},{tt - .3:.2f});tl.set("#e-p{i}",{{display:"none"}},{tt + 1.2:.2f});tl.set("#e-k{i}",{{display:"inline-flex"}},{tt + 1.2:.2f});'
      f'tl.fromTo("#e-k{i}",{{scale:.4}},{{scale:1,duration:.3,ease:"back.out(3)"}},{tt + 1.2:.2f});')
entra("#e-n", t("comando", tE0) - .3, "x:30")

# ===== F · los avisos =====
tW, tM, tP = t("windows", tF0), t("mac", tF0), t("permiso", tF0)
F = f"""<div class="esc" id="F">
 <div class="over" style="position:absolute;left:0;right:0;top:150px;text-align:center">Los avisos que pueden aparecer</div>
 <div id="f-w" style="position:absolute;left:120px;top:260px;width:540px;padding:30px 34px;border-radius:16px;background:#1f3a5f;border:1px solid #3b6aa0;opacity:0">
  <div style="font-size:22px;color:#bcd3ee">🪟 Windows · Control de cuentas</div>
  <div style="font-size:30px;font-weight:800;margin:14px 0 24px;color:#fff">¿Permitir que esta aplicación haga cambios?</div>
  <span id="f-wsi" style="display:inline-block;width:200px;text-align:center;padding:14px;border-radius:10px;background:#4a90e2;color:#fff;font-weight:900;font-size:28px">Sí</span></div>
 <div id="f-m" style="position:absolute;left:690px;top:260px;width:540px;padding:30px 34px;border-radius:16px;background:#2b2b30;border:1px solid #4a4a52;opacity:0">
  <div style="font-size:22px;color:#c9c9d0">🍎 Mac · contraseña</div>
  <div style="font-size:30px;font-weight:800;margin:14px 0 18px;color:#fff">Contraseña de tu compu</div>
  <div style="height:60px;border-radius:10px;background:#1b1b1f;border:2px solid #5a5a62;display:flex;align-items:center;padding:0 20px;font-size:26px;color:#77777f">🔑 <span id="f-mt" style="margin-left:12px">no se ve nada al tipear</span></div></div>
 <div id="f-p" style="position:absolute;left:1260px;top:260px;width:540px;padding:30px 34px;border-radius:16px;background:#232328;border:2px solid {AC};opacity:0">
  <div style="font-size:22px;color:{AC2}">🤖 Claude</div>
  <div style="font-size:30px;font-weight:800;margin:14px 0 24px;color:#fff">¿Permitís que ejecute este comando?</div>
  <span id="f-psi" style="display:inline-block;width:200px;text-align:center;padding:14px;border-radius:10px;background:{AC};color:{NEG};font-weight:900;font-size:28px">Aceptar</span></div>
 <div style="position:absolute;left:0;right:0;top:720px;text-align:center"><span class="chip" id="f-n" style="opacity:0">✅ Es normal: decile que sí</span></div></div>"""
escena("F", tF0, tG0)
entra("#f-w", tW - .2, "y:30"); entra("#f-m", tM - .2, "y:30"); entra("#f-p", tP - .6, "y:30")
T(f'tl.to("#f-wsi",{{backgroundColor:"#7db4f0",duration:.15,yoyo:true,repeat:1}},{t("si", tW):.2f});')
T(f'tl.fromTo("#f-mt",{{opacity:1}},{{opacity:.3,duration:.4,yoyo:true,repeat:3,immediateRender:false}},{t("normal", tM) - .8:.2f});')
T(f'tl.to("#f-psi",{{backgroundColor:"{AC2}",duration:.15,yoyo:true,repeat:1}},{t("acepta", tF0):.2f});')
entra("#f-n", t("normal", tM) - .2, "y:16")

# ===== G · cuanto tarda =====
gs = [("⏱️", "5 a 20 minutos", "según tu internet", t("cinco", tG0)), ("1️⃣", "Una sola vez", "después ya no", t("sola", tG0)),
      ("🚫", "No cierres Claude", "ni apagues la compu", t("cierres", tG0)), ("☕", "Hacé otra cosa", "y volvé", t("otra", tG0))]
G = f"""<div class="esc" id="G">{tarjetas("g-k", [(e, a, b) for e, a, b, _ in gs], top=330, w=380, gap=420, x0=140, h=280)}</div>"""
escena("G", tG0, tH0)
for i, (*_, tt) in enumerate(gs): entra(f"#g-k{i}", tt - .3, "y:30")

# ===== H · chequeo =====
chk = [("Memoria", t("memoria", tH0)), ("Espacio", t("espacio", tH0)), ("Programa de video", t("programa", tH0)),
       ("Motor de edición", t("motor", tH0)), ("Transcriptor", t("transcriptor", tH0))]
lin = "".join(f'<div class="msg" id="h-l{i}" style="font-size:30px;margin:6px 0">✅ {c}</div>' for i, (c, _) in enumerate(chk))
tTL = t("todo", chk[-1][1])
H = f"""<div class="esc" id="H"><div id="h-zoom" style="position:absolute;inset:0">{ventana("h-win", "Claude · Code", f'''
  <div style="position:absolute;left:60px;right:60px;top:40px">
   <div class="msg" id="h-t" style="font-size:30px;color:#9a9aa5;margin-bottom:14px">🔎 Corriendo el chequeo final…</div>{lin}
   <div id="h-listo" style="opacity:0;margin-top:30px;display:inline-block;padding:22px 40px;border-radius:18px;background:{AC};color:{NEG};font-size:46px;font-weight:900">TODO LISTO PARA EDITAR ✅</div></div>''')}</div>
 <div id="h-n" class="card" style="left:1080px;top:820px;padding:20px 30px;font-size:28px;font-weight:800;opacity:0;z-index:35">🛠️ Si falta algo, lo arregla solo</div></div>"""
escena("H", tH0, tI0)
entra("#h-win", tH0, "scale:.97"); entra("#h-t", t("chequeo", tH0) - .3, "y:10")
for i, (_, tt) in enumerate(chk): entra(f"#h-l{i}", tt - .1, "x:-20")
T(f'tl.fromTo("#h-listo",{{opacity:0,scale:.7}},{{opacity:1,scale:1,duration:.45,ease:"back.out(2.5)"}},{tTL:.2f});')
entra("#h-n", t("falta", tH0) - .2, "x:30")

# ===== I · donde queda =====
I = f"""<div class="esc" id="I">
 <div class="card" id="i-c" style="left:560px;top:180px;width:800px;padding:40px 50px;opacity:0;font-size:34px;line-height:1.9">
  <div style="font-weight:900;font-size:40px">📁 EstudioEdicion</div>
  <div id="i-1" style="margin-left:50px;opacity:0">📁 proyectos <span style="color:#8a8a93;font-size:26px">· tus videos</span></div>
  <div id="i-2" style="margin-left:50px;opacity:0">🎨 mi-marca.json <span style="color:#8a8a93;font-size:26px">· tu marca</span></div>
  <div style="margin-left:50px;color:#8a8a93">⚙️ motor</div></div>
 <div style="position:absolute;left:0;right:0;top:720px;text-align:center"><span class="chip" id="i-n" style="opacity:0;border-color:#E0605A;color:#F08A84">🚫 No la borres ni la muevas</span></div></div>"""
escena("I", tI0, tJ0)
entra("#i-c", t("carpeta", tI0) - .3, "scale:.95"); entra("#i-1", t("proyectos", tI0) - .1, "x:-16"); entra("#i-2", t("marca", tI0) - .2, "x:-16")
entra("#i-n", t("borres", tI0) - .2, "y:16")

# ===== J · cierre =====
J_ = f"""<div class="esc" id="J"><div style="position:absolute;left:0;right:0;top:330px;text-align:center">
 <div class="over">Listo ✅</div><div class="tit" style="margin-top:16px">El motor ya está <em>instalado</em></div>
 <div style="margin-top:50px"><span class="chip" id="j-c" style="opacity:0">Próxima clase · tu primer video</span></div></div></div>"""
escena("J", tJ0, DUR + .4)
entra("#j-c", t("proxima", tJ0) - .2, "y:16")
T(f'tl.to("#pasos",{{opacity:0,duration:.3}},{tJ0:.2f});')
T(f'tl.set("#cursor",{{x:1000,y:700}},0);tl.to("#cursor",{{opacity:1,duration:.3}},{tD0 + .5:.2f});tl.to("#cursor",{{opacity:0,duration:.3}},{tE0 - .3:.2f});')
H_ = H

rips = "".join(f'<div class="ripple" id="rp{i}" style="left:{x}px;top:{y}px"></div>' for i, (x, y) in enumerate(ripxy, 1))
pz = "".join(f'<span class="pz {"hecho" if k < 4 else ("on" if k == 4 else "")}">{"✓ " if k < 4 else ""}PASO {k}</span>' for k in range(1, 6))
html_ = f"""<!doctype html><html><head><meta charset="utf-8">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;700;800;900&family=Montserrat:wght@800&family=Playfair+Display:ital,wght@0,700;1,700&display=block">
<script src="https://cdn.jsdelivr.net/npm/gsap@3.12.5/dist/gsap.min.js"></script><style>{CSS}</style></head><body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{DUR}" data-width="1920" data-height="1080">
<audio id="voz" src="assets/voz.wav" data-start="0" data-duration="{DUR}" data-volume="1"></audio>
{A}{B}{C}{D_}{E}{F}{G}{H}{I}{J_}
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

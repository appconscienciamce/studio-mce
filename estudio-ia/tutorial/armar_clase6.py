"""Clase 6 del tutorial: 'Tu propio servidor'. Recorrido animado sincronizado con la voz de Alex (guion_clase6.md).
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
tB0 = t("un", t("vos")) - .2
tC0 = t("te", t("traba", tB0 + 3)) - .2
tD0 = t("para", t("video", tC0 + 3)) - .2
tE0 = t("cuando", t("mes", tD0)) - .2
tF0 = t("despues", tE0) - .2
tG0 = t("para", t("chequeo", tF0)) - .2
tH0 = t("el", t("mires", tG0)) - .2
tI0 = t("los", t("servidor", t("pesado", tH0))) - .2
tJ0 = t("resumiendo", tI0) - .2
AZ = "#6FA8DC"

def tarjetas(pref, items, top=330, w=480, gap=540, x0=180, h=280):
    return "".join(f'<div class="card paso" id="{pref}{i}" style="left:{x0 + i * gap}px;top:{top}px;width:{w}px;height:{h}px"><div class="e">{e}</div><b>{a}</b>'
                   f'<div style="font-size:26px;color:#a9a9b3;margin-top:12px">{b}</div></div>' for i, (e, a, b) in enumerate(items))
def compu(id_, x, y, txt="Tu compu"):
    return (f'<div id="{id_}" style="position:absolute;left:{x}px;top:{y}px;width:380px;text-align:center;opacity:0">'
            f'<div style="width:380px;height:240px;border-radius:18px;background:#1b1b1f;border:6px solid #2e2e34;display:flex;align-items:center;justify-content:center;font-size:90px">💻</div>'
            f'<div style="width:440px;margin-left:-30px;height:20px;border-radius:0 0 14px 14px;background:#2e2e34"></div>'
            f'<div style="font-size:32px;font-weight:800;margin-top:16px">{txt}</div></div>')
def server(id_, x, y):
    return (f'<div id="{id_}" style="position:absolute;left:{x}px;top:{y}px;width:380px;text-align:center;opacity:0">'
            f'<div style="width:380px;height:260px;border-radius:24px;background:linear-gradient(160deg,#1d2a3a,#111820);border:2px solid {AZ};box-shadow:0 0 50px rgba(111,168,220,.25);'
            f'display:flex;flex-direction:column;align-items:center;justify-content:center;gap:12px">'
            + "".join(f'<div style="width:300px;height:44px;border-radius:10px;background:#22344a;display:flex;align-items:center;padding:0 16px;gap:10px">'
                      f'<span style="width:12px;height:12px;border-radius:50%;background:{VERDE}"></span><span style="flex:1;height:6px;border-radius:3px;background:#2f4a66"></span></div>' for _ in range(3))
            + f'</div><div style="font-size:32px;font-weight:800;margin-top:16px">☁️ Tu servidor (VPS)</div></div>')

# ===== A =====
escena("A", 0, tB0)
A = f"""<div class="esc" id="A"><div id="a-tit" style="position:absolute;left:0;right:0;top:250px;text-align:center">
 <div class="over">Clase 6 · Estudio de edición</div><div class="tit" style="margin-top:16px">Tu propio <em>servidor</em></div>
 <div style="margin-top:60px;display:flex;gap:30px;justify-content:center">
  <span class="chip" id="a-c0">🐢 Compu lenta</span><span class="chip" id="a-c1">🔥 Se calienta</span><span class="chip" id="a-c2">🧊 Se traba</span></div></div></div>"""
entra("#a-tit", .2)
entra("#a-c0", t("lenta") - .1, "y:20"); entra("#a-c1", t("calienta") - .1, "y:20"); entra("#a-c2", t("traba") - .1, "y:20")

# ===== B · que es =====
tMa, tRe = t("manda", tB0), t("recibe", tB0)
B = f"""<div class="esc" id="B">{compu("b-pc", 200, 300)}{server("b-sv", 1340, 290)}
 <div id="b-f1" style="position:absolute;left:640px;top:330px;width:640px;text-align:center;opacity:0;font-size:30px;font-weight:800">🎬 tu video <span style="color:{AC}">────────➜</span></div>
 <div id="b-f2" style="position:absolute;left:640px;top:450px;width:640px;text-align:center;opacity:0;font-size:30px;font-weight:800"><span style="color:{VERDE}">➜────────</span> ✅ video editado</div>
 <div style="position:absolute;left:1300px;top:690px;width:460px;text-align:center;display:flex;flex-direction:column;gap:14px;align-items:center">
  <span class="chip" id="b-c0" style="opacity:0">🟢 Prendido siempre</span><span class="chip" id="b-c1" style="opacity:0">💪 Hace lo pesado</span></div>
 <div style="position:absolute;left:200px;top:720px;width:380px;text-align:center"><span class="chip" id="b-c2" style="opacity:0">😌 No se traba</span></div></div>"""
escena("B", tB0, tC0)
entra("#b-pc", tB0 + .2, "y:20"); entra("#b-sv", t("computadora", tB0) - .2, "y:20")
entra("#b-c0", t("prendida", tB0) - .2, "y:14"); entra("#b-c1", t("pesado", tB0) - .3, "y:14")
entra("#b-f1", tMa - .1, "x:-30"); entra("#b-f2", tRe - .1, "x:30"); entra("#b-c2", t("traba", tRe) - .3, "y:14")

# ===== C · cuando conviene =====
cs = [("🧠", "Menos de 8 GB", "de memoria", t("ocho", tC0)), ("🍎", "Mac con Intel", "no está soportada", t("intel", tC0)),
      ("🎧", "Seguir usando la compu", "mientras se edita", t("seguir", tC0))]
C = f"""<div class="esc" id="C"><div class="over" style="position:absolute;left:0;right:0;top:200px;text-align:center">Te conviene si…</div>{tarjetas("c-k", [(e, a, b) for e, a, b, _ in cs])}</div>"""
escena("C", tC0, tD0)
for i, (*_, tt) in enumerate(cs): entra(f"#c-k{i}", tt - .5, "y:30")

# ===== D · que alquilar =====
specs = [("🐧", "Ubuntu", t("ubuntu", tD0)), ("🧠", "8 GB de memoria", t("ocho", tD0)), ("💾", "50 GB de disco", t("cincuenta", tD0))]
fs = "".join(f'<div class="it" id="d-s{i}" style="opacity:0;color:{TX}"><span style="font-size:44px">{e}</span><span>{a}</span></div>' for i, (e, a, _) in enumerate(specs))
D_ = f"""<div class="esc" id="D">
 <div class="card" id="d-c" style="left:300px;top:170px;width:700px;padding:36px 50px;opacity:0"><div class="over">Lo que necesitás</div>{fs}</div>
 <div class="card" id="d-p" style="left:1080px;top:250px;width:560px;padding:40px;text-align:center;opacity:0">
  <div style="font-size:28px;color:#a9a9b3">Ej. Hostinger</div><div style="font-size:30px;margin-top:10px">menos de</div>
  <div style="font-size:96px;font-weight:900;color:{AC2};line-height:1.1">USD 10</div><div style="font-size:30px">por mes</div></div></div>"""
escena("D", tD0, tE0)
entra("#d-c", tD0 + .1, "x:-30")
for i, (*_, tt) in enumerate(specs): entra(f"#d-s{i}", tt - .2, "x:-16")
entra("#d-p", t("hostinger", tD0) - .3, "scale:.9")

# ===== E · los tres datos =====
ds = [("Dirección IP", "203.0.113.25", t("ip", tE0)), ("Usuario", "root", t("root", tE0)), ("Contraseña", "••••••••••", t("contrasena", tE0))]
fd = "".join(f'<div id="e-d{i}" style="display:flex;align-items:center;height:96px;border-bottom:1px solid #2e2e34;opacity:0">'
             f'<span style="width:300px;font-size:30px;color:#8a8a93;font-weight:700">{a}</span><span style="font-size:40px;font-weight:900;font-family:monospace">{b}</span></div>' for i, (a, b, _) in enumerate(ds))
E = f"""<div class="esc" id="E">
 <div class="card" id="e-c" style="left:460px;top:170px;width:1000px;padding:36px 54px;opacity:0"><div class="over">📩 Lo que te da el proveedor</div><div style="margin-top:10px">{fd}</div>
  <div id="e-g" style="margin-top:24px;display:inline-block;padding:12px 28px;border-radius:30px;background:{VERDE};color:{NEG};font-weight:900;font-size:28px;opacity:0">🔐 Guardalos</div></div></div>"""
escena("E", tE0, tF0)
entra("#e-c", tE0 + .1, "scale:.96")
for i, (*_, tt) in enumerate(ds): entra(f"#e-d{i}", tt - .3, "x:-16")
T(f'tl.fromTo("#e-g",{{opacity:0,scale:.6}},{{opacity:1,scale:1,duration:.35,ease:"back.out(3)"}},{t("guardalos", tE0) - .2:.2f});')

# ===== F · instalar en el servidor =====
tEl = t("elegi", tF0)
F = f"""<div class="esc" id="F">{ventana("f-win", "Claude · Code", f'''
  <div style="position:absolute;left:50px;right:50px;top:30px">
   <div class="yo" id="f-hola"><span>hola</span></div>
   <div class="msg" id="f-q" style="font-size:31px">¿Dónde vas a editar tus videos?</div></div>
  <div class="opt" id="f-o0" style="left:60px;top:200px;height:120px"><b>💻 En esta computadora</b></div>
  <div class="opt" id="f-o1" style="left:540px;top:200px;height:120px"><b>☁️ En un servidor</b></div>
  <div style="position:absolute;left:50px;right:50px;top:350px">
   <div class="yo" id="f-datos"><span>IP · usuario · contraseña</span></div>
   <div class="msg" id="f-l0" style="font-size:29px">🔌 Conectado a tu servidor</div>
   <div class="msg" id="f-l1" style="font-size:29px">⚙️ Instalando todo adentro del servidor…</div>
   <div class="msg" id="f-l2" style="font-size:29px">✅ Chequeo: <b style="color:{AC2}">TODO LISTO PARA EDITAR</b></div></div>
  {caja("f-tipeo")}''')}</div>"""
escena("F", tF0, tG0)
entra("#f-win", tF0, "scale:.97"); entra("#f-hola", t("hola", tF0) - .1, "y:10")
entra("#f-q", t("pregunte", tF0) - .2, "y:10"); entra("#f-o0", t("pregunte", tF0) + .3, "scale:.9"); entra("#f-o1", t("pregunte", tF0) + .5, "scale:.9")
click(1290, 462, tEl + .3)
T(f'tl.to("#f-o1",{{borderColor:"{AC}",backgroundColor:"rgba(217,164,65,.22)",duration:.2}},{tEl + .3:.2f});')
entra("#f-datos", t("datos", tF0) - .2, "y:10")
entra("#f-l0", t("conecta", tF0) - .1, "y:8"); entra("#f-l1", t("instala", tF0) - .1, "y:8"); entra("#f-l2", t("chequeo", tF0) - .2, "y:8")

# ===== G · editar igual =====
tSu, tAl, tBa = t("sube", tG0), t("alla", tG0), t("baja", tG0)
G = f"""<div class="esc" id="G">{compu("g-pc", 200, 300)}{server("g-sv", 1340, 290)}
 <div id="g-ch" class="card" style="left:200px;top:160px;width:380px;padding:14px 20px;font-size:26px;font-weight:800;text-align:center;opacity:0">💬 “editalo” + 🎬 mi-video.mp4</div>
 <div id="g-f1" style="position:absolute;left:640px;top:330px;width:640px;text-align:center;opacity:0;font-size:30px;font-weight:800">⬆️ sube tu video <span style="color:{AC}">──────➜</span></div>
 <div id="g-ed" class="chip" style="position:absolute;left:1400px;top:640px;opacity:0">✂️ Editando allá…</div>
 <div id="g-f2" style="position:absolute;left:640px;top:450px;width:640px;text-align:center;opacity:0;font-size:30px;font-weight:800"><span style="color:{VERDE}">➜──────</span> ⬇️ corte + final.mp4</div></div>"""
escena("G", tG0, tH0)
entra("#g-pc", tG0 + .1, "y:20"); entra("#g-sv", tG0 + .3, "y:20")
entra("#g-ch", t("arrastras", tG0) - .2, "y:14")
entra("#g-f1", tSu - .1, "x:-30"); entra("#g-ed", tAl - .2, "scale:.8"); entra("#g-f2", tBa - .1, "x:30")

# ===== H · y el celular =====
H = f"""<div class="esc" id="H">
 <div class="tit2" id="h-t" style="position:absolute;left:0;right:0;top:170px;text-align:center">Se maneja desde una <em>computadora</em></div>
 <div class="card paso" id="h-k0" style="left:330px;top:380px;width:560px;height:280px"><div class="e">💻</div><b>Una compu común alcanza</b>
  <div style="font-size:26px;color:#a9a9b3;margin-top:12px">ahí está Claude con tu carpeta</div></div>
 <div class="card paso" id="h-k1" style="left:1030px;top:380px;width:560px;height:280px"><div class="e">☁️</div><b>El servidor hace lo pesado</b>
  <div style="font-size:26px;color:#a9a9b3;margin-top:12px">no hace falta una compu potente</div></div></div>"""
escena("H", tH0, tI0)
entra("#h-t", tH0 + .1, "y:20"); entra("#h-k0", t("comun", tH0) - .6, "y:30"); entra("#h-k1", t("pesado", tH0) - .6, "y:30")

# ===== I · cuidado =====
I = f"""<div class="esc" id="I"><div style="position:absolute;left:0;right:0;top:250px;text-align:center">
 <div id="i-e" style="font-size:150px;opacity:0">🔑</div>
 <div class="tit2" id="i-t" style="opacity:0;margin-top:10px">Tus datos del servidor = <em>la llave de tu casa</em></div>
 <div style="margin-top:40px"><span class="chip" id="i-c" style="opacity:0;border-color:#E0605A;color:#F08A84">🚫 No se los pases a nadie más</span></div></div></div>"""
escena("I", tI0, tJ0)
entra("#i-e", tI0 + .1, "scale:.6"); entra("#i-t", t("llave", tI0) - .4, "y:20"); entra("#i-c", t("nadie", tI0) - .3, "y:16")

# ===== J · resumen =====
js = [("☁️", "Alquilás un servidor", "", t("alquilas", tJ0)), ("🔑", "Pasás los 3 datos", "a Claude", t("pasas", tJ0)),
      ("🎬", "Editás igual que siempre", "sin que se trabe", t("editas", tJ0))]
J_ = f"""<div class="esc" id="J"><div class="over" style="position:absolute;left:0;right:0;top:200px;text-align:center">Resumiendo</div>{tarjetas("j-k", [(e, a, b) for e, a, b, _ in js])}</div>"""
escena("J", tJ0, DUR + .4)
for i, (*_, tt) in enumerate(js): entra(f"#j-k{i}", tt - .3, "y:30")
T(f'tl.set("#cursor",{{x:1000,y:700}},0);tl.to("#cursor",{{opacity:1,duration:.3}},{tF0 + .5:.2f});tl.to("#cursor",{{opacity:0,duration:.3}},{tG0 - .3:.2f});')

rips = "".join(f'<div class="ripple" id="rp{i}" style="left:{x}px;top:{y}px"></div>' for i, (x, y) in enumerate(ripxy, 1))
pz = "".join(f'<span class="pz hecho">✓ PASO {k}</span>' for k in range(1, 6))
html_ = f"""<!doctype html><html><head><meta charset="utf-8">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;700;800;900&family=Montserrat:wght@800&family=Playfair+Display:ital,wght@0,700;1,700&display=block">
<script src="https://cdn.jsdelivr.net/npm/gsap@3.12.5/dist/gsap.min.js"></script><style>{CSS}</style></head><body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{DUR}" data-width="1920" data-height="1080">
<audio id="voz" src="assets/voz.wav" data-start="0" data-duration="{DUR}" data-volume="1"></audio>
{A}{B}{C}{D_}{E}{F}{G}{H}{I}{J_}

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

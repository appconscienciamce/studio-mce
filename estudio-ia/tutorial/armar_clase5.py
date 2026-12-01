"""Clase 5 del tutorial: 'Si algo falla'. Recorrido animado sincronizado con la voz de Alex (guion_clase5.md).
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
TARDE = {"revisa": ("Revisá", 0, t_rev := 55)}   # (reemplazo, desde, hasta): solo se corrige en ese tramo
FIX.update({"pruebas": "prueba a", "cerra": "cerrá", "conectas": "conectás", "grabas": "grabás", "hola": "hola"})
CLAVE = ("claude", "vertical", "frente", "ruido", "ojos", "cortes", "repetí", "última", "original", "editalo", "básica",
         "solo", "corte", "aprobado", "minutos", "precio", "dejala", "terminado")

def norm(s):
    s = unicodedata.normalize("NFD", s.lower()); s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    s = re.sub(r"[^a-z0-9]", "", s)
    return {"1": "uno", "2": "dos", "3": "tres", "4": "cuatro", "5": "cinco"}.get(s, s)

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
tB0 = t("si", t("camino")) - .2
tC0 = t("tres", tB0) - .2
tD0 = t("si", t("ruido", tC0)) - .2
tE0 = t("el", t("comunidad", tD0)) - .2
tF0 = t("tu", t("nuevo", tE0)) - .2
tG0 = t("repasemos", tF0) - .2
ROJO = "#E0605A"

# ===== A · apertura =====
escena("A", 0, tB0)
A = f"""<div class="esc" id="A"><div id="a-tit" style="position:absolute;left:0;right:0;top:250px;text-align:center">
 <div class="over">Clase 5 · Estudio de edición</div><div class="tit" style="margin-top:16px">Si algo <em>falla</em></div>
 <div style="margin-top:60px;display:flex;gap:30px;justify-content:center">
  <span class="chip" id="a-c0">🛠️ Errores</span><span class="chip" id="a-c1">💡 Mejoras</span><span class="chip" id="a-c2">🔄 Al día solo</span><span class="chip" id="a-c3">🗺️ Resumen</span></div></div></div>"""
entra("#a-tit", .2)
entra("#a-c0", t("falla") - .1, "y:20"); entra("#a-c1", t("mejoras") - .1, "y:20"); entra("#a-c2", t("solo") - .3, "y:20"); entra("#a-c3", t("camino") - .3, "y:20")
T(f'tl.to("#pasos",{{opacity:1,duration:.3}},{tB0:.2f});')

# ===== B · si aparece un error =====
tEr, tLe, tCh = t("error", tB0), t("lee", tB0), t("chequeo", tB0)
tDo, tMa, tVe = t("dos", tB0), t("manda", tB0), t("vemos", tB0)
B = f"""<div class="esc" id="B">
 {ventana("b-win", "Claude · Code", f'''
  <div style="position:absolute;left:50px;right:50px;top:36px">
   <div class="msg" id="b-er" style="padding:18px 26px;border-radius:14px;background:rgba(224,96,90,.12);border:2px solid rgba(224,96,90,.55);font-size:28px;color:#F3A29D">⚠️ Error: no se pudo leer el video</div>
   <div class="msg" id="b-le" style="margin-top:20px;font-size:29px">🔎 Lo reviso y pruebo arreglarlo…</div>
   <div class="msg" id="b-ch" style="font-size:29px">🩺 Corro el chequeo de la instalación</div>
   <div class="msg" id="b-i1" style="font-size:29px;color:#a9a9b3">Intento 1 <span style="color:{ROJO}">✗</span> · Intento 2 <span style="color:{ROJO}">✗</span></div>
   <div class="msg" id="b-ma" style="margin-top:20px;padding:20px 28px;border-radius:16px;background:rgba(217,164,65,.12);border:2px solid rgba(217,164,65,.5)">
    📨 Le mandé el error completo a tu mentor, con el paso donde pasó. <b style="color:{AC2}">Te van a responder.</b></div></div>''')}
 <div id="b-me" class="card" style="left:1250px;top:760px;padding:22px 34px;font-size:30px;font-weight:800;opacity:0;z-index:35">👀 Tu mentor lo revisa</div></div>"""
escena("B", tB0, tC0)
entra("#b-win", tB0, "scale:.97")
entra("#b-er", tEr - .3, "y:12"); entra("#b-le", tLe - .1, "y:10"); entra("#b-ch", tCh - .3, "y:10")
entra("#b-i1", tDo - .1, "y:10"); entra("#b-ma", tMa - .1, "y:12"); entra("#b-me", tVe - .2, "x:30")

# ===== C · tres consejos =====
tLn, tJu, tRa = t("lenta", tC0), t("justa", tC0), t("raro", tC0)
cons = [("🐢", "Compu lenta", "cerrá otros programas mientras edita", tLn), ("☁️", "Compu muy justa", "editá en un servidor propio", tJu),
        ("🎥", "Video raro", "revisá la luz y el ruido", tRa)]
cc = "".join(f'<div class="card paso" id="c-k{i}" style="left:{180 + i * 540}px;top:330px;width:480px;height:300px"><div class="e">{e}</div><b>{a}</b>'
             f'<div style="font-size:26px;color:#a9a9b3;margin-top:12px">{b}</div></div>' for i, (e, a, b, _) in enumerate(cons))
C = f"""<div class="esc" id="C"><div class="over" id="c-t" style="position:absolute;left:0;right:0;top:200px;text-align:center">3 consejos</div>{cc}</div>"""
escena("C", tC0, tD0)
entra("#c-t", tC0 + .1, "y:14")
for i, (*_, tt) in enumerate(cons): entra(f"#c-k{i}", tt - .6, "y:30")

# ===== D · proponer mejoras =====
tEj, tPr, tSu, tCo = t("ejemplo", tD0), t("propuesta", tD0), t("suma", tD0), t("comunidad", tD0)
gente = "".join(f'<span style="display:inline-block;width:64px;height:64px;border-radius:50%;background:#2e2e34;margin:8px;font-size:36px;line-height:64px">🙂</span>' for _ in range(12))
D_ = f"""<div class="esc" id="D">
 <div class="win" id="d-cl" style="left:140px;top:150px;width:900px;height:640px">
  <div class="bar"><span class="dot"></span><span class="dot"></span><span class="dot"></span><span style="margin-left:20px">Claude · Code</span></div>
  <div style="position:relative;height:588px"><div style="position:absolute;left:40px;right:40px;top:40px">
   <div class="yo" id="d-yo"><span>quiero un estilo con fondo blanco</span></div>
   <div class="msg" id="d-ok" style="font-size:30px">💡 Listo: le mandé tu propuesta a tu mentor.</div></div>
   {caja("d-tipeo")}</div></div>
 <div class="card" id="d-idea" style="left:1120px;top:200px;width:640px;padding:30px 36px;opacity:0">
  <div style="font-size:64px">💡</div><div style="font-size:34px;font-weight:800;margin-top:10px">¿Algo que el Estudio no hace?</div>
  <div style="font-size:28px;color:#a9a9b3;margin-top:10px">¿Corregís lo mismo más de una vez?</div>
  <div style="font-size:30px;font-weight:800;color:{AC2};margin-top:16px">Decíselo a Claude</div></div>
 <div class="card" id="d-ap" style="left:1120px;top:200px;width:640px;padding:28px 36px;opacity:0">
  <div class="over" style="font-size:22px">Bandeja de mejoras</div>
  <div style="font-size:32px;font-weight:800;margin-top:14px">"Estilo con fondo blanco"</div>
  <div id="d-ok2" style="margin-top:18px;display:inline-block;padding:10px 26px;border-radius:30px;background:{VERDE};color:{NEG};font-weight:900;font-size:26px;opacity:0">✓ Aprobada</div></div>
 <div id="d-co" style="position:absolute;left:1120px;top:520px;width:640px;text-align:center;opacity:0">{gente}
  <div style="font-size:30px;font-weight:800;margin-top:10px">Le llega a <span style="color:{AC2}">toda la comunidad</span></div></div></div>"""
escena("D", tD0, tE0)
entra("#d-cl", tD0, "scale:.97")
tipear("#d-tipeo", "quiero un estilo con fondo blanco", tEj, 1.1)
T(f'tl.set("#d-tipeo",{{opacity:0}},{tEj + 1.3:.2f});')
entra("#d-idea", tD0 + .4, "x:30"); T(f'tl.to("#d-idea",{{opacity:0,duration:.3}},{tPr - .2:.2f});')
entra("#d-yo", tEj + 1.3, "y:10"); entra("#d-ok", tPr - .2, "y:10"); entra("#d-ap", tPr + .2, "x:30")
T(f'tl.fromTo("#d-ok2",{{opacity:0,scale:.6}},{{opacity:1,scale:1,duration:.35,ease:"back.out(3)"}},{tSu:.2f});')
entra("#d-co", tCo - .6, "y:30")

# ===== E · se actualiza solo =====
tHo, tVr, tIn, tNo = t("hola", tE0), t("version", tE0), t("instala", tE0), t("novedades", tE0)
E = f"""<div class="esc" id="E">
 {ventana("e-win", "Claude · Code", f'''
  <div style="position:absolute;left:50px;right:50px;top:40px">
   <div class="yo" id="e-yo"><span>hola</span></div>
   <div class="msg" id="e-v" style="font-size:31px">🔄 Hay una <b style="color:{AC2}">versión nueva del motor</b>. La instalo en un minuto.</div>
   <div id="e-bw" style="margin:20px 0;height:18px;border-radius:9px;background:#2c2c33;overflow:hidden;opacity:0"><div id="e-bar" style="height:100%;width:0;background:{AC}"></div></div>
   <div class="msg" id="e-n" style="padding:22px 28px;border-radius:16px;background:rgba(217,164,65,.12);border:2px solid rgba(217,164,65,.5)">
    ✨ <b>Novedad:</b> nuevo estilo <b style="color:{AC2}">Explicador claro</b>, sin costo extra.</div></div>
  {caja("e-tipeo")}''')}</div>"""
escena("E", tE0, tF0)
entra("#e-win", tE0, "scale:.97")
tipear("#e-tipeo", "hola", tHo - .3, .3)
T(f'tl.set("#e-tipeo",{{opacity:0}},{tHo + .2:.2f});')
entra("#e-yo", tHo + .2, "y:10"); entra("#e-v", tVr - .3, "y:10")
T(f'tl.to("#e-bw",{{opacity:1,duration:.2}},{tIn - .1:.2f});tl.fromTo("#e-bar",{{width:"0%"}},{{width:"100%",duration:1.4,ease:"power1.inOut"}},{tIn:.2f});')
entra("#e-n", tNo - .2, "y:12")

# ===== F · acceso personal =====
tPe, tPa, tVc = t("personal", tF0), t("pantalla", tF0), t("vencer", tF0)
F = f"""<div class="esc" id="F">
 <div class="card" id="f-c" style="left:360px;top:200px;width:560px;height:420px;text-align:center;padding-top:60px;opacity:0">
  <div style="font-size:120px">🔒</div><div style="font-size:38px;font-weight:900;margin-top:16px">📁 EstudioEdicion</div>
  <div style="font-size:28px;color:#a9a9b3;margin-top:8px">tu llave · tu llave de APIMART</div></div>
 <div class="card" id="f-p" style="left:1000px;top:230px;width:600px;padding:26px 34px;font-size:32px;font-weight:800;opacity:0">🙈 Nunca se muestran en pantalla</div>
 <div class="card" id="f-v" style="left:1000px;top:400px;width:600px;padding:26px 34px;font-size:32px;font-weight:800;opacity:0;border-color:rgba(242,200,121,.8)">⏰ "Tu acceso vence en 5 días"
  <div style="font-size:24px;color:#a9a9b3;font-weight:500;margin-top:8px">Claude te avisa antes</div></div></div>"""
escena("F", tF0, tG0)
entra("#f-c", tF0 + .2, "scale:.9"); entra("#f-p", tPa - .4, "x:30"); entra("#f-v", tVc - .3, "x:30")

# ===== G · resumen del curso =====
pasG = [("uno", "🔌", "Conectás tu Claude"), ("dos", "⚙️", "Instala el motor"), ("tres", "🎥", "Grabás y “editalo”"),
        ("cuatro", "🎨", "Básica o completa + marca"), ("cinco", "💡", "Fallas y mejoras")]
tg, prev = [], tG0
for w, *_ in pasG: prev = t(w, prev + .1); tg.append(prev)
cg = "".join(f'<div class="card paso" id="g-p{i}" style="left:{110 + i * 345}px;top:300px;width:320px;height:250px;padding:26px 20px">'
             f'<div class="e" style="font-size:56px">{e}</div><b style="font-size:30px">{b}</b><div class="ok" style="margin-top:14px;width:40px;height:40px;font-size:22px">{i + 1}</div></div>'
             for i, (_, e, b) in enumerate(pasG))
tTo = t("toca", tG0)
G = f"""<div class="esc" id="G">
 <div class="over" id="g-t" style="position:absolute;left:0;right:0;top:200px;text-align:center">Todo el camino</div>{cg}
 <div id="g-fin" style="position:absolute;left:0;right:0;top:640px;text-align:center;opacity:0">
  <div class="tit2">Ahora te toca a vos: <em>grabá tu primer video</em></div></div></div>"""
escena("G", tG0, DUR + .4)
entra("#g-t", tG0 + .1, "y:14")
for i, tt in enumerate(tg): entra(f"#g-p{i}", tt - .15, "y:30")
entra("#g-fin", tTo - .3, "y:20")
T(f'tl.to("#pasos",{{opacity:0,duration:.3}},{tG0:.2f});')
H = ""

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

"""Clase 3 del tutorial: 'Tu primer video'. Recorrido animado sincronizado con la voz de Alex (guion_clase3.md).
Uso (VPS): python armar_clase3.py <carpeta_con_voz.wav_y_palabras.json>  -> arma <carpeta>/proy (HyperFrames)"""
import html, json, os, re, shutil, sys, unicodedata

D = sys.argv[1]; P = os.path.join(D, "proy"); os.makedirs(os.path.join(P, "assets"), exist_ok=True)
shutil.copy(os.path.join(D, "voz.wav"), os.path.join(P, "assets", "voz.wav"))
W = json.load(open(os.path.join(D, "palabras.json"), encoding="utf-8"))
DUR = round(W[-1][2] + 3.0, 2)
AC, AC2, NEG, TX, VERDE = "#D9A441", "#F2C879", "#0B0B0D", "#EDE6D8", "#5BC88A"
FIX = {"cloud": "Claude", "clod": "Claude", "edítalo": "editalo", "editálo": "editalo", "mirálo": "Miralo", "arrastrálo": "Arrastralo",
       "compo": "compu", "plug": "Claude", "graba": "grabá", "apaga": "Apagá", "apoya": "Apoyá", "hace": "Hacé", "equivocas": "equivocás", "pasa": "pasá", "4": "cuatro", "1": "uno", "2": "dos", "3": "tres"}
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
    cur.append((fx(w), a, b))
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
tB0 = t("primero") - .2
tC0 = t("importante", tB0) - .9
tD0 = t("despues", tC0) - .2
tE0 = t("abri", tD0) - .2
tF0 = t("ahora", tE0 + 8) - .2
tG0 = t("cuando", tF0) - .2
tH0 = t("resumiendo", tG0) - .2

# ===== A · apertura =====
escena("A", 0, tB0)
A = f"""<div class="esc" id="A"><div id="a-tit" style="position:absolute;left:0;right:0;top:250px;text-align:center">
 <div class="over">Clase 3 · Estudio de edición</div><div class="tit" style="margin-top:16px">Tu primer <em>video</em></div>
 <div style="margin-top:60px;display:flex;gap:30px;justify-content:center">
  <span class="chip" id="a-c0">🎥 Grabar bien</span><span class="chip" id="a-c1">🤖 Pasárselo a Claude</span><span class="chip" id="a-c2">✂️ Revisar el corte</span></div></div></div>"""
entra("#a-tit", .2)
entra("#a-c0", t("grabar") - .1, "y:20"); entra("#a-c1", t("pasarselo") - .1, "y:20"); entra("#a-c2", t("corte") - .3, "y:20")
T(f'tl.to("#pasos",{{opacity:1,duration:.3}},{tB0:.2f});')

# ===== B · cuatro reglas =====
reglas = [("uno", "Vertical", "como un reel", "📱"), ("dos", "Luz de frente", "mirando a una ventana", "☀️"),
          ("tres", "Sin ruido", "ventilador y tele apagados", "🔇"), ("cuatro", "A la altura de tus ojos", "unos libros alcanzan", "📚")]
tr, prev = [], tB0
for w, *_ in reglas: prev = t(w, prev + .1); tr.append(prev)
filas = "".join(f'<div class="card regla" id="b-r{i}" style="top:{170 + i * 168}px"><div class="n">{i + 1}</div><div><b>{e} {a}</b><span>{b}</span></div></div>'
                for i, (_, a, b, e) in enumerate(reglas))
B = f"""<div class="esc" id="B">
 <div class="cel" id="b-cel" style="left:260px;top:170px;width:400px;height:720px">
  <div id="b-luz" style="position:absolute;inset:0;background:radial-gradient(circle at 50% 35%,rgba(255,226,160,.55),transparent 65%);opacity:0"></div>
  <svg viewBox="0 0 400 720" style="position:absolute;inset:0"><circle cx="200" cy="300" r="90" fill="#3a3a42"/><path d="M60 720 C60 520 340 520 340 720Z" fill="#3a3a42"/></svg>
  <div id="b-rec" style="position:absolute;top:30px;left:30px;font-size:24px;font-weight:800;color:#ff5a5a">● REC</div></div>
 <div id="b-libros" style="position:absolute;left:250px;top:900px;width:420px;opacity:0">
  <div style="height:34px;background:#7a4b2a;border-radius:6px;margin-bottom:6px"></div><div style="height:34px;background:#3e5e7a;border-radius:6px;margin:0 20px"></div></div>
 <div class="over" id="b-tit" style="position:absolute;left:860px;top:110px">4 reglas para grabar</div>
 {filas}</div>"""
escena("B", tB0, tC0)
entra("#b-cel", tB0, "scale:.9"); entra("#b-tit", tB0 + .2, "y:14")
for i, tt in enumerate(tr): entra(f"#b-r{i}", tt - .15, "x:40")
T(f'tl.to("#b-luz",{{opacity:1,duration:.5}},{tr[1]:.2f});')
T(f'tl.fromTo("#b-rec",{{opacity:1}},{{opacity:.2,duration:.5,yoyo:true,repeat:{int((tC0 - tB0) / 1)},immediateRender:false}},{tB0 + .4:.2f});')
entra("#b-libros", t("libros", tr[3]) - .2, "y:30")

# ===== C · si te equivocas, no cortes =====
tPa, tRe, tSe = t("pausa", tC0), t("repeti", tC0), t("segui", tC0)
tDet, tUlt = t("detecta", tC0), t("ultima", tC0)
tPl = t("pausas", tUlt)
C = f"""<div class="esc" id="C">
 <div id="c-tit" class="tit2" style="position:absolute;left:0;right:0;top:170px;text-align:center">Si te equivocás, <em>no cortes</em></div>
 <div class="toma" id="c-t0" style="left:200px"><b>Toma 1</b><span>"Hola, hoy te…"</span><div class="tacha" id="c-x0"></div></div>
 <div class="toma" id="c-t1" style="left:750px"><b>Toma 2</b><span>"Hola, hoy te mues…"</span><div class="tacha" id="c-x1"></div></div>
 <div class="toma" id="c-t2" style="left:1300px"><b>Toma 3 ✅</b><span>"Hola, hoy te muestro…"</span></div>
 <div id="c-q" class="card" style="left:560px;top:700px;padding:22px 40px;font-size:34px;font-weight:800;opacity:0">El Estudio se queda con <span style="color:{AC2}">la última toma buena</span></div>
 <div style="position:absolute;left:0;right:0;top:820px;text-align:center"><span class="chip" id="c-p" style="opacity:0">✂️ Pausas largas y errores: afuera</span></div></div>"""
escena("C", tC0, tD0)
entra("#c-tit", tC0 + .1, "y:20")
entra("#c-t0", tPa - .2, "y:20"); entra("#c-t1", tRe - .1, "y:20"); entra("#c-t2", tSe - .1, "y:20")
for i in (0, 1):
    T(f'tl.to("#c-x{i}",{{scaleX:1,duration:.35,ease:"power2.out"}},{tDet + .3 * i:.2f});'
      f'tl.to("#c-t{i}",{{opacity:.3,duration:.4}},{tUlt - .3:.2f});')
T(f'tl.to("#c-t2",{{borderColor:"{VERDE}",boxShadow:"0 0 40px rgba(91,200,138,.5)",scale:1.08,duration:.4}},{tUlt:.2f});')
entra("#c-q", tUlt, "y:16")
T(f'tl.to("#c-q",{{opacity:0,duration:.3}},{tPl - .2:.2f});')
entra("#c-p", tPl, "y:16")

# ===== D · pasarlo a la compu =====
tCab, tDri, tWa, tOri = t("cable", tD0), t("drive", tD0), t("whatsapp", tD0), t("original", tD0)
D_ = f"""<div class="esc" id="D">
 <div class="cel" id="d-cel" style="left:300px;top:150px;width:240px;height:430px"><div style="position:absolute;inset:40px 30px;border-radius:16px;background:#2a2a30;display:flex;align-items:center;justify-content:center;font-size:60px">🎬</div></div>
 <div id="d-flecha" style="position:absolute;left:620px;top:310px;font-size:90px;color:{AC};opacity:0">➜</div>
 <div id="d-pc" style="position:absolute;left:820px;top:150px;width:800px;height:470px;border-radius:24px;background:#1b1b1f;border:6px solid #2e2e34;opacity:0;display:flex;align-items:center;justify-content:center;font-size:40px;color:{AC2}">📁 EstudioEdicion</div>
 <div class="via card" id="d-v0" style="left:240px"><b>🔌 Cable</b></div>
 <div class="via card" id="d-v1" style="left:760px"><b>☁️ Google Drive</b></div>
 <div class="via card" id="d-v2" style="left:1280px"><b>💬 WhatsApp web</b></div>
 <div style="position:absolute;left:0;right:0;top:830px;text-align:center"><span class="chip" id="d-ori" style="opacity:0">⭐ Mejor el archivo original, sin comprimir</span></div></div>"""
escena("D", tD0, tE0)
entra("#d-cel", tD0, "x:-30"); entra("#d-flecha", tD0 + .4, "x:-30"); entra("#d-pc", tD0 + .7, "scale:.95")
entra("#d-v0", tCab - .1, "y:20"); entra("#d-v1", tDri - .1, "y:20"); entra("#d-v2", tWa - .1, "y:20")
entra("#d-ori", tOri - .3, "y:16")

# ===== E · arrastrar + editalo + basica =====
tArr, tEsc = t("arrastra", tE0), t("escribi", tE0)
tPre, tEle, tDif = t("preguntar", tE0), t("elegi", tE0), t("diferencia", tE0)
E = f"""<div class="esc" id="E"><div id="e-zoom" style="position:absolute;inset:0">
 {ventana("e-win", "Claude · Code", f'''
  <div style="position:absolute;left:50px;right:50px;top:30px">
   <div class="yo" id="e-file"><span>🎬 mi-video.mp4</span></div>
   <div class="yo" id="e-yo"><span>editalo</span></div>
   <div class="msg" id="e-q" style="font-size:33px">¿Qué edición querés para este video?</div></div>
  <div class="opt" id="e-o0" style="left:60px;top:330px"><b>✂️ BÁSICA</b><span>corte + subtítulos + música · sin costo extra</span></div>
  <div class="opt" id="e-o1" style="left:540px;top:330px"><b>✨ COMPLETA</b><span>+ imágenes y música con IA</span></div>
  <div class="msg" id="e-ok" style="position:absolute;left:50px;top:510px">✅ Dale: hago la <b style="color:{AC2}">edición básica</b>.</div>
  {caja("e-tipeo")}''')}
 </div>
 <div id="e-arch" class="card" style="left:1500px;top:760px;padding:20px 30px;font-size:30px;font-weight:800;opacity:0;z-index:40">🎬 mi-video.mp4</div>
 <div id="e-nota" class="card" style="left:1150px;top:880px;padding:18px 30px;font-size:30px;opacity:0;z-index:35">La diferencia: <b style="color:{AC2}">próxima clase</b></div></div>"""
escena("E", tE0, tF0)
entra("#e-win", tE0, "scale:.97")
T(f'tl.fromTo("#e-arch",{{opacity:0}},{{opacity:1,duration:.3}},{tE0 + .6:.2f});')
mover(1560, 790, tE0 + .9, .5)
T(f'tl.to("#e-arch",{{x:-560,y:-560,duration:.9,ease:"power2.inOut"}},{tArr:.2f});tl.to("#cursor",{{x:1000,y:230,duration:.9,ease:"power2.inOut"}},{tArr:.2f});')
T(f'tl.to("#e-arch",{{opacity:0,duration:.2}},{tArr + .9:.2f});')
entra("#e-file", tArr + .9, "y:10")
mover(1000, 862, max(tEsc - .6, tArr + .95), .45)
tipear("#e-tipeo", "editalo", tEsc + .2, .45)
T(f'tl.set("#e-tipeo",{{opacity:0}},{tEsc + 1:.2f});')
entra("#e-yo", tEsc + 1, "y:10")
entra("#e-q", tPre - .3, "y:12")
entra("#e-o0", tPre, "scale:.9"); entra("#e-o1", tPre + .25, "scale:.9")
click(810, 562, tEle + .3)
T(f'tl.to("#e-o0",{{borderColor:"{AC}",backgroundColor:"rgba(217,164,65,.22)",duration:.2}},{tEle + .3:.2f});')
entra("#e-ok", tEle + .7, "y:10")
entra("#e-nota", tDif - .2, "y:16")

# ===== F · Claude trabaja solo =====
tEs, tRp, tSi, tAr = t("escucha", tF0), t("repeticiones", tF0), t("silencios", tF0), t("arma", tF0)
tTa, tDe = t("tarda", tF0), t("dejarlo", tF0)
items = [("Escuchando el video", "palabra por palabra", tEs), ("Sacando repeticiones", "se queda con la última toma", tRp),
         ("Sacando silencios", "las pausas largas", tSi), ("Armando el corte", "sin efectos todavía", tAr + .5)]
fil = "".join(f'<div class="it" id="f-i{i}"><span class="pend" id="f-p{i}"></span><span class="ok" id="f-k{i}" style="display:none">✓</span>'
              f'<span>{a}<span style="font-size:24px;color:#77777f;font-weight:500;margin-left:16px">{b}</span></span></div>' for i, (a, b, _) in enumerate(items))
F = f"""<div class="esc" id="F">
 {ventana("f-win", "Claude · Code · editando", f'''
  <div style="position:absolute;left:60px;right:60px;top:40px">
   <div style="font-size:26px;color:{AC};font-weight:800;letter-spacing:.2em">CLAUDE TRABAJA SOLO</div>
   <div style="margin:18px 0 10px;height:18px;border-radius:9px;background:#2c2c33;overflow:hidden"><div id="f-bar" style="height:100%;width:0;background:{AC}"></div></div>
   {fil}</div>''')}
 <div id="f-t" class="card" style="left:1080px;top:690px;padding:24px 34px;font-size:32px;font-weight:800;opacity:0;z-index:35">⏱ Más o menos lo que dura tu video</div>
 <div id="f-c" class="card" style="left:1080px;top:810px;padding:24px 34px;font-size:32px;font-weight:800;opacity:0;z-index:35">☕ Podés dejarlo andando</div></div>"""
escena("F", tF0, tG0)
entra("#f-win", tF0, "scale:.97")
T(f'tl.fromTo("#f-bar",{{width:"0%"}},{{width:"100%",duration:{items[-1][2] - tF0:.2f},ease:"none"}},{tF0 + .2:.2f});')
for i, (_, _, tt) in enumerate(items):
    T(f'tl.to("#f-i{i}",{{color:"{TX}",duration:.2}},{tt - .5:.2f});tl.set("#f-p{i}",{{display:"none"}},{tt + .4:.2f});tl.set("#f-k{i}",{{display:"inline-flex"}},{tt + .4:.2f});'
      f'tl.fromTo("#f-k{i}",{{scale:.4}},{{scale:1,duration:.3,ease:"back.out(3)"}},{tt + .4:.2f});')
entra("#f-t", tTa - .1, "x:30"); entra("#f-c", tDe - .2, "x:30")

# ===== G · revisar el corte =====
tCo, tMi = t("corte", tG0), t("miralo", tG0)
tSa, tPr, tAp = t("saca", tG0), t("primera", tG0), t("aprobado", tG0)
G = f"""<div class="esc" id="G"><div id="g-zoom" style="position:absolute;inset:0">
 {ventana("g-win", "Claude · Code", f'''
  <div style="position:absolute;left:50px;top:30px;width:330px;height:560px;border-radius:22px;background:#0f0f12;border:2px solid #33333a;opacity:0;overflow:hidden" id="g-play">
   <svg viewBox="0 0 330 560" style="position:absolute;inset:0"><circle cx="165" cy="230" r="70" fill="#34343c"/><path d="M40 560 C40 400 290 400 290 560Z" fill="#34343c"/></svg>
   <div style="position:absolute;left:20px;right:20px;bottom:24px;height:8px;border-radius:4px;background:#2c2c33"><div id="g-prog" style="height:100%;width:0;background:{AC};border-radius:4px"></div></div>
   <div style="position:absolute;top:16px;left:16px" class="chip" ><span style="font-size:20px">corte · sin efectos</span></div></div>
  <div style="position:absolute;left:420px;right:40px;top:30px">
   <div class="yo" id="g-m0"><span>sacá la parte donde hablo del precio</span></div>
   <div class="msg" id="g-r0" style="font-size:28px;color:#a9a9b3">✂️ Listo, la saqué.</div>
   <div class="yo" id="g-m1"><span>la primera frase dejala</span></div>
   <div class="msg" id="g-r1" style="font-size:28px;color:#a9a9b3">↩️ Volvió la primera frase.</div>
   <div class="yo" id="g-m2"><span>aprobado</span></div></div>
  {caja("g-tipeo")}''')}
 </div>
 <div id="g-ok" style="position:absolute;left:0;right:0;top:420px;text-align:center;opacity:0;z-index:40">
  <span style="display:inline-block;padding:26px 50px;border-radius:20px;background:{VERDE};color:{NEG};font-size:56px;font-weight:900;box-shadow:0 20px 60px rgba(0,0,0,.6)">✅ CORTE APROBADO</span></div></div>"""
escena("G", tG0, tH0)
entra("#g-win", tG0, "scale:.97")
entra("#g-play", tCo - .2, "scale:.9")
T(f'tl.fromTo("#g-prog",{{width:"0%"}},{{width:"100%",duration:{tSa - tCo:.2f},ease:"none"}},{tCo:.2f});')
entra("#g-m0", tSa, "y:10"); entra("#g-r0", tSa + 2.2, "y:8")
entra("#g-m1", tPr - .2, "y:10"); entra("#g-r1", tPr + 1.4, "y:8")
entra("#g-m2", tAp - .1, "y:10")
T(f'tl.fromTo("#g-ok",{{opacity:0,scale:.7}},{{opacity:1,scale:1,duration:.45,ease:"back.out(2.5)"}},{tAp + .4:.2f});')

# ===== H · resumen =====
tH = [t("graba", tH0), t("arrastralo", tH0), t("escribi", tH0), t("revisa", tH0)]
tPx = t("proxima", tH0)
pas = [("🎥", "Grabá bien"), ("🖱️", "Arrastralo"), ("⌨️", "“editalo”"), ("✅", "Revisá y aprobá")]
cards = "".join(f'<div class="card paso" id="h-p{i}" style="left:{140 + i * 420}px"><div class="e">{e}</div><b>{b}</b></div>' for i, (e, b) in enumerate(pas))
H = f"""<div class="esc" id="H">
 <div class="over" id="h-t" style="position:absolute;left:0;right:0;top:250px;text-align:center">Resumiendo</div>
 {cards}
 <div style="position:absolute;left:0;right:0;top:760px;text-align:center"><span class="chip" id="h-px" style="opacity:0">Próxima clase · tu video terminado</span></div></div>"""
escena("H", tH0, DUR + .4)
entra("#h-t", tH0 + .1, "y:14")
for i, tt in enumerate(tH): entra(f"#h-p{i}", tt - .15, "y:30")
entra("#h-px", tPx - .2, "y:16")
T(f'tl.to("#pasos",{{opacity:0,duration:.3}},{tH0:.2f});')

# cursor: visible solo en E
T(f'tl.set("#cursor",{{x:1300,y:700}},0);tl.to("#cursor",{{opacity:1,duration:.3}},{tE0 + .5:.2f});tl.to("#cursor",{{opacity:0,duration:.3}},{tF0 - .4:.2f});')

rips = "".join(f'<div class="ripple" id="rp{i}" style="left:{x}px;top:{y}px"></div>' for i, (x, y) in enumerate(ripxy, 1))
pz = "".join(f'<span class="pz {"hecho" if k < 5 else "on"}">{"✓ " if k < 5 else ""}PASO {k}</span>' for k in range(1, 6))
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

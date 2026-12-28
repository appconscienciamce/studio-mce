"""EDICION COMPLETA · estilo E4 "Explicador claro" (fondo papel crema, la persona adentro de un celular, ventanas de apps,
terminal, tildes, comparaciones, grilla de variantes y subtitulo grande de 1-3 palabras). Pensado para reels VERTICALES.
Corre sobre el corte APROBADO (recepcion/bruto.mp4) y arma un proyecto HyperFrames desde <carpeta>/plan_e4.json.
Uso: python armar_e4.py <carpeta> [--solo-armar] [--workers 2] [--borrador]
Requiere Node.js 22+ y HyperFrames instalado con npm ci (desactivado por defecto). La voz es la del video; la cara aparece adentro del celular cuando no hay una escena encima.

plan_e4.json  (TODOS los tiempos en segundos del CORTE, igual que recepcion/palabras_bruto.json)
{
  "marca": {"acento": "#E4572E", "fondo": "#F3E6D8", "tinta": "#2A1F1A", "verde": "#22A55A", "nombre": "TU NOMBRE", "cierre": "Seguime"},
  "claves": ["claude", "skills"],            # palabras del subtitulo que salen en cursiva de color
  "correcciones": {"cloud": "Claude"},
  "escenas": [
    {"tipo": "gancho", "de": 0, "a": 3.2, "arriba": "TRIAL REELS · INSTAGRAM", "texto": "¿Cómo subir 30 <em>reels</em> por día?",
       "numero": 30, "desde": 1, "abajo": "reels de prueba"},
    {"tipo": "telefono", "de": 3.2, "a": 5.0, "etiqueta": "1 solo <em>video</em>", "rec": true},      # la cara en el celular + etiqueta
    {"tipo": "ventana", "de": 5.0, "a": 9.0, "titulo": "Claude", "pregunta": "¿Qué editamos hoy?", "seccion": "SKILLS",
       "filas": [["Google Drive", "Conectado", 6.0, "toggle"], ["edicion.skill", "Editor profesional", 7.2, "ok"]]},
    {"tipo": "archivo", "de": 9.0, "a": 11.5, "arriba": "01 / 02 · Skill de edición", "nombre": "edicion.skill",
       "destino": "Editor <em>profesional</em>", "t_destino": 10.2},
    {"tipo": "antes_despues", "de": 11.5, "a": 14.0, "titulo": "DEJÁ DE EDITAR A MANO", "t_despues": 12.4},
    {"tipo": "chips", "de": 14.0, "a": 17.0, "telefono": [0, -250, 0.55],     # [x, y, escala]: deja el celular visible ahi
       "items": [["Subtítulos", 14.3], ["Cortes", 14.9], ["Zooms", 15.4], ["Efectos de sonido", 16.0]]},
    {"tipo": "comparacion", "de": 17.0, "a": 21.0, "perdedor": {"nombre": "Editor humano", "precio": "USD 300", "lineas": ["3 días por video"]},
       "ganador": {"nombre": "Claude <em>editor</em>", "precio": "USD 0", "lineas": ["Minutos por video", "24/7"]}, "t_tacha": 18.5, "t_elige": 19.6},
    {"tipo": "tarjetas", "de": 21.0, "a": 25.0, "items": [["Gancho", "cambia el hook", 21.3, "#7B4DFF", "↺", "NADIE TE DICE ESTO"],
                                                     ["Colores", "cambia la paleta", 22.4, "#E8457A", "◐", ""]]},
    {"tipo": "grilla", "de": 25.0, "a": 28.5, "cantidad": 30, "t_destaca": 26.8, "texto": "30 chances de pegar"},
    {"tipo": "terminal", "de": 28.5, "a": 32.0, "comando": "renderizá las 30 variaciones", "t_comando": 28.8,
       "lineas": ["reel_01.mp4 · gancho 1 · cálido", "reel_02.mp4 · gancho 2 · frío"], "t_lineas": 29.8,
       "contador": {"texto": "créditos de video usados", "valor": "0", "t": 31.0}},
    {"tipo": "cta", "de": 32.0, "a": 35.0, "palabra": "IA", "abajo": "y te mando todo por DM ↓"},
    {"tipo": "placa_final", "de": 35.0, "a": 37.0}
  ],
  "musica": "musica-1.mp3", "volumen": 0.30, "subida": 99
}
Salida: <carpeta>/final_e4.mp4  (proyecto editable en <carpeta>/e4/)"""
import html
import json
import os
import re
import shutil
import subprocess
import sys

import studio_home as _home
if not _home.hyperframes_enabled():
    sys.exit("Los estilos animados (HyperFrames) están desactivados. Ver docs/LOCAL_MODE.md.")
HF = _home.hyperframes_cmd()
if not os.path.exists(HF[-1]) or _home.hyperframes_state() is None:
    sys.exit("Faltan los estilos animados: correr «python animados.py instalar» en estudio-ia/paquete.")
D = os.path.abspath(sys.argv[1])
P = os.path.join(D, "e4")
R = os.path.join(D, "recepcion")
BR, PAL = os.path.join(R, "bruto.mp4"), os.path.join(R, "palabras_bruto.json")
plan = json.load(open(os.path.join(D, "plan_e4.json"), encoding="utf-8"))
WORKERS = sys.argv[sys.argv.index("--workers") + 1] if "--workers" in sys.argv else "auto"


def sh(*a, cwd=None, env=None):
    r = subprocess.run(a, capture_output=True, text=True, cwd=cwd, env=env)
    if r.returncode:
        print((r.stdout or "")[-1500:], (r.stderr or "")[-2500:]); sys.exit(1)
    return r


info = json.loads(sh("ffprobe", "-v", "error", "-protocol_whitelist", "file", "-select_streams", "v:0", "-show_entries", "stream=width,height:format=duration",
                     "-of", "json", BR).stdout)
W, H = info["streams"][0]["width"], info["streams"][0]["height"]
DUR = round(float(info["format"]["duration"]), 2)
# todo se disena en un lienzo vertical 1080x1920; en horizontal ese lienzo va escalado en el centro
SW, SH_ = 1080, 1920
ESC = 1 if H > W else H / SH_
OFX = 0 if H > W else (W - SW * ESC) / 2
m = plan.get("marca", {})
AC, FONDO, TINTA = m.get("acento", "#E4572E"), m.get("fondo", "#F3E6D8"), m.get("tinta", "#2A1F1A")
VERDE, GRIS = m.get("verde", "#22A55A"), "#8F8379"
rgb = lambda h: ",".join(str(int(h.lstrip("#")[i:i + 2], 16)) for i in (0, 2, 4))
ACR = rgb(AC)

os.makedirs(os.path.join(P, "compositions"), exist_ok=True)
os.makedirs(os.path.join(P, "assets", "img"), exist_ok=True)
shutil.copy(BR, os.path.join(P, "assets", "cam.mp4"))

BASE_CSS = f"""*{{box-sizing:border-box}} #root{{position:absolute;inset:0;}}
#lz{{position:absolute;left:{OFX:.0f}px;top:0;width:{SW}px;height:{SH_}px;transform:scale({ESC:.4f});transform-origin:0 0;font-family:Inter;color:{TINTA}}}
em{{font-family:'Playfair Display';font-style:italic;font-weight:600;color:{AC}}}
.over{{font-family:'JetBrains Mono';font-weight:700;letter-spacing:.28em;font-size:24px;color:{AC};text-transform:uppercase}}
.card{{position:absolute;background:#FBF7F2;border-radius:30px;box-shadow:0 2px 0 rgba(255,255,255,.8) inset,0 30px 70px rgba(80,50,30,.18),0 6px 16px rgba(80,50,30,.08)}}
.win{{position:absolute;border-radius:26px;overflow:hidden;background:#FBF7F2;box-shadow:0 30px 70px rgba(80,50,30,.2),0 6px 16px rgba(80,50,30,.08)}}
.bar{{height:58px;display:flex;align-items:center;gap:10px;padding:0 22px;background:#F1E9E0;font-size:22px;color:#6f6359;font-weight:700}}
.d{{width:15px;height:15px;border-radius:50%}}
.pill{{display:inline-flex;align-items:center;gap:12px;padding:12px 26px;border-radius:40px;background:#FBF7F2;font-weight:800;font-size:28px;
  box-shadow:0 12px 30px rgba(80,50,30,.16)}}
.ok{{display:inline-flex;align-items:center;justify-content:center;width:34px;height:34px;border-radius:50%;background:{VERDE};color:#fff;font-weight:900;font-size:20px}}
.mono{{font-family:'JetBrains Mono'}}"""
DOTS = '<span class="d" style="background:#EE6A5F"></span><span class="d" style="background:#F5BE4F"></span><span class="d" style="background:#62C554"></span>'
SC = []  # (cid, a, b, z)


def escena(cid, a, b, body, css="", js="", z=5):
    open(os.path.join(P, "compositions", f"{cid}.html"), "w", encoding="utf-8").write(f"""<template>
<style>{BASE_CSS}
{css}</style>
<div id="root" data-composition-id="{cid}" data-width="{W}" data-height="{H}"><div id="lz">
{body}
</div></div>
<script>
const tl = gsap.timeline({{ paused: true }});
{js}
window.__timelines["{cid}"] = tl;
</script>
</template>""")
    SC.append((cid, a, b, z))


rel = lambda t, a: max(0.05, float(t) - a)
entra = lambda sel, t, desde="y:40": (f'tl.fromTo("{sel}",{{opacity:0,{desde}}},{{opacity:1,{desde.split(":")[0]}:{1 if desde.startswith("scale") else 0},'
                                      f'duration:.45,ease:"back.out(1.6)"}},{t:.2f});')
sale = lambda sel, d: f'tl.to("{sel}",{{opacity:0,y:-30,duration:.28,ease:"power2.in"}},{max(.1, d - .32):.2f});'
TEL = (260, 300, 560, 996)  # celular por defecto: left, top, ancho, alto (lienzo 1080x1920)
fotos = {}


def foto(t):
    """cuadro fijo del corte en el segundo t (para el 'antes' y la grilla)"""
    k = f"{t:.1f}"
    if k not in fotos:
        dst = os.path.join(P, "assets", "img", f"cuadro_{k.replace('.', '_')}.jpg")
        if not os.path.exists(dst):
            sh("ffmpeg", "-y", "-v", "error", "-ss", f"{max(0, min(t, DUR - .2)):.2f}", "-protocol_whitelist", "file", "-i", BR, "-frames:v", "1", "-vf", "scale=540:-2", "-q:v", "3", dst)
        fotos[k] = f"assets/img/{os.path.basename(dst)}"
    return fotos[k]


def telefono_html(id_, x, y, w, h, img="", filtro=""):
    return (f'<div id="{id_}" style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;border-radius:{w * .12:.0f}px;background:#1d1a18;'
            f'padding:{w * .025:.0f}px;box-shadow:0 30px 70px rgba(60,40,25,.35)"><div style="width:100%;height:100%;border-radius:{w * .1:.0f}px;overflow:hidden;'
            f'background:url({img}) center/cover;filter:{filtro or "none"}"></div></div>')


estados = []  # (a, b, estado_del_celular)
for n, e in enumerate(plan.get("escenas", [])):
    t, a, b = e["tipo"], float(e["de"]), float(e["a"]); d = b - a; cid = f"e{n}"
    over = html.escape(e.get("arriba", "")); txt = e.get("texto", "")
    est = e.get("telefono")  # [x, y, escala] -> el celular queda visible en esa posicion
    if t == "gancho":
        num = ""
        js = entra(f"#{cid}-t", .1)
        if e.get("numero") is not None:
            num = (f'<div id="{cid}-n" style="position:absolute;left:0;right:0;top:620px;text-align:center;font-weight:900;font-size:340px;line-height:1;'
                   f'color:{AC};text-shadow:0 18px 40px rgba({ACR},.25)">{e.get("desde", 0)}</div>'
                   f'<div id="{cid}-ab" style="position:absolute;left:0;right:0;top:980px;text-align:center;font-family:\'Playfair Display\';font-style:italic;'
                   f'font-size:64px;color:{TINTA}">{e.get("abajo", "")}</div>')
            js += (entra(f"#{cid}-n", .35, "scale:.6") +
                   f'const o{n}={{v:{e.get("desde", 0)}}};tl.to(o{n},{{v:{e["numero"]},duration:{min(1.8, d - .8):.2f},ease:"power2.out",'
                   f'onUpdate:()=>{{document.querySelector("#{cid}-n").textContent=Math.round(o{n}.v)}}}},0.45);' + entra(f"#{cid}-ab", .9))
        escena(cid, a, b, f'<div id="{cid}-t" style="position:absolute;left:70px;right:70px;top:190px;text-align:center"><div class="over">{over}</div>'
                          f'<div style="font-weight:800;font-size:76px;line-height:1.08;margin-top:22px">{txt}</div></div>{num}', "", js + sale(f"#lz > div", d))
        est = est or "oculto"
    elif t == "telefono":
        lab = (f'<div id="{cid}-l" class="pill" style="position:absolute;left:50%;top:{TEL[1] + TEL[3] - 34}px;transform:translateX(-50%)">'
               f'<span style="width:12px;height:12px;border-radius:50%;background:{AC}"></span>{e.get("etiqueta", "")}</div>') if e.get("etiqueta") else ""
        rec = (f'<div id="{cid}-r" style="position:absolute;left:{TEL[0] + 50}px;top:{TEL[1] + 50}px;padding:8px 18px;border-radius:12px;background:rgba(0,0,0,.6);'
               f'color:#fff;font-family:\'JetBrains Mono\';font-size:22px;z-index:2">● REC</div>') if e.get("rec") else ""
        escena(cid, a, b, lab + rec, "", (entra(f"#{cid}-l", .25, "y:20") if lab else "") +
               (f'tl.fromTo("#{cid}-r",{{opacity:1}},{{opacity:.2,duration:.5,yoyo:true,repeat:{max(1, int(d / .5) - 1)}}},0);' if rec else ""), z=7)
        est = est or "centro"
    elif t == "ventana":
        filas, js = "", entra(f"#{cid}-w", .05, "scale:.92") + entra(f"#{cid}-q", .35, "y:16")
        for i, (x, s, ti, tipo) in enumerate(e.get("filas", [])):
            der = ""
            if tipo == "toggle":
                der = (f'<span style="margin-left:auto;width:74px;height:40px;border-radius:20px;background:#d8cfc6;position:relative" id="{cid}-tg{i}">'
                       f'<span id="{cid}-tk{i}" style="position:absolute;left:4px;top:4px;width:32px;height:32px;border-radius:50%;background:#fff;box-shadow:0 2px 6px rgba(0,0,0,.2)"></span></span>')
                js += (f'tl.to("#{cid}-tg{i}",{{backgroundColor:"{VERDE}",duration:.2}},{rel(ti, a) + .35:.2f});'
                       f'tl.to("#{cid}-tk{i}",{{x:34,duration:.25,ease:"back.out(2)"}},{rel(ti, a) + .35:.2f});')
            elif tipo == "ok":
                der = (f'<span id="{cid}-ok{i}" style="margin-left:auto;padding:8px 18px;border-radius:20px;background:rgba(34,165,90,.12);color:{VERDE};'
                       f'font-weight:800;font-size:22px">✓ Agregado</span>')
                js += entra(f"#{cid}-ok{i}", rel(ti, a) + .35, "scale:.5")
            filas += (f'<div id="{cid}-f{i}" style="display:flex;align-items:center;gap:22px;margin:16px 0;padding:22px 26px;border-radius:20px;background:#fff;'
                      f'border:1.5px solid #ece2d8"><span class="mono" style="width:58px;height:58px;border-radius:14px;background:#F3ECE4;display:inline-flex;'
                      f'align-items:center;justify-content:center;font-size:30px">{"📄" if "." in x else "⚙"}</span><span><div style="font-weight:800;font-size:32px"'
                      f'{" class=mono" if "." in x else ""}>{html.escape(x)}</div><div style="font-size:22px;color:{GRIS}">{html.escape(s)}</div></span>{der}</div>')
            js += entra(f"#{cid}-f{i}", rel(ti, a), "y:24")
        sec = f'<div class="over" style="color:{GRIS};margin-top:40px;font-size:20px">{html.escape(e.get("seccion", ""))}</div>' if e.get("seccion") else ""
        escena(cid, a, b, f'<div class="win" id="{cid}-w" style="left:90px;right:90px;top:260px;min-height:900px"><div class="bar">{DOTS}'
                          f'<span style="margin:0 auto;padding-right:70px">✳ {html.escape(e.get("titulo", "Claude"))}</span></div>'
                          f'<div style="padding:46px 50px"><div id="{cid}-q" style="text-align:center"><div style="font-size:54px;color:{AC}">✳</div>'
                          f'<div style="font-family:\'Playfair Display\';font-style:italic;font-size:58px;margin-top:10px">{html.escape(e.get("pregunta", ""))}</div></div>'
                          f'{sec}{filas}</div></div>', "", js + sale(f"#{cid}-w", d))
    elif t == "archivo":
        dest, js = "", entra(f"#{cid}-c", .1) + entra(f"#{cid}-doc", .25, "rotation:-12")
        if e.get("destino"):
            dest = (f'<div id="{cid}-ar" style="position:absolute;left:470px;top:820px;width:120px;border-top:4px dashed {AC};transform-origin:left"></div>'
                    f'<div id="{cid}-de" class="card" style="left:590px;top:620px;width:400px;height:420px;display:flex;flex-direction:column;align-items:center;'
                    f'justify-content:center;text-align:center;padding:30px"><div style="font-size:60px;color:{AC}">✳</div>'
                    f'<div style="font-weight:800;font-size:54px;line-height:1.1;margin-top:14px">{e["destino"]}</div></div>')
            js += (f'tl.fromTo("#{cid}-ar",{{scaleX:0}},{{scaleX:1,duration:.35}},{rel(e.get("t_destino", a + 1), a) - .2:.2f});' +
                   entra(f"#{cid}-de", rel(e.get("t_destino", a + 1), a), "scale:.7") +
                   f'tl.to("#{cid}-doc",{{x:-150,duration:.5,ease:"power2.inOut"}},{rel(e.get("t_destino", a + 1), a) - .5:.2f});')
        escena(cid, a, b, f'<div id="{cid}-c" class="pill" style="position:absolute;left:50%;top:420px;transform:translateX(-50%);font-size:24px">'
                          f'<span style="width:12px;height:12px;border-radius:3px;background:{AC}"></span>{over}</div>'
                          f'<div id="{cid}-doc" class="card" style="left:{390 if not dest else 240}px;top:620px;width:300px;height:400px;padding:40px 34px">'
                          + "".join(f'<div style="height:14px;border-radius:7px;background:#E8DED3;margin:0 0 22px;width:{w}%"></div>' for w in (90, 70, 84, 60)) +
                          f'<div class="mono" style="position:absolute;left:30px;bottom:40px;font-size:30px;color:{AC};font-weight:700">{html.escape(e.get("nombre", ""))}</div></div>'
                          + dest, "", js + sale(f"#lz > div", d))
        est = est or "oculto"
    elif t == "antes_despues":
        tw, th = 336, 598
        js = (entra(f"#{cid}-a", .1, "x:-60") + entra(f"#{cid}-ca", .3, "y:16") +
              entra(f"#{cid}-mid", rel(e.get("t_despues", a + 1), a) - .3, "scale:.3") + entra(f"#{cid}-cd", rel(e.get("t_despues", a + 1), a), "y:16"))
        tit = ""
        if e.get("titulo"):
            tit = (f'<div id="{cid}-tt" style="position:absolute;left:622px;top:560px;width:{tw - 30}px;text-align:center;font-weight:900;font-size:38px;line-height:1.05;'
                   f'color:#fff;text-shadow:0 3px 10px rgba(0,0,0,.7)">{html.escape(e["titulo"])}</div>')
            js += entra(f"#{cid}-tt", rel(e.get("t_despues", a + 1), a) + .25, "scale:.6")
        escena(cid, a, b, telefono_html(f"{cid}-a", 152, 461, tw, th, foto(a + .3), "saturate(.75) brightness(.95)") +
               f'<div id="{cid}-ca" class="pill mono" style="position:absolute;left:170px;top:400px;font-size:22px">ANTES · crudo</div>'
               f'<div id="{cid}-mid" style="position:absolute;left:500px;top:715px;width:84px;height:84px;border-radius:50%;background:#FBF7F2;display:flex;'
               f'align-items:center;justify-content:center;font-size:44px;color:{AC};box-shadow:0 10px 30px rgba(80,50,30,.2)">✳</div>'
               f'<div id="{cid}-cd" class="pill mono" style="position:absolute;left:630px;top:400px;font-size:22px;background:{AC};color:#fff">DESPUÉS · editado ✓</div>'
               + tit, "", js + sale(f"#lz > div", d), z=7)
        est = est or [220, -38, .6]
    elif t == "chips":
        y0 = e.get("y", 1080 if est else 640)
        items = e.get("items", [])
        cols = ["#7B4DFF", "#2F80ED", "#E8457A", "#F2994A", "#22A55A", "#9B51E0"]
        ch = "".join(f'<span class="pill" id="{cid}-{i}" style="font-size:28px;margin:10px"><span style="width:12px;height:12px;border-radius:50%;'
                     f'background:{cols[i % 6]}"></span>{html.escape(x)} <span class="ok">✓</span></span>' for i, (x, _) in enumerate(items))
        escena(cid, a, b, f'<div style="position:absolute;left:60px;right:60px;top:{y0}px;display:flex;flex-wrap:wrap;justify-content:center">{ch}</div>', "",
               "".join(entra(f"#{cid}-{i}", rel(ti, a), "scale:.6") for i, (_, ti) in enumerate(items)) + sale(f"#lz .pill", d), z=7)
        est = est or "oculto"
    elif t == "comparacion":
        pe, ga = e["perdedor"], e["ganador"]
        lin = lambda ls, c, ok: "".join(f'<div style="display:flex;gap:14px;align-items:center;font-size:26px;margin:12px 0;color:{c}">'
                                        f'{"<span class=ok style=width:30px;height:30px;font-size:17px>✓</span>" if ok else "·"} {html.escape(x)}</div>' for x in ls)
        js = (entra(f"#{cid}-p", .1, "x:-50") + entra(f"#{cid}-g", .35, "x:50") +
              f'tl.to("#{cid}-p",{{opacity:.45,rotation:-4,y:30,duration:.4}},{rel(e.get("t_tacha", a + 1), a):.2f});' +
              entra(f"#{cid}-tr", rel(e.get("t_tacha", a + 1), a), "scale:.4") +
              f'tl.fromTo("#{cid}-b",{{scale:.6,opacity:0}},{{scale:1,opacity:1,duration:.4,ease:"back.out(2.5)"}},{rel(e.get("t_elige", a + 2), a):.2f});'
              f'tl.to("#{cid}-g",{{scale:1.05,duration:.3,ease:"power2.out"}},{rel(e.get("t_elige", a + 2), a):.2f});')
        escena(cid, a, b, f'<div id="{cid}-p" class="card" style="left:70px;top:520px;width:430px;height:600px;padding:40px;color:{GRIS};background:#F2ECE6">'
                          f'<div style="width:70px;height:70px;border-radius:50%;background:#e3dbd2;margin-bottom:22px"></div>'
                          f'<div style="font-weight:800;font-size:38px">{pe["nombre"]}</div><div style="font-weight:900;font-size:72px;margin:18px 0">{html.escape(pe["precio"])}</div>'
                          f'{lin(pe.get("lineas", []), GRIS, False)}</div>'
                          f'<div id="{cid}-tr" style="position:absolute;left:60px;top:1080px;font-size:80px">🗑</div>'
                          f'<div id="{cid}-g" class="card" style="left:540px;top:460px;width:470px;height:700px;padding:44px;border:3px solid {AC}">'
                          f'<div style="position:absolute;top:-24px;left:50%;transform:translateX(-50%);padding:8px 22px;border-radius:20px;background:{AC};color:#fff;'
                          f'font-weight:800;font-size:20px;white-space:nowrap;letter-spacing:.1em">★ MEJOR OPCIÓN</div>'
                          f'<div style="font-size:50px;color:{AC}">✳</div><div style="font-weight:800;font-size:44px;margin-top:10px">{ga["nombre"]}</div>'
                          f'<div style="font-weight:900;font-size:80px;margin:16px 0;color:{AC}">{html.escape(ga["precio"])}</div>{lin(ga.get("lineas", []), TINTA, True)}'
                          f'<div id="{cid}-b" style="position:absolute;left:44px;right:44px;bottom:40px;padding:20px;border-radius:16px;background:{VERDE};color:#fff;'
                          f'text-align:center;font-weight:900;font-size:32px">✓ Elegido</div></div>', "", js + sale(f"#lz > div", d))
        est = est or "oculto"
    elif t == "tarjetas":
        items = e.get("items", [])
        cards, js = "", ""
        for i, it in enumerate(items):
            tit_, sub, ti = it[0], it[1], it[2]
            col = it[3] if len(it) > 3 else AC; ico = it[4] if len(it) > 4 else "✦"; tag = it[5] if len(it) > 5 else ""
            pill = (f'<span style="margin-left:auto;padding:12px 22px;border-radius:14px;background:linear-gradient(135deg,{col},#B07CFF);color:#fff;'
                    f'font-weight:900;font-size:22px;transform:rotate(-3deg);white-space:nowrap">"{html.escape(tag)}"</span>') if tag else ""
            cards += (f'<div id="{cid}-{i}" class="card" style="left:70px;right:70px;top:{300 + i * 210}px;height:180px;display:flex;align-items:center;gap:28px;padding:0 34px">'
                      f'<span style="width:110px;height:110px;border-radius:28px;background:{col};color:#fff;display:inline-flex;align-items:center;justify-content:center;'
                      f'font-size:58px;font-weight:900;box-shadow:0 12px 26px rgba(0,0,0,.18)">{ico}</span><span><div class="mono" style="font-size:18px;color:{GRIS}">'
                      f'0{i + 1} · CAMBIA</div><div style="font-weight:900;font-size:50px">{html.escape(tit_)}</div><div style="font-family:\'Playfair Display\';'
                      f'font-style:italic;font-size:30px;color:{GRIS}">{html.escape(sub)}</div></span>{pill}</div>')
            js += entra(f"#{cid}-{i}", rel(ti, a), "x:-70")
        escena(cid, a, b, cards, "", js + sale(f"#lz .card", d))
        est = est or "oculto"
    elif t == "grilla":
        n_ = int(e.get("cantidad", 30)); cols = 5; rows = -(-n_ // cols)
        gx = gy = 18; th = min(299, (1020 - (rows - 1) * gy) / rows); tw = th * 9 / 16
        x0 = (SW - (cols * tw + (cols - 1) * gx)) / 2; y0 = 200
        im = foto(a + d / 2)
        filtros = ["none", "hue-rotate(40deg) saturate(1.4)", "hue-rotate(-30deg)", "saturate(.3)", "hue-rotate(180deg) saturate(1.3)", "sepia(.6)",
                   "contrast(1.3) saturate(1.5)", "hue-rotate(90deg)", "brightness(1.15) saturate(1.2)", "grayscale(1)"]
        top = sorted({(i * 7 + 3) % n_ for i in range(3)})
        tiles = "".join(f'<div id="{cid}-{i}" style="position:absolute;left:{x0 + (i % cols) * (tw + gx):.0f}px;top:{y0 + (i // cols) * (th + gy):.0f}px;width:{tw:.0f}px;height:{th:.0f}px;'
                        f'border-radius:16px;background:url({im}) center/cover;filter:{filtros[i % len(filtros)]};box-shadow:0 8px 18px rgba(60,40,25,.25)">'
                        f'{"<span id=" + cid + "-v" + str(i) + " style=position:absolute;left:10px;bottom:10px;padding:4px_10px;border-radius:8px;background:rgba(0,0,0,.7);color:#fff;font-size:20px;font-weight:800;opacity:0>▶ " + ("1,1M", "371K", "90K")[top.index(i)] + "</span>" if i in top else ""}</div>'
                        for i in range(n_)).replace("padding:4px_10px", "padding:4px 10px")
        js = "".join(f'tl.fromTo("#{cid}-{i}",{{opacity:0,scale:.6}},{{opacity:1,scale:1,duration:.3,ease:"back.out(2)"}},{.05 + i * min(.04, 1.2 / n_):.2f});' for i in range(n_))
        td = rel(e.get("t_destaca", a + d * .5), a)
        js += f'tl.to("#{cid} [id^={cid}-]:not(.top)",{{opacity:.35,duration:.3}},{td:.2f});'
        for i in top:
            js += (f'tl.to("#{cid}-{i}",{{scale:1.45,zIndex:5,opacity:1,boxShadow:"0 0 0 5px {AC},0 20px 40px rgba(60,40,25,.4)",duration:.4,ease:"back.out(1.8)"}},{td + .05:.2f});'
                   f'tl.to("#{cid}-v{i}",{{opacity:1,duration:.2}},{td + .3:.2f});')
        js = js.replace(f'"#{cid} [id^={cid}-]:not(.top)"', "[" + ",".join(f'"#{cid}-{i}"' for i in range(n_) if i not in top) + "]")
        chip = (f'<div id="{cid}-c" class="pill mono" style="position:absolute;left:50%;top:{y0 + rows * (th + gy) + 10:.0f}px;transform:translateX(-50%);'
                f'background:{TINTA};color:#fff;font-size:24px">{html.escape(txt)}</div>') if txt else ""
        escena(cid, a, b, tiles + chip, "", js + (entra(f"#{cid}-c", td + .3, "y:14") if chip else "") + sale(f"#lz > div", d))
        est = est or "oculto"
    elif t == "terminal":
        cmd = e.get("comando", "")
        lns = "".join(f'<div id="{cid}-l{i}" style="margin:8px 0;color:#D7CFC6"><span style="color:{VERDE}">✓</span> {html.escape(x)}</div>'
                      for i, x in enumerate(e.get("lineas", [])))
        js = (entra(f"#{cid}-w", .05, "scale:.92") +
              f'(()=>{{const o={{n:0}};tl.to(o,{{n:{len(cmd)},duration:{min(1.4, .05 * len(cmd)):.2f},ease:"none",onUpdate:()=>{{'
              f'document.querySelector("#{cid}-cmd").textContent={json.dumps(cmd)}.slice(0,Math.round(o.n))}}}},{rel(e.get("t_comando", a + .3), a):.2f});}})();')
        tl0 = rel(e.get("t_lineas", a + 1.2), a)
        js += "".join(entra(f"#{cid}-l{i}", tl0 + i * .22, "x:-16") for i in range(len(e.get("lineas", []))))
        cont = ""
        if e.get("contador"):
            c = e["contador"]
            cont = (f'<div id="{cid}-k" class="card" style="left:90px;right:90px;top:1170px;height:120px;display:flex;align-items:center;padding:0 40px;font-weight:800;'
                    f'font-size:30px">{html.escape(c["texto"])}<span style="flex:1;height:8px;border-radius:4px;background:#ece2d8;margin:0 26px"></span>'
                    f'<span class="mono" style="font-size:56px;color:{VERDE}">{html.escape(str(c["valor"]))}</span></div>')
            js += entra(f"#{cid}-k", rel(c.get("t", b - 1.2), a), "y:30")
        escena(cid, a, b, f'<div class="win" id="{cid}-w" style="left:90px;right:90px;top:380px;height:740px;background:#1E1A17">'
                          f'<div class="bar" style="background:#2A2522;color:#bdb3aa">{DOTS}<span style="margin-left:14px">✳ Claude Code</span></div>'
                          f'<div class="mono" style="padding:34px 40px;font-size:27px"><div style="padding:18px 22px;border-radius:12px;border:1.5px solid #3a332e;color:#fff">'
                          f'<span style="color:{AC}">›</span> <span id="{cid}-cmd"></span><span style="color:{AC}">▍</span></div>'
                          f'<div style="margin-top:26px">{lns}</div></div></div>{cont}', "", js + sale(f"#lz > div", d))
        est = est or "oculto"
    elif t == "cta":
        escena(cid, a, b, f'<div id="{cid}-c" class="card" style="left:150px;right:150px;top:560px;height:560px;text-align:center;padding-top:80px">'
                          f'<div style="font-weight:900;font-size:96px">{html.escape(e.get("arriba", "Comentá"))}</div>'
                          f'<div id="{cid}-p" style="display:inline-block;margin-top:40px;padding:26px 90px;border-radius:80px;background:{AC};color:#fff;font-weight:900;'
                          f'font-size:110px;box-shadow:0 18px 40px rgba({ACR},.45)">"{html.escape(e.get("palabra", "INFO"))}"</div>'
                          f'<div style="font-family:\'Playfair Display\';font-style:italic;font-size:40px;margin-top:46px;color:{GRIS}">{html.escape(e.get("abajo", ""))}</div></div>',
               "", entra(f"#{cid}-c", .05, "scale:.85") + entra(f"#{cid}-p", .4, "scale:.4") +
               f'tl.to("#{cid}-p",{{scale:1.06,duration:.45,ease:"sine.inOut",yoyo:true,repeat:{max(1, int(d / .45) - 2)}}},.9);', z=7)
        est = est or "oculto"
    elif t == "placa_final":
        escena(cid, a, b, f'<div id="{cid}-bg" style="position:absolute;inset:0;background:{FONDO}"></div>'
                          f'<div style="position:absolute;top:760px;left:0;right:0;text-align:center"><div id="{cid}-n" style="font-weight:900;font-size:76px;letter-spacing:.06em;padding:0 70px;overflow-wrap:anywhere">'
                          f'{html.escape(m.get("nombre", ""))}</div><div id="{cid}-b" style="display:inline-block;margin-top:50px;padding:24px 60px;border-radius:60px;'
                          f'background:{AC};color:#fff;font-weight:900;font-size:40px">{html.escape(m.get("cierre", "Seguime"))}</div></div>', "",
               f'tl.fromTo("#{cid}-bg",{{opacity:0}},{{opacity:1,duration:.4}},0);' + entra(f"#{cid}-n", .25, "scale:1.15") + entra(f"#{cid}-b", .8, "scale:.6"), z=9)
        est = est or "oculto"
    else:
        sys.exit(f"Tipo de escena desconocido: {t}")
    estados.append((a, b, est or "oculto"))

# ---------- subtitulos: 1 a 3 palabras, grandes, centrados debajo del celular ----------
FIX = {k.lower(): v for k, v in plan.get("correcciones", {}).items()}
CLAVES = [c.lower() for c in plan.get("claves", [])]
limpia = lambda w: FIX.get(re.sub(r"[.,;:]+$", "", w).lower(), re.sub(r"[.,;:]+$", "", w))
es_clave = lambda w: any(limpia(w).lower().startswith(c) for c in CLAVES)
words = json.load(open(PAL, encoding="utf-8"))
chunks, cur = [], []
for w, t, _ in words:
    if t >= DUR - 0.05:
        continue
    cur.append((limpia(w), t, w))
    if len(cur) == 3 or w.endswith((".", ",", "?", "!")) or es_clave(w):
        chunks.append(cur); cur = []
if cur:
    chunks.append(cur)
ch_html, ch_js = [], []
for i, ch in enumerate(chunks):
    a = ch[0][1]; nxt = chunks[i + 1][0][1] if i + 1 < len(chunks) else DUR
    sp = "".join((f'<em id="w{i}_{j}">{html.escape(w)}</em> ' if es_clave(r) else f'<span id="w{i}_{j}">{html.escape(w)}</span> ')
                 for j, (w, _, r) in enumerate(ch))
    ch_html.append(f'<div id="cap{i}" class="clip cap" data-start="{a:.2f}" data-duration="{max(.25, min(nxt - a, max(1.6, ch[-1][1] - a + .8))):.2f}">{sp}</div>')
    ch_js += [f'tl.fromTo("#w{i}_{j}",{{opacity:.15}},{{opacity:1,duration:.12}},{t:.2f});' for j, (_, t, _) in enumerate(ch)]
open(os.path.join(P, "compositions", "subs.html"), "w", encoding="utf-8").write(f"""<template>
<style>{BASE_CSS}
.cap{{position:absolute;left:{OFX + 40 * ESC:.0f}px;width:{(SW - 80) * ESC:.0f}px;top:{1395 * ESC:.0f}px;text-align:center;font-family:Inter;font-weight:800;
  font-size:{64 * ESC:.0f}px;color:{TINTA};line-height:1.15}} .cap em{{font-size:{72 * ESC:.0f}px;color:{AC}}} .cap span,.cap em{{display:inline-block}}</style>
<div id="root" data-composition-id="subs" data-width="{W}" data-height="{H}">
{chr(10).join(ch_html)}
</div>
<script>
const tl = gsap.timeline({{ paused: true }});
{chr(10).join(ch_js)}
window.__timelines["subs"] = tl;
</script>
</template>""")
SC.append(("subs", 0, DUR, 8))

# ---------- celular con la persona: aparece cuando no hay escena encima ----------
def estado_js(est):
    if est == "centro":
        return "x:0,y:0,scale:1,opacity:1"
    if est == "oculto":
        return "x:0,y:80,scale:.82,opacity:0"
    x, y, s = est
    return f"x:{x},y:{y},scale:{s},opacity:1"


cel = []
estados.sort()
for i, (a, b, est) in enumerate(estados):
    cel.append(f'tl.to("#tel",{{{estado_js(est)},duration:.45,ease:"power3.inOut"}},{max(0, a - .1):.2f});')
    sig = estados[i + 1][0] if i + 1 < len(estados) else None
    if sig is None or sig - b > 0.8:  # huecos cortos: el celular no vuelve al centro
        cel.append(f'tl.to("#tel",{{x:0,y:0,scale:1,opacity:1,duration:.45,ease:"power3.inOut"}},{b - .15:.2f});')
if estados and estados[0][0] < .05 and estados[0][2] == "oculto":
    INICIO = f'gsap.set("#tel",{{{estado_js("oculto")}}});'
else:
    INICIO = ""

host = lambda cid, a, b, z: (f'<div id="{cid}" data-composition-id="{cid}" data-composition-src="compositions/{cid}.html" data-start="{a:.2f}" '
                             f'data-duration="{b - a:.2f}" data-track-index="{z}" data-track-kind="{"captions" if cid == "subs" else "graphics"}" '
                             f'data-width="{W}" data-height="{H}" style="z-index:{z}"></div>')
tx, ty, tw, th = TEL
_home.copy_gsap(P)
_home.copy_fonts(P)
open(os.path.join(P, "index.html"), "w", encoding="utf-8").write(f"""<!doctype html>
<html><head><meta charset="utf-8">
<link rel="stylesheet" href="fuentes.css">
<script src="gsap.min.js"></script></head>
<body style="margin:0;background:{FONDO}">
<div id="root" data-composition-id="main" data-start="0" data-duration="{DUR}" data-width="{W}" data-height="{H}">
 <div id="bg" style="position:absolute;inset:0;z-index:0;background:radial-gradient(ellipse at 50% 38%,#FFF8F1 0%,{FONDO} 55%,#E9D7C6 100%)"></div>
 <div id="grano" style="position:absolute;inset:0;z-index:1;opacity:.35;mix-blend-mode:multiply;background-image:url(&quot;data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='220' height='220'><filter id='n'><feTurbulence type='fractalNoise' baseFrequency='.9' numOctaves='2'/><feColorMatrix values='0 0 0 0 .55 0 0 0 0 .45 0 0 0 0 .38 0 0 0 .22 0'/></filter><rect width='100%25' height='100%25' filter='url(%23n)'/></svg>&quot;)"></div>
 <div id="tel" style="position:absolute;left:{OFX + tx * ESC:.0f}px;top:{ty * ESC:.0f}px;width:{tw * ESC:.0f}px;height:{th * ESC:.0f}px;z-index:6;border-radius:{tw * ESC * .12:.0f}px;
   background:#1d1a18;padding:{tw * ESC * .025:.0f}px;box-shadow:0 34px 80px rgba(60,40,25,.38);transform-origin:50% 50%">
  <div style="width:100%;height:100%;border-radius:{tw * ESC * .1:.0f}px;overflow:hidden;position:relative">
   <video id="camv" class="clip" src="assets/cam.mp4" data-start="0" data-duration="{DUR}" data-has-audio="true" style="width:100%;height:100%;object-fit:cover"></video>
  </div></div>
 {"".join(host(*s) for s in SC)}
</div>
<script>
{INICIO}
const tl = gsap.timeline({{ paused: true }});
{chr(10).join(cel)}
window.__timelines["main"] = tl;
</script>
</body></html>""")
print(f"proyecto E4 armado: {len(SC) - 1} escenas, {len(chunks)} bloques de subtitulos -> {P}")
if "--solo-armar" in sys.argv:
    sys.exit(0)

# ---------- render + musica ----------
SIN = os.path.join(D, "_e4_sin_musica.mp4")
print("renderizando con HyperFrames...", flush=True)
sh(*HF, "render", P, "-o", SIN, "--quality", "draft" if "--borrador" in sys.argv else "looks", "--workers", WORKERS,
   env=_home.hyperframes_env())   # pinned browser, no telemetry or update check: nothing is downloaded meanwhile
SAL = os.path.join(D, "final_e4.mp4")
mus = plan.get("musica")
if mus:
    mus = mus if os.path.isabs(mus) else os.path.join(D, mus)
    vol, s = plan.get("volumen", 0.30), plan.get("subida", DUR + 1)
    sh("ffmpeg", "-y", "-v", "error", "-protocol_whitelist", "file", "-i", SIN, "-stream_loop", "-1", "-protocol_whitelist", "file", "-i", mus, "-filter_complex",
       f"[1:a]atrim=0:{DUR:.2f},asetpts=PTS-STARTPTS,afade=t=in:d=0.6,volume='if(gte(t,{s:.2f}),{vol * 1.35:.3f},{vol:.3f})':eval=frame,"
       f"afade=t=out:st={max(0, DUR - 2.6):.2f}:d=2.6[mus];[0:a]asplit[voz][vk];"
       "[mus][vk]sidechaincompress=threshold=0.06:ratio=3.5:attack=30:release=500:makeup=1[musd];"
       "[voz][musd]amix=inputs=2:normalize=0:duration=first,loudnorm=I=-14:TP=-1.5:LRA=11[a]",
       "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", SAL)
    os.remove(SIN)
else:
    os.replace(SIN, SAL)
print(f"LISTO: {SAL}")

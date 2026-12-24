"""EDICION COMPLETA · estilo E3 "Motion UI con presentador". Corre sobre el corte APROBADO (recepcion/bruto.mp4).
Arma un proyecto HyperFrames (HTML -> video) desde <carpeta>/plan_e3.json, lo renderiza y le mezcla la musica.
Uso: python armar_e3.py <carpeta> [--solo-armar] [--workers 2] [--borrador]
Requiere Node.js 22+ y HyperFrames instalado con npm ci (ver docs/LOCAL_MODE.md); desactivado por defecto.

plan_e3.json  (TODOS los tiempos en segundos del CORTE, igual que recepcion/palabras_bruto.json)
{
  "marca": {"acento": "#D9A441", "acento_luz": "#F2C879", "fondo": "#2a1f14", "negro": "#0B0B0D", "texto": "#EDE6D8",
            "nombre": "TU NOMBRE | @tuusuario", "cierre": "Seguime para mas contenido",
            "fondo_claro": false,        # true si graba contra pared clara: titulos en tarjeta beige y letras con contorno
            "tipografia_titulos": "Playfair Display", "tipografia_texto": "Inter"},   # cualquier letra de Google Fonts
            # "nombre" con " | " -> el @ va en una segunda linea de la placa final
  "marcos": [[6.1, 12.7]],         # el presentador se achica a una tarjeta y abre lugar a un panel (lista/linea/comparacion/formula)
  "claves": ["identidad"],         # palabras de los subtitulos que van en color de acento
  "correcciones": {"ejenplo": "Ejemplo"},   # como escribio mal el transcriptor -> como va
  "escenas": [
    {"tipo": "titulo", "de": 14.0, "a": 16.4, "arriba": "LO MAS PODEROSO", "texto": "no son los <em>numeros</em>."},
    {"tipo": "lista", "de": 6.1, "a": 12.7, "arriba": "EN 30 DIAS", "texto": "Lo que <em>logro</em>",
       "items": [["+13.600 seguidores", 6.85, false], ["No era magia", 8.5, true]]},          # [texto, segundo, tachado]
    {"tipo": "linea", "de": 19.7, "a": 27.4, "arriba": "EL PROCESO", "texto": "Desde <em>mayo</em>",
       "pasos": [["Mayo", "arranca", 20.0], ["Hoy", "todo cambia", 24.6]]},
    {"tipo": "comparacion", "de": 27.5, "a": 34.4, "arriba": "SU DIFERENCIAL", "texto": "No estaba donde <em>creiamos</em>",
       "no": "Sus conocimientos", "si": "Su identidad", "t_no": 30.7, "t_tacha": 31.8, "t_si": 33.8},
    {"tipo": "formula", "de": 39.1, "a": 47.3, "arriba": "LA FORMULA", "partes": [["Experiencia", 40.0], ["+", 41.1], ["Conocimiento", 41.6], ["=", 42.4], ["Una marca que conecta", 42.6]],
       "resultado": "resultados extraordinarios", "t_resultado": 45.5},
    {"tipo": "fichas", "de": 51.4, "a": 56.3, "items": [["Dones", 51.8], ["Talentos", 52.4]]},
    {"tipo": "foto", "de": 0.1, "a": 2.9, "img": "imagenes/persona.png", "etiqueta": "Dra. Ejemplo", "x": 1360, "y": 250},   # donde APUNTA
    {"tipo": "letras", "de": 36.2, "a": 38.1, "texto": "TDAH", "detras": true, "y": 40},       # letras gigantes DETRAS de la cabeza
    {"tipo": "dato", "de": 0.2, "a": 6.0, "numero": 13600, "desde": 140, "abajo": "SEGUIDORES", "detras": true},
    {"tipo": "ventana", "de": 20.0, "a": 24.0, "video": "clips/playa.mp4", "desde": 3.0, "x": 60, "y": 980, "ancho": 460, "alto": 300},
       # video chico SIN sonido sobre la presentadora (esquinas redondeadas, borde de marca, entra con rebote). x/y: donde NO tape la cara
    {"tipo": "placa_final", "de": 83.9, "a": 86.9}
  ],
  "musica": "musica-1.mp3", "volumen": 0.34, "subida": 63.0
}
Salida: <carpeta>/final_e3.mp4  (proyecto editable en <carpeta>/e3/)"""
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
HFBIN = _home.hyperframes_bin()
if not os.path.exists(HFBIN):
    sys.exit("Falta HyperFrames: correr «npm ci» en la carpeta estudio-ia/paquete (ver docs/LOCAL_MODE.md).")
D = os.path.abspath(sys.argv[1])
P = os.path.join(D, "e3")
R = os.path.join(D, "recepcion")
BR, PAL = os.path.join(R, "bruto.mp4"), os.path.join(R, "palabras_bruto.json")
plan = json.load(open(os.path.join(D, "plan_e3.json"), encoding="utf-8"))
WORKERS = sys.argv[sys.argv.index("--workers") + 1] if "--workers" in sys.argv else "auto"


def sh(*a, cwd=None):
    r = subprocess.run(a, capture_output=True, text=True, cwd=cwd)
    if r.returncode:
        print((r.stdout or "")[-1500:], (r.stderr or "")[-2500:]); sys.exit(1)
    return r


info = json.loads(sh("ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height:format=duration",
                     "-of", "json", BR).stdout)
W, H = info["streams"][0]["width"], info["streams"][0]["height"]
DUR = round(float(info["format"]["duration"]), 2)
V = H > W  # vertical
m = plan.get("marca", {})
NEGRO, TXT = m.get("negro", "#0B0B0D"), m.get("texto", "#EDE6D8")
AC, AC2, FONDO = m.get("acento", "#D9A441"), m.get("acento_luz", "#F2C879"), m.get("fondo", "#2a1f14")
AC_OSC = m.get("acento_oscuro", "#8a5f1e")
CLARO = bool(m.get("fondo_claro"))
# (Blanca 2026-11-30) tipografias propias de la marca (nombres de Google Fonts)
F_TIT = m.get("tipografia_titulos") or "Playfair Display"
F_TXT = m.get("tipografia_texto") or "Inter"
def fuentes(t):
    return t.replace("'Playfair Display'", f"'{F_TIT}'").replace("font-family:Inter", f"font-family:'{F_TXT}'")
_extra = [f for f in {F_TIT, F_TXT} if f not in ("Playfair Display", "Inter")]
FUENTES_EXTRA = "".join(f'\n<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family={f.replace(" ", "+")}&display=block">' for f in _extra)   # (Blanca 2026-12-01) pared clara: los titulos dorados no se leen
MARRON = m.get("texto_oscuro", "#4a3420")
_l = [int(FONDO.lstrip("#")[i:i + 2], 16) / 255 for i in (0, 2, 4)]
FONDO_LUZ = 0.2126 * _l[0] + 0.7152 * _l[1] + 0.0722 * _l[2] > 0.55   # fondo de la marca claro: el subtitulo del marco va oscuro
rgb = lambda h: ",".join(str(int(h.lstrip("#")[i:i + 2], 16)) for i in (0, 2, 4))
ACR = rgb(AC)
# medidas segun orientacion
PANEL = "left:60px;right:60px;top:195px" if V else "left:70px;top:150px;width:760px"   # vertical: con zoom 1.3 arranca en y~250 (Instagram tapa arriba)
MARCO = ('scale:.46,x:0,y:490' if V else 'scale:.56,x:360,y:30')
# (Blanca 2026-11-30) margenes seguros de Reels: abajo Instagram tapa ~420 px (texto, botones) y a los costados ~120 px
SUB_Y = 470 if V else 70
SUB_PAD = 150 if V else 60
# subtitulo durante un marco: en vertical va en el hueco entre el panel y la tarjeta del presentador, nunca encima de la cara
TARJ_TOP = H / 2 + 490 - H * 0.46 / 2   # borde de arriba de la tarjeta (MARCO scale .46, y 490)
SUB_MARCO = ("left:0px", f"bottom:{round(H - TARJ_TOP + 24)}px") if V else ("left:1000px", f"bottom:{SUB_Y}px")

os.makedirs(os.path.join(P, "compositions"), exist_ok=True)
os.makedirs(os.path.join(P, "assets"), exist_ok=True)
shutil.copy(BR, os.path.join(P, "assets", "cam.mp4"))

BASE_CSS = f"""#root{{position:absolute;inset:0;}}
.over{{font-family:Montserrat;font-weight:700;letter-spacing:.32em;font-size:28px;color:{AC};text-transform:uppercase;}}
.tit{{font-family:'Playfair Display';font-weight:700;font-size:72px;line-height:1.08;color:{TXT};}}
.tit em{{color:{AC2};font-style:italic;}}
.panel{{position:absolute;{PANEL};border-radius:34px;padding:44px 46px;background:linear-gradient(160deg,rgba(38,30,20,.94),rgba(14,12,10,.95));
  border:1.5px solid rgba({ACR},.45);box-shadow:0 0 60px rgba({ACR},.18),0 30px 80px rgba(0,0,0,.6);color:{TXT};font-family:Inter;}}
.row{{display:flex;align-items:center;gap:22px;font-size:36px;font-weight:700;padding:16px 0;border-bottom:1px solid rgba(237,230,216,.08)}}
.chk{{flex:none;width:48px;height:48px;border-radius:50%;display:inline-flex;align-items:center;justify-content:center;font-size:28px;background:{AC};color:{NEGRO};font-weight:900}}
.no{{background:transparent;border:2px solid #b2453a;color:#d86a5c}}"""
if CLARO:  # tarjeta beige translucida con letras marrones (lo que le funciono a Blanca)
    BASE_CSS += (f"\n.vtit{{background:rgba(245,236,220,.72);backdrop-filter:blur(6px);-webkit-backdrop-filter:blur(6px);"
                 f"border-radius:28px;padding:26px 34px;box-shadow:0 10px 40px rgba(0,0,0,.18)}}"
                 f"\n.vtit .tit{{color:{MARRON}}}\n.vtit .tit em{{color:{AC_OSC}}}\n.vtit .over{{color:{AC_OSC}}}")
if V:  # en vertical todo se ve en un celular: paneles, titulos y fichas un 30% mas grandes
    BASE_CSS += "\n.panel,.chip,.vtit{zoom:1.3}"
SC = []  # (cid, a, b, z)


def escena(cid, a, b, body, css="", js="", z=6):
    open(os.path.join(P, "compositions", f"{cid}.html"), "w", encoding="utf-8").write(fuentes(f"""<template>
<style>{BASE_CSS}
{css}</style>
<div id="root" data-composition-id="{cid}" data-width="{W}" data-height="{H}">
{body}
</div>
<script>
const tl = gsap.timeline({{ paused: true }});
{js}
window.__timelines["{cid}"] = tl;
</script>
</template>"""))
    SC.append((cid, a, b, z))


def rel(t, a):
    return max(0.05, t - a)


def salida(sel, d):
    return f'tl.to("{sel}",{{opacity:0,duration:.28,ease:"power2.in"}},{max(0.1, d - 0.35):.2f});'


# (Blanca 2026-11-30) el degradado terminaba en acento_oscuro y la ultima linea no se leia sobre gris: degradado claro + sombra oscura.
# Con fondo claro: arena con contorno marron (el contorno se pinta por debajo del relleno).
LETRAS_CSS = ("color:#EAD9B8;-webkit-text-stroke:6px #3b2a18;paint-order:stroke fill;filter:drop-shadow(0 6px 14px rgba(0,0,0,.35))" if CLARO else
              f"background:linear-gradient(180deg,{AC2},{AC2} 35%,{AC} 100%);-webkit-background-clip:text;background-clip:text;color:transparent;"
              f"filter:drop-shadow(0 4px 6px rgba(0,0,0,.85)) drop-shadow(0 0 26px rgba(0,0,0,.55)) drop-shadow(0 0 30px rgba({ACR},.3))")
letras_cortes = []
ventanas_html, ventanas_js = [], []
for n, e in enumerate(plan.get("escenas", [])):
    t, a, b = e["tipo"], float(e["de"]), float(e["a"]); d = b - a; cid = f"e{n}"
    over = html.escape(e.get("arriba", "")); tit = e.get("texto", "")
    if t == "titulo":
        escena(cid, a, b, f'<div id="{cid}-w" class="vtit" style="position:absolute;left:{60 if V else 90}px;top:{195 if V else 300}px;width:{640 if V else 640}px">'
                          f'<div class="over">{over}</div><div class="tit" style="margin-top:12px">{tit}</div></div>', "",
               f'tl.fromTo("#{cid}-w",{{opacity:0,y:30}},{{opacity:1,y:0,duration:.5,ease:"power3.out"}},0.1);' + salida(f"#{cid}-w", d))
    elif t == "lista":
        foto = ""
        if e.get("foto"):
            nombre = f"l{n}{os.path.splitext(e['foto'])[1]}"
            os.makedirs(os.path.join(P, "assets", "img"), exist_ok=True); shutil.copy(os.path.join(D, e["foto"]), os.path.join(P, "assets", "img", nombre))
            foto = f'<img src="assets/img/{nombre}" style="width:120px;height:120px;border-radius:50%;border:3px solid {AC};object-fit:cover;margin-bottom:18px">'
        rows = "".join(f'<div class="row" id="{cid}-r{i}"><span class="chk {"no" if bad else ""}" id="{cid}-k{i}">{"✕" if bad else "✓"}</span>'
                       f'<span>{html.escape(x)}</span></div>' for i, (x, _, bad) in enumerate(e["items"]))
        js = f'tl.fromTo("#{cid}-p",{{opacity:0,x:-50}},{{opacity:1,x:0,duration:.5,ease:"power3.out"}},0.15);'
        for i, (_, ti, _) in enumerate(e["items"]):
            lt = rel(ti - 0.1, a)
            js += (f'tl.fromTo("#{cid}-r{i}",{{opacity:0,x:-24}},{{opacity:1,x:0,duration:.32,ease:"power2.out"}},{lt:.2f});'
                   f'tl.fromTo("#{cid}-k{i}",{{scale:0}},{{scale:1,duration:.35,ease:"back.out(2.5)"}},{lt + .12:.2f});')
        escena(cid, a, b, f'<div class="panel" id="{cid}-p">{foto}<div class="over">{over}</div>'
                          f'<div class="tit" style="font-size:58px;margin:10px 0 18px">{tit}</div>{rows}</div>', "", js + salida(f"#{cid}-p", d))
    elif t == "linea":
        pasos = e["pasos"]; PASO = 118 if V else 150
        st = "".join(f'<div class="st" id="{cid}-s{i}" style="top:{i * PASO}px"><span class="dt" id="{cid}-d{i}"></span><div>'
                     f'<div style="font-size:42px;font-weight:800">{html.escape(x)}</div><div style="font-size:30px;color:{AC2}">{html.escape(s)}</div></div></div>'
                     for i, (x, s, _) in enumerate(pasos))
        js = (f'tl.fromTo("#{cid}-p",{{opacity:0,x:-50}},{{opacity:1,x:0,duration:.5,ease:"power3.out"}},0.1);'
              f'tl.fromTo("#{cid}-l",{{scaleY:0}},{{scaleY:1,duration:{max(1, d - 2):.2f},ease:"none"}},0.4);')
        for i, (_, _, ti) in enumerate(pasos):
            js += (f'tl.fromTo("#{cid}-s{i}",{{opacity:0,x:-24}},{{opacity:1,x:0,duration:.35}},{rel(ti, a):.2f});'
                   f'tl.fromTo("#{cid}-d{i}",{{backgroundColor:"{NEGRO}"}},{{backgroundColor:"{AC}",duration:.3}},{rel(ti, a) + .1:.2f});')
        escena(cid, a, b, f'<div class="panel" id="{cid}-p"><div class="over">{over}</div><div class="tit" style="font-size:58px;margin:10px 0 30px">{tit}</div>'
                          f'<div style="position:relative;height:{PASO * len(pasos)}px"><div id="{cid}-l" style="position:absolute;left:23px;top:24px;width:3px;'
                          f'height:{PASO * len(pasos) - 110}px;background:{AC};transform-origin:top"></div>{st}</div></div>',
               f".st{{position:absolute;left:0;display:flex;gap:30px;align-items:flex-start}}.dt{{flex:none;width:50px;height:50px;border-radius:50%;"
               f"background:{NEGRO};border:3px solid {AC};box-shadow:0 0 18px rgba({ACR},.6)}}", js + salida(f"#{cid}-p", d))
    elif t == "comparacion":
        escena(cid, a, b, f'<div class="panel" id="{cid}-p"><div class="over">{over}</div><div class="tit" style="font-size:58px;margin:10px 0 34px">{tit}</div>'
                          f'<div id="{cid}-a" class="box" style="border-color:rgba(237,230,216,.25)"><div style="font-size:30px;color:#9a9286">NO ERA</div>'
                          f'<div style="font-size:50px;font-weight:800">{html.escape(e["no"])}</div><div id="{cid}-x" style="position:absolute;left:30px;right:30px;'
                          f'top:62%;height:5px;background:#b2453a;transform-origin:left"></div></div>'
                          f'<div id="{cid}-b" class="box" style="border-color:{AC};box-shadow:0 0 40px rgba({ACR},.35);margin-top:26px">'
                          f'<div style="font-size:30px;color:{AC}">ERA</div><div style="font-size:50px;font-weight:800;color:{AC2}">{html.escape(e["si"])}</div></div></div>',
               ".box{position:relative;border:2px solid;border-radius:24px;padding:26px 32px}",
               f'tl.fromTo("#{cid}-p",{{opacity:0,x:-50}},{{opacity:1,x:0,duration:.5,ease:"power3.out"}},0.1);'
               f'tl.fromTo("#{cid}-a",{{opacity:0,y:20}},{{opacity:1,y:0,duration:.4}},{rel(e["t_no"], a):.2f});'
               f'tl.fromTo("#{cid}-x",{{scaleX:0}},{{scaleX:1,duration:.35,ease:"power2.out"}},{rel(e["t_tacha"], a):.2f});'
               f'tl.to("#{cid}-a",{{opacity:.45,duration:.3}},{rel(e["t_tacha"], a) + .25:.2f});'
               f'tl.fromTo("#{cid}-b",{{opacity:0,scale:.9}},{{opacity:1,scale:1,duration:.45,ease:"back.out(1.8)"}},{rel(e["t_si"], a):.2f});' + salida(f"#{cid}-p", d))
    elif t == "formula":
        partes = e["partes"]
        eq = "".join(f'<div class="eq{" op" if x.strip() in "+=" else ""}{" res" if i == len(partes) - 1 else ""}" id="{cid}-{i}">{html.escape(x)}</div>'
                     for i, (x, _) in enumerate(partes))
        res = (f'<div id="{cid}-r" style="margin-top:26px;font-family:\'Playfair Display\';font-size:52px;color:{AC2};font-style:italic">'
               f'{html.escape(e["resultado"])}</div>') if e.get("resultado") else ""
        js = f'tl.fromTo("#{cid}-p",{{opacity:0,x:-50}},{{opacity:1,x:0,duration:.5,ease:"power3.out"}},0.1);'
        js += "".join(f'tl.fromTo("#{cid}-{i}",{{opacity:0,y:16}},{{opacity:1,y:0,duration:.32,ease:"power2.out"}},{rel(ti, a):.2f});' for i, (_, ti) in enumerate(partes))
        if res:
            js += f'tl.fromTo("#{cid}-r",{{opacity:0,scale:1.1}},{{opacity:1,scale:1,duration:.45}},{rel(e.get("t_resultado", b - 1.5), a):.2f});'
        escena(cid, a, b, f'<div class="panel" id="{cid}-p"><div class="over">{over}</div><div style="margin-top:22px">{eq}</div>{res}</div>',
               f".eq{{font-size:46px;font-weight:800;padding:8px 0}}.op{{font-size:54px;color:{AC};padding:0}}"
               f".res{{color:{AC2};border-top:2px solid {AC};margin-top:8px;padding-top:16px}}", js + salida(f"#{cid}-p", d))
    elif t == "fichas":
        top0 = 300 if V else 260
        escena(cid, a, b, "".join(f'<div class="chip" id="{cid}-{i}" style="top:{top0 + i * 130}px">{html.escape(x)}</div>' for i, (x, _) in enumerate(e["items"])),
               f".chip{{position:absolute;left:{60 if V else 90}px;padding:22px 44px;border-radius:80px;background:rgba(11,11,13,.82);border:2px solid {AC};"
               f"color:{AC2};font-family:'Playfair Display';font-size:52px;font-style:italic;box-shadow:0 0 34px rgba({ACR},.3)}}",
               "".join(f'tl.fromTo("#{cid}-{i}",{{opacity:0,x:-60,scale:.9}},{{opacity:1,x:0,scale:1,duration:.4,ease:"back.out(1.6)"}},{rel(ti, a):.2f});'
                       for i, (_, ti) in enumerate(e["items"])) + f'tl.to("#{cid} .chip",{{opacity:0,x:-30,duration:.3,stagger:.05}},{max(.1, d - .45):.2f});')
    elif t == "foto":
        src = os.path.join(D, e["img"]); nombre = f"f{n}{os.path.splitext(src)[1]}"
        os.makedirs(os.path.join(P, "assets", "img"), exist_ok=True); shutil.copy(src, os.path.join(P, "assets", "img", nombre))
        tam = e.get("tam", 330)
        et = (f'<div style="margin-top:16px;display:inline-block;padding:10px 26px;border-radius:40px;background:rgba(11,11,13,.86);border:1.5px solid {AC};'
              f'font-family:Inter;font-weight:800;font-size:32px;color:{TXT}">{html.escape(e["etiqueta"])}</div>') if e.get("etiqueta") else ""
        escena(cid, a, b, f'<div id="{cid}-w" style="position:absolute;left:{e.get("x", 1360 if not V else 600)}px;top:{e.get("y", 250)}px;width:{tam}px;text-align:center">'
                          f'<img src="assets/img/{nombre}" style="width:{tam}px;height:{tam}px;border-radius:{"50%" if e.get("redonda", True) else "26px"};object-fit:cover;'
                          f'border:4px solid {AC};box-shadow:0 0 40px rgba({ACR},.6),0 0 110px rgba({ACR},.25)">{et}</div>', "",
               f'tl.fromTo("#{cid}-w",{{opacity:0,scale:.3,x:-160,rotation:-12}},{{opacity:1,scale:1,x:0,rotation:-3,duration:.45,ease:"back.out(1.7)"}},0.0);'
               f'tl.to("#{cid}-w",{{y:-10,rotation:1,duration:.9,ease:"sine.inOut",yoyo:true,repeat:1}},0.5);'
               f'tl.to("#{cid}-w",{{opacity:0,scale:.7,x:80,duration:.3,ease:"power2.in"}},{max(.1, d - .35):.2f});', z=7)
    elif t in ("letras", "dato"):
        es_dato = t == "dato"
        txt = str(e.get("desde", 0)) if es_dato else html.escape(e["texto"])
        size = e.get("tam", (300 if len(txt) <= 6 else 240) if not V else (230 if len(txt) <= 6 else 170))
        js = f'tl.fromTo("#{cid}-w",{{opacity:0,y:50,scale:1.1}},{{opacity:1,y:0,scale:1,duration:.55,ease:"power3.out"}},0.05);'
        if es_dato:
            js += (f'const o{n}={{v:{e.get("desde", 0)}}};tl.to(o{n},{{v:{e["numero"]},duration:{min(2.6, d - .8):.2f},ease:"power2.out",'
                   f'onUpdate:()=>{{document.querySelector("#{cid}-n").textContent=Math.round(o{n}.v).toLocaleString("es-AR")}}}},0.35);')
        sub = (f'<div style="font-family:Montserrat;font-weight:700;letter-spacing:.3em;font-size:34px;color:{MARRON if CLARO else TXT};margin-top:-10px;'
               f'text-shadow:{"none" if CLARO else "0 2px 10px rgba(0,0,0,.85)"}">'
               f'{html.escape(e["abajo"])}</div>') if e.get("abajo") else ""
        escena(cid, a, b, f'<div id="{cid}-w" style="position:absolute;top:{e.get("y", 500 if V else 40)}px;left:0;right:0;text-align:center">'
                          f'<div style="font-family:\'Playfair Display\';font-weight:900;font-size:{size}px;line-height:1;{LETRAS_CSS}"><span id="{cid}-n">{txt}</span></div>{sub}</div>',
               "", js + salida(f"#{cid}-w", d), z=3 if e.get("detras") else 6)
        if e.get("detras"):
            letras_cortes.append((n, a, b))
    elif t == "ventana":
        # (Blanca 2026-12-01) B-roll chico: ventanita de video sin sonido sobre la presentadora
        src = os.path.join(D, e["video"]); nombre = f"v{n}{os.path.splitext(src)[1]}"
        os.makedirs(os.path.join(P, "assets", "clips"), exist_ok=True); shutil.copy(src, os.path.join(P, "assets", "clips", nombre))
        an, al = e.get("ancho", 460 if V else 560), e.get("alto", 300 if V else 340)
        x, y = e.get("x", 60), e.get("y", 980 if V else 120)
        ventanas_html.append(f'<video id="vent{n}" class="clip" src="assets/clips/{nombre}" data-start="{a:.2f}" data-duration="{d:.2f}" '
                             f'data-media-start="{float(e.get("desde", 0)):.2f}" muted data-layout-allow-occlusion style="position:absolute;left:{x}px;top:{y}px;'
                             f'width:{an}px;height:{al}px;object-fit:cover;border-radius:28px;border:4px solid {AC};'
                             f'box-shadow:0 0 34px rgba({ACR},.45),0 18px 50px rgba(0,0,0,.55);z-index:7;transform-origin:50% 50%"></video>')
        ventanas_js += [f'tl.fromTo("#vent{n}",{{opacity:0,scale:.4,rotation:-6}},{{opacity:1,scale:1,rotation:0,duration:.5,ease:"back.out(2)"}},{a:.2f});',
                        f'tl.to("#vent{n}",{{opacity:0,scale:.7,duration:.3,ease:"power2.in"}},{max(a + .1, b - .35):.2f});']
    elif t == "placa_final":
        # (Blanca 2026-11-30) "Nombre | @usuario" con espaciado .3em se salia de la pantalla en vertical
        nom, _, arroba = m.get("nombre", "").partition("|"); nom, arroba = nom.strip(), arroba.strip()
        ancho = (W - 2 * SUB_PAD) if V else W * 0.8
        esp = .3 if len(nom) <= 12 else .14
        tam_n = max(48 if V else 56, min(64 if V else 76, int(ancho / max(1, len(nom) * (0.62 + esp)))))   # si no entra en una linea, baja a dos
        nombre_html = (f'<div id="{cid}-n" style="font-family:Montserrat;font-weight:800;font-size:{tam_n}px;letter-spacing:{esp}em;color:{MARRON if FONDO_LUZ else TXT};'
                       f'padding:0 {SUB_PAD}px;line-height:1.15">{html.escape(nom)}'
                       + (f'<div style="font-family:Inter;font-weight:700;font-size:{min(44, tam_n)}px;letter-spacing:.04em;color:{AC_OSC if FONDO_LUZ else AC2};margin-top:18px">'
                          f'{html.escape(arroba)}</div>' if arroba else "") + '</div>')
        escena(cid, a, b, f'<div id="{cid}-bg" style="position:absolute;inset:0;background:radial-gradient(circle at 50% 45%,rgb({rgb(FONDO)}),rgb(11,11,13) 70%)"></div>'
                          f'<div style="position:absolute;top:{720 if V else 330}px;left:0;right:0;text-align:center">'
                          f'{nombre_html}'
                          f'<div id="{cid}-b" style="display:inline-block;margin-top:56px;padding:24px 60px;border-radius:60px;background:{AC};color:{NEGRO};'
                          f'font-family:Inter;font-weight:900;font-size:38px">{html.escape(m.get("cierre", "Seguime para mas contenido"))}</div></div>', "",
               f'tl.fromTo("#{cid}-bg",{{opacity:0}},{{opacity:1,duration:.35}},0);tl.fromTo("#{cid}-n",{{opacity:0,scale:1.12}},{{opacity:1,scale:1,duration:.6}},0.25);'
               f'tl.fromTo("#{cid}-b",{{opacity:0,scale:.8}},{{opacity:1,scale:1,duration:.4,ease:"back.out(2)"}},0.95);', z=9)
    else:
        sys.exit(f"Tipo de escena desconocido: {t}")

# ---------- recorte de la persona para las letras DETRAS de la cabeza ----------
cortes_html = ""
if letras_cortes and "--solo-armar" not in sys.argv:
    for n, a, b in letras_cortes:
        seg = os.path.join(P, "assets", f"seg{n}.mp4"); cut = os.path.join(P, "assets", f"cut{n}.webm")
        if not os.path.exists(cut):
            sh("ffmpeg", "-y", "-v", "error", "-ss", f"{a:.3f}", "-i", BR, "-t", f"{b - a:.3f}", "-an", "-c:v", "libx264", "-crf", "14", seg)
            print(f"recortando a la persona ({b - a:.1f} s, tarda ~20x la duracion)...", flush=True)
            sh(HFBIN, "remove-background", seg, "-o", cut, "--quality", "best")
for n, a, b in letras_cortes:
    cortes_html += (f'<video id="cut{n}" class="clip" src="assets/cut{n}.webm" data-start="{a:.2f}" data-duration="{b - a:.2f}" data-media-start="0" muted '
                    f'data-layout-allow-occlusion style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover;z-index:4"></video>')

# ---------- subtitulos ----------
FIX = {k.lower(): v for k, v in plan.get("correcciones", {}).items()}
CLAVES = [c.lower() for c in plan.get("claves", [])]
MARCOS = [tuple(x) for x in plan.get("marcos", [])]
limpia = lambda w: FIX.get(re.sub(r"[.,]+$", "", w).lower(), re.sub(r"[.,]+$", "", w))
es_clave = lambda w: any(limpia(w).lower().startswith(c) for c in CLAVES)
en_marco = lambda t: any(a <= t < b for a, b in MARCOS)
words = json.load(open(PAL, encoding="utf-8"))
chunks, cur = [], []
for w, t, _ in words:
    if t >= DUR - 0.05:
        continue
    cur.append((limpia(w), t, w))
    if len(cur) == 4 or w.endswith((".", ",", "?", "!")) or es_clave(w):
        chunks.append(cur); cur = []
if cur:
    chunks.append(cur)
ch_html, ch_js = [], []
fin_marco = lambda t: next((b for a, b in MARCOS if a <= t < b), None)
for i, ch in enumerate(chunks):
    a = ch[0][1]; nxt = chunks[i + 1][0][1] if i + 1 < len(chunks) else DUR
    # (Blanca 2026-11-30) en_marco solo miraba el inicio: un bloque que arrancaba poco antes del final del marco quedaba encima
    # de la cara cuando el presentador volvia a pantalla completa. Ahora: si arranca en la transicion va en la posicion normal,
    # y si arranca dentro del marco se corta 0,3 s antes de que termine.
    fm = fin_marco(a)
    if fm is not None and a < fm - 0.6:
        lado, alto = SUB_MARCO
        nxt = min(nxt, fm - 0.3)
    else:
        lado, alto = ("left:0px", f"bottom:{SUB_Y}px")
    marco_v = fm is not None and a < fm - 0.6 and V
    _txt = MARRON if (FONDO_LUZ and fm is not None and a < fm - 0.6 and V) else TXT
    _cla = AC_OSC if _txt == MARRON else AC2
    sp = "".join(f'<span id="w{i}_{j}" style="color:{_cla if es_clave(r) else _txt}">{html.escape(w)}</span> ' for j, (w, _, r) in enumerate(ch))
    extra = f";color:{MARRON};text-shadow:none" if (marco_v and FONDO_LUZ) else ""
    ch_html.append(f'<div id="cap{i}" class="clip cap" data-start="{a:.2f}" data-duration="{max(.25, min(nxt - a, 2.0)):.2f}" style="{lado};{alto}{extra}">{sp}</div>')
    ch_js += [f'tl.fromTo("#w{i}_{j}",{{opacity:0,y:10}},{{opacity:1,y:0,duration:.14,ease:"power2.out"}},{t:.2f});' for j, (_, t, _) in enumerate(ch)]
escena("subs", 0, DUR, "\n".join(ch_html),
       f".cap{{position:absolute;right:0;text-align:center;padding:0 {SUB_PAD}px;font-family:Inter;font-weight:700;font-size:{56 if V else 50}px;"
       f"color:{TXT};text-shadow:0 3px 14px rgba(0,0,0,.85),0 0 2px rgba(0,0,0,.9)}} .cap span{{display:inline-block}}", "\n".join(ch_js), z=8)

# ---------- raiz ----------
host = lambda cid, a, b, z: (f'<div id="{cid}" data-composition-id="{cid}" data-composition-src="compositions/{cid}.html" data-start="{a:.2f}" '
                             f'data-duration="{b - a:.2f}" data-track-index="{z}" data-track-kind="{"captions" if cid == "subs" else "graphics"}" '
                             f'data-width="{W}" data-height="{H}" style="z-index:{z}"></div>')
cam = []
for i, (a, b) in enumerate(MARCOS):
    prev = i > 0 and abs(MARCOS[i - 1][1] - a) < 0.01; sig = i + 1 < len(MARCOS) and abs(MARCOS[i + 1][0] - b) < 0.01
    if not prev:
        cam += [f'tl.to("#cam",{{{MARCO},borderRadius:"44px",duration:.55,ease:"power3.inOut"}},{a:.2f});', f'tl.to("#cam-frame",{{opacity:1,duration:.4}},{a + .15:.2f});']
    if not sig:
        cam += [f'tl.to("#cam",{{scale:1,x:0,y:0,borderRadius:"0px",duration:.55,ease:"power3.inOut"}},{b - .3:.2f});', f'tl.to("#cam-frame",{{opacity:0,duration:.25}},{b - .35:.2f});']
_home.copy_gsap(P)
open(os.path.join(P, "index.html"), "w", encoding="utf-8").write(f"""<!doctype html>
<html><head><meta charset="utf-8">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;700;800;900&family=Montserrat:wght@700;800&family=Playfair+Display:ital,wght@0,700;0,900;1,700&display=block">
{FUENTES_EXTRA}
<script src="gsap.min.js"></script></head>
<body style="margin:0;background:{NEGRO}">
<div id="root" data-composition-id="main" data-start="0" data-duration="{DUR}" data-width="{W}" data-height="{H}">
 <div id="bg" style="position:absolute;inset:0;background:radial-gradient(circle at 30% 40%,{FONDO} 0%,{NEGRO} 65%);z-index:0"></div>
 <div id="cam" style="position:absolute;inset:0;overflow:hidden;z-index:2;transform-origin:50% 50%">
  <video id="camv" class="clip" src="assets/cam.mp4" data-start="0" data-duration="{DUR}" data-has-audio="true" style="width:100%;height:100%;object-fit:cover"></video>
  <div id="cam-frame" style="position:absolute;inset:0;border:5px solid {AC};border-radius:44px;opacity:0;box-shadow:inset 0 0 40px rgba({ACR},.25)"></div>
 </div>
 {cortes_html}
 {"".join(ventanas_html)}
 {"".join(host(*s) for s in SC)}
</div>
<script>
const tl = gsap.timeline({{ paused: true }});
{chr(10).join(cam + ventanas_js)}
window.__timelines["main"] = tl;
</script>
</body></html>""")
print(f"proyecto E3 armado: {len(SC) - 1} escenas, {len(chunks)} bloques de subtitulos, {len(MARCOS)} marcos -> {P}")
# (Blanca 2026-12-01) aviso si un titulo cae sobre un tramo con zoom: la cara sube y el titulo la puede tapar
_zf = os.path.join(R, "zooms.json")
ZOOMS = json.load(open(_zf)) if os.path.exists(_zf) else []
for e in plan.get("escenas", []):
    if e["tipo"] in ("titulo", "letras", "dato", "foto", "fichas", "ventana") and not en_marco(float(e["de"])):
        z = next(((za, zb) for za, zb in ZOOMS if za < float(e["a"]) and zb > float(e["de"])), None)
        if z:
            print(f"AVISO: '{e['tipo']}' de {e['de']}-{e['a']} s cae sobre un tramo con zoom ({z[0]}-{z[1]} s): la cara queda mas arriba. "
                  f"Sacá un snapshot en {float(e['de']) + .8:.1f} s y, si tapa la cara, bajalo (y) o movelo de tramo.")
# (Blanca 2026-12-01) memoria de escenas: que no se repitan los mismos recursos de un video a otro
_base = os.path.dirname(os.path.dirname(D)) if os.path.basename(os.path.dirname(D)) == "proyectos" else os.path.dirname(D)
_mf = os.path.join(_base, "escenas_usadas.json")
try:
    memo = json.load(open(_mf, encoding="utf-8")) if os.path.exists(_mf) else {}
except Exception:
    memo = {}
usadas = sorted({e["tipo"] + (f": {re.sub('<[^>]+>', '', e.get('arriba') or '')}" if e.get("arriba") else "") for e in plan.get("escenas", [])
                 if e["tipo"] != "placa_final"})
otros = [v for k, v in sorted(memo.items(), key=lambda kv: kv[1].get("fecha", "")) if k != os.path.basename(D)][-3:]
rep_ = sorted({t.split(":")[0] for t in usadas} & set.intersection(*[{t.split(":")[0] for t in o.get("escenas", [])} for o in otros])) if len(otros) >= 2 else []
if rep_:
    print(f"AVISO: estos recursos ya salieron en los ultimos {len(otros)} videos: {', '.join(rep_)}. Si la alumna quiere variedad, cambialos.")
import datetime as _dt
memo[os.path.basename(D)] = {"fecha": _dt.date.today().isoformat(), "escenas": usadas}
json.dump(memo, open(_mf, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
if "--solo-armar" in sys.argv:
    sys.exit(0)

# ---------- render + musica ----------
SIN = os.path.join(D, "_e3_sin_musica.mp4")
print("renderizando con HyperFrames...", flush=True)
sh(HFBIN, "render", P, "-o", SIN, "--quality", "draft" if "--borrador" in sys.argv else "looks", "--workers", WORKERS)
SAL = os.path.join(D, "final_e3.mp4")
placa = [float(e["de"]) for e in plan.get("escenas", []) if e["tipo"] == "placa_final"]
ult = max([t for _, t, _ in words if t < DUR] or [0]) + 0.6   # la ultima palabra dura ~0,6 s
CALLA = max(placa[0], ult) if placa and max(placa[0], ult) < DUR - 0.2 else None
VOZ_F = f"afade=t=out:st={CALLA:.2f}:d={min(0.5, DUR - CALLA):.2f}" if CALLA else "anull"
mus = plan.get("musica")
if mus:
    mus = mus if os.path.isabs(mus) else os.path.join(D, mus)
    vol, s = plan.get("volumen", 0.34), plan.get("subida", DUR + 1)
    sh("ffmpeg", "-y", "-v", "error", "-i", SIN, "-stream_loop", "-1", "-i", mus, "-filter_complex",
       f"[1:a]atrim=0:{DUR:.2f},asetpts=PTS-STARTPTS,afade=t=in:d=0.6,volume='if(gte(t,{s:.2f}),{vol * 1.35:.3f},{vol:.3f})':eval=frame,"
       f"afade=t=out:st={max(0, DUR - 2.6):.2f}:d=2.6[mus];[0:a]{VOZ_F},asplit[voz][vk];"
       "[mus][vk]sidechaincompress=threshold=0.06:ratio=3.5:attack=30:release=500:makeup=1[musd];"
       "[voz][musd]amix=inputs=2:normalize=0:duration=first,loudnorm=I=-14:TP=-1.5:LRA=11[a]",
       "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", SAL)
    os.remove(SIN)
elif CALLA:
    sh("ffmpeg", "-y", "-v", "error", "-i", SIN, "-af", VOZ_F, "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", SAL)
    os.remove(SIN)
else:
    os.replace(SIN, SAL)
print(f"LISTO: {SAL}")

"""STUDIO MCE = Tu Editor Consciente con la identidad de Consciencia MCE (BRANDING.md, versión bootcamp).
No es un fork: toma el editor tal cual (la PC es la fuente) y le aplica la piel encima. Así cada mejora del editor
le llega también a Studio MCE. Si un cambio del editor rompe un reemplazo, FRENA y dice cuál.
Solo reescribe textos (HTML/CSS/servidor) y copia logos: no toca video.

Uso:  python aplicar_tema.py <carpeta_editor> <carpeta_salida>
      (actualizar.sh lo corre solo: ~/herramientas/editor-consciente -> ~/studio-mce/estudio-mce)
"""
import pathlib, re, shutil, sys

AQUI = pathlib.Path(__file__).resolve().parent
SRC = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else pathlib.Path.home() / "herramientas/editor-consciente")
OUT = pathlib.Path(sys.argv[2] if len(sys.argv) > 2 else AQUI / "_salida")

GLIFO = ('<svg class="glifo" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.4" stroke-linecap="round" '
         'stroke-linejoin="round" aria-hidden="true"><rect x="3" y="5" width="13" height="14" rx="2"/><path d="M16 10l5-3v10l-5-3"/></svg>')
MARCA = '<div class="marca"><img src="atlas-sticker.webp" alt=""><div><b>Studio <i>MCE</i></b><span class="by">CONSCIENCIA MCE</span></div></div>'
FUENTES = ('<link href="https://fonts.googleapis.com/css2?family=Averia+Serif+Libre:ital,wght@0,400;0,700;1,400'
           '&family=DM+Sans:opsz,wght@9..40,400;9..40,500;9..40,600&family=DM+Mono:wght@400;500&display=swap" rel="stylesheet">')

# (viejo, nuevo, veces que tiene que aparecer)
HTML = [
    ("<title>Tu Editor Consciente</title>", "<title>Studio MCE · Consciencia MCE</title>", 1),
    ('<link rel="icon" href="logo.svg">', '<link rel="icon" href="icono.ico"><link rel="icon" type="image/png" sizes="192x192" href="icono-192.png">', 1),
    ('content="Editor Consciente"', 'content="Studio MCE"', 1),
    # marca (login y barra lateral)
    ('<div class="marca"><img src="logo.svg" alt=""><div><span class="pre">Tu Editor</span><b>CONSCIENTE</b><span class="by">BY SINAPSIS</span></div></div>', MARCA, 2),
    ('<div class="caja">\n    <div class="marca">', '<div class="caja">\n    <img class="sello" src="atlas-sticker.webp" alt="">\n    <div class="marca">', 1),
    ('<h1>Bienvenido</h1>', '<h1>Antes de editar, <em>la dirección.</em></h1>', 1),
    ('Pegá la llave que te dimos al instalar tu ecosistema. Se guarda en esta computadora.',
     'Pegá la llave de tu estudio. Se guarda en esta computadora.', 1),
    # jerarquía: el dorado solo en la acción principal de cada pantalla
    ('class="btn oro nuevo" id="btnNuevo">＋ Nuevo video', 'class="btn blanco nuevo" id="btnNuevo">＋ Nuevo video', 1),
    ('<h4 class="paso">1 · Tu video</h4>', '<h4 class="paso">01 · Tu video</h4>', 1),
    ('<h4 class="paso">2 · Formato</h4>', '<h4 class="paso">02 · Formato</h4>', 1),
    ('<h4 class="paso">4 · Terminaciones</h4>', '<h4 class="paso">04 · Terminaciones</h4>', 1),
    ('>3 · Tu título <', '>03 · Tu título <', 1),
    ('>3 · Tu gancho <', '>03 · Tu gancho <', 1),
    ('<div style="font-size:30px">🎬</div>', GLIFO, 2),
    ("tiempo=f=>f.min<=1?'⚡ ~1 min'", "tiempo=f=>f.min<=1?'~1 min · rápido'", 1),
    ('Subtítulos de reel con palabras en itálica y título dorado arriba.', 'Subtítulos de reel con palabras en itálica y título arriba.', 1),
    ('subtítulos de reel y título dorado.', 'subtítulos de reel y título arriba.', 1),
    ('<label>Título dorado arriba <small>— línea chica | línea grande, con UNA palabra en MAYÚSCULAS (sale en dorado).',
     '<label>Título arriba <small>— línea chica | línea grande, con UNA palabra en MAYÚSCULAS (sale destacada).', 1),
    ('<button class="btn oro" id="btnOtro" disabled>', '<button class="btn blanco" id="btnOtro" disabled>', 1),
    ('Tu Editor Consciente queda en el Dock', 'Studio MCE queda en el Dock', 1),
    ('aparece Tu Editor Consciente en el Escritorio', 'aparece Studio MCE en el Escritorio', 1),
    # (Alex 12-11) música desde un link: en MCE la app hermana es el Descargador MCE
    ('Para guardar música en tu compu usá <b>Tu Descargador Consciente</b>.', 'Para guardar música en tu compu usá el <b>Descargador MCE</b>.', 1),
]

SERVIDOR = [
    ('"""TU EDITOR CONSCIENTE (by SINAPSIS)', '"""STUDIO MCE (Consciencia MCE; base: Tu Editor Consciente de SINAPSIS)', 1),
    ("'TuEditorConsciente'", "'StudioMCE'", 1),
    ("'Tu Editor Consciente.lnk'", "'Studio MCE.lnk'", 1),
    ("'Tu Editor Consciente by SINAPSIS'", "'Studio MCE by Consciencia MCE'", 1),
    ("Listo: Tu Editor Consciente quedo en tu escritorio.", "Listo: Studio MCE quedo en tu escritorio.", 1),
    ("echo Instalando Tu Editor Consciente...", "echo Instalando Studio MCE...", 1),
    ('filename="instalar-tu-editor-consciente.cmd"', 'filename="instalar-studio-mce.cmd"', 1),
    ('AVISO_DESCARGADOR = " Bajala con Tu Descargador Consciente y subila acá como archivo."',
     'AVISO_DESCARGADOR = " Bajala con el Descargador MCE y subila acá como archivo."', 1),
    ("o el que ya está en el servidor. Misma base que Tu Descargador Consciente (~/herramientas/descargador-sinapsis).",
     "o el que ya está en el servidor. Misma base que el Descargador MCE (carpeta descargador-yt del repo).", 1),
    ("en el editor online avisamos que use Tu Descargador; en el editor instalado en la compu anda directo.",
     "en el editor online avisamos que use el Descargador MCE; en el editor instalado en la compu anda directo.", 1),
]


def aplicar(texto, reglas, nombre):
    for viejo, nuevo, veces in reglas:
        n = texto.count(viejo)
        if n != veces:
            sys.exit(f"FRENO ({nombre}): esperaba {veces} vez/veces y hay {n}:\n  {viejo[:110]}")
        texto = texto.replace(viejo, nuevo)
    return texto


def main():
    if OUT.exists():
        shutil.rmtree(OUT)
    ign = shutil.ignore_patterns("__pycache__", "*.bak*", "_respaldos", "muestras", "trabajos", "*.pyc", ".env", "datos", "subir.sh", "referencias")
    shutil.copytree(SRC, OUT, ignore=ign)
    web = OUT / "web"

    # (Alex 12-11) el fondo de partículas (cerebro, planeta, luces) es ORIGINAL de la marca SINAPSIS: no va en Consciencia MCE
    (web / "particulas.js").unlink(missing_ok=True)

    h = (SRC / "web/index.html").read_text(encoding="utf-8")
    h, n = re.subn(r'<script src="https://cdnjs\.cloudflare\.com/ajax/libs/three\.js/[^"]*"></script>\n<script>\n/\* partículas:.*?</script>\n<script src="/?particulas\.js[^"]*"></script>\n?', "", h, flags=re.S)
    if n != 1: sys.exit("FRENO: no encontré el bloque de partículas en index.html (fondo de la marca SINAPSIS: no va en MCE)")
    # fuentes y hoja de estilo completas
    # (12-11) el editor ahora trae 2 links de fuentes (estética V5): el 1ro se cambia por las de MCE y el resto se saca
    links = re.findall(r'<link href="https://fonts\.googleapis\.com/css2\?[^"]+" rel="stylesheet">\n?', h)
    if not links: sys.exit("FRENO: no encontré el link de fuentes")
    h = h.replace(links[0], FUENTES + ("\n" if links[0].endswith("\n") else ""), 1)
    for l in links[1:]:
        h = h.replace(l, "", 1)
    h, n = re.subn(r"<style>.*?</style>", lambda m: "<style>\n" + (AQUI / "tema.css").read_text(encoding="utf-8") + "</style>", h, flags=re.S)
    if n != 1: sys.exit("FRENO: no encontré el bloque <style>")
    # (12-11) color de la barra del navegador: el editor lo cambia con cada estética, se reemplaza el que haya
    h, n = re.subn(r'<meta name="theme-color" content="#[0-9a-fA-F]{3,8}">', '<meta name="theme-color" content="#080808">', h)
    if n != 1: sys.exit("FRENO: no encontré el theme-color")
    h = aplicar(h, HTML, "index.html")
    (web / "index.html").write_text(h, encoding="utf-8")

    # logos e íconos
    (web / "logo.svg").unlink(missing_ok=True)
    for f in ("atlas-sticker.webp", "atlas-mark.webp", "logo.webp", "mce-logo.webp", "sello-mce.webp", "icono.ico"):
        shutil.copy(AQUI / "marca" / f, web / f)
    for n_ in ("192", "512"):
        shutil.copy(AQUI / "marca" / f"icono-{n_}.png", web / f"icono-{n_}.png")
    (web / "manifest.json").write_text(
        '{"name":"Studio MCE","short_name":"Studio MCE","description":"Studio MCE · edición de video de Consciencia MCE",'
        '"start_url":"/","display":"standalone","background_color":"#080808","theme_color":"#080808",'
        '"icons":[{"src":"icono-192.png","sizes":"192x192","type":"image/png"},{"src":"icono-512.png","sizes":"512x512","type":"image/png"}]}\n',
        encoding="utf-8")
    sw = web / "sw.js"
    sw.write_text(sw.read_text(encoding="utf-8").replace("Tu Editor Consciente", "Studio MCE"), encoding="utf-8")

    s = OUT / "servidor.py"
    s.write_text(aplicar(s.read_text(encoding="utf-8"), SERVIDOR, "servidor.py"), encoding="utf-8")
    # muestras de cada estilo con el video de Santiago (Consciencia MCE)
    (web / "muestras").mkdir(exist_ok=True)
    for m in (AQUI / "muestras-santi").glob("*.*"):
        shutil.copy(m, web / "muestras" / m.name)
    (OUT / "LEEME.md").write_text((AQUI / "LEEME.md").read_text(encoding="utf-8"), encoding="utf-8")
    print("listo:", OUT)


if __name__ == "__main__":
    main()

"""DEMO de STUDIO MCE: la app con la piel de MCE, funcionando sola en el navegador (sin servidor), con datos de ejemplo.
Toma la app ya tematizada (salida de aplicar_tema.py) y le suma el servidor simulado (demo.js) y las secciones
nuevas: Biblioteca, Mi marca, Pedí cambios (texto o voz) y Textos para publicar (extras.js), Publicar (orbita.js)
y Anuncios (anuncios.js). No toca video: solo copia y reescribe HTML.

Uso:  python generar_demo.py <carpeta_app_tematizada> <carpeta_salida>
"""
import pathlib, shutil, sys

AQUI = pathlib.Path(__file__).resolve().parent
APP = pathlib.Path(sys.argv[1])
OUT = pathlib.Path(sys.argv[2])

REEMPLAZOS = [
    ('<script>\nconst $', '<script src="demo.js"></script>\n<script>\nconst $'),
    ('/muestras/', 'muestras/'),
    ('const src=`/api/trabajos/${id}/video?k=${encodeURIComponent(LL)}`;', 'const src=`muestras/${t.formato}.mp4?v=1`;'),
    ('const src=`/api/trabajos/${id}/crudo?k=${encodeURIComponent(LL)}`;', 'const src=`muestras/basico.mp4`;'),
    ("if('serviceWorker' in navigator)navigator.serviceWorker.register('/sw.js').catch(()=>{});", ''),
    ('<link rel="manifest" href="manifest.json">', ''),
    ('placeholder="est_..."', 'placeholder="Escribí cualquier cosa (es una demo)"'),
]

if OUT.exists():
    shutil.rmtree(OUT)
(OUT / "app").mkdir(parents=True)
shutil.copytree(APP / "web", OUT / "app", dirs_exist_ok=True)
(OUT / "app" / "sw.js").unlink(missing_ok=True)
for f in ("demo.js", "demo_carruseles.js", "extras.js", "orbita.js", "anuncios.js"):
    shutil.copy(AQUI / f, OUT / "app" / f)
shutil.copy(AQUI / "LEEME.txt", OUT / "LEEME.txt")
if (AQUI / "fotos-demo").exists():  # fotos de ejemplo para los carruseles con foto
    shutil.copytree(AQUI / "fotos-demo", OUT / "app" / "fotos-demo", dirs_exist_ok=True, ignore=shutil.ignore_patterns("*.txt", "*.png"))

p = OUT / "app" / "index.html"
h = p.read_text(encoding="utf-8")
for a, b in REEMPLAZOS:
    if a not in h:
        sys.exit(f"FRENO (demo): no encontré {a[:70]}")
    h = h.replace(a, b)
import re
h = re.sub(r'<script src="/extras\.js[^"]*"></script>\n?', "", h)  # la app real trae su propio extras.js con datos del servidor
# carruseles/historias, mis fotos y ajustes cuelgan del menu que arma extras.js de la demo: van DESPUES
tarde = []
for nombre in ("carruseles", "recursos", "ajustes"):
    m = re.search(r'<script src="/?' + nombre + r'\.js([^"]*)"></script>\n?', h)
    if not m:
        sys.exit(f"FRENO (demo): no encontré {nombre}.js en el index")
    h = h.replace(m.group(0), "")
    tarde.append(f'<script src="{nombre}.js{m.group(1)}"></script>')
h = h.replace('<script src="demo.js"></script>', '<script src="demo.js"></script>\n<script src="demo_carruseles.js"></script>', 1)
h = h.replace("</style>", "#lnkEsc{display:none!important}\n</style>", 1)
h = h.replace("</body>", '<script src="extras.js"></script>\n<script src="orbita.js"></script>\n<script src="anuncios.js"></script>\n' + "\n".join(tarde) + '\n</body>', 1)
p.write_text(h, encoding="utf-8")
# para abrirla en Windows con doble clic en una ventana propia
(OUT / "Abrir Studio MCE.cmd").write_text(
    '@echo off\r\nset "A=%~dp0app\\index.html"\r\n'
    'if exist "%ProgramFiles%\\Google\\Chrome\\Application\\chrome.exe" (start "" "%ProgramFiles%\\Google\\Chrome\\Application\\chrome.exe" --app="%A%" --window-size=1400,900 & exit /b)\r\n'
    'if exist "%ProgramFiles(x86)%\\Microsoft\\Edge\\Application\\msedge.exe" (start "" "%ProgramFiles(x86)%\\Microsoft\\Edge\\Application\\msedge.exe" --app="%A%" --window-size=1400,900 & exit /b)\r\n'
    'start "" "%A%"\r\n', encoding="utf-8")
print("demo lista:", OUT)

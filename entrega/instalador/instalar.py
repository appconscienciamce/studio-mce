"""Instala Studio MCE en ESTA compu para usarlo y probarlo (Windows o Mac), directo desde el repo.
Sin servidor y sin licencia: es la copia del equipo. El editor corre en http://127.0.0.1:8800 y solo lo ve esta compu.

Uso, desde la carpeta del repo:
    python instalar/instalar.py                    # instala o actualiza (la primera vez tarda 15-30 min)
    python instalar/instalar.py --apimart LLAVE    # suma la llave de ApiMart (la IA: textos, carruseles, imágenes)
    python instalar/arrancar.py                    # abre el editor en el navegador

Qué hace: entorno de Python 3.12 con uv, dependencias (WhisperX, MediaPipe, Starlette...), ffmpeg, el limpiador de audio,
las fuentes, los sonidos (se generan, sin licencias ajenas), una llave local, y copia la app y el motor del repo a la
carpeta de instalación (C:\\StudioMCE en Windows, ~/StudioMCE en Mac). Volver a correrlo después de un `git pull`
actualiza el código sin reinstalar todo.
"""
import argparse, os, pathlib, platform, secrets, shutil, subprocess, sys, time, urllib.request, zipfile

REPO = pathlib.Path(__file__).resolve().parent.parent
WIN = os.name == "nt"
MAC = platform.system() == "Darwin"
DEF = pathlib.Path("C:/StudioMCE") if WIN else pathlib.Path.home() / "StudioMCE"

ap = argparse.ArgumentParser(description="Instala Studio MCE en esta compu")
ap.add_argument("--carpeta", type=pathlib.Path, default=DEF, help=f"dónde instalar (por defecto {DEF})")
ap.add_argument("--apimart", default="", help="llave de ApiMart para los estilos y textos con IA")
ap.add_argument("--sin-modelos", action="store_true", help="no bajar ahora los modelos de voz (~3 GB)")
ap.add_argument("--deps", action="store_true", help="reinstalar las dependencias aunque ya estén")
a = ap.parse_args()
R = a.carpeta.resolve()
t0 = time.time()
N = 9


def paso(n, t):
    print(f"\n== {n}/{N} {t}", flush=True)


def bajar(url, dest):
    dest = pathlib.Path(dest); dest.parent.mkdir(parents=True, exist_ok=True)
    for i in range(3):
        try:
            urllib.request.urlretrieve(url, dest); return
        except Exception as e:
            print(f"   reintento ({e})"); time.sleep(3)
    sys.exit(f"No pude bajar {url}. Revisá la conexión y volvé a correr el instalador.")


def correr(*cmd, **kw):
    r = subprocess.run([str(c) for c in cmd], **kw)
    if r.returncode:
        sys.exit(f"Falló: {' '.join(str(c) for c in cmd)[:200]}")
    return r


def cp(src, dst):
    src, dst = pathlib.Path(src), pathlib.Path(dst)
    if not src.exists():
        print(f"   (falta en el repo: {src.relative_to(REPO)})"); return
    if src.is_dir():
        shutil.copytree(src, dst, dirs_exist_ok=True, ignore=shutil.ignore_patterns("__pycache__", "*.pyc", "muestras"))
    else:
        dst.parent.mkdir(parents=True, exist_ok=True); shutil.copy2(src, dst)


print(f"Studio MCE · instalación de desarrollo en {R}")
R.mkdir(parents=True, exist_ok=True)

# 1. uv (instala Python 3.12 y las librerías rápido)
paso(1, "Preparando Python 3.12")
uv = shutil.which("uv")
if not uv:
    correr(sys.executable, "-m", "pip", "install", "--quiet", "--user", "uv")
    uv_cmd = [sys.executable, "-m", "uv"]
else:
    uv_cmd = [uv]
PY = R / "venv" / ("Scripts/python.exe" if WIN else "bin/python")
nuevo = not PY.exists()
if nuevo:
    correr(*uv_cmd, "venv", R / "venv", "--python", "3.12", "--quiet")

# 2. dependencias
paso(2, "Instalando las librerías (la primera vez tarda)")
if nuevo or a.deps:
    torch = ["torch==2.8.0", "torchaudio==2.8.0", "torchvision==0.23.0"]
    correr(*uv_cmd, "pip", "install", "--quiet", "--python", PY, *torch,
           *([] if MAC else ["--index-url", "https://download.pytorch.org/whl/cpu"]))
    libs = ["whisperx==3.8.6", "faster-whisper==1.2.1", "mediapipe==1.2.3", "opencv-python-headless", "numpy", "pillow",
            "pillow-heif", "hf_xet", "starlette", "uvicorn", "python-multipart", "cryptography", "pyautogui",
            "yt-dlp"]   # música de fondo desde un link (YouTube, Instagram, TikTok)
    if WIN:
        libs.append("pywinauto")   # robot de CapCut (transcripción rápida)
    correr(*uv_cmd, "pip", "install", "--quiet", "--python", PY, *libs)
else:
    print("   ya estaban (usá --deps para reinstalarlas)")
    # instalaciones de antes del 12-11: suma el descargador de música sin reinstalar todo
    correr(*uv_cmd, "pip", "install", "--quiet", "--python", PY, "yt-dlp")

# 3. ffmpeg
paso(3, "ffmpeg y deno (los programas que arman los videos y bajan la música)")
BIN = R / "bin"; BIN.mkdir(exist_ok=True)
if WIN:
    if not (BIN / "ffmpeg.exe").exists():
        z = R / "_ffmpeg.zip"
        bajar("https://github.com/BtbN/FFmpeg-Builds/releases/download/latest/ffmpeg-master-latest-win64-gpl.zip", z)
        with zipfile.ZipFile(z) as zz:
            for n in zz.namelist():
                if n.endswith(("/ffmpeg.exe", "/ffprobe.exe")):
                    (BIN / pathlib.Path(n).name).write_bytes(zz.read(n))
        z.unlink()
    FF = BIN / "ffmpeg.exe"
else:
    FF = shutil.which("ffmpeg")
    if not FF:
        sys.exit("Falta ffmpeg. En Mac: instalá Homebrew (https://brew.sh) y corré `brew install ffmpeg`. Después volvé a correr esto.")
# deno: yt-dlp lo necesita para que YouTube entregue el audio (música desde un link). Misma versión y huellas
# que usa el Descargador (descargador-yt/armar/bajar_componentes.sh).
DENO = {"win": ("deno-x86_64-pc-windows-msvc.zip", "efdeb5d780faba02b4af2dddaaae6b360c188f97f0e43774df56e0240b7aeade"),
        "arm64": ("deno-aarch64-apple-darwin.zip", "09a92f9c78ae8f6215631156dd5585f038aa81f9e20d185d6f8a7dcfe925e17f"),
        "x86_64": ("deno-x86_64-apple-darwin.zip", "a9b39ef1fb1839eb3a5c37573f3967ce43be4ea0cc0592cacec7a924b2f9e6cb")}
deno = BIN / ("deno.exe" if WIN else "deno")
if not deno.exists() and not shutil.which("deno"):
    import hashlib
    nom, huella = DENO["win" if WIN else ("arm64" if platform.machine() == "arm64" else "x86_64")]
    z = R / "_deno.zip"
    bajar(f"https://github.com/denoland/deno/releases/download/v2.9.9/{nom}", z)
    if hashlib.sha256(z.read_bytes()).hexdigest() != huella:
        z.unlink(); sys.exit("deno bajó dañado (no coincide su huella). Volvé a correr el instalador.")
    with zipfile.ZipFile(z) as zz:
        deno.write_bytes(zz.read(deno.name))
    z.unlink()
    if not WIN:
        deno.chmod(0o755)
print("   listo")

# 4. la app y el motor, desde el repo
paso(4, "Copiando la app y el motor del repo")
E, M = REPO / "estudio-mce", REPO / "motor-edicion"
APP, ED, CR = R / "opt" / "editor-consciente", R / "opt" / "creativos" / "edicion", R / "opt" / "creativos"
for f in ("servidor.py", "formatos_ia.py", "recursos.py", "armar_e3_plan.py", "licencia_compu.py", "transcripcion.py"):
    cp(E / f, APP / f)
for d in ("web", "capcut"):
    cp(E / d, APP / d)
for f in ("recepcion.py", "corte_bruto.py", "editar_corto.py"):
    cp(M / f, ED / f)
cp(M / "estilos", ED / "estilos")
cp(M / "apoyo" / "broll_reel.py", CR / "broll_reel.py")
cp(M / "apoyo" / "subtitular_reel.py", CR / "subtitular_reel.py")
cp(M / "apoyo" / "apimart.py", CR / "metodo-6c" / "scripts" / "apimart.py")
# lo más nuevo del motor (lo que todavía no pasó al servidor) pisa lo anterior
EM = E / "motor"
cp(EM / "recepcion.py", ED / "recepcion.py"); cp(EM / "editar_corto.py", ED / "editar_corto.py")
cp(EM / "cine.py", ED / "estilos" / "E5-cine" / "cine.py"); cp(EM / "mecanicos.py", ED / "estilos" / "mecanicos.py")
cp(EM / "broll_reel.py", CR / "broll_reel.py")
cp(E / "local" / "ajustar_rutas.py", R / "ajustar_rutas.py")
cp(E / "local" / "arrancar_local.py", R / "arrancar_local.py")
# copia del equipo: sin licencia (el producto que se vende la sigue pidiendo)
s = (APP / "servidor.py").read_text(encoding="utf-8")
if "copia de desarrollo" not in s:
    assert "def licencia_ok():\n" in s, "cambió licencia_ok en servidor.py: actualizar instalar.py"
    s = s.replace("def licencia_ok():\n", "def licencia_ok():\n    return True, \"\"  # copia de desarrollo (instalar/instalar.py): sin licencia\n", 1)
    v = "    ok, d = licencia_compu.leer(RAIZ_LOCAL)\n    try:"
    assert v in s, "cambió estado_ajustes en servidor.py: actualizar instalar.py"
    s = s.replace(v, "    ok, d = True, {\"cliente\": \"Equipo Consciencia MCE (copia de desarrollo)\"}\n    try:", 1)
    (APP / "servidor.py").write_text(s, encoding="utf-8")
# entrar solo: arrancar abre http://127.0.0.1:8800/#k=<llave> (igual que el paquete de Windows)
h = (APP / "web" / "index.html").read_text(encoding="utf-8")
v = "let LL=localStorage.getItem('tec_llave')||'',"
if "location.hash.match" not in h:
    assert v in h, "cambió la entrada en index.html: actualizar instalar.py"
    h = h.replace(v, "let LL=(location.hash.match(/k=(est_[A-Za-z0-9_-]+)/)||[])[1]||localStorage.getItem('tec_llave')||'',", 1)
    (APP / "web" / "index.html").write_text(h, encoding="utf-8")
(APP / "trabajos").mkdir(exist_ok=True); (APP / "datos").mkdir(exist_ok=True); (R / "datos").mkdir(exist_ok=True)

# 5. modelo de caras, limpiador de audio y fuentes
paso(5, "Modelo de caras, limpiador de audio y fuentes")
fl = ED / "modelos" / "face_landmarker.task"
if not fl.exists():
    bajar("https://storage.googleapis.com/mediapipe-models/face_landmarker/face_landmarker/float16/1/face_landmarker.task", fl)
if WIN and not (CR / "audio" / "deep-filter.exe").exists():
    bajar("https://github.com/Rikorose/DeepFilterNet/releases/download/v0.5.6/deep-filter-0.5.6-x86_64-pc-windows-msvc.exe",
          CR / "audio" / "deep-filter.exe")
for f in (REPO / "estudio-ia" / "paquete" / "fuentes").glob("*.ttf"):
    cp(f, R / "fuentes" / f.name); cp(f, APP / "extras" / "fuentes" / f.name)

# 6. sonidos propios (se generan con ffmpeg)
paso(6, "Generando los sonidos")
S = CR / "anunciante-supremo" / "public" / "sfx"; S.mkdir(parents=True, exist_ok=True)
SON = {
    "whoosh": ["-f", "lavfi", "-i", "anoisesrc=d=0.6:c=pink:a=0.6", "-af", "highpass=f=400,lowpass=f=5000,afade=t=in:d=0.25,afade=t=out:st=0.3:d=0.3"],
    "pop": ["-f", "lavfi", "-i", "sine=f=880:d=0.12", "-af", "afade=t=out:st=0.02:d=0.1,volume=0.8"],
    "pop-hi": ["-f", "lavfi", "-i", "sine=f=1320:d=0.10", "-af", "afade=t=out:st=0.02:d=0.08,volume=0.8"],
    "pop-loud": ["-f", "lavfi", "-i", "sine=f=660:d=0.16", "-af", "afade=t=out:st=0.03:d=0.13"],
    "pop-bell": ["-f", "lavfi", "-i", "sine=f=1046:d=1.2", "-af", "afade=t=out:st=0.05:d=1.15,volume=0.6"],
    "crystal-bell": ["-f", "lavfi", "-i", "sine=f=1568:d=1.6", "-af", "afade=t=out:st=0.05:d=1.5,volume=0.5"],
    "glitch": ["-f", "lavfi", "-i", "anoisesrc=d=0.35:c=white:a=0.5", "-af", "acrusher=bits=4:mix=1,afade=t=out:st=0.2:d=0.15"],
    "riser": ["-f", "lavfi", "-i", "aevalsrc=0.4*sin(2*PI*(200+900*t*t)*t):d=1.5", "-af", "afade=t=in:d=1.2,afade=t=out:st=1.35:d=0.15"],
    "intro-rev": ["-f", "lavfi", "-i", "aevalsrc=0.4*sin(2*PI*(1100-500*t)*t):d=1.0", "-af", "afade=t=in:d=0.8,afade=t=out:st=0.9:d=0.1"],
}
for n, arg in SON.items():
    if not (S / f"{n}.mp3").exists():
        correr(FF, "-v", "error", "-y", *arg, "-ac", "2", "-b:a", "160k", S / f"{n}.mp3")
cp(S / "glitch.mp3", APP / "extras" / "sonidos" / "golpe.mp3")
cp(S, ED / "e3" / "proy" / "assets" / "sfx")

# 7. llave local y ApiMart
paso(7, "Llave local y ApiMart")
LL = R / "opt" / "estudio-ia" / "datos" / "llaves.json"
if not LL.exists():
    LL.parent.mkdir(parents=True, exist_ok=True)
    LL.write_text('{"est_%s":{"alumno":"equipo","plan":"completo","activa":true,"vence":"nunca"}}' % secrets.token_urlsafe(24), encoding="utf-8")
if a.apimart:
    (R / "datos" / "apimart.txt").write_text(a.apimart.strip(), encoding="utf-8")
if not (R / "datos" / "apimart.txt").exists():
    print("   Sin llave de ApiMart: editar videos funciona; los textos, carruseles y estilos con IA no.\n"
          "   Cuando la tengas: python instalar/instalar.py --apimart TU_LLAVE")

# 8. rutas del motor a esta compu
paso(8, "Ajustando rutas a esta compu")
correr(PY, R / "ajustar_rutas.py", R)

# 9. modelos de voz
paso(9, "Modelos de voz (una sola vez, ~3 GB)")
if a.sin_modelos:
    print("   salteado (se bajan solos la primera vez que edites)")
elif not (R / "modelos" / ".listos").exists():
    env = {**os.environ, "HF_HOME": str(R / "modelos"), "TORCH_HOME": str(R / "modelos" / "torch"), "HF_HUB_DISABLE_SYMLINKS_WARNING": "1"}
    correr(PY, "-c", "from faster_whisper import WhisperModel as W; W('medium',device='cpu',compute_type='int8'); "
                     "W('small',device='cpu',compute_type='int8'); import whisperx; whisperx.load_align_model(language_code='es',device='cpu')", env=env)
    (R / "modelos" / ".listos").write_text("ok")
else:
    print("   ya estaban")

print(f"\nLISTO en {round((time.time() - t0) / 60, 1)} min. Para abrir el editor:  python instalar/arrancar.py")

"""Instalador del motor de Studio MCE (Windows, Mac y Linux). No pide permisos de administrador.

Uso:  python instalar.py [--solo-revisar] [--source <carpeta editor-mce-actual>] [--animados]
Lo corre el instalador de un comando (install/install.sh o install.ps1), que antes instala studio-engine.

  --solo-revisar  solo crea la carpeta de Studio MCE y dice qué falta (python, ffmpeg, node, espacio). No descarga nada.
  --source        copia el código de esa carpeta a la carpeta de Studio MCE (sin CapCut ni tests).
  --musica-link   además instala yt-dlp (versión fija, con hashes) para traer música desde un link. Sigue apagado en config.json.
  --animados      además instala los estilos animados (animados.py instalar; necesita Node 22 en el PATH).

Todo vive dentro de STUDIO_HOME (ver studio_home.py). Todo lo que baja está fijado: versiones exactas de paquetes,
y cada archivo que no es un paquete se verifica contra un SHA-256 escrito acá. Si no coincide, se borra y se frena.
"""
import json
import os
import platform
import shutil
import subprocess
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
for cand in (os.path.join(AQUI, "..", "..", "..", "studio_home.py"),      # dentro del repo (opt/estudio-ia/paquete)
             os.path.join(AQUI, "..", "..", "editor", "studio_home.py")):   # ya instalado (estudio-ia/paquete)
    if os.path.exists(cand):
        sys.path.insert(0, os.path.dirname(os.path.abspath(cand)))
        break
import studio_home as SH  # noqa: E402
import preflight  # noqa: E402
from pins import *  # noqa: E402,F401,F403  (pinned downloads: DF_ARCH, CARA_*, MODELOS_HF, sha256, bajar_verificado)

if hasattr(sys.stdout, "reconfigure"):      # consolas de Windows: que los acentos no rompan el programa
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

# Every Python package (direct and transitive) comes from a lockfile with sha256 hashes and is installed with
# --require-hashes. The lockfiles are generated from requisitos/studio-local.in (see docs/LOCAL_MODE.md, "Lockfiles").
REQ = os.path.join(AQUI, "..", "..", "..", "requisitos")
if not os.path.isdir(REQ):                       # already installed: requisitos/ was copied next to the editor code
    REQ = str(SH.EDITOR / "requisitos")
LOCK = os.path.join(REQ, "lock-cpu.txt")
LOCK_PIP = os.path.join(REQ, "pip.lock")
PY = SH.venv_python() if os.path.exists(str(SH.VENV)) else None
VENV_PY = str(SH.VENV / ("Scripts/python.exe" if SH.IS_WIN else "bin/python"))


def paso(t):
    print(f"\n==> {t}", flush=True)


def run(*a, env=None):
    r = subprocess.run(a, env=env)
    if r.returncode:
        sys.exit(f"\nFALLO: {' '.join(a[:6])} ...  (copiá este error y mandalo como 'problema' desde Claude)")


def copiar_codigo(src):
    """editor-mce-actual/ -> STUDIO_HOME (editor/, creativos/, estudio-ia/), sin lo que está en NOT_INSTALLED"""
    src = os.path.abspath(src)
    ign = shutil.ignore_patterns(*SH.NOT_INSTALLED, "*.pyc", "node_modules", ".venv")
    shutil.copytree(os.path.join(src, "opt", "creativos"), SH.CREATIVOS, dirs_exist_ok=True, ignore=ign)
    shutil.copytree(os.path.join(src, "opt", "estudio-ia"), SH.ESTUDIO_IA, dirs_exist_ok=True, ignore=ign)
    for nombre in os.listdir(src):
        if nombre == "opt" or nombre in SH.NOT_INSTALLED or nombre.startswith("."):
            continue
        d, o = os.path.join(src, nombre), os.path.join(SH.EDITOR, nombre)
        if os.path.isdir(d):
            shutil.copytree(d, o, dirs_exist_ok=True, ignore=ign)
        else:
            os.makedirs(SH.EDITOR, exist_ok=True); shutil.copy2(d, o)


print(f"Studio MCE · instalación en {SH.HOME}")
SH.ensure_dirs()
_ff = SH.ffmpeg_dir()           # the engine's pinned media tools (the one-command installer set them up first)
if _ff is not None:
    os.environ["PATH"] = str(_ff) + os.pathsep + os.environ.get("PATH", "")
if not SH.CONFIG.exists():
    SH.save_config(SH.config_defaults())
paso("Revisando esta compu (no se instala nada todavía)")
# A re-run (update) already holds the models and libraries: it only needs room to work.
faltan = preflight.mostrar(preflight.revisar(str(SH.HOME), minimo_gb=3 if SH.VENV.exists() else 10))
if faltan:
    sys.exit(f"\nFaltan {len(faltan)} cosa(s). Resolvelas y volvé a correr esto (la carpeta {SH.HOME} ya quedó creada).")
if "--solo-revisar" in sys.argv:
    sys.exit(0)

if "--source" in sys.argv:
    paso("Copiando el código a la carpeta de Studio MCE")
    copiar_codigo(sys.argv[sys.argv.index("--source") + 1])

paso("Creando el entorno propio de Studio MCE (venv)")
if not os.path.exists(VENV_PY):
    run(sys.executable, "-m", "venv", str(SH.VENV))
run(VENV_PY, "-m", "pip", "install", "-q", "--require-hashes", "-r", LOCK_PIP)

if not os.path.exists(LOCK):
    sys.exit(f"Falta el archivo de versiones {LOCK}. Corré el instalador con --source <carpeta editor-mce-actual>.")
paso("Instalando transcriptor de respaldo, detección de cara y servidor local (versiones y hashes exactos)")
run(VENV_PY, "-m", "pip", "install", "-q", "--require-hashes", "--no-deps", "--only-binary=:all:", "-r", LOCK,
    "--index-url", "https://pypi.org/simple")

paso("Modelo de la cara (detecta cuándo mirás el guion)")
cara = str(SH.MOTOR / "modelos" / "face_landmarker.task")
if os.path.exists(cara) and sha256(cara) == CARA_SHA:
    print("ya estaba (verificado)")
else:
    bajar_verificado(CARA_URL, cara, CARA_SHA)
    print("modelo de la cara OK (verificado)")

paso("Limpiador de voz con IA (si no se puede, se usa una limpieza más simple)")
df = SH.deepfilter_bin()
arch = DF_ARCH.get((platform.system(), platform.machine()))
if os.path.exists(df) and arch and sha256(df) == arch[1]:
    print("ya estaba (verificado)")
elif not arch:
    print(f"no hay limpiador para {platform.system()} {platform.machine()}: se usa la limpieza simple")
else:
    try:
        bajar_verificado(f"https://github.com/Rikorose/DeepFilterNet/releases/download/v{DF_VER}/deep-filter-{DF_VER}-{arch[0]}", df, arch[1])
        if os.name != "nt":
            os.chmod(df, 0o755)
        print("limpiador de voz OK (verificado)")
    except OSError as e:
        print(f"no se pudo bajar el limpiador ({e}): se usa la limpieza simple. Se reintenta corriendo esto de nuevo.")

paso("Modelos de voz (versión exacta de cada uno; una sola vez, puede tardar unos minutos)")
env = dict(os.environ, HF_HOME=str(SH.hf_home()), HF_HUB_DISABLE_TELEMETRY="1")
env.pop("HF_HUB_OFFLINE", None)
BAJAR_HF = """
import hashlib, json, pathlib, sys
from huggingface_hub import snapshot_download
repo, rev, want = sys.argv[1], sys.argv[2], json.loads(sys.argv[3])
p = pathlib.Path(snapshot_download(repo_id=repo, revision=rev, allow_patterns=sorted(want)))
def sha(f):
    h = hashlib.sha256()
    with open(f, "rb") as fh:
        for b in iter(lambda: fh.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()
bad = [n for n, s in sorted(want.items()) if not (p / n).is_file() or sha(p / n) != s]
for n in bad:
    (p / n).resolve().unlink(missing_ok=True)
if bad:
    sys.exit(f"FALLO: {repo}: {bad} no coincide con su sha256. No se instaló.")
ref = p.parents[1] / "refs" / "main"
ref.parent.mkdir(parents=True, exist_ok=True)
ref.write_text(rev)
print(repo, rev[:8], "OK (sha256 de cada archivo)")
"""
for repo, rev, archivos in MODELOS_HF:
    # Solo los archivos fijados, y cada uno con su sha256: si uno no coincide se borra y la instalación frena.
    run(VENV_PY, "-c", BAJAR_HF, repo, rev, json.dumps(archivos), env=env)

if "--musica-link" in sys.argv:
    paso("Música desde un link: instalando yt-dlp fijado (versión y hashes del lockfile). Leé el aviso de docs/LOCAL_MODE.md")
    run(VENV_PY, "-m", "pip", "install", "-q", "--require-hashes", "--no-deps", "-r", os.path.join(REQ, "ytdlp.lock"))
    print("Queda apagado hasta que pongas \"allow_music_download\": true en config.json.")

if "--animados" in sys.argv:
    paso("Estilos animados (HyperFrames con su navegador fijado y una prueba sin red)")
    run(VENV_PY, os.path.join(SH.PAQUETE, "animados.py"), "instalar")

paso("Listo. Ahora corré: python chequeo.py")

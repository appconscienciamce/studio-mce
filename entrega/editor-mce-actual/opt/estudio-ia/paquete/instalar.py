"""Instalador del motor de Studio MCE (Windows, Mac y Linux). No pide permisos de administrador.

Uso:  python instalar.py [--solo-revisar] [--source <carpeta editor-mce-actual>] [--gpu] [--animados]

  --solo-revisar  solo crea la carpeta de Studio MCE y dice qué falta (python, ffmpeg, node, espacio). No descarga nada.
  --source        copia el código de esa carpeta a la carpeta de Studio MCE (sin CapCut ni tests).
  --gpu           motor con placa NVIDIA (si no, versión liviana de procesador).
  --musica-link   además instala yt-dlp (versión fija, con hashes) para traer música desde un link. Sigue apagado en config.json.
  --animados      además corre «npm ci» para los estilos animados (HyperFrames, apagados por defecto).

Todo vive dentro de STUDIO_HOME (ver studio_home.py). Todo lo que baja está fijado: versiones exactas de paquetes,
y cada archivo que no es un paquete se verifica contra un SHA-256 escrito acá. Si no coincide, se borra y se frena.
"""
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
from pins import *  # noqa: E402,F401,F403  (pinned downloads: DF_ARCH, CARA_*, MODELOS_HF, NLTK_*, sha256, bajar_verificado)

if hasattr(sys.stdout, "reconfigure"):      # consolas de Windows: que los acentos no rompan el programa
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

GPU = "--gpu" in sys.argv
# Every Python package (direct and transitive) comes from a lockfile with sha256 hashes and is installed with
# --require-hashes. The lockfiles are generated from requisitos/studio-local.in (see docs/LOCAL_MODE.md, "Lockfiles").
REQ = os.path.join(AQUI, "..", "..", "..", "requisitos")
if not os.path.isdir(REQ):                       # already installed: requisitos/ was copied next to the editor code
    REQ = str(SH.EDITOR / "requisitos")
LOCK = os.path.join(REQ, "lock-gpu.txt" if GPU and platform.system() != "Darwin" else "lock-cpu.txt")
LOCK_PIP = os.path.join(REQ, "pip.lock")
PYTORCH_INDEX = "https://download.pytorch.org/whl/" + ("cu128" if GPU and platform.system() != "Darwin" else "cpu")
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
if not SH.CONFIG.exists():
    SH.save_config(SH.config_defaults())
paso("Revisando esta compu (no se instala nada todavía)")
faltan = preflight.mostrar(preflight.revisar(str(SH.HOME)))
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

paso("Instalando el motor de IA " + ("(con placa NVIDIA)" if GPU else "(versión liviana, solo procesador)"))
if not os.path.exists(LOCK):
    sys.exit(f"Falta el archivo de versiones {LOCK}. Corré el instalador con --source <carpeta editor-mce-actual>.")
paso("Instalando torch, transcriptor, detección de cara y servidor local (versiones y hashes exactos)")
run(VENV_PY, "-m", "pip", "install", "-q", "--require-hashes", "--only-binary=:all:", "-r", LOCK,
    "--index-url", "https://pypi.org/simple", "--extra-index-url", PYTORCH_INDEX)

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
for repo, rev in MODELOS_HF:
    run(VENV_PY, "-c",
        "import sys, pathlib; from huggingface_hub import snapshot_download; "
        "repo, rev = sys.argv[1], sys.argv[2]; p = snapshot_download(repo_id=repo, revision=rev); "
        "ref = pathlib.Path(p).parents[1] / 'refs' / 'main'; ref.parent.mkdir(parents=True, exist_ok=True); ref.write_text(rev); "
        "print(repo, rev[:8], 'OK')", repo, rev, env=env)

paso("Tokenizador de frases (lo pide el alineador; se baja una vez, verificado, para que no baje nada al editar)")
tok = SH.nltk_data() / "tokenizers" / "punkt_tab"
if tok.is_dir():
    print("ya estaba")
else:
    import zipfile
    z = str(SH.nltk_data() / "punkt_tab.zip")
    bajar_verificado(NLTK_URL, z, NLTK_SHA)
    with zipfile.ZipFile(z) as zf:
        for n in zf.namelist():
            if n.startswith(("/", "\\")) or ".." in n.split("/"):
                sys.exit("FALLO: el tokenizador trae rutas raras. No se instaló.")
        zf.extractall(str(SH.nltk_data() / "tokenizers"))
    os.remove(z)
    print("tokenizador OK (verificado)")

if "--musica-link" in sys.argv:
    paso("Música desde un link: instalando yt-dlp fijado (versión y hashes del lockfile). Leé el aviso de docs/LOCAL_MODE.md")
    run(VENV_PY, "-m", "pip", "install", "-q", "--require-hashes", "--no-deps", "-r", os.path.join(REQ, "ytdlp.lock"))
    print("Queda apagado hasta que pongas \"allow_music_download\": true en config.json.")

if "--animados" in sys.argv:
    paso("Estilos animados: instalando HyperFrames con las versiones del lockfile (npm ci, sin scripts)")
    npm = shutil.which("npm") or shutil.which("npm.cmd")
    if not npm:
        sys.exit("Falta npm (viene con Node.js 22.19 o más nuevo).")
    run(npm, "ci", "--ignore-scripts", "--no-audit", "--no-fund", "--prefix", str(SH.PAQUETE))
    print("Quedan apagados hasta que pongas \"enable_hyperframes\": true en config.json (ver docs/LOCAL_MODE.md).")

paso("Listo. Ahora corré: python chequeo.py")

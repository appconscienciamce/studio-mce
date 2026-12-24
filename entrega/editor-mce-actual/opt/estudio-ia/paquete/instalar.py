"""Instalador del motor de Studio MCE (Windows, Mac y Linux). No pide permisos de administrador.

Uso:  python instalar.py [--solo-revisar] [--source <carpeta editor-mce-actual>] [--gpu] [--animados]

  --solo-revisar  solo crea la carpeta de Studio MCE y dice qué falta (python, ffmpeg, node, espacio). No descarga nada.
  --source        copia el código de esa carpeta a la carpeta de Studio MCE (sin CapCut ni tests).
  --gpu           motor con placa NVIDIA (si no, versión liviana de procesador).
  --animados      además corre «npm ci» para los estilos animados (HyperFrames, apagados por defecto).

Todo vive dentro de STUDIO_HOME (ver studio_home.py). Todo lo que baja está fijado: versiones exactas de paquetes,
y cada archivo que no es un paquete se verifica contra un SHA-256 escrito acá. Si no coincide, se borra y se frena.
"""
import hashlib
import os
import platform
import shutil
import subprocess
import sys
import urllib.request

AQUI = os.path.dirname(os.path.abspath(__file__))
for cand in (os.path.join(AQUI, "..", "..", "..", "studio_home.py"),      # dentro del repo (opt/estudio-ia/paquete)
             os.path.join(AQUI, "..", "..", "editor", "studio_home.py")):   # ya instalado (estudio-ia/paquete)
    if os.path.exists(cand):
        sys.path.insert(0, os.path.dirname(os.path.abspath(cand)))
        break
import studio_home as SH  # noqa: E402
import preflight  # noqa: E402

if hasattr(sys.stdout, "reconfigure"):      # consolas de Windows: que los acentos no rompan el programa
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

GPU = "--gpu" in sys.argv
TORCH = ["torch==2.8.0", "torchaudio==2.8.0", "torchvision==0.23.0"]
RESTO = ["whisperx==3.8.6", "faster-whisper==1.2.1", "mediapipe==1.2.3", "opencv-python-headless==5.0.0.93",
         "numpy==2.5.4", "pillow==13.0.0", "starlette==1.10.0", "uvicorn==0.54.0"]
# Modelo de la cara: Google MediaPipe, Apache-2.0. Va dentro del repo; si falta se baja de la ruta versionada y se verifica.
CARA_URL = "https://storage.googleapis.com/mediapipe-models/face_landmarker/face_landmarker/float16/1/face_landmarker.task"
CARA_SHA = "64184e229b263107bc2b804c6625db1341ff2bb731874b0bcc2fe6544e0bc9ff"
# Limpiador de voz: DeepFilterNet 0.5.6 (MIT o Apache-2.0), binario oficial de GitHub fijado por versión y SHA-256.
DF_VER = "0.5.6"
DF_ARCH = {  # (sistema, procesador) -> (archivo del release, sha256)
    ("Windows", "AMD64"): ("x86_64-pc-windows-msvc.exe", "75e11fa16445f560cb6b021521ddb89e89270d13b83089705d98776f58fd7915"),
    ("Darwin", "arm64"): ("aarch64-apple-darwin", "4601e7f4e4c03e59a4c5b5000216ef3add3e808799cfccd95e14e83ea4611081"),
    ("Darwin", "x86_64"): ("x86_64-apple-darwin", "d3be84003acb7c23e738ad7f70a158ec779a8d233a82e7fa3e717d112eb5b50f"),
    ("Linux", "x86_64"): ("x86_64-unknown-linux-musl", "70775e251eee44c0f2451a1e833326cf8bcbbe304d3e7cd12851e6fce72ef7da"),
    ("Linux", "aarch64"): ("aarch64-unknown-linux-gnu", "14e02a1c0028f3ca0bdf83b62b3336e56ba0556894ef295a95e8573f06557166"),
}
# Modelos de voz de Hugging Face, fijados por commit (revisión). Licencias: faster-whisper (Systran) MIT; alineación wav2vec2 Apache-2.0.
MODELOS_HF = [
    ("Systran/faster-whisper-medium", "08e178d48790749d25932bbc082711ddcfdfbc4f"),
    ("Systran/faster-whisper-small", "536b0662742c02347bc0e980a01041f333bce120"),
    ("jonatasgrosman/wav2vec2-large-xlsr-53-spanish", "96d7e9b4e4a78af515a3c6d3cee7c0826045d276"),
]
PY = SH.venv_python() if os.path.exists(str(SH.VENV)) else None
VENV_PY = str(SH.VENV / ("Scripts/python.exe" if SH.IS_WIN else "bin/python"))


def paso(t):
    print(f"\n==> {t}", flush=True)


def run(*a, env=None):
    r = subprocess.run(a, env=env)
    if r.returncode:
        sys.exit(f"\nFALLO: {' '.join(a[:6])} ...  (copiá este error y mandalo como 'problema' desde Claude)")


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def bajar_verificado(url, destino, sha):
    """baja a un temporal, verifica el SHA-256 y recién ahí lo deja en su lugar"""
    os.makedirs(os.path.dirname(destino), exist_ok=True)
    tmp = destino + ".tmp"
    urllib.request.urlretrieve(url, tmp)
    if sha256(tmp) != sha:
        os.remove(tmp)
        sys.exit(f"FALLO: {os.path.basename(destino)} no coincide con el SHA-256 esperado. No se instaló.")
    os.replace(tmp, destino)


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
run(VENV_PY, "-m", "pip", "install", "-q", "--upgrade", "pip")

paso("Instalando el motor de IA " + ("(con placa NVIDIA)" if GPU else "(versión liviana, solo procesador)"))
if platform.system() == "Darwin":
    run(VENV_PY, "-m", "pip", "install", "-q", *TORCH)
else:
    idx = "https://download.pytorch.org/whl/cu128" if GPU else "https://download.pytorch.org/whl/cpu"
    run(VENV_PY, "-m", "pip", "install", "-q", *TORCH, "--index-url", idx)

paso("Instalando transcriptor, detección de cara y servidor local (versiones exactas)")
run(VENV_PY, "-m", "pip", "install", "-q", *RESTO)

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

if "--animados" in sys.argv:
    paso("Estilos animados: instalando HyperFrames con las versiones del lockfile (npm ci, sin scripts)")
    npm = shutil.which("npm") or shutil.which("npm.cmd")
    if not npm:
        sys.exit("Falta npm (viene con Node.js 22.19 o más nuevo).")
    run(npm, "ci", "--ignore-scripts", "--no-audit", "--no-fund", "--prefix", str(SH.PAQUETE))
    print("Quedan apagados hasta que pongas \"enable_hyperframes\": true en config.json (ver docs/LOCAL_MODE.md).")

paso("Listo. Ahora corré: python chequeo.py")

"""Instalador del motor del Estudio de edicion (Windows, Mac y Linux).
Uso: python instalar.py [--gpu]
- Crea un entorno propio (.venv) dentro de esta carpeta: no toca el resto de la computadora.
- Instala la version LIVIANA (solo procesador) del transcriptor. --gpu solo si la PC tiene placa NVIDIA.
- Baja el modelo de la cara, el modelo de voz y el limpiador de voz con IA (una sola vez).
Requisitos previos: Python 3.10 a 3.12 y ffmpeg instalados (el Claude del alumno los instala si faltan)."""
import os
import platform
import shutil
import subprocess
import sys
import urllib.request

AQUI = os.path.dirname(os.path.abspath(__file__))
VENV = os.path.join(AQUI, ".venv")
PY = os.path.join(VENV, "Scripts", "python.exe") if os.name == "nt" else os.path.join(VENV, "bin", "python")
GPU = "--gpu" in sys.argv
TORCH = ["torch==2.8.0", "torchaudio==2.8.0", "torchvision==0.23.0"]
RESTO = ["whisperx==3.8.6", "faster-whisper==1.2.1", "mediapipe==1.2.3", "opencv-python-headless", "numpy", "pillow"]
CARA_URL = "https://storage.googleapis.com/mediapipe-models/face_landmarker/face_landmarker/float16/1/face_landmarker.task"
# limpiador de voz con IA (DeepFilterNet, licencia MIT/Apache): binario oficial de GitHub segun el sistema
DF_VER = "0.5.6"
DF_ARCH = {("Windows", "AMD64"): "x86_64-pc-windows-msvc.exe", ("Darwin", "arm64"): "aarch64-apple-darwin",
           ("Darwin", "x86_64"): "x86_64-apple-darwin", ("Linux", "x86_64"): "x86_64-unknown-linux-musl",
           ("Linux", "aarch64"): "aarch64-unknown-linux-gnu"}


def paso(t):
    print(f"\n==> {t}", flush=True)


def run(*a):
    r = subprocess.run(a)
    if r.returncode:
        sys.exit(f"\nFALLO: {' '.join(a[:6])} ...  (copia este error y mandalo como 'problema' al Estudio)")


v = sys.version_info
if not ((3, 10) <= (v.major, v.minor) <= (3, 12)):
    sys.exit(f"Necesito Python 3.10, 3.11 o 3.12 (tenes {v.major}.{v.minor}). Instala Python 3.12 y volve a correr esto.")
if not shutil.which("ffmpeg") or not shutil.which("ffprobe"):
    sys.exit("Falta ffmpeg. Instalalo y volve a correr esto.")

paso("Creando el entorno propio del Estudio (.venv)")
if not os.path.exists(PY):
    run(sys.executable, "-m", "venv", VENV)
run(PY, "-m", "pip", "install", "-q", "--upgrade", "pip")

paso("Instalando el motor de IA " + ("(con placa NVIDIA)" if GPU else "(version liviana, solo procesador)"))
if platform.system() == "Darwin":
    run(PY, "-m", "pip", "install", "-q", *TORCH)  # en Mac la version comun ya es liviana
else:
    idx = "https://download.pytorch.org/whl/cu128" if GPU else "https://download.pytorch.org/whl/cpu"
    run(PY, "-m", "pip", "install", "-q", *TORCH, "--index-url", idx)

paso("Instalando transcriptor, deteccion de cara y video")
run(PY, "-m", "pip", "install", "-q", *RESTO)

paso("Bajando el modelo de la cara (detecta cuando miras el guion)")
cara = os.path.join(AQUI, "modelos", "face_landmarker.task")
os.makedirs(os.path.dirname(cara), exist_ok=True)
if not os.path.exists(cara):
    urllib.request.urlretrieve(CARA_URL, cara)

paso("Bajando el modelo de voz (una sola vez, puede tardar unos minutos)")
run(PY, "-c", "import whisperx; whisperx.load_model('medium', device='cpu', compute_type='int8', language='es'); "
              "whisperx.load_align_model(language_code='es', device='cpu'); print('modelos de voz OK')")

paso("Bajando el limpiador de voz con IA (saca ruido y eco; si no se puede, se usa una limpieza mas simple)")
df = os.path.join(AQUI, "herramientas", "deep-filter.exe" if os.name == "nt" else "deep-filter")
arch = DF_ARCH.get((platform.system(), platform.machine()))
if os.path.exists(df) and os.path.getsize(df) > 1_000_000:
    print("ya estaba")
elif not arch:
    print(f"no hay limpiador para {platform.system()} {platform.machine()}: se usa la limpieza simple")
else:
    try:
        os.makedirs(os.path.dirname(df), exist_ok=True)
        urllib.request.urlretrieve(f"https://github.com/Rikorose/DeepFilterNet/releases/download/v{DF_VER}/deep-filter-{DF_VER}-{arch}", df + ".tmp")
        os.replace(df + ".tmp", df)
        if os.name != "nt": os.chmod(df, 0o755)
        print("limpiador de voz OK")
    except Exception as e:
        print(f"no se pudo bajar el limpiador ({e}): se usa la limpieza simple. Se puede reintentar corriendo esto de nuevo.")

paso("Listo. Ahora corre: python chequeo.py")

"""Instalador del motor del Estudio de edicion (Windows, Mac y Linux).
Uso: python instalar.py [--gpu]
- Crea un entorno propio (.venv) dentro de esta carpeta: no toca el resto de la computadora.
- Instala la version LIVIANA (solo procesador) del transcriptor. --gpu solo si la PC tiene placa NVIDIA.
- Baja el modelo de la cara y el modelo de voz (una sola vez).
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

paso("Listo. Ahora corre: python chequeo.py")

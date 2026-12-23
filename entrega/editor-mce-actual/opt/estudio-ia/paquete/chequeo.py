"""Chequeo de salud del Estudio de edicion. Uso: python chequeo.py
Revisa todo lo necesario y dice exactamente que falta. Sale con codigo 0 si esta todo listo para editar."""
import ctypes
import os
import platform
import shutil
import subprocess
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
PY = os.path.join(AQUI, ".venv", "Scripts", "python.exe") if os.name == "nt" else os.path.join(AQUI, ".venv", "bin", "python")
mal, avisos = [], []


def ok(t): print(f"  OK   {t}")
def falla(t, arreglo): print(f"  FALTA {t}  ->  {arreglo}"); mal.append(t)
def aviso(t): print(f"  OJO  {t}"); avisos.append(t)


def ram_gb():
    try:
        if os.name == "nt":
            class M(ctypes.Structure):
                _fields_ = [("l", ctypes.c_ulong), ("m", ctypes.c_ulong), ("t", ctypes.c_ulonglong), ("a", ctypes.c_ulonglong),
                            ("tp", ctypes.c_ulonglong), ("ap", ctypes.c_ulonglong), ("tv", ctypes.c_ulonglong),
                            ("av", ctypes.c_ulonglong), ("e", ctypes.c_ulonglong)]
            m = M(); m.l = ctypes.sizeof(M); ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m))
            return m.t / 2**30
        if platform.system() == "Darwin":
            return int(subprocess.run(["sysctl", "-n", "hw.memsize"], capture_output=True, text=True).stdout) / 2**30
        return int(open("/proc/meminfo").read().split()[1]) / 2**20
    except Exception:
        return None


print(f"Estudio de edicion · chequeo · {platform.system()} {platform.machine()}")
version = open(os.path.join(AQUI, "VERSION")).read().strip() if os.path.exists(os.path.join(AQUI, "VERSION")) else "?"
print(f"  version del motor: {version}")

# compu
r = ram_gb()
if r is None: aviso("no pude medir la memoria RAM")
elif r < 7.5: falla(f"memoria RAM {r:.0f} GB (minimo 8 GB)", "edita en un VPS propio en vez de esta PC")
elif r < 15: aviso(f"memoria RAM {r:.0f} GB: alcanza para la edicion basica; para videos largos conviene 16 GB o un VPS"); ok("memoria RAM")
else: ok(f"memoria RAM {r:.0f} GB")
libre = shutil.disk_usage(AQUI).free / 2**30
(ok if libre >= 10 else lambda t: falla(t, "libera espacio en el disco"))(f"espacio libre {libre:.0f} GB (minimo 10 GB)")
if shutil.which("nvidia-smi"):
    aviso("esta PC tiene placa NVIDIA: se puede reinstalar con 'python instalar.py --gpu' para transcribir mas rapido")

# herramientas
if shutil.which("ffmpeg") and shutil.which("ffprobe"):
    filtros = subprocess.run(["ffmpeg", "-hide_banner", "-filters"], capture_output=True, text=True).stdout
    if " ass " in filtros and "sidechaincompress" in filtros: ok("ffmpeg (con subtitulos y mezcla de musica)")
    else: falla("ffmpeg sin soporte de subtitulos (libass)", "instalar una version completa de ffmpeg")
else:
    falla("ffmpeg", "instalar ffmpeg")
if not os.path.exists(PY):
    falla("entorno del Estudio (.venv)", "correr: python instalar.py")
else:
    r2 = subprocess.run([PY, "-c", "import torch, whisperx, faster_whisper, mediapipe, cv2, numpy, PIL; "
                                   "print(torch.__version__, torch.cuda.is_available())"], capture_output=True, text=True)
    if r2.returncode: falla("librerias del motor", "correr de nuevo: python instalar.py")
    else:
        tv, cuda = r2.stdout.split()
        ok(f"motor de IA instalado (torch {tv}{', usando placa NVIDIA' if cuda == 'True' else ', solo procesador'})")
cara = os.path.join(AQUI, "modelos", "face_landmarker.task")
ok("modelo de la cara") if os.path.exists(cara) and os.path.getsize(cara) > 1_000_000 else falla("modelo de la cara", "correr: python instalar.py")
hf = os.path.join(os.environ.get("HF_HOME", os.path.join(os.path.expanduser("~"), ".cache", "huggingface")), "hub")
ok("modelo de voz") if os.path.isdir(hf) and any("faster-whisper-medium" in d for d in os.listdir(hf)) else falla("modelo de voz", "correr: python instalar.py")
df = os.path.join(AQUI, "herramientas", "deep-filter.exe" if os.name == "nt" else "deep-filter")
if os.path.exists(df) and os.path.getsize(df) > 1_000_000:
    r3 = subprocess.run([df, "--version"], capture_output=True, text=True) if os.access(df, os.X_OK) or os.name == "nt" else None
    if r3 is not None and r3.returncode == 0: ok("limpiador de voz con IA")
    else: aviso("el limpiador de voz con IA no arranca en esta compu: se usa la limpieza simple (el video sale igual)")
else:
    aviso("sin limpiador de voz con IA: se usa la limpieza simple (para sumarlo: python instalar.py)")
fu = os.path.join(AQUI, "fuentes")
ok("tipografias") if os.path.isdir(fu) and any(f.endswith(".ttf") for f in os.listdir(fu)) else falla("tipografias", "volver a bajar el motor")

# edicion completa (opcional)
clave = os.path.join(os.path.expanduser("~"), ".estudio-edicion", "apimart.txt")
if os.path.exists(clave) and open(clave).read().strip(): ok("llave de APIMART (edicion completa disponible)")
else: aviso("sin llave de APIMART: por ahora solo edicion BASICA (la completa se activa cuando quieras)")
nodo = shutil.which("node")
nv = subprocess.run([nodo, "--version"], capture_output=True, text=True).stdout.strip() if nodo else ""
if nv and int(nv.lstrip("v").split(".")[0]) >= 22: ok(f"Node.js {nv} (estilo E3 Motion UI disponible)")
else: aviso("sin Node.js 22+: el estilo E3 (Motion UI) no esta disponible; E1 y la basica andan igual")

print()
if mal:
    print(f"RESULTADO: faltan {len(mal)} cosa(s). Arreglalas y volve a correr el chequeo.")
    sys.exit(1)
print("RESULTADO: TODO LISTO para editar." + (f" ({len(avisos)} aviso/s arriba)" if avisos else ""))

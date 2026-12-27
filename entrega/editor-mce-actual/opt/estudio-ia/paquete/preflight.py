"""Revisa lo que hace falta en esta compu SIN instalar nada y sin permisos de administrador.
Lo usan instalar.py y chequeo.py. Devuelve una lista de (estado, nombre, que hacer) con estado OK, FALTA u OJO."""
import ctypes
import os
import platform
import shutil
import subprocess
import sys

PY_MIN, PY_MAX = (3, 12), (3, 12)
NODE_MIN = (22, 19)


def _ram_gb():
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


def _version(cmd):
    try:
        out = subprocess.run(cmd, capture_output=True, text=True, timeout=20).stdout.strip().lstrip("v")
        return tuple(int(x) for x in out.split(".")[:2])
    except Exception:
        return None


def revisar(home, minimo_gb=10):
    # 10 GB before installing (the install itself takes ~7); once installed only room to work is needed.
    r = []
    v = sys.version_info
    if PY_MIN <= (v.major, v.minor) <= PY_MAX:
        r.append(("OK", f"Python {v.major}.{v.minor}", ""))
    else:
        r.append(("FALTA", f"Python 3.12 (esta compu corre {v.major}.{v.minor})",
                  "instalá Python 3.12 desde python.org solo para tu usuario (no pide administrador) y volvé a correr esto con ese Python"))
    ff, fp = shutil.which("ffmpeg"), shutil.which("ffprobe")
    if ff and fp:
        filtros = subprocess.run([ff, "-hide_banner", "-filters"], capture_output=True, text=True).stdout
        if " ass " in filtros and "sidechaincompress" in filtros:
            r.append(("OK", "ffmpeg y ffprobe (con subtítulos y mezcla de música)", ""))
        else:
            r.append(("FALTA", "ffmpeg con subtítulos (libass)", "instalá una versión completa de ffmpeg (por ejemplo la de gyan.dev en Windows o brew en Mac)"))
    else:
        r.append(("FALTA", "ffmpeg y ffprobe", "instalá ffmpeg y que quede en el PATH (Windows: ffmpeg.org o winget; Mac: brew install ffmpeg)"))
    # The pinned Node the installer placed wins over the one on PATH (that is the one the animated styles use).
    fijado = os.path.join(home, "herramientas", "node", "node.exe" if os.name == "nt" else os.path.join("bin", "node"))
    node = fijado if os.path.isfile(fijado) else shutil.which("node")
    nv = _version([node, "--version"]) if node else None
    if nv and nv >= NODE_MIN:
        r.append(("OK", f"Node.js {nv[0]}.{nv[1]} (solo para los estilos animados)", ""))
    else:
        r.append(("OJO", "Node.js 22.19 o más nuevo", "solo hace falta para los estilos animados, que vienen apagados; el resto anda sin Node"))
    try:
        os.makedirs(home, exist_ok=True)
        probe = os.path.join(home, ".escritura")
        open(probe, "w").close(); os.remove(probe)
        r.append(("OK", f"se puede escribir en {home}", ""))
        libre = shutil.disk_usage(home).free / 2**30
        r.append(("OK" if libre >= minimo_gb else "FALTA", f"espacio libre {libre:.1f} GB (mínimo {minimo_gb} GB)", "" if libre >= minimo_gb else "liberá espacio en el disco"))
    except OSError as e:
        r.append(("FALTA", f"escribir en {home} ({e})", "elegí otra carpeta con la variable STUDIO_HOME"))
    ram = _ram_gb()
    if ram is None:
        r.append(("OJO", "no pude medir la memoria RAM", ""))
    elif ram < float(os.environ.get("STUDIO_MIN_RAM_GB") or 7.5):   # override only for CI runners (7 GB Macs)
        r.append(("FALTA", f"memoria RAM {ram:.0f} GB (mínimo 8 GB)", "esta compu no alcanza para el motor"))
    elif ram < 15:
        r.append(("OJO", f"memoria RAM {ram:.0f} GB: alcanza para videos cortos", ""))
    else:
        r.append(("OK", f"memoria RAM {ram:.0f} GB", ""))
    return r


def mostrar(items):
    for estado, nombre, accion in items:
        print(f"  {estado:<5} {nombre}" + (f"  ->  {accion}" if accion else ""))
    return [n for e, n, _ in items if e == "FALTA"]

"""Compatibilidad Windows / Mac del método 6C. Todos los scripts lo importan primero.

- Encuentra ffmpeg, ffprobe, node y npx aunque la Terminal no los tenga en el PATH todavía (recién instalados con
  winget o Homebrew, la ventana vieja no los ve).
- Rutas para los filtros de ffmpeg: en Windows «C:\\...» rompe el filtro (los «:» separan opciones).
- Rutas con acentos o eñes (C:\\Users\\Nombre con tilde): OpenCV y MediaPipe no abren esos archivos en Windows. Las fotos se
  leen y escriben por memoria, y los modelos por su ruta corta de Windows (8.3), que es solo ASCII.
"""
import os
import shutil
import sys

ES_WIN = os.name == "nt"
AQUI = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(AQUI)  # ~/herramientas/metodo-6c

if hasattr(sys.stdout, "reconfigure"):  # Windows con salida por tubería escribe cp1252 y revienta con «✓» o «ñ»
    for _s in (sys.stdout, sys.stderr):
        try:
            _s.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass


def _carpetas_extra():
    if ES_WIN:
        la = os.environ.get("LOCALAPPDATA", "")
        pf = os.environ.get("ProgramFiles", r"C:\Program Files")
        return [os.path.join(BASE, "bin"), os.path.join(BASE, "node"),  # los que baja preparar.py, primero
                os.path.join(la, "Microsoft", "WinGet", "Links"), os.path.join(pf, "nodejs"),
                os.path.join(os.environ.get("ProgramData", r"C:\ProgramData"), "chocolatey", "bin")]
    return [os.path.join(os.sep, "opt", "homebrew", "bin"), "/usr/local/bin", os.path.join(BASE, "bin"), os.path.join(BASE, "node", "bin")]


def ruta_con_extras():
    extras = [c for c in _carpetas_extra() if os.path.isdir(c)]
    if ES_WIN:  # en Windows, los que bajó preparar.py van antes que cualquier otro
        return os.pathsep.join(extras[:2] + [os.environ.get("PATH", "")] + extras[2:])
    return os.pathsep.join([os.environ.get("PATH", "")] + extras)


def herramienta(nombre):
    """ruta completa de un programa (en Windows encuentra «npx.cmd» y «ffmpeg.exe» solos)"""
    return shutil.which(nombre, path=ruta_con_extras()) or nombre


FF = herramienta("ffmpeg")
FP = herramienta("ffprobe")


def env_node():
    """entorno para correr npx/node aunque se hayan instalado recién"""
    return dict(os.environ, PATH=ruta_con_extras())


def ruta_filtro(p):
    """una ruta dentro de un filtro de ffmpeg (lut3d=file=...): barras normales, «:» escapado y entre comillas
    (sin comillas, «D\\:/...» con espacios o eñes rompe el filtro en Windows: lo encontró la prueba real)"""
    r = os.path.abspath(p).replace("\\", "/").replace(":", "\\:").replace("'", "'\\''")
    return "'" + r + "'"


def ruta_segura(p):
    """En Windows, una ruta con acentos se pasa a su forma corta (solo ASCII) para OpenCV, MediaPipe y Whisper."""
    if not ES_WIN or str(p).isascii():
        return p
    try:
        import ctypes
        buf = ctypes.create_unicode_buffer(1024)
        if ctypes.windll.kernel32.GetShortPathNameW(str(p), buf, 1024) and buf.value.isascii():
            return buf.value
    except Exception:
        pass
    # sin rutas cortas (algunos discos las tienen apagadas): una copia en una carpeta sin acentos
    for raiz in (os.environ.get("ProgramData", ""), os.environ.get("PUBLIC", ""), "C:\\metodo-6c-cache"):
        if not raiz or not raiz.isascii():
            continue
        destino = os.path.join(raiz, "metodo-6c-modelos", os.path.basename(str(p)))
        try:
            if os.path.isdir(p):
                if not os.path.exists(destino):
                    shutil.copytree(p, destino)
                return destino
            if os.path.isfile(p):
                if not os.path.exists(destino) or os.path.getsize(destino) != os.path.getsize(p):
                    os.makedirs(os.path.dirname(destino), exist_ok=True)
                    shutil.copy2(p, destino)
                return destino
            os.makedirs(destino, exist_ok=True)  # carpeta que todavía no existe (Whisper la llena al bajar)
            return destino
        except OSError:
            continue
    return p


def _parchear_opencv():
    if not ES_WIN:
        return
    try:
        import cv2
        import numpy as np
    except ImportError:
        return
    if getattr(cv2, "_6c_parcheado", False):
        return
    leer, escribir = cv2.imread, cv2.imwrite

    def imread(ruta, flags=cv2.IMREAD_COLOR):
        if str(ruta).isascii():
            return leer(ruta, flags)
        try:
            return cv2.imdecode(np.fromfile(ruta, dtype=np.uint8), flags)
        except (OSError, ValueError):
            return None

    def imwrite(ruta, img, params=None):
        if str(ruta).isascii():
            return escribir(ruta, img, params or [])
        ok, buf = cv2.imencode(os.path.splitext(str(ruta))[1] or ".png", img, params or [])
        if ok:
            buf.tofile(ruta)
        return ok

    cv2.imread, cv2.imwrite, cv2._6c_parcheado = imread, imwrite, True


_parchear_opencv()

#!/usr/bin/env python3
"""Descargador de YouTube, Instagram, TikTok y Pinterest: mini app local (MP4 / MP3 / portada)
usando yt-dlp + ffmpeg. Funciona en Mac y en Windows.

Se abre en su propia ventana (pywebview); si no se puede, en el navegador.
Por defecto los archivos van a Descargas/YT Descargas (se puede cambiar desde la app).
"""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import urllib.parse
import urllib.request
import uuid
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

IS_WIN = sys.platform == "win32"
IS_MAC = sys.platform == "darwin"
EXE = ".exe" if IS_WIN else ""
# En Windows, sin esto cada yt-dlp / ffmpeg abre una ventana negra de consola.
NOWIN = {"creationflags": 0x08000000} if IS_WIN else {}
# Todo lo que leemos de los programas viene en UTF-8 (títulos con acentos, emojis, etc.).
TXT = {"encoding": "utf-8", "errors": "replace"}
os.environ.setdefault("PYTHONIOENCODING", "utf-8")
os.environ.setdefault("PYTHONUTF8", "1")

PORT = 8765
FROZEN = getattr(sys, "frozen", False)
BASE_DIR = sys._MEIPASS if FROZEN else os.path.dirname(os.path.abspath(__file__))
# BUNDLED: versión para compartir, que trae yt-dlp, ffmpeg, Deno y whisper adentro.
#   Mac: .app hecha con PyInstaller.  Windows: carpeta con Python portátil y los .exe en app/bin.
BUNDLED = FROZEN or os.path.isdir(os.path.join(BASE_DIR, "bin"))


def downloads_dir():
    if IS_WIN:
        # La carpeta Descargas real (puede estar movida a otro disco o a OneDrive).
        try:
            import ctypes
            from ctypes import wintypes

            class GUID(ctypes.Structure):
                _fields_ = [("a", wintypes.DWORD), ("b", wintypes.WORD), ("c", wintypes.WORD),
                            ("d", ctypes.c_ubyte * 8)]
            fid = GUID(0x374DE290, 0x123F, 0x4565, (ctypes.c_ubyte * 8)(0x91, 0x64, 0x39, 0xC4, 0x92, 0x5E, 0x46, 0x7B))
            ptr = ctypes.c_wchar_p()
            if ctypes.windll.shell32.SHGetKnownFolderPath(ctypes.byref(fid), 0, None, ctypes.byref(ptr)) == 0:
                path = ptr.value
                ctypes.windll.ole32.CoTaskMemFree(ptr)
                if path and os.path.isdir(path):
                    return path
        except Exception:
            pass
    return os.path.join(os.path.expanduser("~"), "Downloads")


DEFAULT_OUT_DIR = os.path.join(downloads_dir(), "YT Descargas")
if IS_WIN:
    SUPPORT_DIR = os.path.join(os.environ.get("APPDATA") or os.path.expanduser("~"), "Descargador YT")
else:
    SUPPORT_DIR = os.path.expanduser("~/Library/Application Support/Descargador YT")
CONFIG_PATH = os.path.join(SUPPORT_DIR, "config.json")
if BUNDLED:
    BIN_DIR = os.path.join(BASE_DIR, "bin")
    BUNDLED_YTDLP = os.path.join(BIN_DIR, "yt-dlp" + EXE)
    # yt-dlp se copia a la carpeta de datos para poder actualizarlo (la app en sí no se modifica).
    YTDLP = os.path.join(SUPPORT_DIR, "yt-dlp" + EXE)
    YTDLP_MARK = os.path.join(SUPPORT_DIR, "yt-dlp-version.txt")
    FFMPEG_DIR = BIN_DIR
    WHISPER = os.path.join(BASE_DIR, "whisper", "whisper-cli" + EXE)
    # YouTube exige resolver un desafío en JavaScript para entregar los formatos: yt-dlp usa Deno.
    DENO = os.path.join(BASE_DIR, "deno", "deno" + EXE)
    # El ffmpeg incluido no sabe dónde están los certificados de la Mac: sin esto falla al
    # bajar directo de YouTube (pasa con los recortes) con "certificate verify failed".
    if IS_MAC and os.path.exists("/etc/ssl/cert.pem"):
        os.environ.setdefault("SSL_CERT_FILE", "/etc/ssl/cert.pem")
else:
    YTDLP = shutil.which("yt-dlp") or "/opt/homebrew/bin/yt-dlp"
    FFMPEG_DIR = os.path.dirname(shutil.which("ffmpeg") or "/opt/homebrew/bin/ffmpeg")
    WHISPER = shutil.which("whisper-cli") or "/opt/homebrew/bin/whisper-cli"
    DENO = shutil.which("deno") or "/opt/homebrew/bin/deno"
FFMPEG = os.path.join(FFMPEG_DIR, "ffmpeg" + EXE)
FFPROBE = os.path.join(FFMPEG_DIR, "ffprobe" + EXE)
BREW = shutil.which("brew") or "/opt/homebrew/bin/brew"
JS_ARGS = ["--js-runtimes", "deno:" + DENO] if os.path.exists(DENO) else []
# Transcripción local con whisper.cpp: el modelo se baja una sola vez a la carpeta de datos.
MODEL_NAME = "ggml-large-v3-turbo-q5_0.bin"
MODEL_URL = "https://huggingface.co/ggerganov/whisper.cpp/resolve/main/" + MODEL_NAME
MODEL_SHA256 = "394221709cd5ad1f40c46e6031ca61bce88931e6e088c188294c6d5a55ffa7e2"
MODEL_PATH = os.path.join(SUPPORT_DIR, "models", MODEL_NAME)
TX_LANGS = ("auto", "es", "en", "pt", "it", "fr")
TIME_RE = re.compile(r"^\d+(:\d{1,2}){0,2}$")
BROWSERS = ("firefox", "chrome", "edge", "brave") if IS_WIN else ("chrome", "safari", "firefox", "brave", "edge")
# Redes donde conviene usar la sesión del navegador (Instagram suele pedir login).
COOKIE_SITES = ("instagram.com", "tiktok.com", "pinterest.")
SITES = {"youtube.com": "YouTube", "youtu.be": "YouTube", "instagram.com": "Instagram",
         "tiktok.com": "TikTok", "pinterest.": "Pinterest", "pin.it": "Pinterest"}

jobs = {}  # id -> {url, fmt, status, progress, title, error, ...}
state = {"update": "", "version": ""}
window = None  # ventana de pywebview, si la app corre en modo ventana
durations = {}  # url -> duración en segundos (para validar el recorte)
lock = threading.Lock()
quit_event = threading.Event()  # modo navegador: "Apagar el descargador"
model_lock = threading.Lock()  # una sola descarga del modelo a la vez
tx_lock = threading.Lock()     # una transcripción a la vez (usa toda la máquina)


def run(cmd, **kw):
    return subprocess.run(cmd, capture_output=True, **TXT, **NOWIN, **kw)


def load_config():
    try:
        with open(CONFIG_PATH, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return {}


def save_config(cfg):
    os.makedirs(os.path.dirname(CONFIG_PATH), exist_ok=True)
    with open(CONFIG_PATH, "w", encoding="utf-8") as f:
        json.dump(cfg, f)


def out_dir():
    return load_config().get("out_dir") or DEFAULT_OUT_DIR


def set_out_dir(path):
    cfg = load_config()
    cfg["out_dir"] = os.path.normpath(path)
    save_config(cfg)


def site_of(url):
    host = re.sub(r"^https?://", "", url).split("/")[0].lower()
    return next((name for key, name in SITES.items() if key in host), "Otra web")


def short_path(path):
    """Windows: ruta corta (8.3) para programas que no entienden acentos raros en la ruta."""
    if not IS_WIN or path.isascii():
        return path
    try:
        import ctypes
        buf = ctypes.create_unicode_buffer(1024)
        if ctypes.windll.kernel32.GetShortPathNameW(path, buf, 1024):
            return buf.value
    except Exception:
        pass
    return path


def vtuple(v):
    return tuple(int(x) for x in re.findall(r"\d+", v or ""))


def install_ytdlp():
    """Copia el yt-dlp que viene en la app a la carpeta de datos (si falta o si el de la app es más nuevo)."""
    if not BUNDLED:
        return
    try:
        with open(os.path.join(BIN_DIR, "yt-dlp-version.txt"), encoding="utf-8") as f:
            bundled = f.read().strip()
    except OSError:
        bundled = ""
    try:
        with open(YTDLP_MARK, encoding="utf-8") as f:
            installed = f.read().strip()
    except OSError:
        installed = ""
    if os.path.exists(YTDLP) and vtuple(bundled) <= vtuple(installed):
        return
    os.makedirs(SUPPORT_DIR, exist_ok=True)
    tmp = YTDLP + ".nuevo"
    shutil.copyfile(BUNDLED_YTDLP, tmp)
    os.chmod(tmp, 0o755)
    os.replace(tmp, YTDLP)
    with open(YTDLP_MARK, "w", encoding="utf-8") as f:
        f.write(bundled)


def video_duration(url):
    if url not in durations:
        try:
            cmd = [YTDLP, "--no-playlist", "--skip-download", "--no-warnings", "--encoding", "utf-8",
                   "--print", "%(duration)s", *JS_ARGS, url]
            proc = run(cmd, timeout=60)
            browser = load_config().get("cookies")
            if proc.returncode != 0 and "not a bot" in proc.stderr and browser in BROWSERS:
                proc = run(cmd + ["--cookies-from-browser", browser], timeout=90)
            durations[url] = float(proc.stdout.strip().splitlines()[0])
        except (ValueError, IndexError, subprocess.TimeoutExpired, OSError):
            return None  # no se cachea: puede ser un problema pasajero
    return durations[url]


def ytdlp_version():
    try:
        return run([YTDLP, "--version"], timeout=120).stdout.strip()
    except (OSError, subprocess.TimeoutExpired):
        return "?"


def build_cmd(job):
    opts = job["opts"]
    # Los títulos de TikTok/Instagram son el texto del post: los cortamos para que el nombre no sea eterno.
    # En Windows las rutas no pueden ser muy largas, así que el título se corta un poco antes.
    long_title = "%(title).120B" if IS_WIN else "%(title).150B"
    name = "%(title).90B [%(id)s]" if job["site"] in ("Instagram", "TikTok", "Pinterest") else long_title
    if job["fmt"] != "jpg" and (opts["start"] or opts["end"]):
        name += f" ({(opts['start'] or '0').replace(':', '-')} a {(opts['end'] or 'fin').replace(':', '-')})"
    folder = job["out_dir"]
    if opts["playlist"]:
        folder = os.path.join(folder, "%(playlist_title|Playlist)s")
    cmd = [
        YTDLP, job["url"], *JS_ARGS,
        "--newline", "--no-mtime", "--encoding", "utf-8",
        "--ffmpeg-location", FFMPEG_DIR,
        "-o", os.path.join(folder, name + ".%(ext)s"),
        "--progress-template", "download:PROG %(progress._percent_str)s",
        "--print", "pre_process:TITLE %(playlist_index|)s|%(n_entries|)s|%(title)s", "--no-simulate",
        "--print", "after_move:FILE %(filepath)s",
        "--print", "pre_process:POST %(playlist_title|)s [%(playlist_id|)s]",
    ]
    if IS_WIN:
        cmd += ["--windows-filenames"]
    browser = load_config().get("cookies")
    # YouTube solo usa la cuenta cuando pide "confirmar que no sos un robot" (job["yt_cookies"]).
    if browser in BROWSERS and (any(k in job["url"] for k in COOKIE_SITES) or job.get("yt_cookies")):
        cmd += ["--cookies-from-browser", browser]
    cmd += ["--yes-playlist", "--ignore-errors"] if opts["playlist"] else ["--no-playlist"]
    if job["fmt"] == "jpg":
        # Solo la portada: no se baja el video.
        return cmd + ["--skip-download", "--write-thumbnail", "--convert-thumbnails", "jpg"]
    if job["fmt"] == "mp3":
        cmd += ["-x", "--audio-format", "mp3", "--audio-quality", "0"]
    else:
        # H.264 + AAC en MP4: se abre sin problemas en DaVinci, Premiere, QuickTime, Windows.
        q = job["quality"]
        sort = "res,vcodec:h264,acodec:m4a" if q == "best" else f"res:{q},vcodec:h264,acodec:m4a"
        cmd += ["-S", sort, "--merge-output-format", "mp4", "--remux-video", "mp4"]
    if opts["start"] or opts["end"]:
        cmd += ["--download-sections", f"*{opts['start'] or '0'}-{opts['end'] or 'inf'}",
                "--force-keyframes-at-cuts"]
    if opts["subs"]:
        cmd += ["--write-subs", "--write-auto-subs", "--sub-langs", "es,es-orig,en,en-orig",
                "--sub-format", "srt/best", "--convert-subs", "srt"]
    if opts["thumb"]:
        cmd += ["--write-thumbnail", "--convert-thumbnails", "jpg"]
    return cmd


def run_job(job_id):
    job = jobs[job_id]
    proc, last_lines, errors = run_ytdlp(job)
    if (proc.returncode != 0 and job["site"] == "YouTube" and not job.get("yt_cookies")
            and any("not a bot" in e for e in errors) and load_config().get("cookies") in BROWSERS):
        # YouTube frenó la descarga: reintenta una vez con la sesión del navegador que eligió el usuario.
        with lock:
            job["yt_cookies"] = True
            job["status"], job["progress"], job["files"] = "reintentando con tu cuenta", 0, []
        proc, last_lines, errors = run_ytdlp(job)
    finish_job(job, proc, last_lines, errors)


def run_ytdlp(job):
    proc = subprocess.Popen(build_cmd(job), stdout=subprocess.PIPE, stderr=subprocess.STDOUT, **TXT, **NOWIN)
    last_lines, errors = [], []
    for line in proc.stdout:
        line = line.strip()
        last_lines = (last_lines + [line])[-5:]
        with lock:
            if line.startswith("TITLE "):
                idx, total, title = (line[6:].split("|", 2) + ["", ""])[:3]
                job["title"] = title
                job["count"] = f"{idx} de {total}" if idx and total else ""
                job["progress"], job["status"] = 0, "descargando"
            elif line.startswith("PROG "):
                m = re.search(r"([\d.]+)%", line)
                if m:
                    job["progress"] = float(m.group(1))
                    job["status"] = "descargando"
            elif any(t in line for t in ("[ExtractAudio]", "[Merger]", "[VideoRemuxer]", "[ThumbnailsConvertor]")):
                job["status"] = "convirtiendo"
            elif line.startswith("POST "):
                job["post"] = line[5:]
            elif line.startswith("FILE "):
                job["files"].append(line[5:])
            elif "ERROR" in line:
                errors.append(line)
    proc.wait()
    return proc, last_lines, errors


def finish_job(job, proc, last_lines, errors):
    if not job["opts"]["playlist"] and len(job["files"]) > 1 and job.get("post", " []") != " []":
        # Carruseles de Instagram (varios videos en un post): van juntos en una subcarpeta.
        folder = os.path.join(job["out_dir"], re.sub(r'[/:\\*?"<>|]', "-", job["post"]).strip())
        os.makedirs(folder, exist_ok=True)
        moved = []
        for path in job["files"]:
            if os.path.exists(path):
                dest = os.path.join(folder, os.path.basename(path))
                os.replace(path, dest)
                moved.append(dest)
        job["files"] = moved
    if job["fmt"] == "mp4":
        for path in job["files"]:
            if path.endswith(".mp4") and os.path.exists(path):
                with lock:
                    job["status"] = "convirtiendo a H.264"
                if not ensure_h264(path):
                    errors.append(f"No se pudo convertir {os.path.basename(path)} a H.264")
    auto_tx = False
    with lock:
        n = len(job["files"])
        if proc.returncode == 0 and not errors:
            job["status"], job["progress"] = "listo", 100
            if n > 1:
                job["error"] = f"{n} archivos"
        elif proc.returncode == 0 or job["opts"]["playlist"] and job["title"]:
            # En playlists, algunos videos pueden fallar (privados, borrados) y el resto se baja igual.
            job["status"], job["progress"] = "listo", 100
            job["error"] = errors[-1] if proc.returncode == 0 else f"{len(errors)} video(s) no se pudieron bajar"
        else:
            job["status"] = "error"
            msg = (errors or last_lines or ["Error desconocido"])[-1]
            if "audio codec" in msg:
                msg = "Este video no tiene audio, así que no se puede pasar a MP3."
            elif "not a bot" in msg and job.get("yt_cookies"):
                msg = ("YouTube sigue pidiendo confirmar que no sos un robot, incluso con tu cuenta. "
                       "Revisá que tengas YouTube abierto con tu sesión en ese navegador, o esperá unas horas.")
            elif "not a bot" in msg:
                msg = ("YouTube frenó las descargas desde tu conexión (pide confirmar que no sos un robot). "
                       "Abajo de todo elegí el navegador donde tenés YouTube abierto con tu cuenta y probá de nuevo, "
                       "o esperá unas horas.")
            elif "cookies" in msg.lower() and job.get("yt_cookies"):
                msg = ("No pude usar la sesión de tu navegador. Cerralo del todo y probá de nuevo, "
                       "o elegí Firefox abajo de todo." if IS_WIN else
                       "No pude usar la sesión de tu navegador. Si la Mac te pidió permiso, tocá "
                       "\"Permitir siempre\" y probá de nuevo.")
            elif "IP address is blocked" in msg:
                msg = "Este post no está disponible desde tu país."
            elif re.search(r"login|log in|cookies|rate-limit|private", msg, re.I) and job["site"] != "YouTube":
                msg = (f"{job['site']} pide iniciar sesión. Abajo de todo elegí el navegador donde tenés "
                       f"tu cuenta abierta y probá de nuevo. ({msg})")
            job["error"] = msg
        auto_tx = job["opts"].get("transcribe") and job["fmt"] in ("mp4", "mp3") and job["status"] == "listo"
    if auto_tx:
        for path in job["files"]:
            if os.path.exists(path):
                start_transcription(path)


def ensure_model(job):
    """Baja el modelo de whisper la primera vez (≈550 MB), con progreso en la tarjeta."""
    with model_lock:
        if os.path.exists(MODEL_PATH):
            return True
        os.makedirs(os.path.dirname(MODEL_PATH), exist_ok=True)
        part = MODEL_PATH + ".part"
        try:
            import hashlib
            sha = hashlib.sha256()
            with urllib.request.urlopen(MODEL_URL, timeout=60) as r, open(part, "wb") as f:
                total = int(r.headers.get("Content-Length") or 0)
                done = 0
                while chunk := r.read(1 << 20):
                    f.write(chunk)
                    sha.update(chunk)
                    done += len(chunk)
                    with lock:
                        job["status"] = "bajando el motor"
                        job["progress"] = done * 100 / total if total else 0
            if sha.hexdigest() != MODEL_SHA256:
                raise ValueError("el archivo bajó incompleto")
            os.replace(part, MODEL_PATH)
            return True
        except Exception as e:
            if os.path.exists(part):
                os.remove(part)
            with lock:
                job["status"] = "error"
                job["error"] = f"No se pudo bajar el motor de transcripción ({e}). Revisá internet y probá de nuevo."
            return False


def start_transcription(path):
    job_id = uuid.uuid4().hex
    with lock:
        jobs[job_id] = {"id": job_id, "kind": "tx", "url": "", "site": "", "fmt": "tx", "opts": {}, "clip": "",
                        "source": path, "lang": load_config().get("tx_lang", "auto"), "status": "en cola",
                        "progress": 0, "title": os.path.basename(path), "count": "", "error": "",
                        "files": [], "post": ""}
    threading.Thread(target=run_transcription, args=(job_id,), daemon=True).start()


def run_transcription(job_id):
    job = jobs[job_id]
    if not ensure_model(job):
        return
    with tx_lock:
        with lock:
            job["status"], job["progress"] = "transcribiendo", 0
        tmp = tempfile.mkdtemp(prefix="descargador-")
        wav = os.path.join(tmp, "audio.wav")
        conv = run([FFMPEG, "-v", "error", "-y", "-i", job["source"], "-vn", "-ar", "16000", "-ac", "1",
                    "-c:a", "pcm_s16le", wav])
        if conv.returncode != 0 or not os.path.exists(wav):
            shutil.rmtree(tmp, ignore_errors=True)
            with lock:
                job["status"] = "error"
                job["error"] = "Este archivo no tiene audio para transcribir."
            return
        base = os.path.splitext(job["source"])[0]
        # whisper escribe en la carpeta temporal y después movemos el .txt y el .srt al lado del archivo:
        # así no hay problemas con nombres con acentos o emojis.
        tx_base = os.path.join(short_path(tmp), "transcripcion")
        cmd = [WHISPER, "-m", short_path(MODEL_PATH), "-f", os.path.join(short_path(tmp), "audio.wav"),
               "-l", job["lang"], "-otxt", "-osrt", "-of", tx_base, "-pp",
               "-t", str(min(8, os.cpu_count() or 4))]
        proc = subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, **TXT, **NOWIN)
        tail = []
        for line in proc.stderr:
            tail = (tail + [line.strip()])[-3:]
            m = re.search(r"progress =\s*(\d+)%", line)
            if m:
                with lock:
                    job["progress"] = float(m.group(1))
        proc.wait()
        files = []
        if proc.returncode == 0 and os.path.exists(tx_base + ".txt"):
            for ext in (".txt", ".srt"):
                if os.path.exists(tx_base + ext):
                    shutil.move(tx_base + ext, base + ext)
                    files.append(base + ext)
        shutil.rmtree(tmp, ignore_errors=True)
        with lock:
            if files:
                job["status"], job["progress"] = "listo", 100
                job["files"] = files
            else:
                job["status"] = "error"
                job["error"] = "No se pudo transcribir. " + (tail[-1] if tail else "")


def ensure_h264(path):
    """Pasa a H.264 los videos que no se abren en todos lados (VP9/AV1, típico de Instagram)."""
    probe = run([FFPROBE, "-v", "error", "-select_streams", "v:0", "-show_entries",
                 "stream=codec_name", "-of", "csv=p=0", path])
    codec = probe.stdout.strip()
    if not codec or codec in ("h264", "hevc"):
        return True
    tmp = path[:-4] + ".convirtiendo.mp4"
    base = [FFMPEG, "-y", "-v", "error", "-i", path, "-map", "0:v:0", "-map", "0:a?"]
    tail = ["-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", tmp]
    encoders = [["-c:v", "libx264", "-crf", "18", "-preset", "fast"]]
    if IS_MAC:
        encoders.insert(0, ["-c:v", "h264_videotoolbox", "-q:v", "70"])
    for enc in encoders:
        if run(base + enc + tail).returncode == 0:
            os.replace(tmp, path)
            return True
    if os.path.exists(tmp):
        os.remove(tmp)
    return False


def run_update():
    with lock:
        state["update"] = "Actualizando…"
    cmd = [YTDLP, "-U"] if BUNDLED else [BREW, "upgrade", "yt-dlp"]
    try:
        proc = run(cmd, timeout=600)
        ok, out = proc.returncode == 0, (proc.stderr + proc.stdout)
    except (OSError, subprocess.TimeoutExpired) as e:
        ok, out = False, str(e)
    version = ytdlp_version()
    with lock:
        if ok:
            state["update"] = f"Listo, estás en la versión {version}"
            if BUNDLED:
                try:
                    with open(YTDLP_MARK, "w", encoding="utf-8") as f:
                        f.write(version)
                except OSError:
                    pass
        else:
            state["update"] = "No se pudo actualizar: " + (out.strip().splitlines() or ["error"])[-1]
        state["version"] = version


def open_path(path):
    if IS_WIN:
        os.startfile(path)
    else:
        subprocess.Popen(["open", path])


def reveal_path(path):
    if IS_WIN:
        subprocess.Popen(["explorer", "/select,", os.path.normpath(path)])
    else:
        subprocess.Popen(["open", "-R", path])


def powershell(script):
    """Windows sin ventana de la app: diálogos nativos con PowerShell."""
    full = "[Console]::OutputEncoding=[Text.Encoding]::UTF8;Add-Type -AssemblyName System.Windows.Forms;" + script
    try:
        return run(["powershell", "-NoProfile", "-STA", "-ExecutionPolicy", "Bypass", "-Command", full]).stdout
    except OSError:
        return ""


def ps_quote(s):
    return "'" + s.replace("'", "''") + "'"


def choose_folder():
    if window:
        import webview
        picked = window.create_file_dialog(webview.FileDialog.FOLDER, directory=out_dir())
        if picked:
            set_out_dir(picked[0] if isinstance(picked, (list, tuple)) else picked)
        return out_dir()
    if IS_WIN:
        path = powershell("$d=New-Object System.Windows.Forms.FolderBrowserDialog;"
                          "$d.Description='Elegí dónde guardar las descargas';"
                          f"$d.SelectedPath={ps_quote(out_dir())};"
                          "if($d.ShowDialog() -eq 'OK'){$d.SelectedPath}").strip()
    else:
        script = 'POSIX path of (choose folder with prompt "Elegí dónde guardar las descargas")'
        path = run(["osascript", "-e", script]).stdout.strip()
    if path and os.path.isdir(path):
        set_out_dir(path)
    return out_dir()


def pick_media():
    if window:
        import webview
        return list(window.create_file_dialog(
            webview.FileDialog.OPEN, directory=out_dir(), allow_multiple=True,
            file_types=("Video o audio (*.mp4;*.mov;*.m4v;*.mkv;*.webm;*.mp3;*.m4a;*.wav;*.aac;*.ogg;*.flac)",
                        "Todos los archivos (*.*)")) or [])
    if IS_WIN:
        out = powershell("$d=New-Object System.Windows.Forms.OpenFileDialog;$d.Multiselect=$true;"
                         "$d.Title='Elegí videos o audios para transcribir';"
                         f"$d.InitialDirectory={ps_quote(out_dir())};"
                         "$d.Filter='Video o audio|*.mp4;*.mov;*.m4v;*.mkv;*.webm;*.mp3;*.m4a;*.wav;*.aac;*.ogg;*.flac|Todos los archivos|*.*';"
                         "if($d.ShowDialog() -eq 'OK'){$d.FileNames}")
    else:
        script = ('set fs to choose file with prompt "Elegí videos o audios para transcribir" '
                  'with multiple selections allowed\nset out to ""\nrepeat with f in fs\n'
                  'set out to out & POSIX path of f & linefeed\nend repeat\nreturn out')
        out = run(["osascript", "-e", script]).stdout
    return [l.strip() for l in out.splitlines() if l.strip()]


PAGE = open(os.path.join(BASE_DIR, "ui.html"), encoding="utf-8").read()


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def send(self, code, body, ctype="application/json"):
        data = body.encode() if isinstance(body, str) else body
        self.send_response(code)
        self.send_header("Content-Type", ctype + "; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        url = urllib.parse.urlparse(self.path)
        if url.path == "/api/info":
            target = urllib.parse.parse_qs(url.query).get("url", [""])[0]
            dur = video_duration(target) if re.match(r"^https?://", target) else None
            return self.send(200, json.dumps({"duration": dur}))
        if url.path == "/api/transcript":
            job = jobs.get(urllib.parse.parse_qs(url.query).get("id", [""])[0])
            text = ""
            if job and job["files"] and os.path.exists(job["files"][0]):
                with open(job["files"][0], encoding="utf-8", errors="replace") as f:
                    text = f.read().strip()
            return self.send(200, json.dumps({"text": text}))
        if self.path == "/":
            self.send(200, PAGE, "text/html")
        elif self.path == "/api/jobs":
            with lock:
                self.send(200, json.dumps({"jobs": list(reversed(list(jobs.values()))), "out_dir": out_dir(),
                                           "version": state["version"], "update": state["update"],
                                           "cookies": load_config().get("cookies", ""),
                                           "home": os.path.expanduser("~"), "app": window is not None,
                                           "os": "win" if IS_WIN else "mac",
                                           "tx_lang": load_config().get("tx_lang", "auto"),
                                           "model_ready": os.path.exists(MODEL_PATH)}))
        else:
            self.send(404, "{}")

    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))) or b"{}")
        if self.path == "/api/download":
            fmt = body.get("fmt") if body.get("fmt") in ("mp3", "jpg") else "mp4"
            quality = body.get("quality") if body.get("quality") in ("best", "2160", "1080", "720") else "1080"
            start, end = str(body.get("start", "")).strip(), str(body.get("end", "")).strip()
            opts = {"start": start if TIME_RE.match(start) else "", "end": end if TIME_RE.match(end) else "",
                    "subs": bool(body.get("subs")), "thumb": bool(body.get("thumb")),
                    "playlist": bool(body.get("playlist")), "transcribe": bool(body.get("transcribe"))}
            clip = f"recorte {opts['start'] or '0:00'}–{opts['end'] or 'fin'}" if opts["start"] or opts["end"] else ""
            dest = out_dir()
            os.makedirs(dest, exist_ok=True)
            for url in body.get("urls", []):
                if not re.match(r"^https?://", url):
                    continue
                job_id = uuid.uuid4().hex
                with lock:
                    jobs[job_id] = {"id": job_id, "kind": "dl", "url": url, "site": site_of(url), "fmt": fmt, "quality": quality, "opts": opts,
                                    "clip": clip, "out_dir": dest, "status": "en cola", "progress": 0,
                                    "title": "", "count": "", "error": "", "files": [], "post": ""}
                threading.Thread(target=run_job, args=(job_id,), daemon=True).start()
            self.send(200, "{}")
        elif self.path == "/api/open":
            os.makedirs(out_dir(), exist_ok=True)
            open_path(out_dir())
            self.send(200, "{}")
        elif self.path == "/api/folder":
            self.send(200, json.dumps({"out_dir": choose_folder()}))
        elif self.path == "/api/transcribe":
            job = jobs.get(body.get("job_id", ""))
            paths = [f for f in (job["files"] if job else []) if os.path.exists(f)]
            for path in paths:
                start_transcription(path)
            self.send(200, json.dumps({"started": len(paths)}))
        elif self.path == "/api/pickmedia":
            picked = [p for p in pick_media() if os.path.isfile(p)]
            for path in picked:
                start_transcription(path)
            self.send(200, json.dumps({"started": len(picked)}))
        elif self.path == "/api/reveal":
            path = body.get("path", "")
            if os.path.exists(path):
                reveal_path(path)
            self.send(200, "{}")
        elif self.path == "/api/txlang":
            cfg = load_config()
            cfg["tx_lang"] = body.get("lang") if body.get("lang") in TX_LANGS else "auto"
            save_config(cfg)
            self.send(200, "{}")
        elif self.path == "/api/cookies":
            cfg = load_config()
            cfg["cookies"] = body.get("browser") if body.get("browser") in BROWSERS else ""
            save_config(cfg)
            self.send(200, "{}")
        elif self.path == "/api/update":
            threading.Thread(target=run_update, daemon=True).start()
            self.send(200, "{}")
        elif self.path == "/api/quit":
            self.send(200, "{}")
            if window:
                window.destroy()
            else:
                threading.Thread(target=self.server.shutdown, daemon=True).start()
                quit_event.set()
        else:
            self.send(404, "{}")


def webview2_installed():
    """Windows: la ventana propia necesita el motor WebView2 de Microsoft (viene con Windows 10/11 al día)."""
    import winreg
    key = r"Microsoft\EdgeUpdate\Clients\{F3017226-FE2A-4295-8BDF-00C3A9A7E4C5}"
    for hive, path in ((winreg.HKEY_LOCAL_MACHINE, "SOFTWARE\\WOW6432Node\\" + key),
                       (winreg.HKEY_LOCAL_MACHINE, "SOFTWARE\\" + key),
                       (winreg.HKEY_CURRENT_USER, "SOFTWARE\\" + key)):
        try:
            with winreg.OpenKey(hive, path) as k:
                version = winreg.QueryValueEx(k, "pv")[0]
                if version and version != "0.0.0.0":
                    return True
        except OSError:
            pass
    return False


def main():
    global window
    if sys.stderr is None:
        # Sin consola (app de Mac o pythonw en Windows): los errores van a un archivo para poder revisarlos.
        try:
            os.makedirs(SUPPORT_DIR, exist_ok=True)
            sys.stderr = open(os.path.join(SUPPORT_DIR, "registro.txt"), "a", encoding="utf-8", buffering=1)
        except OSError:
            pass
    if os.environ.get("DESCARGADOR_NAVEGADOR"):
        webview = None
    else:
        try:
            import webview
        except Exception:
            webview = None
    if webview and IS_WIN and not webview2_installed():
        webview = None
    if webview:
        # Modo ventana: cada instancia usa su propio puerto libre, así nunca chocan entre sí.
        server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    else:
        try:
            server = ThreadingHTTPServer(("127.0.0.1", PORT), Handler)
        except OSError:
            # Ya está corriendo: solo abrimos la página.
            webbrowser.open(f"http://localhost:{PORT}")
            raise SystemExit
    url = f"http://localhost:{server.server_address[1]}"
    if sys.stdout:
        print("URL", url, flush=True)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    try:
        install_ytdlp()
    except OSError:
        pass

    def load_version():
        state["version"] = ytdlp_version()
    threading.Thread(target=load_version, daemon=True).start()
    if webview:
        try:
            icon = None
            if IS_WIN:
                import ctypes
                # Para que Windows muestre el ícono de la app en la barra de tareas (y no el de Python).
                ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("Descargador.YT")
                icon = os.path.join(BASE_DIR, "icono.ico")
            window = webview.create_window("Descargador MCE", url, width=720, height=900, min_size=(520, 620),
                                           text_select=True)
            webview.start(icon=icon if icon and os.path.exists(icon) else None)
            return  # se cerró la ventana: termina la app
        except Exception:
            window = None  # no se pudo abrir la ventana: seguimos en el navegador
    webbrowser.open(url)
    quit_event.wait()


if __name__ == "__main__":
    main()

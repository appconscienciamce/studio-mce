"""Where Studio MCE lives on this computer. Every path in the editor comes from here.

STUDIO_HOME (env) overrides the per-OS default:
  Windows  %LOCALAPPDATA%/StudioMCE
  macOS    ~/Library/Application Support/StudioMCE
  Linux    ~/.local/share/studio-mce

Layout under the home folder (same relative layout the old server used under /opt):
  creativos/    video engine and its scripts
  estudio-ia/   AI styles package and installer
  editor/       the local server and the web app
  venv/         the Python environment made by the installer
  datos/        the person's data (library, music, brand, token)
  trabajos/     one folder per video job
  config.json   settings (see config_defaults)

Only the standard library is used here, because the engine scripts import this module too.
"""
import hmac
import json
import os
import secrets
import sys
import tempfile
import threading
import time
from pathlib import Path


def _default_home():
    if sys.platform == "win32":
        base = os.environ.get("LOCALAPPDATA") or str(Path.home() / "AppData" / "Local")
        return Path(base) / "StudioMCE"
    if sys.platform == "darwin":
        return Path.home() / "Library" / "Application Support" / "StudioMCE"
    return Path.home() / ".local" / "share" / "studio-mce"


HOME = Path(os.environ.get("STUDIO_HOME") or _default_home()).expanduser().resolve()
CREATIVOS = HOME / "creativos"
ESTUDIO_IA = HOME / "estudio-ia"
PAQUETE = ESTUDIO_IA / "paquete"
EDITOR = HOME / "editor"
VENV = HOME / "venv"
DATOS = HOME / "datos"
TRABAJOS = HOME / "trabajos"
MOTOR = CREATIVOS / "edicion"
FUENTES = EDITOR / "extras" / "fuentes"
CONFIG = HOME / "config.json"
TOKEN_FILE = DATOS / "local_token"

IS_WIN = sys.platform == "win32"

ENGINE_VERSION = "1.0.0"   # shown by GET /api/version
API_VERSION = 2            # the contract Business negotiates against; bump when a route changes shape


def venv_python():
    """The installer's Python; falls back to the interpreter that is running this code."""
    p = VENV / ("Scripts/python.exe" if IS_WIN else "bin/python")
    return str(p) if p.exists() else sys.executable


def hf_home():
    return HOME / "modelos" / "hf"


YTDLP_VERSION = "2026.12.12"   # the only yt-dlp version the music-link feature accepts (requisitos/ytdlp.lock)


def deepfilter_bin():
    """DeepFilterNet binary placed by the installer (path may not exist: callers must check)."""
    return str(HOME / "herramientas" / ("deep-filter.exe" if IS_WIN else "deep-filter"))


def ffpath(path):
    """A path ready to be used inside an ffmpeg filter argument (forward slashes, ':' escaped for Windows drives)."""
    return str(path).replace("\\", "/").replace(":", "\\:")


def nltk_data():
    return HOME / "modelos" / "nltk_data"


def export_env():
    """Make child processes (engine scripts) resolve the same home and import this module."""
    os.environ["STUDIO_HOME"] = str(HOME)
    sep = os.pathsep
    parts = [str(EDITOR), str(CREATIVOS / "metodo-6c" / "scripts"), str(CREATIVOS)]
    old = os.environ.get("PYTHONPATH", "")
    os.environ["PYTHONPATH"] = sep.join(parts + ([old] if old else []))
    # models live inside STUDIO_HOME (pinned by the installer) and are never fetched while editing
    # forced, not setdefault: an inherited HF_HUB_OFFLINE=0 must not let an engine process reach the network
    os.environ["HF_HOME"] = str(hf_home())
    os.environ["HF_HUB_OFFLINE"] = "1"
    os.environ["TRANSFORMERS_OFFLINE"] = "1"
    os.environ["HF_DATASETS_OFFLINE"] = "1"
    os.environ["HF_HUB_DISABLE_TELEMETRY"] = "1"
    os.environ["NLTK_DATA"] = str(nltk_data())   # whisperx's sentence tokenizer, placed by the installer


def ensure_dirs():
    for d in (HOME, DATOS, TRABAJOS):
        d.mkdir(parents=True, exist_ok=True)
    _private(HOME)


def _private(path):
    """Owner-only permissions where the OS supports it (no-op on Windows: the user profile is already per-user)."""
    if IS_WIN:
        return
    try:
        os.chmod(path, 0o700 if Path(path).is_dir() else 0o600)
    except OSError:
        pass


# ---------- config ----------
def config_defaults():
    return {
        "business_url": "",            # MCE Business base URL, written by the pairing step
        "device_token": "",            # this computer's token for Business, written by the pairing step
        "device_id": "",               # this computer's id in Business, written by the pairing step (S3)
        "custom_business": False,      # true only when a person confirmed a Business host other than the default (written by `pair --custom-business`)
        "pre_pair": {},                # allowed_origins / allow_dev_origin as they were before pairing; restored when the pairing is wiped
        "business_public_keys": [],    # [{"kid","ed25519_public"}] trusted Business signing keys (base64url, 32 bytes), written by pairing (S3); empty = refuse every browser token
        "allowed_origins": ["https://business.conscienciamce.com"],   # web origins allowed to call this engine (CORS)
        "allow_dev_origin": False,     # also accept http://localhost:3000 (a Business dev server); never on in production
        "team_styles": False,          # unlock the team-only styles (none ship in this build)
        "allow_music_download": False,  # music from a link (yt-dlp): off, see docs/LOCAL_MODE.md
        "enable_hyperframes": False,   # animated styles that need the HyperFrames renderer: off until its license is verified
        "port": 8800,
    }


def load_config():
    cfg = config_defaults()
    try:
        data = json.loads(CONFIG.read_text(encoding="utf-8"))
        if isinstance(data, dict):
            cfg.update({k: v for k, v in data.items() if k in cfg})
    except (OSError, ValueError):
        pass
    return cfg


def save_config(cfg):
    """Atomic write: a unique temp file in the same folder (mkstemp creates it 0600), fsync, then os.replace.
    Callers that read-modify-write must hold update_config()'s lock."""
    ensure_dirs()
    fd, tmp = tempfile.mkstemp(dir=str(HOME), prefix="config.", suffix=".tmp")
    try:
        if hasattr(os, "fchmod"):
            os.fchmod(fd, 0o600)
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(json.dumps(cfg, ensure_ascii=False, indent=1))
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, CONFIG)
    except BaseException:
        try:
            os.unlink(tmp)
        except OSError:
            pass
        raise


_CFG_THREAD_LOCK = threading.RLock()
LOCK_WAIT = 10.0   # seconds to wait for another process that is writing config.json


def _lock_file():
    return CONFIG.with_suffix(".lock")


class _ConfigLock:
    """in-process lock + an OS lock on a sidecar file, so the CLI and the server never interleave read-modify-write"""
    def __enter__(self):
        _CFG_THREAD_LOCK.acquire()
        try:
            ensure_dirs()
            self.fd = os.open(_lock_file(), os.O_RDWR | os.O_CREAT, 0o600)
            deadline = time.monotonic() + LOCK_WAIT
            while True:
                try:
                    if IS_WIN:
                        import msvcrt
                        os.lseek(self.fd, 0, os.SEEK_SET)
                        msvcrt.locking(self.fd, msvcrt.LK_NBLCK, 1)
                    else:
                        import fcntl
                        fcntl.flock(self.fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
                    return self
                except OSError:
                    if time.monotonic() >= deadline:
                        raise TimeoutError("config.json está ocupado por otro proceso")
                    time.sleep(0.05)
        except BaseException:
            self._close()
            _CFG_THREAD_LOCK.release()
            raise

    def _close(self):
        fd, self.fd = getattr(self, "fd", None), None
        if fd is not None:
            try:
                if IS_WIN:
                    import msvcrt
                    os.lseek(fd, 0, os.SEEK_SET)
                    msvcrt.locking(fd, msvcrt.LK_UNLCK, 1)
                else:
                    import fcntl
                    fcntl.flock(fd, fcntl.LOCK_UN)
            except OSError:
                pass
            os.close(fd)

    def __exit__(self, *a):
        self._close()
        _CFG_THREAD_LOCK.release()


def update_config(fn):
    """Locked read-modify-write. `fn(cfg)` edits the dict and returns True to save it (anything else = leave the file alone).
    -> whatever fn returned."""
    with _ConfigLock():
        cfg = load_config()
        r = fn(cfg)
        if r is True:
            save_config(cfg)
        return r


def home_outside_profile():
    """Windows only: True when STUDIO_HOME is outside the user's own profile (then other accounts may read config.json)"""
    if not IS_WIN:
        return False
    roots = [os.environ.get(k) for k in ("LOCALAPPDATA", "USERPROFILE")]
    for r in roots:
        if r:
            try:
                HOME.relative_to(Path(r).resolve())
                return False
            except ValueError:
                pass
    return True


# ---------- the per-install token ----------
def local_token():
    """The one token that opens this install's API. Created on first run and kept in DATOS/local_token."""
    ensure_dirs()
    try:
        t = TOKEN_FILE.read_text(encoding="utf-8").strip()
        if len(t) >= 32:
            return t
    except OSError:
        pass
    t = secrets.token_urlsafe(32)
    # create with owner-only mode from the start (no window where it is world-readable)
    fd = os.open(TOKEN_FILE, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        f.write(t)
    _private(TOKEN_FILE)
    return t


def token_ok(candidate, expected):
    """Constant-time comparison."""
    if not candidate or not expected:
        return False
    return hmac.compare_digest(candidate.encode("utf-8"), expected.encode("utf-8"))


# ---------- animated styles (HyperFrames) ----------
GSAP = CREATIVOS / "vendor" / "gsap" / "3.12.5" / "gsap.min.js"


def copy_gsap(dest_dir):
    """Put the vendored, pinned GSAP next to a generated composition (compositions load it as ./gsap.min.js)."""
    import shutil
    shutil.copy(GSAP, Path(dest_dir) / "gsap.min.js")


# Bundled fonts (all SIL OFL 1.1, files in extras/fuentes/): (family, weight, style, file). The web UI and the generated
# compositions only use these; nothing is fetched from a font CDN.
FONT_FACES = [
    ("Inter", 400, "normal", "Inter-Regular.ttf"),
    ("Montserrat", 800, "normal", "Montserrat-ExtraBold.ttf"),
    ("Montserrat", 900, "normal", "Montserrat-Black.ttf"),
    ("Poppins", 500, "normal", "Poppins-Medium.ttf"),
    ("Poppins", 600, "normal", "Poppins-SemiBold.ttf"),
    ("Poppins", 900, "normal", "Poppins-Black.ttf"),
    ("Playfair Display", 700, "normal", "PlayfairDisplay-Bold.ttf"),
    ("Playfair Display", 700, "italic", "PlayfairDisplay-BoldItalic.ttf"),
    ("Anton", 400, "normal", "Anton-Regular.ttf"),
    ("Bebas Neue", 400, "normal", "BebasNeue-Regular.ttf"),
    ("Nunito", 900, "normal", "Nunito-Black.ttf"),
    ("Cinzel", 400, "normal", "Cinzel.ttf"),
    ("DM Serif Display", 400, "italic", "DMSerifDisplay-Italic.ttf"),
    ("Instrument Serif", 400, "italic", "InstrumentSerif-Italic.ttf"),
]


def font_css(prefix):
    """@font-face rules for the bundled fonts; `prefix` is the URL directory where the files are served."""
    return "".join(
        f'@font-face{{font-family:"{fam}";font-weight:{w};font-style:{st};font-display:swap;src:url("{prefix}{fn}") format("truetype")}}\n'
        for fam, w, st, fn in FONT_FACES)


def copy_fonts(dest_dir):
    """Put the bundled fonts and a fuentes.css next to a generated composition (it loads ./fuentes.css)."""
    import shutil
    d = Path(dest_dir) / "fuentes"
    d.mkdir(parents=True, exist_ok=True)
    for _fam, _w, _st, fn in FONT_FACES:
        shutil.copy(FUENTES / fn, d / fn)
    (Path(dest_dir) / "fuentes.css").write_text(font_css("fuentes/"), encoding="utf-8", newline="\n")


def hyperframes_bin():
    """HyperFrames CLI installed by `npm ci` from estudio-ia/paquete/package-lock.json (never fetched with npx)."""
    return str(PAQUETE / "node_modules" / ".bin" / ("hyperframes.cmd" if IS_WIN else "hyperframes"))


def hyperframes_enabled():
    return bool(load_config().get("enable_hyperframes"))


# ---------- what the installer does NOT copy ----------
# CapCut transcription drives the CapCut desktop app with pyautogui/pywinauto (Windows only, takes over mouse and
# keyboard). The code stays in the repo for reference, but it is not installed and servidor.CAPCUT is False.
NOT_INSTALLED = ("capcut", "transcripcion.py", "tests", "__pycache__")

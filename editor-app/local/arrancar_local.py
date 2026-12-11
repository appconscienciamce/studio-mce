"""Abre Tu Editor Consciente en la compu: prende el servidor local (solo esta compu lo ve) y abre el navegador.
Lo usa el ícono del escritorio. Si ya estaba prendido, solo abre el navegador."""
import json, os, pathlib, sys, threading, urllib.request, webbrowser

RAIZ = pathlib.Path(__file__).resolve().parent
os.chdir(RAIZ)  # las rutas sin letra de disco (/TuEditor/...) se resuelven en este disco
os.environ["PYTHONUTF8"] = "1"
os.environ["PYTHONIOENCODING"] = "utf-8"
os.environ["HF_HOME"] = str(RAIZ / "modelos")
os.environ["TORCH_HOME"] = str(RAIZ / "modelos" / "torch")
os.environ["HF_HUB_DISABLE_SYMLINKS_WARNING"] = "1"
os.environ["PATH"] = str(RAIZ / "bin") + os.pathsep + os.environ.get("PATH", "")
os.environ["EDITOR_HOST"] = "127.0.0.1:8800"
k = RAIZ / "datos" / "apimart.txt"
if k.exists() and k.read_text(encoding="utf-8").strip():
    os.environ["APIMART_KEY"] = k.read_text(encoding="utf-8").strip()

if sys.stdout is None or sys.stderr is None:  # sin consola (ícono): todo al registro
    (RAIZ / "datos").mkdir(exist_ok=True)
    sys.stdout = sys.stderr = open(RAIZ / "datos" / "editor.log", "a", encoding="utf-8", buffering=1)

if os.name == "nt":  # que ffmpeg y el motor no abran ventanas negras
    import subprocess
    _orig = subprocess.Popen.__init__

    def _sin_ventana(self, *a, **kw):
        kw.setdefault("creationflags", 0x08000000)
        _orig(self, *a, **kw)
    subprocess.Popen.__init__ = _sin_ventana

llaves = json.loads((RAIZ / "opt" / "estudio-ia" / "datos" / "llaves.json").read_text(encoding="utf-8"))
URL = f"http://127.0.0.1:8800/#k={next(iter(llaves))}"
try:
    urllib.request.urlopen("http://127.0.0.1:8800/", timeout=1)
    webbrowser.open(URL); sys.exit(0)
except Exception:
    pass

threading.Timer(3, lambda: webbrowser.open(URL)).start()
sys.path.insert(0, str(RAIZ / "opt" / "editor-consciente"))
import servidor  # noqa: E402
servidor.main()

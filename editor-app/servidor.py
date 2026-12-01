"""TU EDITOR CONSCIENTE (by SINAPSIS) - servidor de la app de edición. Código propio, 2026-11-23.

La persona entra con SU llave est_, sube su video crudo, elige el formato, y el servidor hace TODO:
escucha (saca retomas y silencios) -> LA PERSONA REVISA EL CORTE (tilda/destilda frases) -> corte en bruto -> formato.
Un trabajo a la vez. Al terminar, mira y descarga el mp4.

Dos modos:
- SINAPSIS (VPS de Alex): llaves de /opt/estudio-ia/datos/llaves.json, motor en /opt/creativos/edicion (código fuente).
- CLIENTE (servidor propio del cliente, lo arma instalar.sh): existe /opt/editor-consciente/config.json con "modo":"cliente";
  llaves locales, motor compilado y LICENCIA (sin licencia activa no edita).
"""
import datetime, hashlib, json, os, pathlib, queue, re, secrets, shutil, subprocess, threading, time

import uvicorn
from starlette.applications import Starlette
from starlette.requests import Request
from starlette.responses import FileResponse, JSONResponse, PlainTextResponse, Response
from starlette.routing import Mount, Route
from starlette.staticfiles import StaticFiles

BASE = pathlib.Path(os.environ.get("EDITOR_BASE", "/opt/editor-consciente"))
CONF = json.loads((BASE / "config.json").read_text(encoding="utf-8")) if (BASE / "config.json").exists() else {}
CLIENTE = CONF.get("modo") == "cliente"
TRAB = BASE / "trabajos"; TRAB.mkdir(parents=True, exist_ok=True)
WEB = BASE / "web"
LLAVES = BASE / "datos" / "llaves.json" if CLIENTE else pathlib.Path("/opt/estudio-ia/datos/llaves.json")
PY = CONF.get("python", "/opt/creativos/venv-wx/bin/python")
MOTOR = CONF.get("motor", "/opt/creativos/edicion")
HOST = CONF.get("host") or os.environ.get("EDITOR_HOST", "editor.TU-DOMINIO.com")
MAX_BYTES = 4 * 1024 ** 3
LIC = None
if CLIENTE:
    from licencia import Licencia
    LIC = Licencia(BASE, CONF["codigo"])

try:
    import formatos_ia
    ESTILOS_IA = formatos_ia.ESTILOS
except Exception:
    formatos_ia, ESTILOS_IA = None, {}
FORMATOS = {**ESTILOS_IA, "basica": "Corte limpio", "E8": "Charla limpia", "E5": "Cine con frase fija",
            "E9": "Factos", "E10": "Calavera", "E12": "Horizontal en vertical"}
MECANICOS = {"E9": "facto", "E10": "calavera", "E12": "horizontal"}
PASOS = ["Subido", "Escuchando el video", "Revisá el corte", "Sacando retomas y silencios", "Aplicando el formato", "Listo"]
SCRIPTS = {"recepcion": "recepcion.py", "corte_bruto": "corte_bruto.py",
           "cine": "estilos/E5-cine/cine.py", "charla": "estilos/E8-charla-limpia/charla.py",
           "mecanicos": "estilos/mecanicos.py"}


def script(nombre):
    """en el cliente el motor va compilado: se corre por el lanzador; en SINAPSIS, el .py directo"""
    return [PY, f"{MOTOR}/correr.py", nombre] if CLIENTE else [PY, f"{MOTOR}/{SCRIPTS[nombre]}"]


def licencia_ok():
    return (True, "") if not CLIENTE else LIC.ok()


# ---------- llaves ----------
def alumno_de(llave):
    if not llave or not re.fullmatch(r"est_[A-Za-z0-9_-]{20,64}", llave):
        return None
    try:
        d = json.loads(LLAVES.read_text(encoding="utf-8"))
    except Exception:
        return None
    v = d.get(llave)
    if not v or not v.get("activa", True):
        return None
    vence = v.get("vence")
    if vence and vence != "nunca" and vence < datetime.date.today().isoformat():
        return None
    return v


def huella(llave):
    return hashlib.sha256(llave.encode()).hexdigest()[:16]


def llave_de(req):
    a = req.headers.get("authorization", "")
    return a[7:].strip() if a.lower().startswith("bearer ") else req.query_params.get("k", "")


def exigir(req):
    k = llave_de(req)
    v = alumno_de(k)
    return (k, v) if v else (None, None)


# ---------- trabajos ----------
def leer(tid):
    f = TRAB / tid / "estado.json"
    return json.loads(f.read_text(encoding="utf-8")) if f.exists() else None


def escribir(t):
    f = TRAB / t["id"] / "estado.json"
    tmp = f.with_suffix(".tmp"); tmp.write_text(json.dumps(t, ensure_ascii=False, indent=1), encoding="utf-8"); tmp.replace(f)


def publico(t):
    return {k: t.get(k) for k in ("id", "nombre", "formato", "formato_nombre", "titulo", "cta", "estado", "paso", "pasos",
                                  "creado", "terminado", "duracion", "aviso", "error", "posicion", "revisar",
                                  "audio_ia", "seg_audio", "seg_maquina")}


DEEPFILTER = CONF.get("deepfilter", "/opt/creativos/audio/deep-filter")


def limpiar_audio(d, log):
    """Reductor de ruido con IA (DeepFilterNet, nivel 'natural' -a 24) sobre el audio del crudo, antes de escuchar el video.
    Guarda el original como original_crudo.*. Si algo falla, sigue con el audio original: nunca frena la edición."""
    crudo = next(d.glob("crudo.*")); a = d / "_audio"; a.mkdir(exist_ok=True)
    try:
        correr(["ffmpeg", "-v", "error", "-y", "-i", str(crudo), "-vn", "-ac", "1", "-ar", "48000", "-c:a", "pcm_s16le",
                str(a / "voz.wav")], str(d), log)
        correr([DEEPFILTER, "-D", "-a", "24", "-o", str(a / "df"), str(a / "voz.wav")], str(d), log)
        limpio = d / "crudo_limpio.mp4"
        correr(["ffmpeg", "-v", "error", "-y", "-i", str(crudo), "-i", str(a / "df" / "voz.wav"), "-map", "0:v:0", "-map", "1:a:0",
                "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2", "-shortest",
                "-movflags", "+faststart", str(limpio)], str(d), log)
        crudo.rename(d / ("original_" + crudo.name)); limpio.rename(d / "crudo.mp4")
        return True
    except Cancelado:
        raise
    except Exception as e:
        with open(log, "a", encoding="utf-8") as lf:
            lf.write(f"\n[audio IA] no se pudo, sigue con el original: {str(e)[-300:]}\n")
        return False
    finally:
        shutil.rmtree(a, ignore_errors=True)


COLA = queue.Queue()


class Cancelado(Exception):
    pass


def cancelado(d):
    return (pathlib.Path(d) / "cancelado").exists()


def correr(cmd, cwd, log):
    if cancelado(pathlib.Path(log).parent):
        raise Cancelado()
    t0 = datetime.datetime.now()
    with open(log, "a", encoding="utf-8") as lf:
        lf.write("\n$ " + " ".join(cmd) + "\n"); lf.flush()
        r = subprocess.run(cmd, cwd=cwd, stdout=lf, stderr=subprocess.STDOUT, text=True)
        lf.write(f"[tardo {(datetime.datetime.now() - t0).total_seconds():.0f} s]\n")
    if cancelado(pathlib.Path(log).parent):
        raise Cancelado()
    if r.returncode:
        raise RuntimeError(pathlib.Path(log).read_text(encoding="utf-8", errors="ignore")[-600:])


def dimensiones(f):
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                          "stream=width,height:stream_side_data=rotation", "-of", "json", str(f)], capture_output=True, text=True).stdout
    s = json.loads(out)["streams"][0]
    rot = 0
    for sd in s.get("side_data_list", []) or []:
        rot = abs(int(sd.get("rotation", 0) or 0))
    return (s["height"], s["width"]) if rot in (90, 270) else (s["width"], s["height"])


def duracion(f):
    try:
        return round(float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(f)],
                                          capture_output=True, text=True).stdout), 1)
    except Exception:
        return None


def procesar(tid):
    t = leer(tid); d = TRAB / tid; log = d / "registro.txt"; T0 = time.time()

    def paso(i, estado="trabajando"):
        ahora = datetime.datetime.now()
        if t.get("_desde") is not None and t.get("paso") is not None:     # segundos que llevo el paso anterior
            t.setdefault("tiempos", {})[PASOS[t["paso"]]] = round((ahora - datetime.datetime.fromisoformat(t["_desde"])).total_seconds())
        t["_desde"] = ahora.isoformat(timespec="seconds")
        t["paso"] = i; t["estado"] = estado; escribir(t)

    try:
        if cancelado(d):
            raise Cancelado()
        ok, motivo = licencia_ok()
        if not ok:
            raise PermissionError(motivo)
        if t.get("fase", "recepcion") == "recepcion":
            paso(1)
            if t.get("audio_ia") and not t.get("audio_hecho"):
                ta = time.time()
                t["audio_hecho"] = limpiar_audio(d, log)
                t["seg_audio"] = round(time.time() - ta)
            correr([*script("recepcion"), str(d)], MOTOR, log)
            if t.get("revisar", True):
                t["seg_maquina"] = round(t.get("seg_maquina", 0) + time.time() - T0)
                t["fase"] = "corte"; paso(2, "revisar"); return       # espera que la persona apruebe el corte
            t["fase"] = "corte"
        else:
            if (d / "recepcion_ajustes.json").exists() and t.get("ajustado"):
                paso(3)
                correr([*script("recepcion"), str(d)], MOTOR, log)     # rehace los tramos con lo que tildó la persona
        paso(3)
        if not (t.get("reusa") and (d / "recepcion" / "bruto.mp4").exists()):   # "otro estilo" reusa el corte ya hecho
            w, h = dimensiones(next(d.glob("crudo.*")))
            dims = ["--ancho", "1080", "--alto", "1920"] if h >= w else ["--ancho", "1920", "--alto", "1080"]
            correr([*script("corte_bruto"), str(d), *dims], MOTOR, log)
        control = d / "recepcion" / "control.md"
        t["aviso"] = None
        if control.exists() and "FRENADO" in control.read_text(encoding="utf-8", errors="ignore"):
            t["aviso"] = "El control automático marcó algo para revisar en el corte (una palabra repetida o partida). Miralo antes de publicar."
        paso(4)
        bruto = d / "recepcion" / "bruto.mp4"; final = d / "final.mp4"
        if t["formato"] in ESTILOS_IA:
            formatos_ia.run(t["formato"], str(d), str(bruto), str(final), t.get("titulo", ""), t.get("cta", ""), str(log))
        elif t["formato"] in MECANICOS:
            cmd = [*script("mecanicos"), MECANICOS[t["formato"]], str(bruto), str(final)]
            if t.get("titulo"): cmd += ["--titulo", t["titulo"]]
            correr(cmd, str(d), log)
        elif t["formato"] == "E5":
            correr([*script("cine"), str(bruto), str(final), t.get("titulo") or "Mirá esto|hasta el final"], str(d), log)
        else:
            cmd = [*script("charla"), str(bruto), str(final)]
            if t["formato"] == "E8":
                if t.get("titulo"): cmd += ["--titulo", t["titulo"]]
                if t.get("cta"): cmd += ["--cta", t["cta"]]
            correr(cmd, str(d), log)
        t["duracion"] = duracion(final)
        t["terminado"] = datetime.datetime.now().isoformat(timespec="seconds")
        t["seg_maquina"] = round(t.get("seg_maquina", 0) + time.time() - T0)
        paso(5, "listo")
        for x in d.glob("*_tmp"):
            shutil.rmtree(x, ignore_errors=True)
    except PermissionError as e:
        t["estado"] = "error"; t["error"] = str(e); escribir(t)
    except Exception as e:
        if cancelado(d):
            t["estado"] = "cancelado"; escribir(t); return
        t["estado"] = "error"; t["error"] = "No se pudo terminar la edición. Ya quedó registrado para revisarlo."
        t["detalle"] = str(e)[-600:]; escribir(t)


def obrero():
    while True:
        tid = COLA.get()
        try:
            procesar(tid)
        finally:
            COLA.task_done()


def reencolar():
    pend = []
    for e in TRAB.glob("*/estado.json"):
        t = json.loads(e.read_text(encoding="utf-8"))
        if t.get("estado") in ("en cola", "trabajando"):
            t["estado"] = "en cola"; escribir(t); pend.append(t)
    for t in sorted(pend, key=lambda x: x["creado"]):
        COLA.put(t["id"])


def posiciones():
    pend = [json.loads(e.read_text(encoding="utf-8")) for e in TRAB.glob("*/estado.json")]
    pend = sorted([t for t in pend if t.get("estado") == "en cola"], key=lambda x: x["creado"])
    return {t["id"]: i + 1 for i, t in enumerate(pend)}


# ---------- rutas ----------
async def inicio(req):
    return FileResponse(WEB / "index.html", headers={"Cache-Control": "no-cache"})


async def entrar(req):
    try:
        k = (await req.json()).get("llave", "").strip()
    except Exception:
        k = ""
    v = alumno_de(k)
    if not v:
        return JSONResponse({"ok": False, "error": "Esa llave no funciona o está vencida."}, 401)
    ok, motivo = licencia_ok()
    return JSONResponse({"ok": True, "nombre": v["alumno"], "plan": v.get("plan"), "formatos": FORMATOS,
                         "licencia": ok, "licencia_motivo": motivo})


async def subir(req):
    k, v = exigir(req)
    if not v:
        return JSONResponse({"error": "llave"}, 401)
    ok, motivo = licencia_ok()
    if not ok:
        return JSONResponse({"error": motivo}, 402)
    q = req.query_params
    formato = q.get("formato", "basica")
    if formato not in FORMATOS:
        return JSONResponse({"error": "formato"}, 400)
    nombre = (q.get("nombre") or "video")[:80]
    ext = os.path.splitext(nombre)[1].lower()
    if ext not in (".mp4", ".mov", ".m4v", ".webm"):
        return JSONResponse({"error": "Subí un video .mp4 o .mov"}, 400)
    tid = datetime.datetime.now().strftime("%m%d-%H%M%S-") + secrets.token_hex(3)
    d = TRAB / tid; d.mkdir(parents=True)
    dest = d / ("crudo.mov" if ext == ".mov" else "crudo.mp4")
    n = 0
    with open(dest, "wb") as f:
        async for trozo in req.stream():
            n += len(trozo)
            if n > MAX_BYTES:
                f.close(); shutil.rmtree(d, ignore_errors=True)
                return JSONResponse({"error": "El video pesa más de 4 GB."}, 413)
            f.write(trozo)
    if n < 10000:
        shutil.rmtree(d, ignore_errors=True)
        return JSONResponse({"error": "El archivo llegó vacío."}, 400)
    t = {"id": tid, "dueno": huella(k), "alumno": v["alumno"], "nombre": nombre, "formato": formato,
         "formato_nombre": FORMATOS[formato], "titulo": (q.get("titulo") or "")[:140], "cta": (q.get("cta") or "")[:80],
         "revisar": q.get("revisar", "1") != "0", "audio_ia": q.get("audio", "1") != "0", "fase": "recepcion",
         "estado": "en cola", "paso": 0, "pasos": PASOS, "creado": datetime.datetime.now().isoformat(timespec="seconds"), "bytes": n}
    escribir(t); COLA.put(tid)
    return JSONResponse(publico(t))


async def lista(req):
    k, v = exigir(req)
    if not v:
        return JSONResponse({"error": "llave"}, 401)
    h = huella(k); pos = posiciones(); out = []
    for e in TRAB.glob("*/estado.json"):
        t = json.loads(e.read_text(encoding="utf-8"))
        if t.get("dueno") == h:
            t["posicion"] = pos.get(t["id"]); out.append(publico(t))
    return JSONResponse(sorted(out, key=lambda x: x["creado"], reverse=True))


def propio(req):
    k, v = exigir(req)
    if not v:
        return None
    tid = req.path_params["tid"]
    t = leer(tid) if re.fullmatch(r"[\w-]{6,40}", tid) else None
    return t if t and t.get("dueno") == huella(k) else None


async def uno(req):
    t = propio(req)
    if not t:
        return JSONResponse({"error": "no"}, 404)
    t["posicion"] = posiciones().get(t["id"])
    return JSONResponse(publico(t))


async def frases(req):
    t = propio(req)
    f = TRAB / t["id"] / "recepcion" / "frases.json" if t else None
    if not f or not f.exists():
        return JSONResponse({"error": "no"}, 404)
    fr = json.loads(f.read_text(encoding="utf-8"))
    return JSONResponse([{"i": x["i"], "a": round(x["a"], 1), "b": round(x["b"], 1), "txt": x["txt"],
                          "estado": x["estado"], "motivo": (x.get("motivo") or "").strip()} for x in fr])


async def aprobar(req):
    """la persona aprobó el corte: guarda lo que tildó/destildó y sigue"""
    t = propio(req)
    if not t or t.get("estado") != "revisar":
        return JSONResponse({"error": "no"}, 400)
    try:
        quedan = set(int(i) for i in (await req.json()).get("quedan", []))
    except Exception:
        return JSONResponse({"error": "datos"}, 400)
    d = TRAB / t["id"]
    fr = json.loads((d / "recepcion" / "frases.json").read_text(encoding="utf-8"))
    forzar = {}
    for x in fr:
        quiere = "QUEDA" if x["i"] in quedan else "RETOMA"
        if (x["estado"] == "QUEDA") != (quiere == "QUEDA"):
            forzar[str(x["i"])] = quiere
    if forzar:
        (d / "recepcion_ajustes.json").write_text(json.dumps({"forzar": forzar}, ensure_ascii=False), encoding="utf-8")
    t["ajustado"] = bool(forzar); t["estado"] = "en cola"; t["paso"] = 3; t["fase"] = "corte"
    escribir(t); COLA.put(t["id"])
    return JSONResponse(publico(t))


async def video(req):
    t = propio(req)
    f = TRAB / t["id"] / "final.mp4" if t else None
    if not f or not f.exists():
        return PlainTextResponse("no", 404)
    nombre = re.sub(r"[^\w-]+", "-", os.path.splitext(t["nombre"])[0])[:40] + "-editado.mp4"
    disp = "attachment" if req.query_params.get("bajar") else "inline"
    return FileResponse(f, media_type="video/mp4", headers={"Content-Disposition": f'{disp}; filename="{nombre}"'})


async def crudo(req):
    """el video original, para escuchar una frase al revisar el corte"""
    t = propio(req)
    f = next((TRAB / t["id"]).glob("crudo.*"), None) if t else None
    return FileResponse(f, media_type="video/mp4") if f else PlainTextResponse("no", 404)


async def cancelar(req):
    """frena un video en espera, editando o esperando la revision"""
    t = propio(req)
    if not t or t.get("estado") not in ("en cola", "trabajando", "revisar"):
        return JSONResponse({"error": "no"}, 400)
    d = TRAB / t["id"]
    (d / "cancelado").write_text(datetime.datetime.now().isoformat(timespec="seconds"), encoding="utf-8")
    if t["estado"] == "trabajando":
        subprocess.run(["pkill", "-f", f"trabajos/{t['id']}"], capture_output=True)   # corta los procesos de ese video
    else:
        t["estado"] = "cancelado"; escribir(t)
    return JSONResponse({"ok": True})


async def otro_estilo(req):
    """mismo video, otro estilo: reusa el video subido y el corte ya aprobado (no hay que subirlo de nuevo)"""
    t = propio(req)
    if not t or not (TRAB / t["id"] / "recepcion" / "bruto.mp4").exists():
        return JSONResponse({"error": "Este video todavia no tiene el corte hecho."}, 400)
    ok, motivo = licencia_ok()
    if not ok:
        return JSONResponse({"error": motivo}, 402)
    try:
        q = await req.json()
    except Exception:
        q = {}
    formato = q.get("formato", "")
    if formato not in FORMATOS:
        return JSONResponse({"error": "formato"}, 400)
    o = TRAB / t["id"]
    tid = datetime.datetime.now().strftime("%m%d-%H%M%S-") + secrets.token_hex(3)
    d = TRAB / tid; d.mkdir(parents=True)
    crudo_o = next(o.glob("crudo.*"))
    try:
        os.link(crudo_o, d / crudo_o.name)          # mismo archivo, sin ocupar disco de nuevo
    except OSError:
        shutil.copy2(crudo_o, d / crudo_o.name)
    shutil.copytree(o / "recepcion", d / "recepcion", ignore=shutil.ignore_patterns("*_tmp"))
    if (o / "recepcion_ajustes.json").exists():
        shutil.copy2(o / "recepcion_ajustes.json", d)
    n = {"id": tid, "dueno": t["dueno"], "alumno": t.get("alumno"), "nombre": t["nombre"], "formato": formato,
         "formato_nombre": FORMATOS[formato], "titulo": (q.get("titulo") or "")[:140], "cta": (q.get("cta") or "")[:80],
         "revisar": False, "fase": "corte", "reusa": True, "origen": t["id"],
         "estado": "en cola", "paso": 3, "pasos": PASOS, "creado": datetime.datetime.now().isoformat(timespec="seconds"),
         "bytes": t.get("bytes")}
    escribir(n); COLA.put(tid)
    return JSONResponse(publico(n))


async def borrar(req):
    t = propio(req)
    if not t or t.get("estado") == "trabajando":
        return JSONResponse({"error": "no"}, 400)
    shutil.rmtree(TRAB / t["id"], ignore_errors=True)
    return JSONResponse({"ok": True})


async def instalador(req):
    """el .cmd que deja el ícono en el escritorio de Windows"""
    url = f"https://{HOST}/"; ico = f"https://{HOST}/icono.ico"
    ps = (
        "$ErrorActionPreference='Stop';"
        "$d=Join-Path $env:LOCALAPPDATA 'TuEditorConsciente';New-Item -ItemType Directory -Force $d|Out-Null;"
        f"Invoke-WebRequest -UseBasicParsing '{ico}' -OutFile (Join-Path $d 'icono.ico');"
        "$nav=@(\"$env:ProgramFiles\\Google\\Chrome\\Application\\chrome.exe\",\"${env:ProgramFiles(x86)}\\Google\\Chrome\\Application\\chrome.exe\",\"$env:LOCALAPPDATA\\Google\\Chrome\\Application\\chrome.exe\",\"${env:ProgramFiles(x86)}\\Microsoft\\Edge\\Application\\msedge.exe\",\"$env:ProgramFiles\\Microsoft\\Edge\\Application\\msedge.exe\")|?{Test-Path $_}|select -First 1;"
        "if(-not $nav){Write-Host 'No encontre Chrome ni Edge';exit 1};"
        "$esc=[Environment]::GetFolderPath('Desktop');$w=New-Object -ComObject WScript.Shell;"
        "foreach($lugar in @($esc,(Join-Path $env:APPDATA 'Microsoft\\Windows\\Start Menu\\Programs'))){"
        "$s=$w.CreateShortcut((Join-Path $lugar 'Tu Editor Consciente.lnk'));$s.TargetPath=$nav;"
        f"$s.Arguments='--app={url} --user-data-dir=\"'+(Join-Path $d 'perfil')+'\" --window-size=1280,820';"
        "$s.IconLocation=(Join-Path $d 'icono.ico');$s.Description='Tu Editor Consciente by SINAPSIS';$s.Save()};"
        "Write-Host 'Listo: Tu Editor Consciente quedo en tu escritorio.'"
    )
    cmd = ("@echo off\r\necho Instalando Tu Editor Consciente...\r\n"
           f"powershell -NoProfile -ExecutionPolicy Bypass -Command \"{ps}\"\r\necho.\r\npause\r\n")
    return Response(cmd, media_type="application/octet-stream",
                    headers={"Content-Disposition": 'attachment; filename="instalar-tu-editor-consciente.cmd"'})


class R:
    """envoltorio ASGI explícito: compilado (Cython) Starlette no reconoce las funciones y las llamaría mal"""
    def __init__(self, fn):
        self.fn = fn

    async def __call__(self, scope, receive, send):
        resp = await self.fn(Request(scope, receive, send))
        await resp(scope, receive, send)


app = Starlette(routes=[
    Route("/", R(inicio)),
    Route("/api/entrar", R(entrar), methods=["POST"]),
    Route("/api/subir", R(subir), methods=["POST"]),
    Route("/api/trabajos", R(lista)),
    Route("/api/trabajos/{tid}", R(uno)),
    Route("/api/trabajos/{tid}/frases", R(frases)),
    Route("/api/trabajos/{tid}/aprobar", R(aprobar), methods=["POST"]),
    Route("/api/trabajos/{tid}/borrar", R(borrar), methods=["POST"]),
    Route("/api/trabajos/{tid}/cancelar", R(cancelar), methods=["POST"]),
    Route("/api/trabajos/{tid}/otro-estilo", R(otro_estilo), methods=["POST"]),
    Route("/api/trabajos/{tid}/video", R(video)),
    Route("/api/trabajos/{tid}/crudo", R(crudo)),
    Route("/descargar/windows", R(instalador)),
    Mount("/", StaticFiles(directory=WEB), name="web"),
])


def main():
    if LIC:
        LIC.vigilar()
    reencolar()
    threading.Thread(target=obrero, daemon=True).start()
    uvicorn.run(app, host="127.0.0.1", port=int(os.environ.get("EDITOR_PORT", CONF.get("puerto", 8800))), log_level="warning")


if __name__ == "__main__":
    main()

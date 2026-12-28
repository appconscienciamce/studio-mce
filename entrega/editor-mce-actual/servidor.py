"""STUDIO MCE (Consciencia MCE; base: Tu Editor Consciente de la base) - servidor de la app de edición. Código propio, 2026-11-23.

Corre SOLO en la computadora de la persona: escucha en 127.0.0.1 y todo /api pide el token propio de esta
instalación (Authorization: Bearer). La persona sube su video crudo, elige el formato, y el servidor hace TODO:
escucha (saca retomas y silencios) -> LA PERSONA REVISA EL CORTE (tilda/destilda frases) -> corte en bruto -> formato.
Un trabajo a la vez. Al terminar, mira y descarga el mp4.

Todas las rutas salen de studio_home.py (carpeta STUDIO_HOME). La IA sale por MCE Business (ai_provider.py).
"""
import asyncio, datetime, hashlib, json, os, pathlib, queue, re, secrets, shutil, subprocess, sys, threading, time

import uvicorn
from starlette.applications import Starlette
from starlette.requests import Request
from starlette.responses import FileResponse, JSONResponse, PlainTextResponse, Response
from starlette.routing import Mount, Route
from starlette.staticfiles import StaticFiles

import ai_provider
import engine_bridge
import business_token
import jobprocs
import emparejar
import origenes
import urlguard
import studio_home as SH
SH.ensure_dirs(); SH.export_env()
BASE = SH.HOME                       # datos del usuario: datos/, trabajos/ (el código vive en SH.EDITOR)
CONF = json.loads(SH.CONFIG.read_text(encoding="utf-8")) if SH.CONFIG.exists() else {}
TOKEN = SH.local_token()          # token propio de esta instalación (se crea en la primera corrida)
CFG = SH.load_config()
TRAB = BASE / "trabajos"; TRAB.mkdir(parents=True, exist_ok=True)
WEB = SH.EDITOR / "web" if (SH.EDITOR / "web").is_dir() else pathlib.Path(__file__).resolve().parent / "web"
FUENTES_DIR = SH.FUENTES if SH.FUENTES.is_dir() else pathlib.Path(__file__).resolve().parent / "extras" / "fuentes"
PY = SH.venv_python()
MOTOR = str(SH.MOTOR)
BIND = "127.0.0.1"                # nunca 0.0.0.0: el editor es solo de esta compu
PUERTO = int(os.environ.get("STUDIO_PORT") or CFG.get("port") or 8800)
MAX_BYTES = 4 * 1024 ** 3

try:
    import formatos_ia
    ESTILOS_IA = formatos_ia.ESTILOS
except Exception:
    formatos_ia, ESTILOS_IA = None, {}
FORMATOS = {**ESTILOS_IA, "basica": "Corte limpio", "E8": "Charla limpia", "E5": "Cine con frase fija",
            "E9": "Factos", "E10": "Calavera", "E12": "Horizontal en vertical"}
MECANICOS = {"E9": "facto", "E10": "calavera", "E12": "horizontal"}
import recursos as _rec
# (2026-12-20) subtítulos configurables (letra, palabras por renglón, resaltado). Valen en estos estilos; el resto trae los suyos.
SUBS_CONFIG = ("basico", "basico-fotos", "basica", "E8")
try:
    sys.path.insert(0, MOTOR); import subs_opciones as _subs
except Exception:
    _subs = None


def subs_pedidos(v):
    """lo que mandó la app (JSON) -> opciones limpias o None (= subtítulos como siempre)"""
    try:
        d = json.loads(v) if isinstance(v, str) else v
    except Exception:
        return None
    if not isinstance(d, dict) or not d:
        return None
    return _subs.limpiar(d) if _subs else None
BIBLIO = _rec.Biblioteca(BASE, PY, getattr(formatos_ia, "llm_vision", None) if formatos_ia else None)
PASOS = ["Subido", "Escuchando el video", "Revisá el corte", "Sacando retomas y silencios", "Aplicando el formato", "Listo"]
SCRIPTS = {"recepcion": "recepcion.py", "corte_bruto": "corte_bruto.py",
           "cine": "estilos/E5-cine/cine.py", "charla": "estilos/E8-charla-limpia/charla.py",
           "mecanicos": "estilos/mecanicos.py"}


def script(nombre):
    """el comando para correr un script del motor con el Python del entorno de Studio MCE"""
    return [PY, f"{MOTOR}/{SCRIPTS[nombre]}"]


# ---------- acceso: un solo token por instalación ----------
ESTILOS_EQUIPO = ()     # (2026-12-22) estilos de clientas: solo el equipo los ve y los usa
YO = {"alumno": "local"}


def es_equipo(v):
    return bool(CFG.get("team_styles"))


def formatos_de(v):
    return {k: n for k, n in FORMATOS.items() if k not in ESTILOS_EQUIPO or es_equipo(v)}


def huella(dueno):
    """el dueño de los datos (trabajos, musica, fotos, marcas, formatos): `local` para el CLI/plugin y la pagina propia del
    motor, `w-<negocio>` para cada negocio que entra con el token firmado de Business. Una persona con dos negocios tiene
    dos carpetas separadas; ningun negocio ve los datos de otro ni los locales."""
    return dueno


def llave_de(req):
    """el token, SOLO del encabezado Authorization: Bearer (nunca de la URL)"""
    a = req.headers.get("authorization", "")
    return a[7:].strip() if a.lower().startswith("bearer ") else ""


def exigir(req):
    """-> (dueno, v) o (None, None). Con el token firmado de Business (ya verificado por la Guardia) el dueño es el negocio;
    con el token local, `local` -- pero nunca si el pedido viene de un origen de Business."""
    c = req.scope.get("studio_negocio")
    if c:
        if formatos_ia:
            formatos_ia.WORKSPACE.set(c["wsp"])      # AI calls made for this request go out on behalf of this business
        return c.owner, {"alumno": c["sub"], "user": c["sub"], "wsp": c["wsp"], "org": c["org"]}
    o = req.headers.get("origin")
    if o is not None and o not in ORIGENES_PROPIOS:
        return None, None
    return ("local", YO) if SH.token_ok(llave_de(req), TOKEN) else (None, None)


# ---------- trabajos ----------
def leer(tid):
    f = TRAB / tid / "estado.json"
    return json.loads(f.read_text(encoding="utf-8")) if f.exists() else None


def escribir(t):
    f = TRAB / t["id"] / "estado.json"
    tmp = f.with_suffix(".tmp"); tmp.write_text(json.dumps(t, ensure_ascii=False, indent=1), encoding="utf-8")
    for i in range(20):  # en Windows falla si alguien lee estado.json justo en ese momento: reintentar
        try:
            tmp.replace(f); return
        except PermissionError:
            if i == 19:
                raise
            time.sleep(0.05 * (i + 1))


def progreso(t):
    """Compact progress for a 2 s poll: {etapa, paso, de, porcentaje, mensaje}. Stage based (the engine does not know how long
    a stage will take), never the log. `mensaje` is the warning, the error or a short line for the stage."""
    pasos = t.get("pasos") or PASOS
    n = max(1, len(pasos) - 1); paso = max(0, min(int(t.get("paso") or 0), n)); est = t.get("estado")
    if est == "listo":
        pct = 100
    else:
        pct = min(99, round(100 * (paso + (0.5 if est == "trabajando" else 0)) / n))
    if est == "error":
        msg = str(t.get("error") or "")[:300]
    elif est == "en cola":
        msg = "En la fila" + (f" (lugar {t['posicion']})" if t.get("posicion") else "")
    elif est == "revisar":
        msg = "Esperando que revises el corte"
    elif est == "elegir":
        msg = "Esperando que elijas los momentos"
    else:
        msg = str(t.get("aviso") or "")[:300]
    return {"etapa": pasos[paso], "paso": paso, "de": n, "porcentaje": pct, "mensaje": msg}


def publico(t):
    out = _publico(t)
    out["progreso"] = progreso(t)
    return out


def _publico(t):
    return {k: t.get(k) for k in ("id", "nombre", "formato", "formato_nombre", "titulo", "cta", "estado", "paso", "pasos",
                                  "creado", "terminado", "duracion", "aviso", "error", "posicion", "revisar",
                                  "audio_ia", "seg_audio", "seg_maquina", "origen", "indicaciones", "version", "recursos", "usados",
                                  "tipo", "origen_clips", "hijos", "n_momentos")}


DEEPFILTER = SH.deepfilter_bin()


def limpiar_audio(d, log):
    """Reductor de ruido con IA (DeepFilterNet, nivel 'natural' -a 24) sobre el audio del crudo, antes de escuchar el video.
    Guarda el original como original_crudo.*. Si algo falla, sigue con el audio original: nunca frena la edición."""
    crudo = next(d.glob("crudo.*")); a = d / "_audio"; a.mkdir(exist_ok=True)
    limite = max(900, 3 * (duracion(crudo) or 0))
    try:
        correr(["ffmpeg", "-v", "error", "-y", "-protocol_whitelist", "file", "-i", str(crudo), "-vn", "-ac", "1", "-ar", "48000", "-c:a", "pcm_s16le",
                str(a / "voz.wav")], str(d), log, limite)
        correr([DEEPFILTER, "-D", "-a", "24", "-o", str(a / "df"), str(a / "voz.wav")], str(d), log)
        limpio = d / "crudo_limpio.mp4"
        correr(["ffmpeg", "-v", "error", "-y", "-protocol_whitelist", "file", "-i", str(crudo), "-protocol_whitelist", "file", "-i", str(a / "df" / "voz.wav"), "-map", "0:v:0", "-map", "1:a:0",
                "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2", "-shortest",
                "-movflags", "+faststart", str(limpio)], str(d), log, limite)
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


MUSICA = BASE / "datos" / "musica"; MUSICA.mkdir(parents=True, exist_ok=True)
VOL_MUSICA = {"suave": 0.12, "media": 0.20, "fuerte": 0.30}
EXT_MUSICA = (".mp3", ".m4a", ".wav", ".aac", ".ogg", ".flac")


def pista_musica(dueno, mid):
    """Ruta de una música subida por la persona (solo las suyas)."""
    if not mid or not re.fullmatch(r"[a-f0-9]{12}", mid):
        return None
    base = (MUSICA / dueno).resolve()
    for p in base.glob(mid + ".*"):
        if p.suffix.lower() in EXT_MUSICA and p.resolve().is_relative_to(base):
            return p
    return None


def mezclar_musica(final, pista, vol, log):
    """(2026-12-11) Música de fondo elegida por la persona, en cualquier estilo: baja sola cuando se habla
    (sidechain), entra y sale con fundido y se repite si es más corta que el video. Si falla, queda el video sin música."""
    dur = duracion(final) or 0
    if dur <= 0:
        return False
    v = VOL_MUSICA.get(vol, VOL_MUSICA["media"]); salida = final.with_name("final_musica.mp4")
    filtro = (f"[1:a]atrim=0:{dur:.2f},asetpts=PTS-STARTPTS,afade=t=in:d=0.8,"
              f"afade=t=out:st={max(0, dur - 2.5):.2f}:d=2.5,volume={v}[mus];"
              "[0:a]asplit[voz][vk];"
              "[mus][vk]sidechaincompress=threshold=0.03:ratio=8:attack=25:release=420:makeup=1[musd];"
              "[voz][musd]amix=inputs=2:normalize=0:duration=first,loudnorm=I=-14:TP=-1.5:LRA=11[a]")
    try:
        correr(["ffmpeg", "-v", "error", "-y", "-protocol_whitelist", "file", "-i", str(final), "-stream_loop", "-1", "-protocol_whitelist", "file", "-i", str(pista),
                "-filter_complex", filtro, "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                "-movflags", "+faststart", str(salida)], str(final.parent), log)
        final.with_name("final_sin_musica.mp4").unlink(missing_ok=True)
        final.rename(final.with_name("final_sin_musica.mp4")); salida.rename(final)
        return True
    except Cancelado:
        raise
    except Exception as e:
        with open(log, "a", encoding="utf-8") as lf:
            lf.write(f"\n[musica] no se pudo mezclar, queda sin música: {str(e)[-300:]}\n")
        salida.unlink(missing_ok=True)
        return False


MARCAS = BASE / "datos" / "marcas"; MARCAS.mkdir(parents=True, exist_ok=True)
CAMPOS_MARCA = {"nombre": 80, "tonos": 200, "siempre": 300, "nunca": 300, "firma": 140, "publico": 300, "frases": 600,
                "color": 7, "letra": 10, "usuario": 40}   # (2026-12-12) identidad visual: la usan carruseles e historias


def marca_de(dueno):
    f = MARCAS / f"{dueno}.json"
    try:
        return json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}
    except Exception:
        return {}


def extra_ia(t):
    """lo que la IA que planifica tiene que saber además de la transcripción: la marca y lo que pidió la persona"""
    m = marca_de(t.get("dueno", "")); partes = []
    if m.get("nombre"): partes.append(f"Marca: {m['nombre']}.")
    if m.get("publico"): partes.append(f"Le habla a: {m['publico']}.")
    if m.get("tonos"): partes.append(f"Tono: {m['tonos']}.")
    if m.get("siempre"): partes.append(f"Palabras que usa: {m['siempre']}.")
    if m.get("nunca"): partes.append(f"Palabras que NO usa nunca en títulos ni textos: {m['nunca']}.")
    txt = ""
    if partes:
        txt += "Identidad de la persona (respetala en títulos y textos):\n" + " ".join(partes)
    if t.get("indicaciones"):
        txt += ("\n\n" if txt else "") + ("Indicaciones de la persona para esta edición (aplicá todo lo que se pueda hacer con este estilo; "
                                            "lo que no, ignoralo): " + t["indicaciones"])
    return txt


COLA = queue.Queue()


class Cancelado(Exception):
    pass


def cancelado(d):
    return (pathlib.Path(d) / "cancelado").exists()


class TiempoAgotado(RuntimeError):
    pass


def correr(cmd, cwd, log, timeout=None):
    """runs one command of a job; `timeout` (seconds, wall clock) stops it and its children if it runs longer (used on user-provided media)"""
    if cancelado(pathlib.Path(log).parent):
        raise Cancelado()
    t0 = datetime.datetime.now()
    with open(log, "a", encoding="utf-8") as lf:
        lf.write("\n$ " + " ".join(cmd) + "\n"); lf.flush()
        job = pathlib.Path(log).parent.name
        p = jobprocs.start(job, cmd, cwd=cwd, stdout=lf, stderr=subprocess.STDOUT, text=True)
        try:
            try:
                p.wait(timeout)
            except subprocess.TimeoutExpired:
                jobprocs.kill(p); p.wait()
                lf.write(f"[tiempo agotado: {timeout:.0f} s]\n")
                raise TiempoAgotado("El paso tardó más de lo razonable y se frenó.")
        finally:
            jobprocs.done(job, p)
        r = p
        lf.write(f"[tardo {(datetime.datetime.now() - t0).total_seconds():.0f} s]\n")
    if cancelado(pathlib.Path(log).parent):
        raise Cancelado()
    if r.returncode:
        raise RuntimeError(pathlib.Path(log).read_text(encoding="utf-8", errors="ignore")[-600:])


def transcribir_con_capcut(t, d, log, escribir):
    """(2026-12-11) Modos de transcripcion. rapida = CapCut solo; calidad = WhisperX + CapCut + Claude en los
    desacuerdos. Solo en la compu de la persona y con CapCut instalado; si algo falla sigue con WhisperX (el video sale igual).
    Devuelve los argumentos extra para recepcion.py."""
    modo = t.get("transcripcion", "whisperx")
    if modo not in ("rapida", "calidad") or not CAPCUT or (d / "recepcion" / "palabras.json").exists():
        return []
    import transcripcion
    if not transcripcion.capcut_disponible():
        t["transcribio"] = "whisperx"; return []
    (d / "recepcion").mkdir(exist_ok=True)
    cc = d / "recepcion" / "palabras_capcut.json"
    t["aviso"] = "CapCut está transcribiendo tu video: no toques el mouse ni el teclado por un minuto."; escribir(t)
    try:
        ok = transcripcion.con_capcut(PY, next(d.glob("crudo.*")), cc, log)
    except Exception as e:
        ok = False
        open(log, "a", encoding="utf-8").write(f"\n[capcut] fallo: {e}\n")
    t["aviso"] = None; escribir(t)
    if not ok:
        open(log, "a", encoding="utf-8").write("\n[capcut] no se pudo: sigue con WhisperX\n")
        t["transcribio"] = "whisperx"; return []
    if modo == "rapida":
        shutil.copy(cc, d / "recepcion" / "palabras.json")
        t["transcribio"] = "rapida"; return ["--rapida"]
    correr([*script("recepcion"), str(d), "--solo-palabras"], MOTOR, log)       # 1ro WhisperX, despues se combina
    try:
        n = transcripcion.calidad(str(d / "recepcion"), formatos_ia.llm, str(log))
        open(log, "a", encoding="utf-8").write(f"\n[calidad] {n} desacuerdos resueltos con Claude\n")
    except Exception as e:
        open(log, "a", encoding="utf-8").write(f"\n[calidad] no se pudo combinar ({e}): queda WhisperX\n")
    t["transcribio"] = "calidad"; return []


def escuchar_con_motor(t, d, log):
    """(2026-12-26) Transcribe con studio-engine (y marca dónde no mira a cámara). Devuelve los argumentos extra para
    recepcion.py. Si el motor no puede en esta compu, recepcion.py transcribe con su respaldo (faster-whisper)."""
    rec = d / "recepcion"
    if (rec / "palabras.json").exists():
        return ["--motor"] if t.get("transcribio") == "motor" else []
    rec.mkdir(exist_ok=True)
    crudo = next((d / f for f in ("crudo.mov", "crudo.mp4", "crudo.MOV") if (d / f).exists()), None)
    if crudo is None:
        return []
    try:
        r = engine_bridge.listen(crudo, rec, log, d.name, cancelled=lambda: cancelado(d))
    except engine_bridge.EngineUnavailable:
        t["transcribio"] = "propia"; return []
    except engine_bridge.EngineFailed as e:
        if cancelado(d):
            raise Cancelado()
        with open(log, "a", encoding="utf-8") as lf:
            lf.write(f"[el motor no pudo transcribir ({e.code}): se usa la transcripción propia]\n")
        for f in ("palabras.json", "mirada.json"):
            (rec / f).unlink(missing_ok=True)
        t["transcribio"] = "propia"; return []
    t["transcribio"] = "motor"; t["mirada"] = r["gaze"]
    return ["--motor"]


def mirada_marcada(d):
    try:
        return any(x.get("mirada") for x in json.loads((d / "recepcion" / "frases.json").read_text(encoding="utf-8")))
    except (OSError, ValueError):
        return False


def dimensiones(f):
    out = subprocess.run(["ffprobe", "-v", "error", "-protocol_whitelist", "file", "-select_streams", "v:0", "-show_entries",
                          "stream=width,height:stream_side_data=rotation", "-of", "json", str(f)], capture_output=True, text=True, timeout=60).stdout
    s = json.loads(out)["streams"][0]
    rot = 0
    for sd in s.get("side_data_list", []) or []:
        rot = abs(int(sd.get("rotation", 0) or 0))
    return (s["height"], s["width"]) if rot in (90, 270) else (s["width"], s["height"])


def duracion(f):
    try:
        return round(float(subprocess.run(["ffprobe", "-v", "error", "-protocol_whitelist", "file", "-show_entries", "format=duration", "-of", "csv=p=0", str(f)],
                                          capture_output=True, text=True, timeout=60).stdout), 1)
    except Exception:
        return None


def procesar(tid):
    t = leer(tid)
    ws = t.get("wsp") or (formatos_ia.espacio_de(t.get("dueno")) if formatos_ia else None)
    marca = formatos_ia.WORKSPACE.set(ws) if formatos_ia else None      # AI calls of this job carry its business (local jobs: none)
    try:
        return _procesar(tid, t)
    finally:
        if marca is not None:
            formatos_ia.WORKSPACE.reset(marca)


def _procesar(tid, t):
    d = TRAB / tid; log = d / "registro.txt"; T0 = time.time()
    if t.get("tipo") == "clips":                 # (2026-12-20) clips de un video largo: su propio recorrido, misma cola
        return _cl.procesar(tid)

    def paso(i, estado="trabajando"):
        ahora = datetime.datetime.now()
        if t.get("_desde") is not None and t.get("paso") is not None:     # segundos que llevo el paso anterior
            t.setdefault("tiempos", {})[PASOS[t["paso"]]] = round((ahora - datetime.datetime.fromisoformat(t["_desde"])).total_seconds())
        t["_desde"] = ahora.isoformat(timespec="seconds")
        t["paso"] = i; t["estado"] = estado; escribir(t)

    try:
        if cancelado(d):
            raise Cancelado()
        # "Mi video ya viene editado" (sin_corte): la recepción corre con --respetar (2026-12-11): no corta nada,
        # el bruto es el crudo entero, pero se escucha igual para los subtítulos y los estilos. Sin pantalla de revisar.
        respetar = ["--respetar"] if t.get("sin_corte") else []
        if t.get("fase", "recepcion") == "recepcion":
            paso(1)
            if t.get("audio_ia") and not t.get("audio_hecho"):
                ta = time.time()
                t["audio_hecho"] = limpiar_audio(d, log)
                t["seg_audio"] = round(time.time() - ta)
            extra_rec = transcribir_con_capcut(t, d, log, escribir)       # rapida / calidad (solo en la compu, con CapCut)
            if not extra_rec:
                extra_rec = escuchar_con_motor(t, d, log)
            correr([*script("recepcion"), str(d), *respetar, *extra_rec], MOTOR, log)
            hacer_previa(d, log)          # light 480p copy for the page (a failure never stops the job)
            if t.get("revisar", True) and not respetar:
                t["seg_maquina"] = round(t.get("seg_maquina", 0) + time.time() - T0)
                t["fase"] = "corte"; paso(2, "revisar"); return       # espera que la persona apruebe el corte
            t["fase"] = "corte"
        else:
            if (d / "recepcion_ajustes.json").exists() and t.get("ajustado"):
                paso(3)
                correr([*script("recepcion"), str(d), *({"rapida": ["--rapida"], "motor": ["--motor"]}.get(t.get("transcribio"), []))], MOTOR, log)     # rehace los tramos con lo que tildó la persona
        paso(3)
        if not (t.get("reusa") and (d / "recepcion" / "bruto.mp4").exists()):   # "otro estilo" reusa el corte ya hecho
            w, h = dimensiones(next(d.glob("crudo.*")))
            dims = ["--ancho", "1080", "--alto", "1920"] if h >= w else ["--ancho", "1920", "--alto", "1080"]
            correr([*script("corte_bruto"), str(d), *dims], MOTOR, log)
        control = d / "recepcion" / "control.md"
        t["aviso"] = None
        if control.exists() and "FRENADO" in control.read_text(encoding="utf-8", errors="ignore"):
            t["aviso"] = "El control automático marcó algo para revisar en el corte (una palabra repetida o partida). Miralo antes de publicar."
        elif not t.get("revisar", True) and mirada_marcada(d):
            t["aviso"] = "En algunas frases no mirás a cámara. Quedaron en el video: miralo antes de publicar."
        paso(4)
        bruto = d / "recepcion" / "bruto.mp4"; final = d / "final.mp4"
        if t["formato"] in ESTILOS_IA:
            props = BIBLIO.para_editar(t["dueno"], t["recursos"], sin_etiqueta=t["formato"] in FOTOS_MINIMAS) if t.get("recursos") else []
            formatos_ia.run(t["formato"], str(d), str(bruto), str(final), t.get("titulo", ""), t.get("cta", ""), str(log),
                            extra=extra_ia(t), recursos=props, subs=t.get("subs"),
                            marca=marca_de(t.get("dueno", "")).get("nombre", ""))
            if (d / "recursos_usados.json").exists():
                t["usados"] = json.loads((d / "recursos_usados.json").read_text(encoding="utf-8"))
        elif t["formato"] in MECANICOS:
            cmd = [*script("mecanicos"), MECANICOS[t["formato"]], str(bruto), str(final)]
            if t.get("titulo"): cmd += ["--titulo", t["titulo"]]
            correr(cmd, str(d), log)
        elif t["formato"] == "E5":
            correr([*script("cine"), str(bruto), str(final), t.get("titulo") or "Mirá esto|hasta el final"], str(d), log)
        else:
            cmd = [*script("charla"), str(bruto), str(final)]
            if t.get("subs"):
                (d / "subs_opciones.json").write_text(json.dumps(t["subs"], ensure_ascii=False), encoding="utf-8")
                cmd += ["--subs-opciones", str(d / "subs_opciones.json")]
            if t["formato"] == "E8":
                if t.get("titulo"): cmd += ["--titulo", t["titulo"]]
                if t.get("cta"): cmd += ["--cta", t["cta"]]
            correr(cmd, str(d), log)
        pista = pista_musica(t.get("dueno", ""), t.get("musica"))
        if pista:
            t["musica_ok"] = mezclar_musica(final, pista, t.get("vol_musica", "media"), log)
            if not t["musica_ok"]:
                t["aviso"] = "No se pudo poner la música (el archivo puede estar dañado). El video salió sin música."
        t["duracion"] = duracion(final)
        t["terminado"] = datetime.datetime.now().isoformat(timespec="seconds")
        t["seg_maquina"] = round(t.get("seg_maquina", 0) + time.time() - T0)
        paso(5, "listo")
        for x in d.glob("*_tmp"):
            shutil.rmtree(x, ignore_errors=True)
    except PermissionError as e:     # the OS text names the file: it goes to detalle, never to the person
        t["estado"] = "error"
        t["error"] = "La compu no dejó abrir o guardar un archivo del video. Revisá que la carpeta no esté bloqueada y probá de nuevo."
        t["detalle"] = str(e)[-600:]; escribir(t)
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
    """el navegador comprueba el token (ya viene en el encabezado) y trae lo que necesita para pintar la app"""
    k, v = exigir(req)
    if not v:
        return JSONResponse({"ok": False, "error": "Ese token no es el de este Studio."}, 401)
    return JSONResponse({"ok": True, "nombre": "tu estudio", "formatos": formatos_de(v),
                         "musica_link": bool(SH.load_config().get("allow_music_download"))})


async def version(req):
    """public (no token): lets a page find out whether this is Studio MCE, which API it speaks and whose computer it is"""
    cfg = config_viva()
    device_id = cfg["device_id"] or None
    return JSONResponse({"app": "studio-mce", "api": SH.API_VERSION, "version": SH.ENGINE_VERSION,
                         "device_id": device_id, "paired": bool(device_id and cfg["llaves"])})


async def sesion(req):
    """what a page needs to draw the screens for the person behind the token (replaces /api/entrar for Business)"""
    k, v = exigir(req)
    if not v:
        return JSONResponse({"error": "llave"}, 401)
    try:
        libre = shutil.disk_usage(TRAB).free
    except OSError:
        libre = None
    return JSONResponse({"ok": True, "api": SH.API_VERSION, "version": SH.ENGINE_VERSION,
                         "formatos": formatos_de(v),
                         "subtitulos": {"estilos": list(SUBS_CONFIG), "disponible": _subs is not None,
                                        **({"fuentes": _subs.catalogo()} if _subs is not None else {})},
                         "capacidades": {"clips": True, "ia": ai_provider.paired(), "subidas": True, "previa": True,
                                         "musica_link": bool(SH.load_config().get("allow_music_download")),
                                         "animados": SH.hyperframes_enabled(),
                                         # additive (api 2): which animated styles this computer can run, and the photos
                                         # each photo style needs from Mis fotos y videos
                                         "estilos_animados": [e for e in getattr(formatos_ia, "ESTILOS_HF", ())
                                                              if e in formatos_de(v)],
                                         "fotos_minimas": {e: n for e, n in FOTOS_MINIMAS.items() if e in formatos_de(v)}},
                         "limites": {"reel_bytes": MAX_BYTES, "clips_bytes": _cl.MAX_BYTES, "clips_segundos": _cl.MAX_SEG,
                                 "parte_bytes": subidas.PARTE_MAX},
                         "espacio_libre_bytes": libre})


def usar_subidas(req):
    """a Business page never sends a multi-GB video in one request: it uses upload sessions (subidas.py)"""
    if req.scope.get("studio_negocio"):
        return JSONResponse({"error": "usar_subidas", "mensaje": "Subí el video en partes con /api/subidas."}, 400)
    return None


EXT_REEL = (".mp4", ".mov", ".m4v", ".webm")


def crear_reel(k, v, q, nombre, formato, tid, n):
    """the job of a reel whose raw video is already at TRAB/<tid>/crudo.* (`q` = the same options the old upload took as a query)"""
    sin_corte = q.get("sin_corte") == "1" or pide_sin_corte(q.get("indicaciones") or "")
    t = {"id": tid, "dueno": huella(k), "alumno": v["alumno"], "wsp": v.get("wsp"), "nombre": nombre, "formato": formato,
         "formato_nombre": FORMATOS[formato], "titulo": (q.get("titulo") or "")[:140], "cta": (q.get("cta") or "")[:80],
         "revisar": q.get("revisar", "1") != "0" and not sin_corte, "sin_corte": sin_corte, "audio_ia": q.get("audio", "1") != "0", "fase": "recepcion",
         "indicaciones": (q.get("indicaciones") or "").strip()[:1200], "version": 1, "recursos": album_pedido(q.get("recursos"), formato),
         "transcripcion": q.get("transcripcion") if q.get("transcripcion") in ("rapida", "calidad") else "whisperx",
         "musica": q.get("musica") if pista_musica(huella(k), q.get("musica")) else None,
         "vol_musica": q.get("vol_musica") if q.get("vol_musica") in VOL_MUSICA else "media",
         "estado": "en cola", "paso": 0, "pasos": PASOS, "creado": datetime.datetime.now().isoformat(timespec="seconds"), "bytes": n}
    t["subs"] = subs_pedidos(q.get("subs"))
    escribir(t); COLA.put(tid)
    return t


async def subir(req):
    """one-request upload: only the local token (CLI/plugin and the engine's own page). A business uses /api/subidas."""
    k, v = exigir(req)
    if not v:
        return JSONResponse({"error": "llave"}, 401)
    if (r := usar_subidas(req)):
        return r
    q = req.query_params
    formato = q.get("formato", "basica")
    if formato not in formatos_de(v):
        return JSONResponse({"error": "formato"}, 400)
    if (falta := faltan_fotos(k, formato, q.get("recursos"))):
        return JSONResponse({"error": falta, "mensaje": falta}, 400)
    nombre = (q.get("nombre") or "video")[:80]
    ext = os.path.splitext(nombre)[1].lower()
    if ext not in EXT_REEL:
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
    return JSONResponse(publico(crear_reel(k, v, q, nombre, formato, tid, n)))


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
    if not t:
        return JSONResponse({"error": "no"}, 404)
    if t.get("estado") != "revisar":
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


async def previa(req):
    """the light 480p copy of the raw video (H.264/AAC, low bitrate) for «Revisá el corte»: the browser never needs the multi-GB original.
    Range requests work (FileResponse), so a <video> can seek and fetch() can read it in pieces."""
    t = propio(req)
    f = TRAB / t["id"] / "previa.mp4" if t else None
    if not f or not f.exists():
        return JSONResponse({"error": "previa_pendiente" if t else "no"}, 404)
    return FileResponse(f, media_type="video/mp4", headers={"Content-Disposition": 'inline; filename="previa.mp4"'})


def hacer_previa(d, log):
    """480p (short side) low-bitrate MP4 of the raw video, next to it as previa.mp4. Never fails the job: no preview = the page waits or falls back."""
    destino = d / "previa.mp4"
    if destino.exists():
        return True
    crudo = next(d.glob("crudo.*"), None)
    if not crudo:
        return False
    tmp = d / "previa.parcial.mp4"
    vf = "scale=w='if(gt(iw,ih),-2,trunc(min(480,iw)/2)*2)':h='if(gt(iw,ih),trunc(min(480,ih)/2)*2,-2)'"
    try:
        correr(["ffmpeg", "-v", "error", "-y", "-protocol_whitelist", "file", "-i", str(crudo), "-map", "0:v:0", "-map", "0:a:0?", "-vf", vf,
                "-c:v", "libx264", "-preset", "veryfast", "-crf", "32", "-maxrate", "700k", "-bufsize", "1400k", "-pix_fmt", "yuv420p",
                "-c:a", "aac", "-b:a", "64k", "-ac", "1", "-movflags", "+faststart", str(tmp)], str(d), log,
                max(600, 2 * (duracion(crudo) or 0)))
        tmp.replace(destino)
        return True
    except Cancelado:
        raise
    except Exception as e:
        with open(log, "a", encoding="utf-8") as lf:
            lf.write(f"\n[previa] no se pudo, la página sigue sin vista previa liviana: {str(e)[-300:]}\n")
        tmp.unlink(missing_ok=True)
        return False


async def cancelar(req):
    """frena un video en espera, editando o esperando la revision"""
    t = propio(req)
    if not t:
        return JSONResponse({"error": "no"}, 404)
    if t.get("estado") not in ("en cola", "trabajando", "revisar"):
        return JSONResponse({"error": "no"}, 400)
    d = TRAB / t["id"]
    (d / "cancelado").write_text(datetime.datetime.now().isoformat(timespec="seconds"), encoding="utf-8")
    if t["estado"] == "trabajando":
        jobprocs.kill_job(d.name)   # stops the tracked processes of this video, on any OS
    else:
        t["estado"] = "cancelado"; escribir(t)
    return JSONResponse({"ok": True})


async def otro_estilo(req):
    """mismo video, otro estilo: reusa el video subido y el corte ya aprobado (no hay que subirlo de nuevo)"""
    t = propio(req)
    if not t:
        return JSONResponse({"error": "no"}, 404)
    if not (TRAB / t["id"] / "recepcion" / "bruto.mp4").exists():
        return JSONResponse({"error": "Este video todavia no tiene el corte hecho."}, 400)
    try:
        q = await req.json()
    except Exception:
        q = {}
    formato = q.get("formato", "")
    k, v = exigir(req)
    if formato not in formatos_de(v):
        return JSONResponse({"error": "formato"}, 400)
    rec = album_pedido(q["recursos"], formato) if "recursos" in q else (t.get("recursos") or album_pedido("", formato))
    if (falta := faltan_fotos(k, formato, rec)):
        return JSONResponse({"error": falta, "mensaje": falta}, 400)
    return JSONResponse(publico(derivar(t, formato, q.get("titulo"), q.get("cta"), (q.get("indicaciones") or "").strip()[:1200], recursos=rec)))


async def cambios(req):
    """Pedí cambios: misma edición, mismo estilo, con lo que la persona escribió o dictó -> versión nueva (la anterior queda)"""
    t = propio(req)
    if not t:
        return JSONResponse({"error": "no"}, 404)
    if t.get("estado") != "listo" or not (TRAB / t["id"] / "recepcion" / "bruto.mp4").exists():
        return JSONResponse({"error": "Este video todavía no está listo."}, 400)
    try:
        pedido = ((await req.json()).get("pedido") or "").strip()[:1200]
    except Exception:
        pedido = ""
    if len(pedido) < 3:
        return JSONResponse({"error": "Escribí o dictá qué querés cambiar."}, 400)
    previas = (t.get("indicaciones") + " · " if t.get("indicaciones") else "")
    titulo = "" if re.search(r"t[ií]tulo|gancho|frase de arriba", pedido, re.I) else t.get("titulo")   # si pide otro título, lo escribe la IA
    n = derivar(t, t["formato"], titulo, t.get("cta"), (previas + pedido)[-1200:], version=(t.get("version") or 1) + 1,
                recursos=t.get("recursos", ""))
    return JSONResponse(publico(n))


def raiz(t):
    """el trabajo original (el que se subió) de una cadena de versiones"""
    vistos = set()
    while t.get("origen") and t["origen"] not in vistos:
        vistos.add(t["origen"]); o = leer(t["origen"])
        if not o:
            break
        t = o
    return t


def album_pedido(v, formato=None):
    """qué parte de Mis fotos y videos usa una edición: '' = nada, '*' = todo, o el nombre de un álbum.
    Los estilos que se arman solo con fotos de la persona usan todo el álbum si no se eligió uno."""
    v = str(v or "").strip()
    alb = "*" if v in ("*", "todos", "1") else _rec.limpiar_album(v) if v and v != "0" else ""
    return alb or ("*" if formato in FOTOS_MINIMAS else "")


FOTOS_MINIMAS = getattr(formatos_ia, "FOTOS_MINIMAS", {}) if formatos_ia else {}


def faltan_fotos(k, formato, recursos):
    """el mensaje si el estilo pide fotos propias y no alcanzan (None si está bien o el estilo no las pide)"""
    if formato not in FOTOS_MINIMAS:
        return None
    hay = sum(1 for r in BIBLIO.para_editar(huella(k), album_pedido(recursos, formato), sin_etiqueta=True) if r.get("tipo") == "foto")
    return None if hay >= FOTOS_MINIMAS[formato] else formatos_ia.faltan_fotos_msg(formato)


SIN_CORTE_RE = re.compile(
    r"\b(no|sin|ni)\b[^.,;\n]{0,25}\b(cort|recort)|"                # no cortes / sin cortar / no hagas ningun recorte
    r"\bya\b[^.,;\n]{0,25}\b(cortad|editad|cortes|recortad|montad)|"  # ya tiene los cortes / ya viene editado
    r"\b(dejalo|dejá|deja|dejar)\b[^.\n]{0,15}\b(entero|completo|como esta|como está)", re.I)


def pide_sin_corte(texto):
    """True si en las indicaciones la persona pide que no se corte (12-10: lo escribio y el editor corto igual)"""
    return bool(SIN_CORTE_RE.search(texto or ""))


def derivar(t, formato, titulo, cta, indicaciones, version=1, recursos=""):
    o = TRAB / t["id"]
    tid = datetime.datetime.now().strftime("%m%d-%H%M%S-") + secrets.token_hex(3)
    d = TRAB / tid; d.mkdir(parents=True)
    crudo_o = next(o.glob("crudo.*"))
    try:
        os.link(crudo_o, d / crudo_o.name)          # mismo archivo, sin ocupar disco de nuevo
    except OSError:
        shutil.copy2(crudo_o, d / crudo_o.name)
    if (o / "previa.mp4").exists():
        shutil.copy2(o / "previa.mp4", d / "previa.mp4")      # small: the light preview of the same raw video
    shutil.copytree(o / "recepcion", d / "recepcion", ignore=shutil.ignore_patterns("*_tmp"))
    if (o / "recepcion_ajustes.json").exists():
        shutil.copy2(o / "recepcion_ajustes.json", d)
    n = {"id": tid, "dueno": t["dueno"], "alumno": t.get("alumno"), "wsp": t.get("wsp"), "nombre": t["nombre"], "formato": formato,
         "formato_nombre": FORMATOS[formato], "titulo": (titulo or "")[:140], "cta": (cta or "")[:80],
         "revisar": False, "fase": "corte", "reusa": True, "origen": raiz(t)["id"], "indicaciones": indicaciones or "",
         "musica": t.get("musica"), "vol_musica": t.get("vol_musica", "media"),   # otro estilo / versión 2: misma música
         "subs": t.get("subs"),
         "version": version, "recursos": recursos or "", "estado": "en cola", "paso": 3, "pasos": PASOS,
         "creado": datetime.datetime.now().isoformat(timespec="seconds"), "bytes": t.get("bytes")}
    escribir(n); COLA.put(tid)
    return n


async def portada(req):
    """foto del video terminado (o del original) para la Biblioteca; se hace una vez y queda guardada"""
    t = propio(req)
    if not t:
        return PlainTextResponse("no", 404)
    d = TRAB / t["id"]; jpg = d / "portada.jpg"
    if not jpg.exists():
        src = next((x for x in (d / "final.mp4", d / "previa.mp4") if x.exists()), None) or next(d.glob("crudo.*"), None)
        if not src:
            return PlainTextResponse("no", 404)
        dur = duracion(src) or 4
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{min(dur * 0.35, 8):.2f}", "-protocol_whitelist", "file", "-i", str(src), "-frames:v", "1",
                        "-vf", "scale=360:-2", "-q:v", "4", str(jpg)], capture_output=True)
        if not jpg.exists():
            return PlainTextResponse("no", 404)
    return FileResponse(jpg, media_type="image/jpeg", headers={"Cache-Control": "private, max-age=86400"})


# ---------- ajustes ----------
CAPCUT = False   # CapCut es automatización de escritorio de Windows: no entra en la instalación local (docs/LOCAL_MODE.md)


def estado_ajustes(local=True):
    cfg = SH.load_config()          # se relee: el paso de emparejado escribe el archivo con el servidor andando
    out = {"ok": True, "local": True, "capcut": CAPCUT, "emparejado": bool(origenes.trusted_business(cfg) and cfg["device_token"]),
           "business_url": cfg["business_url"], "equipo": bool(cfg["team_styles"]),
           "musica_link": bool(cfg["allow_music_download"])}
    if local:       # local paths only for the CLI/plugin and the engine's own page, never for a browser session of a business
        out["home"] = str(SH.HOME)
    return out


async def ajustes(req):
    """solo lectura: el emparejado con Business lo escribe el plugin, no esta pantalla"""
    k, v = exigir(req)
    if not v:
        return JSONResponse({"error": "llave", "local": True}, 401)
    return JSONResponse(estado_ajustes(local=k == "local"))


async def marca(req):
    k, v = exigir(req)
    if not v:
        return JSONResponse({"error": "llave"}, 401)
    h = huella(k)
    if req.method == "POST":
        try:
            q = await req.json()
        except Exception:
            return JSONResponse({"error": "datos"}, 400)
        m = {c: str(q.get(c) or "").strip()[:n] for c, n in CAMPOS_MARCA.items()}
        if m["color"] and not re.fullmatch(r"#[0-9A-Fa-f]{6}", m["color"]):
            m["color"] = ""
        if m["letra"] not in ("", "serif", "moderna"):
            m["letra"] = ""
        (MARCAS / f"{h}.json").write_text(json.dumps(m, ensure_ascii=False, indent=1), encoding="utf-8")
        return JSONResponse({"ok": True, **m})
    return JSONResponse(marca_de(h))


def transcripcion(d):
    f = d / "recepcion" / "frases.json"
    if not f.exists():
        return ""
    fr = json.loads(f.read_text(encoding="utf-8"))
    return " ".join(x["txt"] for x in fr if x.get("estado") == "QUEDA")[:6000]


REDES = {"instagram": "Instagram (reel): descripción de 3 a 6 líneas cortas con un cierre que invite a comentar o guardar; 5 hashtags.",
         "tiktok": "TikTok: descripción de 1 o 2 líneas, directa; 4 hashtags.",
         "youtube": "YouTube Shorts: un título de hasta 70 caracteres en la primera línea y debajo una descripción de 2 a 3 líneas; "
                    "en 'hashtags' van etiquetas separadas por comas."}


async def textos(req):
    """Textos para publicar: descripción, hashtags y 3 títulos alternativos, con la voz de la persona y su marca"""
    t = propio(req)
    if not t or t.get("estado") != "listo":
        return JSONResponse({"error": "no"}, 404)
    try:
        q = await req.json()
    except Exception:
        q = {}
    red = q.get("red") if q.get("red") in REDES else "instagram"
    d = TRAB / t["id"]; cache = d / "textos.json"
    todo = json.loads(cache.read_text(encoding="utf-8")) if cache.exists() else {}
    if red in todo and not q.get("otra"):
        return JSONResponse(todo[red])
    tx = transcripcion(d) or transcripcion(TRAB / (t.get("origen") or t["id"]))
    if not tx or not formatos_ia:
        return JSONResponse({"error": "Todavía no tengo la transcripción de este video."}, 400)
    m = marca_de(t["dueno"])
    sis = ("Escribís los textos para publicar el video de un creador de contenido, en español rioplatense neutro (voseo), "
           "con SU voz: auténtico, sin humo, sin promesas exageradas, sin emojis de más (máximo 2). No inventes datos que no dijo. "
           "Respondé SOLO un JSON.")
    ped = (f"Transcripción del video: {tx}\n\nRed: {REDES[red]}\n"
           + (f"Marca: {json.dumps(m, ensure_ascii=False)}\n" if m else "")
           + (f"Terminá la descripción con su frase de cierre, tal cual: {m['firma']}\n" if m.get("firma") else "")
           + (f"Que sea distinto a esta versión anterior: {json.dumps(todo.get(red), ensure_ascii=False)}\n" if q.get("otra") and todo.get(red) else "")
           + 'Devolvé {"descripcion": "...", "hashtags": "#a #b ...", "titulos": ["título de portada 1", "2", "3"]} '
             "(títulos de portada de 3 a 7 palabras, distintos entre sí).")
    import asyncio
    try:
        r = await asyncio.to_thread(formatos_ia.llm, sis, ped, str(d / "registro.txt"), "")
        out = {"descripcion": str(r.get("descripcion", "")).strip(), "hashtags": str(r.get("hashtags", "")).strip(),
               "titulos": [str(x).strip() for x in (r.get("titulos") or [])][:3]}
    except Exception:
        return JSONResponse({"error": "No pude escribirlos ahora. Probá de nuevo en un momento."}, 502)
    todo[red] = out
    cache.write_text(json.dumps(todo, ensure_ascii=False, indent=1), encoding="utf-8")
    return JSONResponse(out)


CARRUSELES = BASE / "datos" / "carruseles"; CARRUSELES.mkdir(parents=True, exist_ok=True)


def carruseles_de(h):
    f = CARRUSELES / f"{h}.json"
    try:
        return json.loads(f.read_text(encoding="utf-8")) if f.exists() else []
    except Exception:
        return []


async def carruseles(req):
    """GET: los carruseles guardados de la persona. POST: guarda cambios de uno (textos editados, diseño) o lo borra."""
    k, v = exigir(req)
    if not v:
        return JSONResponse({"error": "llave"}, 401)
    h = huella(k); todos = carruseles_de(h)
    if req.method == "POST":
        try:
            q = await req.json()
        except Exception:
            return JSONResponse({"error": "datos"}, 400)
        c = next((x for x in todos if x["id"] == q.get("id")), None)
        if not c:
            return JSONResponse({"error": "no"}, 404)
        if q.get("borrar"):
            todos.remove(c)
        else:
            if isinstance(q.get("slides"), list):
                c["slides"] = [{"titulo": str(s.get("titulo", ""))[:140], "texto": str(s.get("texto", ""))[:420],
                                **({"sticker": str(s.get("sticker") or "")[:160]} if s.get("sticker") else {}),
                                **({"etapa": str(s.get("etapa"))[:40]} if s.get("etapa") else {}),
                                **({"combo": str(s.get("combo"))} if re.fullmatch(r"[a-z]{2,20}", str(s.get("combo") or "")) else {}),  # color de esa historia
                                **({"foto": str(s.get("foto"))} if re.fullmatch(r"-|[\w-]{4,40}", str(s.get("foto") or "")) else {}),
                                # (2026-12-20) editor de doble clic: tamaño, color del título y del resaltado de esa placa
                                **({"fs": round(min(1.6, max(.6, float(s.get("fs")))), 2)} if re.fullmatch(r"[0-9.]{1,5}", str(s.get("fs") or "")) else {}),
                                **{c: str(s.get(c)) for c in ("col", "hlc") if re.fullmatch(r"#[0-9a-fA-F]{6}", str(s.get(c) or ""))}}
                               for s in q["slides"][:12] if isinstance(s, dict)]
            if isinstance(q.get("diseno"), dict):
                c["diseno"] = {a: str(b)[:40] for a, b in q["diseno"].items()}
            if "caption" in q:
                c["caption"] = str(q.get("caption") or "")[:2200]
        (CARRUSELES / f"{h}.json").write_text(json.dumps(todos, ensure_ascii=False, indent=1), encoding="utf-8")
        return JSONResponse({"ok": True})
    return JSONResponse(todos)


def etapas_de(q):
    """(2026-12-12) secuencia de historias elegida en el estudio: [{"nombre","guia"}], de 3 a 9."""
    out = []
    for e in (q.get("etapas") or [])[:9]:
        if isinstance(e, dict) and str(e.get("nombre") or "").strip():
            out.append({"nombre": str(e["nombre"]).strip()[:40], "guia": str(e.get("guia") or "").strip()[:240]})
    return out if len(out) >= 3 else []


async def carrusel_una(req):
    """Rehace UNA historia (o placa) de la secuencia con el contexto de las otras."""
    k, v = exigir(req)
    if not v:
        return JSONResponse({"error": "llave"}, 401)
    try:
        q = await req.json()
    except Exception:
        return JSONResponse({"error": "datos"}, 400)
    if not formatos_ia:
        return JSONResponse({"error": "La IA no está disponible en este momento."}, 503)
    hist = q.get("tipo") == "historias"
    slides = [s for s in (q.get("slides") or []) if isinstance(s, dict)][:12]
    try:
        i = int(q.get("i"))
    except Exception:
        return JSONResponse({"error": "datos"}, 400)
    if not slides or not 0 <= i < len(slides):
        return JSONResponse({"error": "datos"}, 400)
    m = marca_de(huella(k))
    resumen = "\n".join(f"{j + 1}. [{str(s.get('etapa') or '')[:40]}] {str(s.get('titulo') or '')[:140]} — {str(s.get('texto') or '')[:300]}"
                        for j, s in enumerate(slides))
    etapa = str(q.get("etapa") or slides[i].get("etapa") or "").strip()[:40]
    guia = str(q.get("guia") or "").strip()[:240]
    sis = ("Escribís historias y carruseles de Instagram de un creador, en español rioplatense neutro (voseo), con SU voz: "
           "auténtico, claro, sin promesas exageradas, sin emojis. No inventes datos. Marcá entre asteriscos la palabra de más peso del título. "
           "Respondé SOLO un JSON.")
    ped = (f"Secuencia actual:\n{resumen}\n\nReescribí SOLO la número {i + 1}" + (f" (etapa: {etapa}; {guia})" if etapa else "")
           + ": que sea distinta a la actual, que encaje con la anterior y la siguiente, 'titulo' de 2 a 9 palabras y 'texto' de máx. "
           + ("22" if hist else "38") + " palabras.\n"
           + (f"Marca: {json.dumps(m, ensure_ascii=False)}\n" if m else "")
           + (f"Indicaciones de la persona: {str(q.get('indicaciones'))[:600]}\n" if q.get("indicaciones") else "")
           + _fp.texto_ia(huella(k), q.get("formato"))
           + ("'sticker' = el sticker de Instagram que conviene y su texto (ej.: 'Encuesta: ¿Te pasa? Sí / No'; tipos: encuesta, pregunta, deslizador, cuestionario o link) o vacío si no hace falta.\n" if hist else "")
           + ('Devolvé {"titulo": "...", "texto": "...", "sticker": ""}' if hist else 'Devolvé {"titulo": "...", "texto": "..."}'))
    import asyncio
    try:
        r = await asyncio.to_thread(formatos_ia.llm, sis, ped, str(CARRUSELES / f"{huella(k)}.log"), "")
        s = {"titulo": str(r.get("titulo", "")).strip()[:140], "texto": str(r.get("texto", "")).strip()[:420]}
        if not s["titulo"]:
            raise ValueError("vacio")
        if hist:
            s["sticker"] = str(r.get("sticker") or "").strip()[:160]
        if etapa:
            s["etapa"] = etapa
    except Exception:
        return JSONResponse({"error": "No pude rehacerla ahora. Probá de nuevo."}, 502)
    return JSONResponse(s)


async def carrusel(req):
    """Carrusel para Instagram: de una idea/guion o de lo que dijo la persona en un video, con su marca.
    La IA escribe las placas; el diseño se dibuja en el navegador (sin costo de imágenes)."""
    k, v = exigir(req)
    if not v:
        return JSONResponse({"error": "llave"}, 401)
    h = huella(k)
    try:
        q = await req.json()
    except Exception:
        return JSONResponse({"error": "datos"}, 400)
    hist = q.get("tipo") == "historias"
    etapas = etapas_de(q) if hist else []
    n = len(etapas) if etapas else (max(3, min(7, int(q.get("placas") or 5))) if hist else max(4, min(10, int(q.get("placas") or 7))))
    texto = str(q.get("texto") or "").strip()[:6000]; origen = ""
    if q.get("tid"):
        tid = str(q["tid"])
        t = leer(tid) if re.fullmatch(r"[\w-]{6,40}", tid) else None
        if not t or t.get("dueno") != h:
            return JSONResponse({"error": "No encontré ese video."}, 404)
        texto = transcripcion(TRAB / t["id"]) or transcripcion(TRAB / (t.get("origen") or t["id"]))
        origen = t.get("nombre", "")
        if not texto:
            return JSONResponse({"error": "Todavía no tengo lo que dijiste en ese video."}, 400)
    if len(texto) < 12:
        return JSONResponse({"error": "Contame la idea con un poco más de detalle."}, 400)
    if not formatos_ia:
        return JSONResponse({"error": "La IA no está disponible en este momento."}, 503)
    m = marca_de(h)
    sis = ("Escribís carruseles para Instagram de un creador de contenido, en español rioplatense neutro (voseo), con SU voz: "
           "auténtico, claro, sin humo ni promesas exageradas, sin emojis. No inventes datos ni cifras que no estén en el material. "
           "En cada 'titulo' marcá entre asteriscos la palabra o las 2-3 palabras de más peso (ej.: 'El marketing tradicional *quedó obsoleto*'); "
           "en 'texto' marcá como mucho una. El diseño las resalta con un recuadro de color. "
           "Respondé SOLO un JSON.")
    if hist and etapas:
        cuerpo = (f"Armá una secuencia de {n} HISTORIAS de Instagram (9:16) con objetivo «{str(q.get('objetivo') or '')[:60]}». "
                  "Cada historia se lee en 2 o 3 segundos y cumple SU etapa, en este orden:\n"
                  + "".join(f"- Historia {i + 1} = {e['nombre'].upper()}: {e['guia'] or 'cumplí esta etapa'}\n" for i, e in enumerate(etapas))
                  + "- 'titulo' de 2 a 9 palabras y 'texto' de máx. 22 palabras. Si la última es una acción, 'texto' = el llamado en máx. 5 palabras (va dentro de un botón).\n"
                  "- En cada historia, 'sticker' = el sticker de Instagram que conviene poner y con qué texto "
                  "(encuesta, pregunta, deslizador, cuestionario o link). No en todas: 2 o 3 en total, el resto vacío.\n")
    elif hist:
        cuerpo = (f"Armá una secuencia de {n} HISTORIAS de Instagram (9:16) que se lean en 2 o 3 segundos cada una:\n"
                  "- Historia 1 = GANCHO: una pregunta o frase que identifique al que mira, en 'titulo' (máx. 9 palabras); 'texto' de máx. 12 palabras.\n"
                  f"- Historias 2 a {n - 1} = una idea corta por historia: 'titulo' de 2 a 7 palabras y 'texto' de máx. 22 palabras.\n"
                  f"- Historia {n} = ACCIÓN: 'titulo' (máx. 8 palabras) que invite a actuar y 'texto' = el llamado en máx. 5 palabras "
                  "(ej.: 'Respondé QUIERO', 'Tocá el link'), va dentro de un botón.\n"
                  "- En cada historia, 'sticker' = el sticker de Instagram que conviene poner y con qué texto "
                  "(encuesta, pregunta, deslizador, cuestionario o link; ej.: 'Encuesta: ¿Te pasa? Sí / Todo el tiempo'). "
                  "No en todas: 2 o 3 en total, el resto vacío.\n")
    else:
        cuerpo = ""
    ped = (f"Material (idea, guion o lo que dijo en un video):\n{texto}\n\n" + cuerpo
           + ("" if hist else f"Armá un carrusel de {n} placas que se lea solo, sin el video:\n"
           "- Placa 1 = PORTADA: un gancho que frene el scroll (máx. 9 palabras) en 'titulo' y una bajada corta en 'texto' (máx. 12 palabras).\n"
           f"- Placas 2 a {n - 1} = DESARROLLO: una idea por placa; 'titulo' de 2 a 7 palabras y 'texto' de 12 a 38 palabras. "
           "Que cada placa deje ganas de pasar a la siguiente.\n"
           f"- Placa {n} = CIERRE: una conclusión o invitación (guardar, compartir, comentar) en 'titulo' (máx. 8 palabras) y 'texto' (máx. 22 palabras).\n")
           + (f"Marca: {json.dumps(m, ensure_ascii=False)}\n" if m else "")
           + (f"La placa final puede usar su frase de cierre: {m['firma']}\n" if m.get("firma") else "")
           + (f"Indicaciones de la persona: {str(q.get('indicaciones'))[:600]}\n" if q.get("indicaciones") else "")
           + _fp.texto_ia(h, q.get("formato"))
           + ('Devolvé {"tema": "tema en 3 a 6 palabras", "slides": [{"titulo": "...", "texto": "...", "sticker": ""}]}' if hist else
              'Devolvé {"tema": "tema en 3 a 6 palabras", "slides": [{"titulo": "...", "texto": "..."}], '
              '"caption": "descripción para publicar de 3 a 6 líneas cortas + 5 hashtags al final"}'))
    import asyncio
    log = CARRUSELES / f"{h}.log"
    try:
        r = await asyncio.to_thread(formatos_ia.llm, sis, ped, str(log), "")
        slides = [{"titulo": str(s.get("titulo", "")).strip()[:140], "texto": str(s.get("texto", "")).strip()[:420],
                   **({"sticker": str(s.get("sticker")).strip()[:160]} if hist and s.get("sticker") else {})}
                  for s in (r.get("slides") or []) if isinstance(s, dict)][:12]
        for i, s in enumerate(slides[:len(etapas)]):
            s["etapa"] = etapas[i]["nombre"]
        if len(slides) < 3:
            raise ValueError("pocas placas")
    except Exception:
        return JSONResponse({"error": "No pude escribir el carrusel ahora. Probá de nuevo en un momento."}, 502)
    c = {"id": secrets.token_hex(5), "tipo": "historias" if hist else "carrusel", "creado": datetime.datetime.now().isoformat(timespec="seconds"),
         "tema": str(r.get("tema") or "").strip()[:80] or slides[0]["titulo"][:60], "origen": origen,
         "slides": slides, "caption": "" if hist else str(r.get("caption") or "").strip()[:2200],
         **({"formato": str(q["formato"])} if re.fullmatch(r"[0-9a-f]{6,16}", str(q.get("formato") or "")) else {}),
         "diseno": {a: str(b)[:40] for a, b in (q.get("diseno") or {}).items()} if isinstance(q.get("diseno"), dict) else {}}
    todos = [c] + carruseles_de(h)
    (CARRUSELES / f"{h}.json").write_text(json.dumps(todos[:60], ensure_ascii=False, indent=1), encoding="utf-8")
    return JSONResponse(c)


# ---------- MIS FOTOS Y VIDEOS ----------
async def recursos_lista(req):
    k, v = exigir(req)
    if not v:
        return JSONResponse({"error": "llave"}, 401)
    h = huella(k)
    items = [{c: it.get(c) for c in ("id", "tipo", "nombre", "album", "etiqueta", "estado", "dur", "orient", "creado")}
             for it in BIBLIO.indice(h)]
    return JSONResponse({"items": items, "albumes": BIBLIO.albumes(h), "ocupado": BIBLIO.ocupado(h), "tope": _rec.TOPE_BYTES,
                         "estilos": list(getattr(formatos_ia, "ESTILOS_PROPIOS", ()))})


async def musica_subir(req):
    """(2026-12-11) la persona sube su música de fondo (mp3, m4a, wav...). Queda guardada para sus videos.
    La música desde un link (YouTube, Instagram, TikTok) entra por musica_link."""
    k, v = exigir(req)
    if not v:
        return JSONResponse({"error": "llave"}, 401)
    h = huella(k); nombre = (req.query_params.get("nombre") or "musica.mp3")[:120]
    ext = os.path.splitext(nombre)[1].lower()
    if ext not in EXT_MUSICA:
        return JSONResponse({"error": "Subí la música en mp3, m4a, wav, aac, ogg o flac."}, 400)
    mid = secrets.token_hex(6); carpeta = MUSICA / h; carpeta.mkdir(parents=True, exist_ok=True)
    dest = carpeta / (mid + ext); n = 0
    with open(dest, "wb") as f:
        async for trozo in req.stream():
            n += len(trozo)
            if n > 60 * 1024 ** 2:
                f.close(); dest.unlink(missing_ok=True)
                return JSONResponse({"error": "La música pesa más de 60 MB."}, 413)
            f.write(trozo)
    if n < 2000:
        dest.unlink(missing_ok=True)
        return JSONResponse({"error": "El archivo de música llegó vacío."}, 400)
    (carpeta / (mid + ".nombre")).write_text(nombre, encoding="utf-8")
    return JSONResponse({"ok": True, "id": mid, "nombre": nombre})


TIPO_MUSICA = {".mp3": "audio/mpeg", ".m4a": "audio/mp4", ".wav": "audio/wav", ".aac": "audio/aac", ".ogg": "audio/ogg", ".flac": "audio/flac"}


async def musica_lista(req):
    """(2026-12-11) sección «Mi música»: las canciones que la persona subió o trajo desde un link."""
    k, v = exigir(req)
    if not v:
        return JSONResponse({"error": "llave"}, 401)
    carpeta = MUSICA / huella(k); items = []
    if carpeta.is_dir():
        for p in carpeta.iterdir():
            if p.suffix.lower() in EXT_MUSICA and re.fullmatch(r"[a-f0-9]{12}", p.stem):
                n = carpeta / (p.stem + ".nombre")
                items.append({"id": p.stem, "nombre": n.read_text(encoding="utf-8") if n.exists() else p.name,
                              "mb": round(p.stat().st_size / 1024 ** 2, 1), "t": int(p.stat().st_mtime)})
    return JSONResponse({"items": sorted(items, key=lambda x: -x["t"])})


async def musica_archivo(req):
    """la canción para escucharla en el reproductor"""
    k, v = exigir(req)
    p = pista_musica(huella(k), req.path_params["mid"]) if v else None
    if not p:
        return PlainTextResponse("no", 404)
    return FileResponse(p, media_type=TIPO_MUSICA.get(p.suffix.lower(), "audio/mpeg"), headers={"Cache-Control": "private, max-age=86400"})


async def musica_borrar(req):
    k, v = exigir(req)
    if not v:
        return JSONResponse({"error": "llave"}, 401)
    p = pista_musica(huella(k), req.path_params["mid"])
    if not p:
        return JSONResponse({"error": "No encontré esa canción."}, 404)
    p.unlink(missing_ok=True); p.with_suffix(".nombre").unlink(missing_ok=True)
    return JSONResponse({"ok": True})


def _ytdlp():
    """yt-dlp for music links: ONLY the copy the installer pinned inside this venv (installar.py --musica-link).
    Never a yt-dlp found on PATH, and never another version."""
    try:
        from importlib import metadata
        if metadata.version("yt-dlp") != SH.YTDLP_VERSION:
            return None
        import yt_dlp  # noqa: F401
    except Exception:
        return None
    return [sys.executable, "-m", "yt_dlp", "--ignore-config"]


AVISO_DESCARGADOR = " Bajala con el Descargador MCE y subila acá como archivo."


async def musica_link(req):
    """(2026-12-11) música de fondo desde un link (YouTube, Instagram, TikTok...): baja solo el audio en mp3
    y queda guardada igual que una subida. YouTube suele frenar las descargas que salen de un servidor:
    en el editor online avisamos que use el Descargador MCE; en el editor instalado en la compu anda directo."""
    k, v = exigir(req)
    if not v:
        return JSONResponse({"error": "llave"}, 401)
    if not SH.load_config().get("allow_music_download"):      # apagado por defecto: puede ir contra las condiciones de las plataformas
        return JSONResponse({"error": "Traer música desde un link está desactivado en esta instalación. Subí la canción como archivo."}, 403)
    try:
        url = str((await req.json()).get("url", "")).strip()
    except Exception:
        url = ""
    if not re.fullmatch(r"https?://\S{4,500}", url):
        return JSONResponse({"error": "Pegá un link completo (que empiece con https://)."}, 400)
    try:
        urlguard.revisar(url)
    except urlguard.LinkNoPermitido as e:
        return JSONResponse({"error": str(e)}, 400)
    yd = _ytdlp()
    if not yd:
        return JSONResponse({"error": "Falta instalar la pieza para bajar música desde links (instalar.py --musica-link)." + AVISO_DESCARGADOR}, 501)
    h = huella(k); mid = secrets.token_hex(6); carpeta = MUSICA / h
    tmp = carpeta / (mid + ".bajando"); tmp.mkdir(parents=True, exist_ok=True)
    cmd = yd + [url, "--no-playlist", "--no-warnings", "--encoding", "utf-8", "-x", "--audio-format", "mp3",
                "--audio-quality", "2", "--max-filesize", "60M", "--match-filter", "duration<=1200",
                "-o", str(tmp / "pista.%(ext)s"), "--print", "after_move:%(title)s"]
    try:
        p = await asyncio.to_thread(subprocess.run, cmd, capture_output=True, text=True, encoding="utf-8",
                                    errors="replace", timeout=300, creationflags=0x08000000 if os.name == "nt" else 0)
        salida = (p.stdout or "") + (p.stderr or "")
    except subprocess.TimeoutExpired:
        p, salida = None, "timeout"
    mp3 = tmp / "pista.mp3"
    if not (p and p.returncode == 0 and mp3.exists() and mp3.stat().st_size > 2000):
        shutil.rmtree(tmp, ignore_errors=True)
        if "not a bot" in salida or "Sign in to confirm" in salida:
            msg = "YouTube no deja bajar esta canción desde el editor online." + AVISO_DESCARGADOR
        elif "does not pass filter" in salida:
            msg = "Esa canción dura más de 20 minutos. Elegí una más corta."
        elif "larger than max-filesize" in salida or "File is larger" in salida:
            msg = "Esa canción pesa más de 60 MB. Elegí una más corta."
        elif salida == "timeout":
            msg = "Tardó demasiado en bajar. Probá de nuevo o" + AVISO_DESCARGADOR.lower()
        elif re.search(r"login|log in|private|cookies|rate-limit", salida, re.I):
            msg = "Ese link pide iniciar sesión o es privado." + AVISO_DESCARGADOR
        else:
            msg = "No pude bajar la música de ese link." + AVISO_DESCARGADOR
        return JSONResponse({"error": msg}, 400)
    dest = carpeta / (mid + ".mp3"); mp3.replace(dest); shutil.rmtree(tmp, ignore_errors=True)
    titulo = ((p.stdout or "").strip().splitlines() or ["musica"])[-1].strip()[:110] or "musica"
    nombre = titulo + ".mp3"
    (carpeta / (mid + ".nombre")).write_text(nombre, encoding="utf-8")
    return JSONResponse({"ok": True, "id": mid, "nombre": nombre})


async def recursos_subir(req):
    """un archivo por pedido (el navegador manda varios en fila): foto o video, al álbum indicado"""
    k, v = exigir(req)
    if not v:
        return JSONResponse({"error": "llave"}, 401)
    h = huella(k); q = req.query_params
    nombre = (q.get("nombre") or "archivo")[:120]
    album = _rec.limpiar_album(q.get("album"))
    rid, dest, tipo, err = BIBLIO.nuevo(h, nombre, album)
    if err:
        return JSONResponse({"error": err}, 400)
    tope = _rec.MAX_FOTO if tipo == "foto" else _rec.MAX_VIDEO
    n = 0
    with open(dest, "wb") as f:
        async for trozo in req.stream():
            n += len(trozo)
            if n > tope:
                f.close(); dest.unlink(missing_ok=True)
                return JSONResponse({"error": f"«{nombre}» pesa demasiado (máximo {tope // 1024 ** 2} MB)."}, 413)
            f.write(trozo)
    if n < 2000:
        dest.unlink(missing_ok=True)
        return JSONResponse({"error": f"«{nombre}» llegó vacío."}, 400)
    it = BIBLIO.registrar(h, rid, nombre, album, tipo, dest)
    return JSONResponse({c: it.get(c) for c in ("id", "tipo", "nombre", "album", "estado")})


async def recurso_uno(req):
    """POST: cambiar la descripción o el álbum, o borrarlo"""
    k, v = exigir(req)
    if not v:
        return JSONResponse({"error": "llave"}, 401)
    h = huella(k); rid = req.path_params["rid"]
    if not re.fullmatch(r"r[0-9a-f]{8}", rid) or not BIBLIO.uno(h, rid):
        return JSONResponse({"error": "no"}, 404)
    try:
        q = await req.json()
    except Exception:
        return JSONResponse({"error": "datos"}, 400)
    if q.get("borrar"):
        BIBLIO.borrar(h, rid)
        return JSONResponse({"ok": True})
    it = BIBLIO.editar(h, rid, q.get("etiqueta"), q.get("album"))
    return JSONResponse({"ok": True, "etiqueta": it.get("etiqueta"), "album": it.get("album")})


async def recurso_archivo(req):
    """la miniatura (?mini=1) o el archivo para verlo"""
    k, v = exigir(req)
    rid = req.path_params["rid"]
    if not v or not re.fullmatch(r"r[0-9a-f]{8}", rid):
        return PlainTextResponse("no", 404)
    mini = bool(req.query_params.get("mini"))
    f = BIBLIO.archivo(huella(k), rid, mini=mini)
    if not f:
        return PlainTextResponse("no", 404)
    return FileResponse(f, media_type="image/jpeg" if f.suffix == ".jpg" else "video/mp4",
                        headers={"Cache-Control": "private, max-age=604800"})


async def borrar(req):
    t = propio(req)
    if not t:
        return JSONResponse({"error": "no"}, 404)
    if t.get("estado") == "trabajando":
        return JSONResponse({"error": "no"}, 400)
    shutil.rmtree(TRAB / t["id"], ignore_errors=True)
    return JSONResponse({"ok": True})


# (2026-12-20) módulos nuevos: reciben este módulo para usar exigir/huella/propio sin importarlo dos veces
import formatos_propios as _fp, youtube_pack as _yt
_fp.S = _yt.S = sys.modules[__name__]
import clips_largos as _cl, cambios_audio as _ca          # (2026-12-20) clips de un video largo + cambios por audio con revisión
_cl.S = _ca.S = sys.modules[__name__]
import subidas                                             # (2026-12-24) resumable chunked uploads for Business pages
subidas.S = sys.modules[__name__]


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
    Route("/api/version", R(version)),
    Route("/api/sesion", R(sesion)),
    Route("/api/subir", R(subir), methods=["POST"]),
    Route("/api/subidas", R(subidas.crear), methods=["POST"]),
    Route("/api/subidas/{uid}", R(subidas.una), methods=["GET", "PUT", "DELETE"]),
    Route("/api/subidas/{uid}/terminar", R(subidas.terminar), methods=["POST"]),
    Route("/api/trabajos", R(lista)),
    Route("/api/trabajos/{tid}", R(uno)),
    Route("/api/trabajos/{tid}/frases", R(frases)),
    Route("/api/trabajos/{tid}/aprobar", R(aprobar), methods=["POST"]),
    Route("/api/trabajos/{tid}/borrar", R(borrar), methods=["POST"]),
    Route("/api/trabajos/{tid}/cancelar", R(cancelar), methods=["POST"]),
    Route("/api/trabajos/{tid}/otro-estilo", R(otro_estilo), methods=["POST"]),
    Route("/api/trabajos/{tid}/cambios", R(cambios), methods=["POST"]),
    Route("/api/trabajos/{tid}/textos", R(textos), methods=["POST"]),
    Route("/api/trabajos/{tid}/portada", R(portada)),
    Route("/api/marca", R(marca), methods=["GET", "POST"]),
    Route("/api/ajustes", R(ajustes), methods=["GET", "POST"]),
    Route("/api/carrusel", R(carrusel), methods=["POST"]),
    Route("/api/carrusel/una", R(carrusel_una), methods=["POST"]),
    Route("/api/carruseles", R(carruseles), methods=["GET", "POST"]),
    Route("/api/formatos", R(_fp.formatos), methods=["GET", "POST"]),
    Route("/api/trabajos/{tid}/youtube", R(_yt.youtube), methods=["POST"]),
    Route("/api/clips/subir", R(_cl.subir), methods=["POST"]),
    Route("/api/clips/{tid}", R(_cl.momentos)),
    Route("/api/clips/{tid}/elegir", R(_cl.elegir), methods=["POST"]),
    Route("/api/trabajos/{tid}/cambios/borrador", R(_ca.borrador), methods=["POST"]),
    Route("/api/trabajos/{tid}/cambios/audio", R(_ca.audio), methods=["POST"]),
    Route("/api/recursos", R(recursos_lista)),
    Route("/api/recursos/subir", R(recursos_subir), methods=["POST"]),
    Route("/api/musica/subir", R(musica_subir), methods=["POST"]),
    Route("/api/musica/link", R(musica_link), methods=["POST"]),
    Route("/api/musica", R(musica_lista)),
    Route("/api/musica/{mid}/archivo", R(musica_archivo)),
    Route("/api/musica/{mid}", R(musica_borrar), methods=["DELETE"]),
    Route("/api/recursos/{rid}", R(recurso_uno), methods=["POST"]),
    Route("/api/recursos/{rid}/archivo", R(recurso_archivo)),
    Route("/api/trabajos/{tid}/video", R(video)),
    Route("/api/trabajos/{tid}/crudo", R(crudo)),
    Route("/api/trabajos/{tid}/previa", R(previa)),
    Mount("/fuentes", StaticFiles(directory=FUENTES_DIR), name="fuentes"),   # bundled OFL fonts; the UI loads no font CDN
    Mount("/", StaticFiles(directory=WEB), name="web"),
])


# ---------- guardia: solo esta compu, solo con token ----------
HOSTS_OK = {f"127.0.0.1:{PUERTO}", f"localhost:{PUERTO}", "127.0.0.1", "localhost"}
ORIGENES_PROPIOS = origenes.self_origins(PUERTO)
CABECERAS_SEG = [(b"x-content-type-options", b"nosniff"), (b"referrer-policy", b"no-referrer"),
                 (b"x-frame-options", b"DENY"), (b"cache-control", b"no-store"),
                 (b"content-security-policy", b"default-src 'self'; connect-src 'self'; img-src 'self' blob: data:; media-src 'self' blob:; "
                  b"style-src 'self' 'unsafe-inline'; script-src 'self' 'unsafe-inline'; font-src 'self'; frame-ancestors 'none'; "
                  b"base-uri 'none'; form-action 'self'")]
RUTAS_PUBLICAS = {"/api/version"}      # sin token (pero igual pasan por Host y Origin)
_CFG_CACHE = {"clave": False, "origenes": frozenset(), "llaves": {}, "device_id": ""}
_REPLAY = business_token.ReplayCache()


def config_viva():
    """allowed origins, trusted Business keys and device id; parsed again only when the bytes of config.json change
    (the content is the cache key, not the mtime: a rewrite in the same clock tick must not leave a revoked key trusted)"""
    try:
        clave = SH.CONFIG.read_bytes()
    except OSError:
        clave = None
    if clave is None or _CFG_CACHE["clave"] != clave:
        cfg = SH.load_config()
        _CFG_CACHE.update(clave=clave, origenes=origenes.allowed(cfg), llaves=business_token.load_keys(cfg),
                          device_id=str(cfg.get("device_id") or ""))
    return _CFG_CACHE


def origenes_negocio():
    return config_viva()["origenes"]


class Guardia:
    """ASGI puro (el upload es streaming). (1) rechaza un Host que no sea de esta compu (DNS rebinding);
    (2) rechaza un Origin que no sea de esta compu ni de la lista de Business (403, antes de leer el cuerpo);
    (3) CORS solo para esos origenes: origen exacto, nunca *, nunca cookies; responde el preflight (incluye
    Access-Control-Request-Private-Network); (4) todo /api pide Authorization: Bearer. Un pedido que viene de un origen de
    Business NO puede usar el token local (ese es solo del CLI/plugin y de la pagina propia del motor): necesita el token firmado
    de Business (_autenticar_negocio)."""
    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            if scope["type"] == "lifespan":
                return await self.app(scope, receive, send)
            return
        h = {k.decode("latin-1").lower(): v.decode("latin-1") for k, v in scope["headers"]}
        nombres = [k for k, _ in scope["headers"]]
        if any(nombres.count(n) > 1 for n in (b"origin", b"authorization", b"host")):
            return await self._corto(send, 400, b'{"error":"cabecera repetida"}', b"application/json")
        if h.get("host", "").lower() not in HOSTS_OK:
            return await self._corto(send, 421, b"host")
        origen = h.get("origin")
        negocio = None                       # el origen de Business que hizo el pedido (o None)
        if origen is not None:
            if origen in ORIGENES_PROPIOS:
                pass                         # la pagina propia del motor (modo depuracion): sigue con el token local
            elif origen in origenes_negocio():
                negocio = origen
            else:
                return await self._corto(send, 403, b'{"error":"origen"}', b"application/json")
        es_api = scope["path"].startswith("/api/") or scope["path"] == "/api"
        extra = self._cors(negocio) if negocio else []
        if es_api and negocio and scope["method"] == "OPTIONS":
            return await self._preflight(send, h, negocio)
        if es_api and "," in h.get("range", ""):        # one range per request: a multi-range answer is a cheap way to make the engine re-read a huge file
            return await self._corto(send, 416, b'{"error":"range"}', b"application/json", extra)
        if es_api and scope["path"] not in RUTAS_PUBLICAS:
            if negocio:
                claims = self._autenticar_negocio(scope, h, negocio)
                if not claims:
                    return await self._corto(send, 401, b'{"error":"llave"}', b"application/json", extra)
                scope["studio_negocio"] = claims
            else:
                a = h.get("authorization", "")
                tok = a[7:].strip() if a[:7].lower() == "bearer " else ""
                if not SH.token_ok(tok, TOKEN):
                    return await self._corto(send, 401, b'{"error":"llave"}', b"application/json")
        if scope["path"] in RUTAS_PUBLICAS and scope["method"] not in ("GET", "HEAD"):
            return await self._corto(send, 405, b'{"error":"metodo"}', b"application/json", extra)
        if not es_api and not scope["path"].startswith("/fuentes/") and not SH.serve_ui(SH.load_config()):
            # a paired computer is used from Business's screens: its own page is off unless serve_ui is true (S-049)
            return await self._corto(send, 404, b"no")

        async def con_cabeceras(m):
            if m["type"] == "http.response.start":
                ya = {k.lower() for k, _ in m.get("headers", [])}
                m = {**m, "headers": list(m.get("headers", [])) + [x for x in CABECERAS_SEG + extra + ([(b"vary", b"Origin")] if es_api and not negocio else []) if x[0] not in ya]}
            await send(m)
        await self.app(scope, receive, con_cabeceras)

    def _autenticar_negocio(self, scope, h, origen):
        """token firmado de Business -> claims, o None. Falla cerrado: sin llaves, sin device_id o con cualquier duda, None."""
        a = h.get("authorization", "")
        tok = a[7:].strip() if a[:7].lower() == "bearer " else ""
        cfg = config_viva()
        try:
            c = business_token.verify(tok, keys=cfg["llaves"], device_id=cfg["device_id"], issuers=cfg["origenes"])
            huella_pedido = "|".join((scope["method"], scope["path"], scope.get("query_string", b"").decode("latin-1"),
                                      h.get("x-upload-offset", ""), h.get("content-length", "")))
            business_token.check_replay(_REPLAY, c, scope["method"], huella_pedido)
        except business_token.TokenError:
            return None
        return c

    @staticmethod
    def _cors(origen):
        return [(b"access-control-allow-origin", origen.encode("latin-1")), (b"vary", b"Origin"),
                (b"access-control-expose-headers", b"Content-Disposition, Content-Range, Accept-Ranges"),
                (b"access-control-allow-private-network", b"true")]

    async def _preflight(self, send, h, origen):
        met = h.get("access-control-request-method", "").upper()
        pedidos = [x.strip().lower() for x in h.get("access-control-request-headers", "").split(",") if x.strip()]
        if met not in origenes.METHODS or any(x not in origenes.HEADERS for x in pedidos):
            return await self._corto(send, 403, b'{"error":"preflight"}', b"application/json", self._cors(origen))
        cab = self._cors(origen) + [(b"access-control-allow-methods", ", ".join(origenes.METHODS).encode()),
                                    (b"access-control-allow-headers", b"Authorization, Content-Type, X-Upload-Offset, Range"),
                                    (b"access-control-max-age", b"600")]
        await send({"type": "http.response.start", "status": 204, "headers": cab + CABECERAS_SEG})
        await send({"type": "http.response.body", "body": b""})

    @staticmethod
    async def _corto(send, status, body, tipo=b"text/plain", extra=()):
        await send({"type": "http.response.start", "status": status,
                    "headers": [(b"content-type", tipo), (b"content-length", str(len(body)).encode())] + list(extra) + CABECERAS_SEG})
        await send({"type": "http.response.body", "body": body})


app = Guardia(app)


def main():
    reencolar()
    threading.Thread(target=obrero, daemon=True).start()
    threading.Thread(target=subidas.bucle_limpieza, daemon=True).start()     # drops upload sessions nobody finished
    emparejar.start_watcher()      # revocation + key rotation check: at start and every 10 minutes
    print(f"Studio MCE escuchando en http://{BIND}:{PUERTO}  (solo esta compu). Token en: {SH.TOKEN_FILE}", flush=True)
    uvicorn.run(app, host=BIND, port=PUERTO, log_level="warning")


if __name__ == "__main__":
    main()

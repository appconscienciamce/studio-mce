"""Resumable chunked uploads, browser -> engine (2026-12-24, slice S4).

A Business page cannot send a multi-GB video in one request and cannot start over after a dropped connection, so it uploads in
parts of at most 16 MB into a session. Routes (all need the signed Business token or the local token, see docs/LOCAL_MODE.md §14):

    POST   /api/subidas                  create    {kind, filename, size, sha256, params?}   -> 201 {id, offset, size, parte_max, vence}
    PUT    /api/subidas/{id}             one part  X-Upload-Offset: <bytes already stored>, Content-Length <= 16 MB, raw body
    GET    /api/subidas/{id}             where to resume: {offset, size, ...}
    POST   /api/subidas/{id}/terminar    finish    {sha256?} -> hands the file to the same job creation as the one-request upload
    DELETE /api/subidas/{id}             abort

Every mutating request needs its own signed token (the replay fingerprint is method + path + query + X-Upload-Offset + Content-Length).
Sessions belong to the data owner (`local` or `w-<workspace>`): another owner's id is a 404. Partial files live in
STUDIO_HOME/subidas/<owner>/, a folder nothing serves. A session nobody touched for 24 h is deleted.
Module wiring: servidor.py sets `S` to itself (same pattern as clips_largos.py).
"""
import asyncio, hashlib, json, os, pathlib, re, secrets, shutil, subprocess, time

from starlette.responses import JSONResponse

S = None                                   # the servidor module
PARTE_MAX = 16 * 1024 ** 2                 # most bytes accepted in one PUT
VENCE = 24 * 3600                          # seconds without activity before a session is dropped
MARGEN = 2 * 1024 ** 3                     # free disk that must remain after the declared size is reserved
MARGEN_PARTE = 256 * 1024 ** 2             # the same, checked on every part
MAX_ACTIVAS = 8                            # open sessions per owner
KINDS = ("video", "clips", "music", "resource")
ID = re.compile(r"[a-f0-9]{16}")
OFFSET = re.compile(r"[0-9]{1,15}")
SHA = re.compile(r"[a-f0-9]{64}")
OWNER = re.compile(r"[a-z0-9-]{1,70}")     # `local` or `w-<workspace>`: also a safe folder name
# the options each kind accepts (the same ones the one-request upload took as a query string)
PARAMS = {"video": ("formato", "titulo", "cta", "revisar", "audio", "indicaciones", "sin_corte", "recursos", "transcripcion",
                    "musica", "vol_musica", "subs"),
          "clips": ("cuantos", "largo", "tema"), "music": (), "resource": ("album",)}
MIN_BYTES = {"video": 10000, "clips": 10000, "music": 2000, "resource": 2000}
_ocupadas = set()                          # ids with a PUT or a finish in flight (one event loop thread: no lock needed)
_ultima_limpieza = [0.0]


def _raiz():
    d = S.BASE / "subidas"
    d.mkdir(parents=True, exist_ok=True)
    return d


def _libre():
    """free bytes where the parts are stored (a function so tests can fake a full disk)"""
    return shutil.disk_usage(_raiz()).free


def _err(code, status, mensaje, **extra):
    return JSONResponse({"error": code, "mensaje": mensaje, **extra}, status)


def _ext_ok(kind, ext):
    if kind == "video":
        return ext in S.EXT_REEL
    if kind == "clips":
        return ext in S._cl.EXT_LARGO
    if kind == "music":
        return ext in S.EXT_MUSICA
    return ext in S._rec.FOTOS or ext in S._rec.VIDEOS


def _tope(kind, ext):
    if kind == "video":
        return S.MAX_BYTES
    if kind == "clips":
        return S._cl.MAX_BYTES
    if kind == "music":
        return 60 * 1024 ** 2
    return S._rec.MAX_FOTO if ext in S._rec.FOTOS else S._rec.MAX_VIDEO


# ---------- storage ----------
def _dir(dueno):
    if not OWNER.fullmatch(dueno or ""):
        raise ValueError("owner")
    return _raiz() / dueno


def _meta(dueno, uid):
    return _dir(dueno) / (uid + ".json")


def _parte(dueno, uid):
    return _dir(dueno) / (uid + ".parte")


def _leer(dueno, uid):
    if not ID.fullmatch(uid or ""):
        return None
    try:
        m = json.loads(_meta(dueno, uid).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    return m if isinstance(m, dict) and m.get("id") == uid else None


def _guardar(dueno, m):
    f = _meta(dueno, m["id"])
    tmp = f.with_suffix(".tmp")
    tmp.write_text(json.dumps(m, ensure_ascii=False), encoding="utf-8")
    tmp.replace(f)


def _offset(dueno, uid):
    try:
        return _parte(dueno, uid).stat().st_size
    except OSError:
        return 0


def _borrar(dueno, uid):
    for f in (_parte(dueno, uid), _meta(dueno, uid)):
        f.unlink(missing_ok=True)


def _todas():
    """every open session of every owner -> [(owner, meta)]"""
    out = []
    for od in _raiz().iterdir():
        if od.is_dir() and OWNER.fullmatch(od.name):
            for f in od.glob("*.json"):
                m = _leer(od.name, f.stem)
                if m:
                    out.append((od.name, m))
    return out


def reservado():
    """bytes the open sessions still have to write: they count against the free disk so two sessions cannot both promise the same space"""
    return sum(max(0, int(m["size"]) - _offset(o, m["id"])) for o, m in _todas() if not m.get("hecho"))


def hay_espacio(total):
    return _libre() - reservado() >= total + MARGEN


def _vence(t):
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(t + VENCE))


def _actividad(dueno, uid):
    t = 0.0
    for f in (_parte(dueno, uid), _meta(dueno, uid)):
        try:
            t = max(t, f.stat().st_mtime)
        except OSError:
            pass
    return t


def limpiar_vencidas(ahora=None):
    """delete sessions (and orphan partial files) with no activity for VENCE seconds -> how many sessions were removed"""
    ahora = time.time() if ahora is None else ahora
    n = 0
    for od in _raiz().iterdir():
        if not (od.is_dir() and OWNER.fullmatch(od.name)):
            continue
        ids = {f.name.split(".")[0] for f in od.iterdir() if f.suffix in (".json", ".parte", ".tmp")}
        for uid in ids:
            if ID.fullmatch(uid) and uid not in _ocupadas and ahora - _actividad(od.name, uid) > VENCE:
                _borrar(od.name, uid)
                _meta(od.name, uid).with_suffix(".tmp").unlink(missing_ok=True)
                n += 1
    return n


def bucle_limpieza():
    while True:
        try:
            limpiar_vencidas()
        except Exception:
            pass
        time.sleep(1800)


def _publica(dueno, m):
    off = m["size"] if m.get("hecho") else _offset(dueno, m["id"])
    out = {"id": m["id"], "kind": m["kind"], "nombre": m["nombre"], "size": m["size"], "offset": off, "parte_max": PARTE_MAX,
           "terminada": bool(m.get("hecho")), "vence": _vence(_actividad(dueno, m["id"]) or time.time())}
    if m.get("hecho"):
        out["resultado"] = m["hecho"]
    return out


# ---------- routes ----------
async def crear(req):
    k, v = S.exigir(req)
    if not v:
        return JSONResponse({"error": "llave"}, 401)
    h = S.huella(k)
    try:
        q = await req.json()
    except Exception:
        q = None
    if not isinstance(q, dict):
        return _err("datos", 400, "El pedido no es válido.")
    kind = q.get("kind")
    if kind not in KINDS:
        return _err("kind", 400, "Tipo de subida desconocido.")
    nombre = os.path.basename(str(q.get("filename") or "").replace("\\", "/")).strip()
    nombre = "".join(c for c in nombre if c.isprintable())[:120]
    ext = os.path.splitext(nombre)[1].lower()
    if not nombre or not _ext_ok(kind, ext):
        return _err("extension", 400, "Ese tipo de archivo no se puede subir acá.")
    size = q.get("size")
    if not isinstance(size, int) or isinstance(size, bool) or size < MIN_BYTES[kind]:
        return _err("size", 400, "El archivo está vacío o el tamaño no es válido.")
    if size > _tope(kind, ext):
        return _err("tope", 413, f"El archivo pesa más de {_tope(kind, ext) // 1024 ** 2} MB.", max_bytes=_tope(kind, ext))
    sha = q.get("sha256")
    if not (isinstance(sha, str) and SHA.fullmatch(sha.lower())):
        return _err("sha256", 400, "Falta la huella sha256 del archivo (64 caracteres hexadecimales).")
    params = {}
    crudos = q.get("params", {}) if q.get("params") is not None else {}
    if not isinstance(crudos, dict) or len(crudos) > 30:
        return _err("params", 400, "Las opciones no son válidas.")
    for a, b in crudos.items():
        if a not in PARAMS[kind]:
            return _err("params", 400, f"Opción desconocida: {str(a)[:40]}")
        b = json.dumps(b, ensure_ascii=False) if isinstance(b, (dict, list)) else ("1" if b is True else "0" if b is False else str(b))
        if len(b) > 4000:
            return _err("params", 400, "Una opción es demasiado larga.")
        params[a] = b
    if kind == "video" and params.get("formato", "basica") not in S.formatos_de(v):
        return _err("formato", 400, "Ese estilo no existe.")
    if kind == "video" and (falta := S.faltan_fotos(k, params.get("formato", "basica"), params.get("recursos"))):
        return _err("fotos", 400, falta)
    if kind == "video":
        params.setdefault("formato", "basica")
    ahora = time.time()
    if ahora - _ultima_limpieza[0] > 600:
        _ultima_limpieza[0] = ahora
        limpiar_vencidas(ahora)
    d = _dir(h); d.mkdir(parents=True, exist_ok=True)
    abiertas = [m for o, m in _todas() if o == h and not m.get("hecho")]
    if len(abiertas) >= MAX_ACTIVAS:
        return _err("demasiadas", 429, "Hay demasiadas subidas sin terminar. Terminá o cancelá alguna.")
    if not hay_espacio(size):
        return _err("disco", 507, "No hay espacio suficiente en esta computadora para ese archivo. Liberá lugar y probá de nuevo.",
                    libre_bytes=max(0, _libre() - reservado()), necesario_bytes=size + MARGEN)
    uid = secrets.token_hex(8)
    m = {"id": uid, "kind": kind, "nombre": nombre, "ext": ext, "size": size, "sha256": sha.lower(),
         "params": params, "creado": int(ahora)}
    _parte(h, uid).write_bytes(b"")
    _guardar(h, m)
    return JSONResponse(_publica(h, m), 201)


async def una(req):
    k, v = S.exigir(req)
    if not v:
        return JSONResponse({"error": "llave"}, 401)
    h = S.huella(k); uid = req.path_params["uid"]
    m = _leer(h, uid)
    if not m:
        return _err("no", 404, "No encontré esa subida (puede que haya vencido).")
    if req.method == "GET":
        return JSONResponse(_publica(h, m))
    if req.method == "DELETE":
        if uid in _ocupadas:
            return _err("ocupada", 409, "La subida está en curso. Probá de nuevo en un momento.")
        _borrar(h, uid)
        return JSONResponse({"ok": True})
    return await _poner(req, h, m)


async def _poner(req, h, m):
    """PUT: one part, written at exactly the offset the engine already holds"""
    uid = m["id"]
    if m.get("hecho"):
        return _err("terminada", 409, "Esta subida ya terminó.", offset=m["size"])
    if uid in _ocupadas:
        return _err("ocupada", 409, "Ya hay una parte en camino para esta subida.", offset=_offset(h, uid))
    pedido = req.headers.get("x-upload-offset", "")
    if not OFFSET.fullmatch(pedido):
        return _err("offset", 400, "Falta X-Upload-Offset.", offset=_offset(h, uid))
    cl = req.headers.get("content-length", "")
    if not OFFSET.fullmatch(cl):
        return _err("largo", 411, "Falta Content-Length.")
    pedido, cl = int(pedido), int(cl)
    actual = _offset(h, uid)
    if pedido != actual:
        return _err("offset", 409, "La parte no empieza donde quedó la subida.", offset=actual)
    if cl == 0:
        return _err("vacia", 400, "La parte llegó vacía.", offset=actual)
    if cl > PARTE_MAX:
        return _err("parte", 413, "La parte pesa más de 16 MB.", offset=actual, parte_max=PARTE_MAX)
    if actual + cl > m["size"]:
        return _err("excede", 413, "La parte se pasa del tamaño declarado.", offset=actual)
    if _libre() < cl + MARGEN_PARTE:
        return _err("disco", 507, "Se quedó sin espacio la computadora.", offset=actual)
    _ocupadas.add(uid)
    try:
        n = 0
        fd = os.open(_parte(h, uid), os.O_RDWR | os.O_CREAT | getattr(os, "O_BINARY", 0))     # create-safe: never fails on a part that is not there yet
        with os.fdopen(fd, "r+b") as f:
            f.seek(actual)
            try:
                async for trozo in req.stream():
                    n += len(trozo)
                    if n > cl:                         # more bytes than the header promised
                        raise ValueError("de-mas")
                    await asyncio.to_thread(f.write, trozo)
                if n != cl:
                    raise ValueError("incompleta")
                f.flush()
            except ValueError:
                f.truncate(actual)
                return _err("parte", 400, "La parte no llegó completa. Reintentá desde el offset.", offset=actual)
            except OSError:
                f.truncate(actual)
                return _err("disco", 507, "No se pudo escribir en el disco de la computadora.", offset=actual)
            except BaseException:
                f.truncate(actual)                     # client gone or server stopping: leave the file as it was before this part
                raise
    finally:
        _ocupadas.discard(uid)
    return JSONResponse({"offset": actual + n, "size": m["size"], "completa": actual + n == m["size"]})


def _sha256(ruta):
    h = hashlib.sha256()
    with open(ruta, "rb") as f:
        while (b := f.read(1024 * 1024)):
            h.update(b)
    return h.hexdigest()


def _mover(origen, destino):
    destino.parent.mkdir(parents=True, exist_ok=True)
    try:
        os.replace(origen, destino)
    except OSError:
        shutil.move(str(origen), str(destino))


FORMATOS_OK = {"video": {"mov", "mp4", "matroska", "webm"}, "clips": {"mov", "mp4", "matroska", "webm"},
               "music": {"mp3", "wav", "mov", "mp4", "ogg", "flac", "aac"}}


def sondear(ruta, kind, ext):
    """ffprobe the finished file (file protocol only) and check the container really is what the kind allows -> None if fine, else an error code.
    A playlist or script renamed to .mp4 is a different format for ffmpeg (hls, concat...) and is refused here, before any other tool opens it."""
    permitidos = FORMATOS_OK.get(kind)
    if kind == "resource":
        if ext in S._rec.FOTOS:
            return None                                # photos are decoded by Pillow, never by ffmpeg's demuxers
        permitidos = FORMATOS_OK["video"]
    try:
        r = subprocess.run(["ffprobe", "-v", "error", "-protocol_whitelist", "file", "-show_entries", "format=format_name", "-of", "json",
                            str(ruta)], capture_output=True, text=True, timeout=60)
        nombres = set(str(json.loads(r.stdout)["format"]["format_name"]).split(","))
    except FileNotFoundError:
        return "ffprobe"
    except Exception:
        return "formato"
    return None if nombres & permitidos else "formato"


async def terminar(req):
    k, v = S.exigir(req)
    if not v:
        return JSONResponse({"error": "llave"}, 401)
    h = S.huella(k); uid = req.path_params["uid"]
    m = _leer(h, uid)
    if not m:
        return _err("no", 404, "No encontré esa subida (puede que haya vencido).")
    if m.get("hecho"):                                  # a retry after a lost answer: same result, nothing is created twice
        return JSONResponse(_publica(h, m))
    if uid in _ocupadas:
        return _err("ocupada", 409, "La subida está en curso.", offset=_offset(h, uid))
    _ocupadas.add(uid)                                  # no await between the check above and this line: two finishes cannot both pass
    try:
        try:
            cuerpo = await req.json() if (req.headers.get("content-length") or "0") not in ("", "0") else {}
        except Exception:
            cuerpo = None
        if not isinstance(cuerpo, dict):
            return _err("datos", 400, "El pedido no es válido.")
        sha = cuerpo.get("sha256")
        if sha is not None and not (isinstance(sha, str) and sha.lower() == m["sha256"]):
            return _err("sha256", 400, "La huella no coincide con la que se indicó al crear la subida.")
        actual = _offset(h, uid)
        if actual != m["size"]:
            return _err("tamano", 409, "Todavía faltan partes: el archivo no está completo.", offset=actual, size=m["size"])
        if await asyncio.to_thread(_sha256, _parte(h, uid)) != m["sha256"]:
            _borrar(h, uid)                             # corrupt in transit: the person starts over with a new session
            return _err("sha256", 422, "El archivo llegó dañado. Volvé a subirlo.")
        malo = await asyncio.to_thread(sondear, _parte(h, uid), m["kind"], m["ext"])
        if malo:
            _borrar(h, uid)
            return _err(malo, 503 if malo == "ffprobe" else 422,
                        "Falta ffmpeg en esta computadora." if malo == "ffprobe" else "El archivo no es un video o audio válido de ese tipo.")
        try:
            res = await asyncio.to_thread(_entregar, k, v, h, m)
        except _Rechazo as e:
            _borrar(h, uid)
            return _err(e.code, e.status, e.mensaje)
        except Exception:
            # _entregar put the file back where it was: the session is still complete and the page can ask to finish again
            if not _parte(h, uid).exists():
                _borrar(h, uid)
                return _err("entrega", 500, "No se pudo crear el trabajo. Volvé a subir el archivo.")
            return _err("entrega", 500, "No se pudo crear el trabajo. Probá terminar de nuevo.", offset=m["size"], size=m["size"])
        m["hecho"] = res
        try:
            _guardar(h, m)
        except OSError:
            _borrar(h, uid)                             # the job exists; without the record a retry would only be a 404
            return JSONResponse({"id": uid, "kind": m["kind"], "nombre": m["nombre"], "size": m["size"], "offset": m["size"],
                                 "parte_max": PARTE_MAX, "terminada": True, "resultado": res})
        _parte(h, uid).unlink(missing_ok=True)
        return JSONResponse(_publica(h, m))
    finally:
        _ocupadas.discard(uid)


class _Rechazo(Exception):
    def __init__(self, code, status, mensaje):
        self.code, self.status, self.mensaje = code, status, mensaje


def _entregar(k, v, h, m):
    """hand the finished file to the same code the one-request upload uses -> the public result.
    Runs in a thread. If anything fails after the file was moved, it is moved back so the session stays complete (or is dropped by the caller)."""
    parte = _parte(h, m["id"]); p = m["params"]; n = m["size"]; nombre = m["nombre"]; ext = m["ext"]
    destino = [None]; carpeta = [None]
    try:
        if m["kind"] in ("video", "clips"):
            import datetime
            tid = datetime.datetime.now().strftime("%m%d-%H%M%S-") + secrets.token_hex(3)
            d = S.TRAB / tid; d.mkdir(parents=True); carpeta[0] = d
            if m["kind"] == "video":
                destino[0] = d / ("crudo.mov" if ext == ".mov" else "crudo.mp4")
                _mover(parte, destino[0])
                t = S.crear_reel(k, v, p, nombre[:80], p.get("formato", "basica"), tid, n)
            else:
                destino[0] = d / ("crudo" + (ext if ext in (".mov", ".mkv", ".webm") else ".mp4"))
                _mover(parte, destino[0])
                t = S._cl.crear(k, v, p, nombre[:80], tid, n)
            return S.publico(t)
        if m["kind"] == "music":
            mid = secrets.token_hex(6); c = S.MUSICA / h; c.mkdir(parents=True, exist_ok=True)
            destino[0] = c / (mid + ext)
            _mover(parte, destino[0])
            (c / (mid + ".nombre")).write_text(nombre, encoding="utf-8")
            return {"ok": True, "id": mid, "nombre": nombre}
        album = S._rec.limpiar_album(p.get("album"))
        rid, dest, tipo, err = S.BIBLIO.nuevo(h, nombre, album)
        if err:
            raise _Rechazo("biblioteca", 400, err)
        destino[0] = dest
        _mover(parte, dest)
        it = S.BIBLIO.registrar(h, rid, nombre, album, tipo, dest)
        return {c: it.get(c) for c in ("id", "tipo", "nombre", "album", "estado")}
    except BaseException:
        if destino[0] is not None and destino[0].exists() and not parte.exists():
            try:
                _mover(destino[0], parte)
            except Exception:
                pass
        if carpeta[0] is not None:
            shutil.rmtree(carpeta[0], ignore_errors=True)
        raise

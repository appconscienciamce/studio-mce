"""Pairing of this computer with MCE Business (the `studio-mce pair | unpair | status` commands) and the background check
that keeps the pairing honest.

    python emparejar.py pair XXXXX-XXXXX [--business https://...] [--name "Mi compu"]
    python emparejar.py unpair
    python emparejar.py status [--check]

Flow (docs/LOCAL_MODE.md, section 13):
  pair    POST {business}/api/studio/local/pair  {code, device_name, os, engine_version, api_version, port}
          -> {device_id, device_token (std_...), business_origin, signing_keys:[{kid, ed25519_public}]}
          Saved to STUDIO_HOME/config.json (owner-only file). The token is never printed or logged.
  check   GET  {business}/api/studio/local/device  (Bearer token) at start and every 10 minutes:
            200 -> still connected (then the signing keys are refreshed from GET .../keys, which follows a rotation)
            401 -> revoked, unknown or the owner lost access: the token, device id and keys are deleted (unpaired)
            404 / 503 / 5xx / no network -> nothing changes (transient), logged without secrets
  unpair  deletes the token, device id and keys here. Business has no revoke route for a device token: to cut a computer
          off for good, revoke it from the Studio > Computadora screen in Business.

Standard library only (the engine's own modules import this too). The token only ever travels to the paired https address.
"""
import argparse
import json
import os
import platform
import re
import socket
import sys
import threading
import urllib.error
import urllib.parse
import urllib.request

import origenes
import studio_home as SH

PATH_PAIR = "/api/studio/local/pair"
PATH_KEYS = "/api/studio/local/keys"
PATH_DEVICE = "/api/studio/local/device"
CHECK_EVERY = 600          # seconds
TIMEOUT = 15               # seconds per request
MAX_RESPONSE = 64 * 1024   # bytes: a pairing answer is a few hundred
MAX_KEYS = 8
_CODE_ALPHABET = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"   # same as Business: no look-alike letters
_ID = re.compile(r"[A-Za-z0-9_-]{1,64}")
_TOKEN = re.compile(r"std_[A-Za-z0-9_-]{20,160}")
_KID = re.compile(r"[A-Za-z0-9_.-]{1,64}")
_B64 = re.compile(r"[A-Za-z0-9_-]{43}")               # 32 bytes, base64url without padding
_LOCAL_HOSTS = ("localhost", "127.0.0.1", "::1")
_LOCK = threading.Lock()


class PairError(RuntimeError):
    """Something the person can act on; the message is safe to show."""


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    """A redirect could carry the Authorization header somewhere else: never follow one."""
    def redirect_request(self, *a, **k):
        return None


_OPENER = urllib.request.build_opener(_NoRedirect)


def log(msg):
    """One line, static text and numbers only. Never pass a token, a code or a response body here."""
    print(f"[emparejado] {msg}", flush=True)


# ---------- validation ----------
def normalize_code(raw):
    """what the person typed -> the 10 canonical characters, or None. Case, spaces and dashes do not matter."""
    if not isinstance(raw, str):
        return None
    code = re.sub(r"[\s-]", "", raw).upper()
    return code if len(code) == 10 and all(c in _CODE_ALPHABET for c in code) else None


def business_base(url, dev=False):
    """a Business address -> its origin (scheme://host[:port], no path). https only; http only for this computer and only with dev."""
    u = urllib.parse.urlsplit(str(url or "").strip())
    try:
        port = u.port
    except ValueError:
        port = None
        u = urllib.parse.urlsplit("")
    local = u.hostname in _LOCAL_HOSTS
    if not u.hostname or u.username or u.password or u.query or u.fragment or u.path not in ("", "/"):
        raise PairError("La dirección de Business no es válida. Tiene que ser solo el sitio, por ejemplo " + origenes.DEFAULT_ORIGIN)
    if not (u.scheme == "https" or (u.scheme == "http" and local and dev)):
        raise PairError("La dirección de Business tiene que empezar con https:// (http:// solo en esta compu y con --dev).")
    host = f"[{u.hostname}]" if ":" in u.hostname else u.hostname
    return f"{u.scheme}://{host}" + (f":{port}" if port else "")


def clean_keys(raw):
    """[{kid, ed25519_public}] from Business -> a list with only well-formed entries (kid + 32-byte key), or []"""
    out, seen = [], set()
    for e in raw[:MAX_KEYS] if isinstance(raw, list) else []:
        if not isinstance(e, dict):
            continue
        kid, pub = e.get("kid"), e.get("ed25519_public")
        if isinstance(kid, str) and _KID.fullmatch(kid) and isinstance(pub, str) and _B64.fullmatch(pub) and kid not in seen:
            seen.add(kid)
            out.append({"kid": kid, "ed25519_public": pub})
    return out


def _origin_matches(declared, base):
    """the origin Business says it is must be the address we talked to: an answer cannot move our trust elsewhere"""
    return isinstance(declared, str) and declared.strip().lower().rstrip("/") == base.lower()


# ---------- http ----------
def _request(method, url, *, body=None, token=None):
    """-> (status, parsed JSON or None). Raises OSError-family only for network failures (callers decide)."""
    headers = {"Accept": "application/json"}
    data = None
    if body is not None:
        data = json.dumps(body).encode("utf-8")
        headers["Content-Type"] = "application/json"
    if token:
        headers["Authorization"] = "Bearer " + token
    req = urllib.request.Request(url, method=method, data=data, headers=headers)
    try:
        with _OPENER.open(req, timeout=TIMEOUT) as r:
            status, raw = r.status, r.read(MAX_RESPONSE + 1)
    except urllib.error.HTTPError as e:
        status, raw = e.code, e.read(MAX_RESPONSE + 1)
    if len(raw) > MAX_RESPONSE:
        return status, None
    try:
        parsed = json.loads(raw.decode("utf-8")) if raw else None
    except (ValueError, UnicodeDecodeError):
        parsed = None
    return status, parsed


# ---------- pair ----------
def _device_name(name):
    base = name if name is not None else socket.gethostname()
    cleaned = re.sub(r"[^\w .-]", "", str(base), flags=re.UNICODE).strip()[:80]
    return cleaned or "Studio MCE"


def _os_name():
    return {"Windows": "Windows", "Darwin": "macOS", "Linux": "Linux"}.get(platform.system(), "Otro")


def _engine_port(cfg):
    try:
        return int(os.environ.get("STUDIO_PORT") or cfg.get("port") or 8800)
    except ValueError:
        return int(cfg.get("port") or 8800)


def pair(code, business_url=None, *, dev=False, name=None):
    """Trade a one-time code for this computer's device token and save the pairing. Returns {device_id, business_url}."""
    norm = normalize_code(code)
    if not norm:
        raise PairError("El código no es válido: son 10 letras y números, por ejemplo ABCDE-23456.")
    cfg = SH.load_config()
    base = business_base(business_url or origenes.DEFAULT_ORIGIN, dev)
    payload = {"code": norm, "device_name": _device_name(name), "os": _os_name(), "engine_version": SH.ENGINE_VERSION,
               "api_version": SH.API_VERSION, "port": _engine_port(cfg)}
    try:
        status, data = _request("POST", base + PATH_PAIR, body=payload)
    except (urllib.error.URLError, TimeoutError, OSError):
        raise PairError("No pude hablar con Business (sin conexión o tardó demasiado). Probá de nuevo.") from None
    if status == 404:
        raise PairError("Studio todavía no está habilitado en Business. Pedile a quien administra que lo active.")
    if status == 503:
        raise PairError("Business no tiene Studio disponible en este momento. Probá de nuevo en unos minutos.")
    if status == 429:
        raise PairError("Hubo demasiados intentos. Esperá unos minutos y pedí un código nuevo.")
    if status == 400:
        raise PairError("El código no sirve: está vencido, ya se usó o está mal escrito. Pedí uno nuevo en Business (dura 10 minutos).")
    if status != 200 or not isinstance(data, dict):
        raise PairError(f"Business no pudo emparejar esta compu (error {status}). Probá de nuevo más tarde.")
    device_id, token, origin = data.get("device_id"), data.get("device_token"), data.get("business_origin")
    keys = clean_keys(data.get("signing_keys"))
    if not (isinstance(device_id, str) and _ID.fullmatch(device_id) and isinstance(token, str) and _TOKEN.fullmatch(token) and keys):
        raise PairError("La respuesta de Business no tiene el formato esperado; no se guardó nada.")
    if not _origin_matches(origin, base):
        raise PairError("Business respondió con otra dirección distinta a la que usaste; no se guardó nada.")
    if base.startswith("https://") and not origenes.clean(base):
        raise PairError("La dirección de Business no es una dirección web válida; no se guardó nada.")
    with _LOCK:
        cfg = SH.load_config()
        cfg.update(business_url=base, device_id=device_id, device_token=token, business_public_keys=keys)
        if base.startswith("https://"):
            cfg.update(allowed_origins=[origenes.clean(base)], allow_dev_origin=False)
        else:   # local Business dev server (--dev): the single http origin the engine ever accepts
            cfg.update(allowed_origins=[], allow_dev_origin=(base == origenes.DEV_ORIGIN))
        SH.save_config(cfg)
    return {"device_id": device_id, "business_url": base}


# ---------- unpair / wipe ----------
def _wipe(only_if_token=None):
    """Forget the token, the device id and the keys. With `only_if_token`, only if that token is still the saved one
    (a check that started before a new pairing must not delete the new one). -> True when something was deleted."""
    with _LOCK:
        cfg = SH.load_config()
        if only_if_token is not None and cfg.get("device_token") != only_if_token:
            return False
        had = bool(cfg.get("device_token") or cfg.get("device_id") or cfg.get("business_public_keys"))
        cfg.update(business_url="", device_id="", device_token="", business_public_keys=[],
                   allowed_origins=[origenes.DEFAULT_ORIGIN], allow_dev_origin=False)
        if had:
            SH.save_config(cfg)
        return had


def unpair():
    return _wipe()


# ---------- status ----------
def status():
    cfg = SH.load_config()
    paired = bool(cfg.get("business_url") and cfg.get("device_token") and cfg.get("device_id"))
    return {"paired": paired, "business_url": cfg.get("business_url") or "", "device_id": cfg.get("device_id") or "",
            "keys": len(clean_keys(cfg.get("business_public_keys")))}


# ---------- background check ----------
def check_device():
    """One look at Business. -> 'unpaired' | 'active' | 'revoked' | 'unavailable'. Changes the config only on 'revoked' (wipe)
    and, when active, on a key rotation."""
    cfg = SH.load_config()
    token, url = str(cfg.get("device_token") or ""), str(cfg.get("business_url") or "")
    if not token or not url:
        return "unpaired"
    try:
        base = business_base(url, dev=True)      # http is only ever accepted for this computer itself
    except PairError:
        log("la dirección de Business guardada no es segura; no se consulta")
        return "unavailable"
    try:
        status_, _ = _request("GET", base + PATH_DEVICE, token=token)
    except (urllib.error.URLError, TimeoutError, OSError):
        log("sin conexión con Business; se reintenta más tarde")
        return "unavailable"
    if status_ == 401:
        if _wipe(only_if_token=token):
            log("Business ya no reconoce esta compu (revocada o sin acceso): se borró el emparejado")
        return "revoked"
    if status_ != 200:
        log(f"Business no pudo contestar ahora (código {status_}); se mantiene el emparejado")
        return "unavailable"
    refresh_keys(base, token)
    return "active"


def refresh_keys(base=None, token=None):
    """Follow a key rotation: replace the saved keys with Business's list. Never shrinks to nothing and never accepts
    an answer that claims another origin. -> True when the saved keys changed."""
    cfg = SH.load_config()
    base = base or cfg.get("business_url") or ""
    token = token or cfg.get("device_token") or ""
    if not base or not token:
        return False
    try:
        status_, data = _request("GET", base + PATH_KEYS)
    except (urllib.error.URLError, TimeoutError, OSError):
        log("no pude actualizar las llaves de Business; se reintenta más tarde")
        return False
    if status_ != 200 or not isinstance(data, dict):
        return False
    keys = clean_keys(data.get("signing_keys"))
    if not keys or not _origin_matches(data.get("business_origin"), base):
        return False
    with _LOCK:
        cfg = SH.load_config()
        if cfg.get("device_token") != token or clean_keys(cfg.get("business_public_keys")) == keys:
            return False
        cfg["business_public_keys"] = keys
        SH.save_config(cfg)
    log("llaves de Business actualizadas")
    return True


def watch(stop, interval=CHECK_EVERY):
    """loop for a daemon thread: check now, then every `interval` seconds, until `stop` (a threading.Event) is set"""
    while not stop.is_set():
        try:
            check_device()
        except Exception as e:   # the watcher must never die: log the kind of error only
            log(f"error inesperado en la revisión ({type(e).__name__})")
        stop.wait(interval)


def start_watcher():
    stop = threading.Event()
    threading.Thread(target=watch, args=(stop,), daemon=True, name="pairing-check").start()
    return stop


# ---------- command line ----------
def main(argv=None):
    ap = argparse.ArgumentParser(prog="studio-mce", description="Conectar esta compu con MCE Business")
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("pair", help="emparejar con el código que muestra Business")
    p.add_argument("code")
    p.add_argument("--business", default=None, help="dirección de Business (por defecto " + origenes.DEFAULT_ORIGIN + ")")
    p.add_argument("--name", default=None, help="nombre de esta compu (por defecto el de la máquina)")
    p.add_argument("--dev", action="store_true", help="permitir http://localhost (solo para desarrollar Business)")
    sub.add_parser("unpair", help="olvidar el emparejado en esta compu")
    s = sub.add_parser("status", help="ver si esta compu está emparejada")
    s.add_argument("--check", action="store_true", help="además preguntarle a Business")
    a = ap.parse_args(argv)
    try:
        if a.cmd == "pair":
            r = pair(a.code, a.business, dev=a.dev, name=a.name)
            print(f"Listo: esta compu quedó emparejada con {r['business_url']}.")
            print("Si el servidor de Studio está corriendo, ya toma el cambio solo.")
            return 0
        if a.cmd == "unpair":
            print("Se borró el emparejado de esta compu." if unpair() else "Esta compu no estaba emparejada.")
            print("Para cortar el acceso del todo, revocá la compu en Business (Studio > Computadora).")
            return 0
        st = status()
        remote = check_device() if a.check and st["paired"] else None
        if remote == "revoked":
            st = status()
        print("Emparejada con " + st["business_url"] if st["paired"] else "Sin emparejar. Pedí un código en Business (Studio > Computadora).")
        if st["paired"]:
            print(f"  compu: {st['device_id']}   llaves de Business: {st['keys']}")
            if remote:
                print({"active": "  Business: conectada", "unavailable": "  Business: no pude confirmarlo ahora",
                       "revoked": "  Business: ya no reconoce esta compu (se borró el emparejado)", "unpaired": ""}[remote])
        return 0
    except PairError as e:
        print("Error: " + str(e), file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())

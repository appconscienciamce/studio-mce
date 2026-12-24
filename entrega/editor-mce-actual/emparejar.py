"""Pairing of this computer with MCE Business (the `studio-mce pair | unpair | status` commands) and the background check
that keeps the pairing honest.

    python emparejar.py pair [XXXXX-XXXXX] [--name "Mi compu"]      (asks for the code when it is left out)
    python emparejar.py pair XXXXX-XXXXX --custom-business --business https://...   (another host: typed confirmation, interactive only)
    python emparejar.py unpair
    python emparejar.py status [--check]

Flow (docs/LOCAL_MODE.md, section 13):
  pair    POST {business}/api/studio/local/pair  {code, device_name, os, engine_version, api_version, port}
          -> {device_id, device_token (std_...), business_origin, signing_keys:[{kid, ed25519_public}]}
          Saved to STUDIO_HOME/config.json (owner-only file). The token is never printed or logged.
  check   GET  {business}/api/studio/local/device  (Bearer token) at start and every 10 minutes:
            200 -> still connected (then the signing keys are refreshed from GET .../keys, which follows a rotation)
            401 twice in a row, 60 s apart -> revoked, unknown or the owner lost access: the token, device id and keys are
            deleted (unpaired). One 401 alone changes nothing (a Business misconfiguration must not unpair everyone)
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
import time
import urllib.error
import urllib.parse
import urllib.request

import ai_provider
import origenes
import studio_home as SH

PATH_PAIR = "/api/studio/local/pair"
PATH_KEYS = "/api/studio/local/keys"
PATH_DEVICE = "/api/studio/local/device"
CHECK_EVERY = 600          # seconds
TIMEOUT = 15               # seconds: connect and each read
DEADLINE = 30              # seconds: the whole request, however slowly the server answers
CONFIRM_401_AFTER = 60     # seconds between the two 401s that unpair
MAX_RESPONSE = 64 * 1024   # bytes: a pairing answer is a few hundred
MAX_KEYS = 8
_CODE_ALPHABET = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"   # same as Business: no look-alike letters
_ID = re.compile(r"[A-Za-z0-9_-]{1,64}")
_TOKEN = re.compile(r"std_[A-Za-z0-9_-]{20,160}")
_KID = re.compile(r"[A-Za-z0-9_.-]{1,64}")
_B64 = re.compile(r"[A-Za-z0-9_-]{43}")               # 32 bytes, base64url without padding
_LOCAL_HOSTS = origenes.LOCAL_HOSTS
_clock = time.monotonic     # replaced in tests
_strike = {}                # token -> time of its first 401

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
    deadline = time.monotonic() + DEADLINE
    try:
        with _OPENER.open(req, timeout=TIMEOUT) as r:
            status, raw = r.status, ai_provider.read_limited(r, MAX_RESPONSE, deadline)
    except urllib.error.HTTPError as e:
        status, raw = e.code, ai_provider.read_limited(e, MAX_RESPONSE, deadline)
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


def pair(code, business_url=None, *, dev=False, name=None, custom=False, confirm=None):
    """Trade a one-time code for this computer's device token and save the pairing.
    Only the default Business origin is accepted unless `custom` is true AND `confirm(host)` returns True (the person
    typed the host back). Returns {device_id, business_url, replaced}."""
    norm = normalize_code(code)
    if not norm:
        raise PairError("El código no es válido: son 10 letras y números, por ejemplo ABCDE-23456.")
    cfg = SH.load_config()
    base = business_base(business_url or origenes.DEFAULT_ORIGIN, dev)
    if base.startswith("https://") and base != origenes.DEFAULT_ORIGIN:
        host = base[len("https://"):]
        if not custom:
            raise PairError(f"Solo se puede emparejar con {origenes.DEFAULT_ORIGIN}. Para usar otra dirección hace falta --custom-business.")
        if confirm is None or not confirm(host):
            raise PairError("No se confirmó la dirección de Business; no se hizo nada.")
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

    replaced = []

    def save(cfg):
        was = bool(cfg.get("device_token"))
        if not was:   # remember how the person had it, to give it back when this pairing is wiped
            cfg["pre_pair"] = {"allowed_origins": cfg.get("allowed_origins"), "allow_dev_origin": cfg.get("allow_dev_origin") is True}
        cfg.update(business_url=base, device_id=device_id, device_token=token, business_public_keys=keys,
                   custom_business=(base != origenes.DEFAULT_ORIGIN))
        if base.startswith("https://"):
            cfg.update(allowed_origins=[origenes.clean(base)], allow_dev_origin=False)      # iss must be this origin and no other
        else:       # a Business dev server on this computer (--dev)
            cfg.update(allowed_origins=[], allow_dev_origin=True)
        replaced.append(was)
        return True
    SH.update_config(save)
    return {"device_id": device_id, "business_url": base, "replaced": replaced[0]}


# ---------- unpair / wipe ----------
def _wipe(only_if_token=None):
    """Forget the token, the device id and the keys, and give back the origins the person had before pairing.
    With `only_if_token`, only if that token is still the saved one (a check that started before a new pairing must not
    delete the new one). -> True when something was deleted."""
    def go(cfg):
        if only_if_token is not None and cfg.get("device_token") != only_if_token:
            return False
        had = bool(cfg.get("device_token") or cfg.get("device_id") or cfg.get("business_public_keys"))
        pre = cfg.get("pre_pair") if isinstance(cfg.get("pre_pair"), dict) else {}
        prev = pre.get("allowed_origins")
        cfg.update(business_url="", device_id="", device_token="", business_public_keys=[], custom_business=False, pre_pair={},
                   allowed_origins=prev if isinstance(prev, list) else [origenes.DEFAULT_ORIGIN],
                   allow_dev_origin=pre.get("allow_dev_origin") is True)
        go.had = had
        return had
    go.had = False
    SH.update_config(go)
    return go.had


def unpair():
    _strike.clear()
    return _wipe()


# ---------- status ----------
def status():
    cfg = SH.load_config()
    base = origenes.trusted_business(cfg)
    paired = bool(base and cfg.get("device_token") and cfg.get("device_id"))
    return {"paired": paired, "business_url": base or "", "device_id": cfg.get("device_id") or "",
            "keys": len(clean_keys(cfg.get("business_public_keys"))), "custom": cfg.get("custom_business") is True,
            "home_warning": SH.home_outside_profile()}


# ---------- background check ----------
def check_device():
    """One look at Business. -> 'unpaired' | 'active' | 'suspect' | 'revoked' | 'unavailable'.
    A first 401 is only 'suspect' (nothing changes); a second 401 for the same token at least CONFIRM_401_AFTER seconds later
    is 'revoked' and wipes the pairing. A saved address that is not a trusted one counts as unpaired (nothing is sent)."""
    cfg = SH.load_config()
    token = str(cfg.get("device_token") or "")
    base = origenes.trusted_business(cfg)
    if not token or not cfg.get("business_url"):
        return "unpaired"
    if not base:
        log("la dirección de Business guardada no es de confianza; se trata como sin emparejar")
        return "unpaired"
    try:
        status_, _ = _request("GET", base + PATH_DEVICE, token=token)
    except (urllib.error.URLError, TimeoutError, OSError):
        log("sin conexión con Business; se reintenta más tarde")
        return "unavailable"
    if status_ == 401:
        now, first = _clock(), _strike.get(token)
        if first is not None and now - first >= CONFIRM_401_AFTER:
            _strike.clear()
            if _wipe(only_if_token=token):
                log("Business ya no reconoce esta compu (revocada o sin acceso): se borró el emparejado")
            return "revoked"
        if first is None:
            _strike.clear()
            _strike[token] = now
            log("Business no reconoció esta compu; se vuelve a comprobar en un minuto antes de desemparejar")
        return "suspect"
    _strike.clear()
    if status_ != 200:
        log(f"Business no pudo contestar ahora (código {status_}); se mantiene el emparejado")
        return "unavailable"
    refresh_keys(base, token)
    return "active"


def refresh_keys(base=None, token=None):
    """Follow a key rotation: replace the saved keys with Business's list. Never shrinks to nothing and never accepts
    an answer that claims another origin. -> True when the saved keys changed."""
    cfg = SH.load_config()
    base = base or origenes.trusted_business(cfg) or ""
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
    def go(cfg):
        if cfg.get("device_token") != token or clean_keys(cfg.get("business_public_keys")) == keys:
            return False
        cfg["business_public_keys"] = keys
        return True
    changed = SH.update_config(go)
    if changed:
        log("llaves de Business actualizadas")
    return changed


def watch(stop, interval=CHECK_EVERY):
    """loop for a daemon thread: check now, then every `interval` seconds, until `stop` (a threading.Event) is set"""
    while not stop.is_set():
        wait = interval
        try:
            if check_device() == "suspect":
                wait = CONFIRM_401_AFTER + 1      # look again soon; a second 401 is what unpairs
        except Exception as e:   # the watcher must never die: log the kind of error only
            log(f"error inesperado en la revisión ({type(e).__name__})")
        stop.wait(wait)


def start_watcher():
    stop = threading.Event()
    threading.Thread(target=watch, args=(stop,), daemon=True, name="pairing-check").start()
    return stop


# ---------- command line ----------
def _ask_host(host):
    """interactive confirmation for a non-default Business host: refused when nobody is at the keyboard"""
    if not sys.stdin.isatty():
        print("Para emparejar con otra dirección tiene que haber una persona en la terminal.", file=sys.stderr)
        return False
    print(f"Vas a mandar el acceso de esta compu a: {host}")
    print("Solo seguí si es la dirección de tu Business y la conocés. Si alguien te la pasó por un chat, no sigas.")
    return input("Escribí la dirección tal cual para confirmar: ").strip().lower() == host.lower()



def main(argv=None):
    ap = argparse.ArgumentParser(prog="studio-mce", description="Conectar esta compu con MCE Business")
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("pair", help="emparejar con el código que muestra Business")
    p.add_argument("code", nargs="?", default=None, help="si se omite, se pide por teclado")
    p.add_argument("--business", default=None, help="otra dirección de Business (solo con --custom-business; por defecto " + origenes.DEFAULT_ORIGIN + ")")
    p.add_argument("--custom-business", action="store_true", help="aceptar una dirección que no es la de producción (pide confirmación escrita)")
    p.add_argument("--name", default=None, help="nombre de esta compu (por defecto el de la máquina)")
    p.add_argument("--dev", action="store_true", help="permitir http://localhost (solo para desarrollar Business)")
    sub.add_parser("unpair", help="olvidar el emparejado en esta compu")
    s = sub.add_parser("status", help="ver si esta compu está emparejada")
    s.add_argument("--check", action="store_true", help="además preguntarle a Business")
    a = ap.parse_args(argv)
    try:
        if a.cmd == "pair":
            code = a.code
            if code is None:
                try:
                    code = input("Código de emparejado (XXXXX-XXXXX): ")
                except EOFError:
                    code = ""
            r = pair(code, a.business, dev=a.dev, name=a.name, custom=a.custom_business, confirm=_ask_host if a.custom_business else None)
            print(f"Listo: esta compu quedó emparejada con {r['business_url']}.")
            if r["replaced"]:
                print("Ojo: esta compu ya estaba emparejada. El emparejado anterior queda sin usar acá pero sigue vivo en Business:")
                print("revocá la compu vieja en Business (Studio > Computadora).")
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
        if st["home_warning"]:
            print("Aviso: la carpeta de Studio está fuera de tu perfil de usuario; otras cuentas de esta compu podrían leer el token.")
        print("Emparejada con " + st["business_url"] if st["paired"] else "Sin emparejar. Pedí un código en Business (Studio > Computadora).")
        if st["paired"]:
            print(f"  compu: {st['device_id']}   llaves de Business: {st['keys']}")
            if remote:
                print({"active": "  Business: conectada", "unavailable": "  Business: no pude confirmarlo ahora",
                       "suspect": "  Business: no reconoció esta compu; si se repite en un minuto se desempareja",
                       "revoked": "  Business: ya no reconoce esta compu (se borró el emparejado)", "unpaired": ""}[remote])
        return 0
    except PairError as e:
        print("Error: " + str(e), file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())

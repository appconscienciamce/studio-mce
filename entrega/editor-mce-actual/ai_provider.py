"""AI provider for the local editor: every text and vision call goes to MCE Business.

    POST {business_url}/api/studio/local/ai
    Authorization: Bearer {device token}      (std_...)
    X-Studio-Workspace: {workspace id}       (optional: which business the work is for)
    {"kind": "text" | "vision", "system": str, "messages": [...], "max_tokens": int, "images": [base64 jpeg, ...]}
    -> {"text": str}

`business_url` and `device_token` are read from STUDIO_HOME/config.json. They are written by the pairing step
(done from Claude), never from code or environment defaults. There is no third-party key path. The contract is
documented in docs/LOCAL_MODE.md.
"""
import json
import re
import urllib.error
import urllib.parse
import urllib.request

import studio_home as SH

PATH = "/api/studio/local/ai"
TIMEOUT = {"text": 180, "vision": 120}      # seconds
MAX_IMAGES = 8                            # per request
MAX_REQUEST = 4 * 1024 * 1024              # bytes of JSON body sent to Business (Vercel rejects bodies over ~4.5 MB)
MAX_RESPONSE = 4 * 1024 * 1024             # bytes: a plan or a one-line description is far smaller
NOT_PAIRED = "Conectá Studio con Business desde Claude"
_WSP = re.compile(r"[a-z0-9-]{1,64}")


class AIError(RuntimeError):
    """Something the person can act on; the message is safe to show."""


class NotPaired(AIError):
    pass


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    """Never follow a redirect: the Authorization header must only ever go to the paired Business address."""
    def redirect_request(self, *a, **k):
        return None


_OPENER = urllib.request.build_opener(_NoRedirect)


def _pairing():
    cfg = SH.load_config()
    url, tok = str(cfg.get("business_url") or "").strip().rstrip("/"), str(cfg.get("device_token") or "").strip()
    if not url or not tok:
        raise NotPaired(NOT_PAIRED)
    u = urllib.parse.urlsplit(url)
    local = u.hostname in ("localhost", "127.0.0.1", "::1")
    if u.scheme != "https" and not (u.scheme == "http" and local):      # the token never travels in clear text over the internet
        raise AIError("La dirección de Business guardada no es segura (tiene que empezar con https://). " + NOT_PAIRED)
    if not u.hostname or u.username or u.password or u.query or u.fragment:
        raise AIError("La dirección de Business guardada no es válida. " + NOT_PAIRED)
    return url + PATH, tok


def paired():
    try:
        _pairing()
        return True
    except AIError:
        return False


def ask(kind, system, messages, max_tokens, images=None, workspace=None):
    """One call to Business. Returns the text. Raises AIError with a clear message otherwise."""
    if kind not in ("text", "vision"):
        raise ValueError("kind must be 'text' or 'vision'")
    url, token = _pairing()
    if workspace is not None and not (isinstance(workspace, str) and _WSP.fullmatch(workspace)):
        raise AIError("El negocio indicado no es válido.")
    body = {"kind": kind, "system": system, "messages": messages, "max_tokens": int(max_tokens)}
    if images:
        if len(images) > MAX_IMAGES:
            raise AIError(f"Son demasiadas imágenes para una sola consulta (máximo {MAX_IMAGES}).")
        body["images"] = list(images)
    data = json.dumps(body).encode("utf-8")
    if len(data) > MAX_REQUEST:
        raise AIError("El pedido a la IA es demasiado grande (máximo 4 MB). Probá con menos fotos o con un texto más corto.")
    headers = {"Authorization": "Bearer " + token, "Content-Type": "application/json", "Accept": "application/json"}
    if workspace:
        headers["X-Studio-Workspace"] = workspace
    req = urllib.request.Request(url, method="POST", data=data, headers=headers)
    try:
        with _OPENER.open(req, timeout=TIMEOUT[kind]) as r:
            raw = r.read(MAX_RESPONSE + 1)
    except urllib.error.HTTPError as e:
        if e.code in (401, 403):
            raise AIError("Business no reconoce esta compu (el emparejado venció o se quitó). " + NOT_PAIRED) from None
        if e.code == 402:
            raise AIError("El negocio no tiene saldo de IA disponible en Business.") from None
        if e.code == 423:
            raise AIError("Para usar Studio hay que aceptar los términos en Business.") from None
        if e.code == 413:
            raise AIError("El pedido a la IA es demasiado grande (máximo 4 MB). Probá con menos fotos o con un texto más corto.") from None
        if e.code == 429:
            raise AIError("Business pidió esperar un momento (límite de uso). Probá de nuevo en unos minutos.") from None
        if 300 <= e.code < 400:
            raise AIError("Business respondió con una redirección: no se sigue por seguridad.") from None
        raise AIError(f"Business no pudo responder (error {e.code}).") from None
    except (urllib.error.URLError, TimeoutError, OSError):
        raise AIError("No pude hablar con Business (sin conexión o tardó demasiado). Probá de nuevo.") from None
    if len(raw) > MAX_RESPONSE:
        raise AIError("La respuesta de Business es demasiado grande.")
    try:
        text = json.loads(raw.decode("utf-8"))["text"]
    except (ValueError, KeyError, TypeError):
        raise AIError("La respuesta de Business no tiene el formato esperado.") from None
    if not isinstance(text, str):
        raise AIError("La respuesta de Business no tiene el formato esperado.")
    return text

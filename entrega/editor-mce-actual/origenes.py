"""Which web origins may talk to this engine from a browser (CORS allowlist). Pure functions, standard library only.

The allowlist comes from STUDIO_HOME/config.json (`allowed_origins`). The default is the production Business origin.
`http://localhost:3000` (a Business dev server) is accepted only when `allow_dev_origin` is true. Nothing else is ever
accepted: no wildcard, no `null`, no path, no credentials. A malformed entry in the config is dropped, never guessed.
"""
import re
import urllib.parse

DEFAULT_ORIGIN = "https://business.conscienciamce.com"
DEV_ORIGIN = "http://localhost:3000"
# scheme://host[:port], lowercase, https only (the dev origin is the single http exception and has its own flag)
_HTTPS = re.compile(r"https://[a-z0-9]([a-z0-9-]{0,61}[a-z0-9])?(\.[a-z0-9]([a-z0-9-]{0,61}[a-z0-9])?)+(:[0-9]{1,5})?")
# what a browser may ask for in a preflight; anything else is refused
METHODS = ("GET", "POST", "PUT", "DELETE", "OPTIONS")
HEADERS = ("authorization", "content-type", "x-upload-offset", "range")


def clean(value):
    """one config entry -> a normalised origin, or None if it is not an acceptable one"""
    if not isinstance(value, str):
        return None
    v = value.strip().lower()
    if v.endswith("/"):
        v = v[:-1]
    return v if _HTTPS.fullmatch(v) else None


def allowed(cfg):
    """the effective allowlist (a frozenset) for a loaded config"""
    raw = cfg.get("allowed_origins")
    items = raw if isinstance(raw, list) else [DEFAULT_ORIGIN]
    out = {o for o in (clean(x) for x in items) if o}
    if cfg.get("allow_dev_origin") is True:
        out.add(DEV_ORIGIN)
    return frozenset(out)


def self_origins(port):
    """the engine's own origins (its debug UI served from 127.0.0.1)"""
    return frozenset({f"http://127.0.0.1:{port}", f"http://localhost:{port}"})


LOCAL_HOSTS = ("localhost", "127.0.0.1", "::1")


def trusted_business(cfg):
    """The Business origin this computer may send its token to, or None (= treat as unpaired).
    The default production origin always; any other https host only if `custom_business` is true (written by a confirmed
    `pair --custom-business`); http only for this computer and only when `allow_dev_origin` and `custom_business` are both true."""
    u = urllib.parse.urlsplit(str(cfg.get("business_url") or "").strip())
    try:
        port = u.port
    except ValueError:
        return None
    if not u.hostname or u.username or u.password or u.query or u.fragment or u.path not in ("", "/"):
        return None
    host = f"[{u.hostname}]" if ":" in u.hostname else u.hostname
    origin = f"{u.scheme}://{host}" + (f":{port}" if port else "")
    custom = cfg.get("custom_business") is True
    if u.scheme == "https":
        if origin == DEFAULT_ORIGIN:
            return origin
        return origin if custom and clean(origin) else None
    if u.scheme == "http" and u.hostname in LOCAL_HOSTS and custom and cfg.get("allow_dev_origin") is True:
        return origin
    return None

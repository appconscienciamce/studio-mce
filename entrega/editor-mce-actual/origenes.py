"""Which web origins may talk to this engine from a browser (CORS allowlist). Pure functions, standard library only.

The allowlist comes from STUDIO_HOME/config.json (`allowed_origins`). The default is the production Business origin.
`http://localhost:3000` (a Business dev server) is accepted only when `allow_dev_origin` is true. Nothing else is ever
accepted: no wildcard, no `null`, no path, no credentials. A malformed entry in the config is dropped, never guessed.
"""
import re

DEFAULT_ORIGIN = "https://business.conscienciamce.com"
DEV_ORIGIN = "http://localhost:3000"
# scheme://host[:port], lowercase, https only (the dev origin is the single http exception and has its own flag)
_HTTPS = re.compile(r"https://[a-z0-9]([a-z0-9-]{0,61}[a-z0-9])?(\.[a-z0-9]([a-z0-9-]{0,61}[a-z0-9])?)+(:[0-9]{1,5})?")
# what a browser may ask for in a preflight; anything else is refused
METHODS = ("GET", "POST", "PUT", "DELETE", "OPTIONS")
HEADERS = ("authorization", "content-type", "x-upload-offset")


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

"""Verification of the signed tokens that MCE Business hands to the browser (JWS compact, Ed25519).

Contract (docs/LOCAL_MODE.md, section 12):
  header   {"alg":"EdDSA","kid":"<key id>","typ":"JWT"}     alg is checked, never trusted from a table of options
  claims   iss  Business origin (must be one of the allowed origins)
           aud  "studio-engine:<device_id>"                  a token is for ONE computer
           sub  person id   wsp  workspace (business) id   org  organization id
           scp  space separated scopes   iat/exp  seconds, exp - iat <= 300   jti  16-64 chars [A-Za-z0-9_-]
Trusted public keys come from config.json (`business_public_keys`: [{"kid","ed25519_public"}], base64url, 32 bytes).
An empty or invalid key list means every token is refused (fail closed). Rotation = list two keys with different kids.

Only a signature made by a listed key is ever trusted; nothing in the token chooses the algorithm or the key material.
"""
import base64
import binascii
import json
import re
import threading
import time

try:
    from cryptography.exceptions import InvalidSignature
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
except ImportError:  # no crypto library -> nothing can be verified -> everything is refused
    Ed25519PublicKey = None

MAX_TOKEN = 4096
MAX_LIFETIME = 300          # seconds, exp - iat
LEEWAY = 60                 # clock difference tolerated, seconds
MAX_REPLAY = 50000
_B64 = re.compile(r"[A-Za-z0-9_-]+")
_ID = re.compile(r"[A-Za-z0-9_-]{1,64}")
_JTI = re.compile(r"[A-Za-z0-9_-]{16,64}")
_KID = re.compile(r"[A-Za-z0-9_.-]{1,64}")
_MUTATING = ("POST", "PUT", "DELETE", "PATCH")


class TokenError(Exception):
    """the token is refused; `.code` is a short reason for logs and tests (never shown to the page)"""
    def __init__(self, code):
        super().__init__(code)
        self.code = code


def _unb64(s):
    if not _B64.fullmatch(s):
        raise TokenError("encoding")
    try:
        return base64.urlsafe_b64decode(s + "=" * (-len(s) % 4))
    except (binascii.Error, ValueError):
        raise TokenError("encoding")


def load_keys(cfg):
    """config -> {kid: Ed25519PublicKey}. Bad entries are skipped; no library or no valid key -> empty (fail closed)"""
    out = {}
    if Ed25519PublicKey is None:
        return out
    raw = cfg.get("business_public_keys")
    for e in raw if isinstance(raw, list) else []:
        try:
            kid, pub = e["kid"], e["ed25519_public"]
            if not (isinstance(kid, str) and _KID.fullmatch(kid) and isinstance(pub, str)):
                continue
            b = _unb64(pub)
            if len(b) == 32:
                out[kid] = Ed25519PublicKey.from_public_bytes(b)
        except (KeyError, TypeError, ValueError, TokenError):
            continue
    return out


class Claims(dict):
    """verified claims; .owner is the data folder name for this workspace"""
    @property
    def owner(self):
        return "w-" + self["wsp"]


class ReplayCache:
    """remembers (jti, fingerprint) of mutating requests until the token expires; the same pair twice is a replay"""
    def __init__(self, clock=time.time):
        self._seen, self._lock, self._clock = {}, threading.Lock(), clock

    def check_and_add(self, jti, fingerprint, exp):
        now = self._clock()
        with self._lock:
            if len(self._seen) >= MAX_REPLAY // 2:
                self._seen = {k: e for k, e in self._seen.items() if e > now}
            if len(self._seen) >= MAX_REPLAY:
                raise TokenError("replay-cache-full")
            k = (jti, fingerprint)
            if k in self._seen and self._seen[k] > now:
                raise TokenError("replay")
            self._seen[k] = exp + LEEWAY


def verify(token, *, keys, device_id, issuers, now=None):
    """-> Claims, or raises TokenError. Does not touch the replay cache (see check_replay)."""
    now = time.time() if now is None else now
    if not keys or not device_id or not issuers:
        raise TokenError("not-configured")
    if not isinstance(token, str) or not token or len(token) > MAX_TOKEN:
        raise TokenError("size")
    parts = token.split(".")
    if len(parts) != 3 or not all(parts):
        raise TokenError("format")
    try:
        header = json.loads(_unb64(parts[0]))
        claims = json.loads(_unb64(parts[1]))
    except (ValueError, UnicodeDecodeError):
        raise TokenError("json")
    if not isinstance(header, dict) or not isinstance(claims, dict):
        raise TokenError("json")
    if header.get("alg") != "EdDSA" or "crit" in header or header.get("b64") is False:
        raise TokenError("alg")
    kid = header.get("kid")
    key = keys.get(kid) if isinstance(kid, str) else None
    if key is None:
        raise TokenError("kid")
    sig = _unb64(parts[2])
    try:
        key.verify(sig, (parts[0] + "." + parts[1]).encode("ascii"))
    except (InvalidSignature, ValueError):
        raise TokenError("signature")
    # --- the signature is good: now the claims ---
    if not (isinstance(claims.get("iss"), str) and claims["iss"] in issuers):
        raise TokenError("iss")
    if claims.get("aud") != "studio-engine:" + device_id:
        raise TokenError("aud")
    for name in ("sub", "wsp", "org"):
        v = claims.get(name)
        if not (isinstance(v, str) and _ID.fullmatch(v)):
            raise TokenError(name)
    if not (isinstance(claims.get("scp"), str) and 0 < len(claims["scp"]) <= 200):
        raise TokenError("scp")
    iat, exp = claims.get("iat"), claims.get("exp")
    if any(isinstance(x, bool) or not isinstance(x, int) for x in (iat, exp)):
        raise TokenError("time")
    if not (0 < exp - iat <= MAX_LIFETIME):
        raise TokenError("lifetime")
    if now >= exp + LEEWAY:
        raise TokenError("expired")
    if iat > now + LEEWAY:
        raise TokenError("not-yet")
    if not (isinstance(claims.get("jti"), str) and _JTI.fullmatch(claims["jti"])):
        raise TokenError("jti")
    return Claims({k: claims[k] for k in ("iss", "aud", "sub", "wsp", "org", "scp", "iat", "exp", "jti")})


def is_mutating(method):
    return method.upper() in _MUTATING


def check_replay(cache, claims, method, fingerprint):
    """GET/HEAD reuse the token; a mutating request may not repeat the same (jti, request) pair"""
    if is_mutating(method):
        cache.check_and_add(claims["jti"], fingerprint, claims["exp"])

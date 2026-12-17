"""Input download: https only, allowlisted hosts, no redirects to other hosts, size cap while streaming."""

from __future__ import annotations

import hashlib
import ipaddress
import socket
import ssl
import time
import urllib.error
import urllib.request
from collections.abc import Callable
from pathlib import Path
from typing import Any, BinaryIO, Protocol, cast
from urllib.parse import urljoin, urlsplit

from studio_engine.config import Config
from studio_engine.errors import EngineError
from studio_engine.workdir import Workdir

MAX_REDIRECTS = 3
CHUNK = 256 * 1024
Resolver = Callable[[str, int], list[str]]


class Response(Protocol):
    status: int
    headers: Any

    def read(self, n: int = -1) -> bytes: ...
    def close(self) -> None: ...


Opener = Callable[[str, float], Response]


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):  # type: ignore[no-untyped-def]
        return None


def _https_only_opener() -> urllib.request.OpenerDirector:
    # Not build_opener(): that one also installs file:, ftp: and http: handlers.
    opener = urllib.request.OpenerDirector()
    for handler in (
        urllib.request.HTTPSHandler(context=ssl.create_default_context()),
        _NoRedirect(),
        urllib.request.HTTPErrorProcessor(),
        urllib.request.HTTPDefaultErrorHandler(),
        urllib.request.UnknownHandler(),  # any other scheme raises instead of silently returning None
    ):
        opener.add_handler(handler)
    return opener


def _default_opener(url: str, timeout: float) -> Response:
    # check_url() already enforced https and the host allowlist; the opener cannot speak anything else.
    req = urllib.request.Request(url, headers={"User-Agent": "studio-engine"})  # noqa: S310
    try:
        return cast(Response, _https_only_opener().open(req, timeout=timeout))
    except urllib.error.HTTPError as e:
        return cast(Response, e)


def _default_resolver(host: str, port: int) -> list[str]:
    return sorted({str(info[4][0]) for info in socket.getaddrinfo(host, port, type=socket.SOCK_STREAM)})


def _forbidden_address(addr: str, host: str) -> bool:
    ip: ipaddress.IPv4Address | ipaddress.IPv6Address = ipaddress.ip_address(addr.split("%", 1)[0])
    if isinstance(ip, ipaddress.IPv6Address) and ip.ipv4_mapped is not None:
        ip = ip.ipv4_mapped  # ::ffff:169.254.169.254 is judged as 169.254.169.254
    if ip.is_link_local or ip.is_multicast or ip.is_unspecified:
        return True  # cloud metadata (169.254.169.254) and friends are never reachable, allowlisted or not
    if host == "localhost" and (ip.is_loopback or ip.is_private):
        # Internal addresses only for the literal dev host "localhost", and only when it is allowlisted.
        return False
    # Everything that is not globally routable: private, loopback, CGNAT 100.64/10 (other clouds' metadata),
    # 192.0.0/24, documentation and reserved ranges.
    return not ip.is_global


def check_url(url: str, cfg: Config, resolver: Resolver = _default_resolver) -> None:
    parts = urlsplit(url)
    if parts.scheme != "https":
        raise EngineError("invalid_input", "input url must use https")
    host = (parts.hostname or "").lower()
    if not host or parts.username or parts.password:
        raise EngineError("invalid_input", "input url has no valid host")
    if host not in cfg.input_hosts:
        raise EngineError("invalid_input", "input host is not allowed")
    try:
        addresses = resolver(host, parts.port or 443)
    except OSError:
        raise EngineError("input_fetch_failed", "input host could not be resolved") from None
    if not addresses or any(_forbidden_address(a, host) for a in addresses):
        raise EngineError("invalid_input", "input host resolves to a forbidden address")


def fetch_inputs(
    job: dict[str, Any],
    wd: Workdir,
    cfg: Config,
    deadline: float,
    opener: Opener = _default_opener,
    resolver: Resolver = _default_resolver,
    on_progress: Callable[[int, int], None] | None = None,
) -> None:
    limit = job["limits"]["maxInputBytes"]
    declared = sum(i["sizeBytes"] for i in job["inputs"])
    if declared > limit:
        raise EngineError("input_too_large", "declared inputs exceed maxInputBytes")
    budget = limit
    for n, item in enumerate(job["inputs"], start=1):
        budget -= _fetch_one(item, wd, cfg, deadline, budget, opener, resolver)
        if on_progress:
            on_progress(n, len(job["inputs"]))


def _fetch_one(
    item: dict[str, Any], wd: Workdir, cfg: Config, deadline: float, budget: int, opener: Opener, resolver: Resolver
) -> int:
    url = item["url"]
    target = wd.input_path(item["name"])
    for _ in range(MAX_REDIRECTS + 1):
        check_url(url, cfg, resolver)
        resp = _open(opener, url, deadline)
        try:
            if 300 <= resp.status < 400:
                location = resp.headers.get("Location") if resp.headers else None
                if not location:
                    raise EngineError("input_fetch_failed", "redirect without location")
                nxt = urljoin(url, location)
                if urlsplit(nxt).hostname != urlsplit(url).hostname:
                    raise EngineError("invalid_input", "redirect to another host is not allowed")
                url = nxt
                continue
            if resp.status != 200:
                raise EngineError("input_fetch_failed", f"input could not be fetched (HTTP {resp.status})")
            return _stream(resp, target, item, budget, deadline)
        finally:
            resp.close()
    raise EngineError("input_fetch_failed", "too many redirects")


def _open(opener: Opener, url: str, deadline: float) -> Response:
    remaining = deadline - time.monotonic()
    if remaining <= 0:
        raise EngineError("timeout", "time limit reached while fetching inputs")
    try:
        return opener(url, min(remaining, 60.0))
    except (urllib.error.URLError, OSError, TimeoutError):
        raise EngineError("input_fetch_failed", "input could not be fetched") from None


def _stream(resp: Response, target: Any, item: dict[str, Any], budget: int, deadline: float) -> int:
    digest = hashlib.sha256()
    written = 0
    out: BinaryIO
    # read1 returns what has arrived instead of waiting for a full chunk, so a server that trickles bytes cannot
    # keep one read() alive past the deadline; each wait is also bounded by the socket timeout set at open.
    read = getattr(resp, "read1", None) or resp.read
    declared = int(item["sizeBytes"])
    with Path(target).open("xb") as out:
        while True:
            if time.monotonic() > deadline:
                raise EngineError("timeout", "time limit reached while fetching inputs")
            try:
                chunk = read(CHUNK)
            except (OSError, TimeoutError):
                raise EngineError("input_fetch_failed", "input download was interrupted") from None
            if not chunk:
                break
            written += len(chunk)
            if written > budget:
                raise EngineError("input_too_large", "input exceeds maxInputBytes")
            if written > declared:
                raise EngineError("input_too_large", "input is larger than its declared sizeBytes")
            digest.update(chunk)
            out.write(chunk)
    if written == 0:
        raise EngineError("input_fetch_failed", "input is empty")
    expected = item.get("sha256")
    if expected and digest.hexdigest() != expected:
        raise EngineError("invalid_input", "input sha256 does not match")
    return written

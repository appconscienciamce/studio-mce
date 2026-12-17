"""Download rules: https, allowlist, no internal addresses, no cross-host redirects, size cap, sha256."""

from __future__ import annotations

import hashlib
import time
from pathlib import Path

import pytest

from conftest import ALLOWED_HOST, FakeResponse, make_job, opener_for, public_resolver
from studio_engine.config import Config
from studio_engine.errors import EngineError
from studio_engine.fetch import check_url, fetch_inputs
from studio_engine.workdir import Workdir

URL = f"https://{ALLOWED_HOST}/signed/source.mp4"


def _code(fn) -> str:  # type: ignore[no-untyped-def]
    with pytest.raises(EngineError) as e:
        fn()
    return e.value.code


@pytest.mark.parametrize(
    ("url", "resolved", "code"),
    [
        ("http://files.example/a.mp4", ["93.184.216.34"], "invalid_input"),
        ("https://other.example/a.mp4", ["93.184.216.34"], "invalid_input"),
        ("https://user:pw@files.example/a.mp4", ["93.184.216.34"], "invalid_input"),
        ("https://files.example/a.mp4", ["169.254.169.254"], "invalid_input"),
        ("https://files.example/a.mp4", ["10.0.0.5"], "invalid_input"),
        ("https://files.example/a.mp4", ["127.0.0.1"], "invalid_input"),
    ],
)
def test_url_rules(cfg: Config, url: str, resolved: list[str], code: str) -> None:
    assert _code(lambda: check_url(url, cfg, lambda _h, _p: resolved)) == code


def test_metadata_ip_refused_even_when_allowlisted(tmp_path: Path) -> None:
    cfg = Config.from_env({"STUDIO_ENGINE_WORKDIR_ROOT": str(tmp_path), "STUDIO_ENGINE_INPUT_HOSTS": "169.254.169.254"})
    meta = lambda _h, _p: ["169.254.169.254"]  # noqa: E731
    assert _code(lambda: check_url("https://169.254.169.254/latest", cfg, meta)) == "invalid_input"


def test_localhost_only_when_allowlisted(tmp_path: Path) -> None:
    loop = lambda _h, _p: ["127.0.0.1"]  # noqa: E731
    root = str(tmp_path)
    closed = Config.from_env({"STUDIO_ENGINE_WORKDIR_ROOT": root, "STUDIO_ENGINE_INPUT_HOSTS": "files.example"})
    assert _code(lambda: check_url("https://localhost/a.mp4", closed, loop)) == "invalid_input"
    dev = Config.from_env({"STUDIO_ENGINE_WORKDIR_ROOT": str(tmp_path), "STUDIO_ENGINE_INPUT_HOSTS": "localhost"})
    check_url("https://localhost/a.mp4", dev, loop)


def _fetch(cfg: Config, workdir: Path, routes, job=None):  # type: ignore[no-untyped-def]
    wd = Workdir(workdir, cfg.workdir_root)
    wd.prepare()
    fetch_inputs(job or make_job(), wd, cfg, time.monotonic() + 30, opener=opener_for(routes), resolver=public_resolver)
    return wd


def test_happy_path_writes_into_in(cfg: Config, workdir: Path) -> None:
    wd = _fetch(cfg, workdir, {URL: FakeResponse(200, b"x" * 1000)})
    assert (wd.inputs / "source.mp4").read_bytes() == b"x" * 1000


def test_same_host_redirect_is_followed(cfg: Config, workdir: Path) -> None:
    moved = f"https://{ALLOWED_HOST}/signed/v2/source.mp4"
    wd = _fetch(cfg, workdir, {URL: FakeResponse(302, headers={"Location": moved}), moved: FakeResponse(200, b"ok")})
    assert (wd.inputs / "source.mp4").read_bytes() == b"ok"


def test_cross_host_redirect_is_refused(cfg: Config, workdir: Path) -> None:
    routes = {URL: FakeResponse(302, headers={"Location": "https://169.254.169.254/latest/meta-data"})}
    assert _code(lambda: _fetch(cfg, workdir, routes)) == "invalid_input"


def test_http_error_is_retryable_fetch_failure(cfg: Config, workdir: Path) -> None:
    assert _code(lambda: _fetch(cfg, workdir, {URL: FakeResponse(403)})) == "input_fetch_failed"


def test_size_cap_enforced_while_streaming(cfg: Config, workdir: Path) -> None:
    job = make_job(maxInputBytes=1000)
    assert _code(lambda: _fetch(cfg, workdir, {URL: FakeResponse(200, b"x" * 5000)}, job)) == "input_too_large"


def test_declared_size_over_cap_fails_before_download(cfg: Config, workdir: Path) -> None:
    job = make_job(maxInputBytes=10)
    assert _code(lambda: _fetch(cfg, workdir, {}, job)) == "input_too_large"


def test_sha256_mismatch(cfg: Config, workdir: Path) -> None:
    job = make_job()
    job["inputs"][0]["sha256"] = hashlib.sha256(b"other").hexdigest()
    assert _code(lambda: _fetch(cfg, workdir, {URL: FakeResponse(200, b"x")}, job)) == "invalid_input"


def test_sha256_match(cfg: Config, workdir: Path) -> None:
    job = make_job()
    job["inputs"][0]["sha256"] = hashlib.sha256(b"x").hexdigest()
    _fetch(cfg, workdir, {URL: FakeResponse(200, b"x")}, job)


def test_workdir_outside_root_is_refused(tmp_path: Path) -> None:
    cfg = Config.from_env({"STUDIO_ENGINE_WORKDIR_ROOT": str(tmp_path / "root")})
    (tmp_path / "root").mkdir()
    (tmp_path / "elsewhere").mkdir()
    assert _code(lambda: Workdir(tmp_path / "elsewhere", cfg.workdir_root)) == "invalid_input"


def test_dirty_workdir_is_refused_and_left_untouched(cfg: Config, workdir: Path) -> None:
    (workdir / "out").mkdir()
    (workdir / "out" / "foreign.txt").write_text("keep")
    wd = Workdir(workdir, cfg.workdir_root)
    assert _code(wd.prepare) == "invalid_input"
    assert (workdir / "out" / "foreign.txt").read_text() == "keep"

"""Regression tests from the E0 external review: every stream is checked, downloads honour the deadline and the
declared size, internal address ranges stay closed, and SIGTERM cannot break the terminal event."""

from __future__ import annotations

import io
import subprocess
import time
import urllib.error
from dataclasses import dataclass, replace
from pathlib import Path

import pytest

from conftest import (
    ALLOWED_HOST,
    FakeResponse,
    events_of,
    make_job,
    needs_media,
    opener_for,
    public_resolver,
    write_job,
)
from studio_engine import cli, selftest
from studio_engine.cli import execute
from studio_engine.config import Config
from studio_engine.errors import Canceled, EngineError
from studio_engine.fetch import _https_only_opener, _stream, check_url, fetch_inputs
from studio_engine.workdir import Workdir

URL = f"https://{ALLOWED_HOST}/signed/source.mp4"


def _code(fn) -> str:  # type: ignore[no-untyped-def]
    with pytest.raises(EngineError) as e:
        fn()
    return e.value.code


# --- every stream is validated -------------------------------------------------------------------------------


def _two_stream_mkv(tmp: Path, second: list[str]) -> bytes:
    out = tmp / "two.mkv"
    subprocess.run(
        [
            "ffmpeg", "-nostdin", "-hide_banner", "-loglevel", "error", "-y",
            "-f", "lavfi", "-i", "testsrc2=size=360x640:rate=10:duration=2",
            *second,
            "-map", "0:v", "-map", "1:v", "-c:v:0", "libx264", "-preset", "ultrafast", "-pix_fmt:v:0", "yuv420p",
            str(out),
        ],
        check=True,
        timeout=120,
    )
    return out.read_bytes()


def _run(cfg: Config, workdir: Path, body: bytes, kind: str = "thumbnail") -> tuple[int, list[dict]]:
    params = {"atMs": 500, "width": 200} if kind == "thumbnail" else None
    job = make_job(kind, params)
    job["inputs"][0]["sizeBytes"] = len(body)
    path = write_job(workdir, job)
    buf = io.StringIO()
    code = execute(path, workdir, cfg, stream=buf, opener=opener_for({URL: FakeResponse(200, body)}),
                   resolver=public_resolver)
    return code, events_of(buf)


@needs_media
def test_second_stream_over_the_pixel_cap_is_refused(cfg: Config, workdir: Path, tmp_path: Path) -> None:
    body = _two_stream_mkv(tmp_path, ["-f", "lavfi", "-i", "testsrc2=size=720x1280:rate=10:duration=2",
                                      "-c:v:1", "libx264"])
    capped = replace(cfg, max_image_pixels=360 * 640)
    code, events = _run(capped, workdir, body)
    assert (code, events[-1]["code"]) == (3, "unsupported_media")
    assert not (workdir / "out").exists()


@needs_media
def test_second_stream_with_a_codec_off_the_list_is_refused(cfg: Config, workdir: Path, tmp_path: Path) -> None:
    body = _two_stream_mkv(tmp_path, ["-f", "lavfi", "-i", "testsrc2=size=64x64:rate=10:duration=2",
                                      "-c:v:1", "mjpeg"])
    code, events = _run(cfg, workdir, body)
    assert (code, events[-1]["code"]) == (3, "unsupported_media")


@needs_media
def test_frame_comes_from_the_validated_stream(cfg: Config, workdir: Path, tmp_path: Path) -> None:
    # Both streams allowed; the tool's default would pick the larger one. The thumbnail must come from stream 0.
    body = _two_stream_mkv(tmp_path, ["-f", "lavfi", "-i", "testsrc2=size=720x1280:rate=10:duration=2",
                                      "-c:v:1", "libx264"])
    code, events = _run(cfg, workdir, body, kind="probe")
    assert code == 0
    thumb = next(o for o in events[-1]["outputs"] if o["name"] == "thumb.jpg")
    assert (thumb["width"], thumb["height"]) == (360, 640)


# --- downloads -------------------------------------------------------------------------------------------------


@dataclass
class Trickle:
    """A server that sends one byte every `delay` seconds and never fills a chunk."""

    delay: float
    status: int = 200
    headers: dict | None = None

    def read1(self, _n: int = -1) -> bytes:
        time.sleep(self.delay)
        return b"x"

    def read(self, _n: int = -1) -> bytes:  # what a blocking read(256 KB) would do: wait for the whole chunk
        time.sleep(5)
        return b"x" * 10_000

    def close(self) -> None:
        pass


def test_trickling_download_stops_at_the_deadline(cfg: Config, workdir: Path) -> None:
    wd = Workdir(workdir, cfg.workdir_root)
    wd.prepare()
    item = {"name": "source.mp4", "sizeBytes": 10_000}
    started = time.monotonic()
    assert _code(lambda: _stream(Trickle(0.05), wd.input_path("source.mp4"), item, 10_000, started + 1)) == "timeout"
    assert time.monotonic() - started < 2


def test_input_larger_than_its_declared_size_is_refused(cfg: Config, workdir: Path) -> None:
    wd = Workdir(workdir, cfg.workdir_root)
    wd.prepare()
    job = make_job()
    job["inputs"][0]["sizeBytes"] = 100
    opener = opener_for({URL: FakeResponse(200, b"x" * 101)})
    code = _code(lambda: fetch_inputs(job, wd, cfg, time.monotonic() + 30, opener, public_resolver))
    assert code == "input_too_large"


@pytest.mark.parametrize("url", ["file:///etc/passwd", "http://example.com/", "ftp://example.com/x"])
def test_default_opener_only_speaks_https(url: str) -> None:
    with pytest.raises(urllib.error.URLError):
        _https_only_opener().open(url, timeout=1)


@pytest.mark.parametrize(
    "addr",
    ["100.100.100.200", "100.64.0.1", "192.0.0.170", "198.18.0.1", "::ffff:169.254.169.254", "::ffff:10.0.0.1",
     "fd00::1", "fe80::1"],
)
def test_non_global_addresses_are_refused(cfg: Config, addr: str) -> None:
    assert _code(lambda: check_url(URL, cfg, lambda _h, _p: [addr])) == "invalid_input"


def test_localhost_over_ipv6_is_allowed_when_allowlisted(tmp_path: Path) -> None:
    dev = Config.from_env({"STUDIO_ENGINE_WORKDIR_ROOT": str(tmp_path), "STUDIO_ENGINE_INPUT_HOSTS": "localhost"})
    check_url("https://localhost/a.mp4", dev, lambda _h, _p: ["::1", "127.0.0.1"])


# --- SIGTERM and selftest --------------------------------------------------------------------------------------


def test_sigterm_after_the_terminal_path_started_is_ignored() -> None:
    cli._Run.settled = True
    try:
        assert cli._on_sigterm(15, None) is None
    finally:
        cli._Run.settled = False


def test_selftest_without_writable_scratch_fails_cleanly(monkeypatch: pytest.MonkeyPatch,
                                                         capsys: pytest.CaptureFixture[str]) -> None:
    def boom(*_a, **_k):  # type: ignore[no-untyped-def]
        raise OSError(30, "Read-only file system")

    monkeypatch.setattr(selftest.tempfile, "TemporaryDirectory", boom)
    assert selftest.selftest() == 1
    err = capsys.readouterr().err
    assert '"step": "scratch space"' in err and "Traceback" not in err


def test_selftest_with_invalid_configuration_fails_cleanly(monkeypatch: pytest.MonkeyPatch,
                                                           capsys: pytest.CaptureFixture[str]) -> None:
    monkeypatch.setenv("STUDIO_ENGINE_LOG_LEVEL", "x")
    assert selftest.selftest() == 1
    err = capsys.readouterr().err
    assert '"step": "configuration"' in err and "Traceback" not in err


def test_selftest_canceled_by_sigterm_exits_with_the_canceled_code(monkeypatch: pytest.MonkeyPatch,
                                                                    capsys: pytest.CaptureFixture[str]) -> None:
    def term(_cfg: object = None) -> int:
        raise Canceled()

    monkeypatch.setattr(selftest, "_selftest", term)
    assert selftest.selftest() == 4
    err = capsys.readouterr().err
    assert '"step": "canceled"' in err and "Traceback" not in err

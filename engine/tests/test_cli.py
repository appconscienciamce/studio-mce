"""End-to-end runs: one test per exit code and per error code the engine can produce today."""

from __future__ import annotations

import io
import json
import os
import signal
import subprocess
import sys
import time
from dataclasses import replace
from pathlib import Path

import pytest

from conftest import REPO, FakeResponse, events_of, make_job, needs_media, opener_for, public_resolver, write_job
from studio_engine import media
from studio_engine.cli import execute, main
from studio_engine.config import Config
from studio_engine.errors import EngineError

URL = "https://files.example/signed/source.mp4"


def _run(cfg: Config, workdir: Path, job: dict, body: bytes | None = None, **routes):  # type: ignore[no-untyped-def]
    path = write_job(workdir, job)
    buf = io.StringIO()
    table = {URL: FakeResponse(200, body if body is not None else b"x" * 1000), **routes}
    code = execute(path, workdir, cfg, stream=buf, opener=opener_for(table), resolver=public_resolver)
    events = events_of(buf)
    assert events, "the engine must always emit a terminal event"
    assert [e["type"] for e in events].count("result") + [e["type"] for e in events].count("error") == 1
    assert events[-1]["type"] in {"result", "error"}
    return code, events


def _with_size(job: dict, size: int) -> dict:
    job["inputs"][0]["sizeBytes"] = size
    return job


@needs_media
def test_exit_0_probe_writes_report_and_thumbnail(cfg: Config, workdir: Path, clip: bytes) -> None:
    code, events = _run(cfg, workdir, _with_size(make_job(), len(clip)), clip)
    assert code == 0
    result = events[-1]
    assert result["type"] == "result"
    names = {o["name"]: o for o in result["outputs"]}
    assert set(names) == {"probe.json", "thumb.jpg"}
    assert names["thumb.jpg"]["width"] == 360
    report = json.loads((workdir / "out" / "probe.json").read_text("utf-8"))
    assert report["schema"] == "studio-probe@1"
    assert report["video"]["width"] == 360 and report["video"]["height"] == 640
    assert 2900 <= report["durationMs"] <= 3100
    assert report["audio"]["channels"] == 1


@needs_media
def test_exit_0_thumbnail_clamps_time_past_the_end(cfg: Config, workdir: Path, clip: bytes) -> None:
    job = _with_size(make_job("thumbnail", {"atMs": 999_999, "width": 180}), len(clip))
    code, events = _run(cfg, workdir, job, clip)
    assert code == 0
    assert [o["name"] for o in events[-1]["outputs"]] == ["thumb.jpg"]


def test_exit_1_internal_on_unexpected_failure(cfg: Config, workdir: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    from studio_engine import jobs

    def boom(_ctx):  # type: ignore[no-untyped-def]
        raise RuntimeError("bug")

    monkeypatch.setitem(jobs.HANDLERS, "probe", boom)
    monkeypatch.setattr("studio_engine.cli.HANDLERS", jobs.HANDLERS)
    code, events = _run(cfg, workdir, make_job())
    assert code == 1 and events[-1]["code"] == "internal"
    assert not (workdir / "in").exists(), "workdir is cleaned on failure"


def test_exit_2_input_fetch_failed(cfg: Config, workdir: Path) -> None:
    code, events = _run(cfg, workdir, make_job(), **{URL: FakeResponse(403)})
    assert (code, events[-1]["code"], events[-1]["retryable"]) == (2, "input_fetch_failed", True)


def test_exit_2_timeout(cfg: Config, workdir: Path) -> None:
    job = make_job(maxSeconds=5)
    slow = FakeResponse(200, b"x" * 1000, chunk_delay=6)
    code, events = _run(cfg, workdir, job, **{URL: slow})
    assert (code, events[-1]["code"]) == (2, "timeout")


def test_exit_2_resource_exhausted_when_child_is_killed() -> None:
    with pytest.raises(EngineError) as e:
        media.run(
            [sys.executable, "-c", "import os, signal; os.kill(os.getpid(), signal.SIGKILL)"],
            time.monotonic() + 10,
            "decode_failed",
            "x",
        )
    assert e.value.code == "resource_exhausted"


def test_exit_3_invalid_job_json(cfg: Config, workdir: Path) -> None:
    path = workdir / "job.json"
    path.write_text("{not json", encoding="utf-8")
    buf = io.StringIO()
    assert execute(path, workdir, cfg, stream=buf) == 3
    assert events_of(buf)[-1]["code"] == "invalid_input"


def test_every_kit_job_fixture_is_accepted(workdir: Path) -> None:
    from studio_engine.contract import IMPLEMENTED_KINDS, load_job

    for name in ("engine-job-probe.json", "engine-job-render-reel.json"):
        job = json.loads((REPO / "kit" / "fixtures" / name).read_text("utf-8"))["job"]
        assert load_job(write_job(workdir, job))["kind"] in IMPLEMENTED_KINDS


def test_exit_3_input_too_large(cfg: Config, workdir: Path) -> None:
    code, events = _run(cfg, workdir, make_job(maxInputBytes=100))
    assert (code, events[-1]["code"]) == (3, "input_too_large")


@needs_media
def test_exit_3_unsupported_media(cfg: Config, workdir: Path) -> None:
    code, events = _run(cfg, workdir, make_job(), b"this is not a video" * 50)
    assert (code, events[-1]["code"]) == (3, "unsupported_media")


@needs_media
def test_exit_3_media_too_long(cfg: Config, workdir: Path, clip: bytes) -> None:
    short = replace(cfg, max_media_ms=1000)
    code, events = _run(short, workdir, _with_size(make_job(), len(clip)), clip)
    assert (code, events[-1]["code"]) == (3, "media_too_long")


@needs_media
def test_exit_3_output_too_large(cfg: Config, workdir: Path, clip: bytes) -> None:
    code, events = _run(cfg, workdir, _with_size(make_job(maxOutputBytes=10), len(clip)), clip)
    assert (code, events[-1]["code"]) == (3, "output_too_large")
    assert not (workdir / "out").exists()


def test_exit_3_decode_failed_from_media_step() -> None:
    with pytest.raises(EngineError) as e:
        media.run([sys.executable, "-c", "raise SystemExit(1)"], time.monotonic() + 10, "decode_failed", "x")
    assert e.value.code == "decode_failed"


_SLOW_RUNNER = """
import signal, sys, time
sys.path.insert(0, {tests!r})
from conftest import FakeResponse, opener_for, public_resolver
from studio_engine.cli import _on_sigterm, execute
from studio_engine.config import Config
signal.signal(signal.SIGTERM, _on_sigterm)
cfg = Config.from_env({{"STUDIO_ENGINE_WORKDIR_ROOT": {root!r}, "STUDIO_ENGINE_INPUT_HOSTS": "files.example"}})
slow = FakeResponse(200, b"x" * 1000, chunk_delay=0.2)
sys.exit(execute(__import__("pathlib").Path({job!r}), __import__("pathlib").Path({wd!r}), cfg,
                 opener=opener_for({{{url!r}: slow}}), resolver=public_resolver))
"""


@pytest.mark.skipif(not hasattr(signal, "SIGKILL"), reason="POSIX signals only")
def test_exit_4_sigterm_cleans_workdir_and_emits_canceled(tmp_path: Path, workdir: Path) -> None:
    job_path = write_job(workdir, make_job())
    script = _SLOW_RUNNER.format(
        tests=str(Path(__file__).parent), root=str(tmp_path), job=str(job_path), wd=str(workdir), url=URL
    )
    env = {**os.environ, "PYTHONPATH": str(Path(__file__).resolve().parents[1])}
    proc = subprocess.Popen([sys.executable, "-c", script], stdout=subprocess.PIPE, env=env, text=True)
    deadline = time.monotonic() + 10
    while not (workdir / "in" / "source.mp4").exists() and time.monotonic() < deadline:
        time.sleep(0.05)
    proc.send_signal(signal.SIGTERM)
    out, _ = proc.communicate(timeout=20)
    events = [json.loads(line) for line in out.splitlines()]
    assert proc.returncode == 4
    assert events[-1] == {"type": "error", "code": "canceled", "message": "terminated by SIGTERM", "retryable": False}
    assert not (workdir / "in").exists() and not (workdir / "out").exists()
    assert job_path.exists(), "job.json belongs to the runner and stays"


def test_version_flag(capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["--version"]) == 0
    assert "studio-engine" in capsys.readouterr().out


@needs_media
def test_selftest_runs_without_network(capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("STUDIO_ENGINE_FONTS_DIR", str(Path(__file__).resolve().parents[1] / "studio_engine" / "fonts"))
    assert main(["selftest"]) == 0
    lines = [json.loads(line) for line in capsys.readouterr().out.splitlines()]
    ok = {line["kind"] for line in lines if line.get("selftest") == "ok"}
    # transcribe_local needs a model and an explicit flag, so the selftest leaves it out.
    assert ok == {"probe", "thumbnail", "extract_audio", "rough_cut", "render_reel"}

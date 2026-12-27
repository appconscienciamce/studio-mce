"""Gaze detection: per-frame decision, phrase rule, the job gate, and (when installed) the real model on a face."""

from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any

import pytest
from test_reel import _ffmpeg, run_job, transcript

from conftest import HAS_MEDIA_TOOLS
from studio_engine import gaze
from studio_engine.config import Config
from studio_engine.cut_rules import rough_cut


@pytest.fixture(scope="module")
def clip(tmp_path_factory: pytest.TempPathFactory) -> bytes:
    """8 s synthetic portrait clip (no people)."""
    if not HAS_MEDIA_TOOLS:
        pytest.skip("ffmpeg/ffprobe not installed")
    out = tmp_path_factory.mktemp("gaze") / "clip.mp4"
    _ffmpeg("-f", "lavfi", "-i", "testsrc2=size=360x640:rate=25:duration=8", "-c:v", "libx264", "-preset",
            "ultrafast", "-pix_fmt", "yuv420p", str(out))
    return out.read_bytes()


IDENTITY = [[1.0, 0.0, 0.0, 0.0], [0.0, 1.0, 0.0, 0.0], [0.0, 0.0, 1.0, 0.0], [0.0, 0.0, 0.0, 1.0]]


def _yawed(deg: float) -> list[list[float]]:
    import math

    r = math.radians(deg)
    return [[math.cos(r), 0.0, math.sin(r), 0.0], [0.0, 1.0, 0.0, 0.0], [-math.sin(r), 0.0, math.cos(r), 0.0],
            [0.0, 0.0, 0.0, 1.0]]


@pytest.mark.parametrize(("signals", "looking"), [
    ((0.0, 0.0, 0.2, 0.05, 0.1), True),     # straight at the lens
    ((30.0, 0.0, 0.2, 0.05, 0.1), False),   # head turned
    ((5.0, 0.6, 0.2, 0.05, 0.1), False),    # eyes to a side
    ((0.0, 0.0, 0.8, 0.0, 0.1), False),     # reading notes below the camera
    ((0.0, 0.0, 0.8, 0.0, 0.7), True),      # a blink also scores "down"
    ((0.0, 0.0, 0.1, 0.6, 0.1), False),     # eyes up
])
def test_looking_at_camera(signals: tuple[float, float, float, float, float], looking: bool) -> None:
    assert gaze.looking_at_camera(*signals) is looking


def test_signals_read_yaw_from_the_transform_matrix() -> None:
    yaw, side, *_ = gaze.signals({"eyeLookOutLeft": 0.5, "eyeLookInRight": 0.5}, _yawed(30))
    assert yaw == pytest.approx(30, abs=0.01) and side == pytest.approx(0.5)
    assert gaze.signals({}, IDENTITY)[0] == pytest.approx(0)


@pytest.mark.parametrize(("w", "h", "rot", "expected"), [
    (1080, 1920, 0, (480, 854)), (1920, 1080, 0, (854, 480)), (1920, 1080, 90, (480, 854)), (640, 480, 0, (640, 480))])
def test_frame_size_keeps_the_aspect_and_follows_rotation(w: int, h: int, rot: int, expected: tuple[int, int]) -> None:
    assert gaze.frame_size(w, h, rot) == expected


def test_a_landscape_frame_is_searched_in_square_windows_centre_first() -> None:
    assert gaze.windows(480, 854) == [(0, 480)]
    assert gaze.windows(854, 480) == [(187, 480), (0, 480), (374, 480)]


# ---- the phrase rule --------------------------------------------------------------------------

WORDS = [("Hoy", 0, 400), ("te", 420, 600), ("cuento", 620, 1500),
         ("Leo", 3000, 3400), ("mis", 3420, 3700), ("notas", 3720, 4600),
         ("Sí.", 6000, 6300)]
T = transcript(WORDS, [(0, 2), (3, 5), (6, 6)], 8000)


def _samples(away: tuple[int, int] | None, face: bool = True) -> list[tuple[int, bool | None]]:
    out: list[tuple[int, bool | None]] = []
    for ms in range(0, 8000, 250):
        off = away is not None and away[0] <= ms <= away[1]
        out.append((ms, None if (off and not face) else not off))
    return out


def _verdicts(edl: dict[str, Any]) -> dict[str, tuple[str, str | None]]:
    return {d["phraseId"]: (d["verdict"], d["reason"]) for d in edl["decisions"]}


def test_a_phrase_said_away_from_the_camera_goes_to_review() -> None:
    edl = rough_cut(T, {}, _samples((3000, 4600)))
    v = _verdicts(edl)
    assert v["p2"] == ("review", "gaze_off_script") and v["p1"] == ("keep", None)
    assert all(not (c["inMs"] < 4600 and c["outMs"] > 3000) for c in edl["clips"])


def test_no_face_counts_as_looking_away() -> None:
    assert _verdicts(rough_cut(T, {}, _samples((3000, 4600), face=False)))["p2"] == ("review", "gaze_off_script")


def test_a_short_glance_or_a_short_phrase_is_kept() -> None:
    assert _verdicts(rough_cut(T, {}, _samples((3000, 3400))))["p2"] == ("keep", None)
    assert _verdicts(rough_cut(T, {}, _samples((5900, 6400))))["p3"] == ("keep", None)  # 300 ms phrase


def test_without_samples_the_cut_is_the_transcript_only_cut() -> None:
    assert rough_cut(T, {}, None) == rough_cut(T, {})


def test_gaze_never_overrides_a_stronger_verdict() -> None:
    words = [("Hoy", 0, 400), ("te", 420, 600), ("cuento", 620, 1500), ("Hoy", 3000, 3400), ("te", 3420, 3700),
             ("cuento", 3720, 4600)]
    t = transcript(words, [(0, 2), (3, 5)], 8000)
    v = _verdicts(rough_cut(t, {}, _samples((0, 1500))))
    assert v["p1"] == ("drop", "retake")


# ---- the job gate ------------------------------------------------------------------------------


def test_gaze_asked_but_not_enabled_cuts_without_it(cfg: Config, workdir: Path, clip: bytes) -> None:
    code, events = run_job(cfg, workdir, "rough_cut", {"gazeDetection": True},
                           {"transcript.json": json.dumps(T).encode(), "source.mp4": clip})
    assert code == 0
    assert any(e["type"] == "log" and "not enabled" in e["message"] for e in events)


def test_gaze_samples_reach_the_cut(cfg: Config, workdir: Path, clip: bytes, monkeypatch: pytest.MonkeyPatch) -> None:
    from dataclasses import replace

    monkeypatch.setattr(gaze, "analyze", lambda *_a, **_k: _samples((3000, 4600)))
    on = replace(cfg, gaze_detection=True)
    code, _events = run_job(on, workdir, "rough_cut", {"gazeDetection": True},
                           {"transcript.json": json.dumps(T).encode(), "source.mp4": clip})
    assert code == 0
    edl = json.loads((workdir / "out" / "edl.json").read_text())
    assert _verdicts(edl)["p2"] == ("review", "gaze_off_script")


# ---- the real model (needs the `ml` extra and network for the pinned model and test picture) --------------------

REAL = os.environ.get("STUDIO_ENGINE_TEST_ML") == "1"


@pytest.mark.skipif(not REAL, reason="set STUDIO_ENGINE_TEST_ML=1 with the ml extra installed")
def test_the_real_model_finds_a_face_looking_at_the_camera(tmp_path: Path) -> None:
    import subprocess
    import urllib.request
    from dataclasses import replace

    # MediaPipe's own test picture (Apache-2.0), a person facing the camera.
    pic = tmp_path / "portrait.jpg"
    req = urllib.request.Request("https://storage.googleapis.com/mediapipe-assets/portrait.jpg",
                                 headers={"User-Agent": "studio-engine-tests"})
    pic.write_bytes(urllib.request.urlopen(req, timeout=60).read())
    clip = tmp_path / "face.mp4"
    subprocess.run(["ffmpeg", "-nostdin", "-loglevel", "error", "-y", "-loop", "1", "-i", str(pic), "-t", "3",
                    "-vf", "scale=720:-2,format=yuv420p", "-c:v", "libx264", "-preset", "ultrafast", str(clip)],
                   check=True, timeout=120)
    cfg = replace(Config.from_env({"STUDIO_ENGINE_MODELS_DIR": str(tmp_path / "assets")}), asset_downloads=True)
    probe = json.loads(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                                       "stream=width,height", "-of", "json", str(clip)],
                                      capture_output=True, check=True, timeout=60).stdout)["streams"][0]
    import time

    samples = gaze.analyze(cfg, clip, probe["width"], probe["height"], 0, 3000, time.monotonic() + 120,
                           lambda _m: None, lambda _p: None)
    assert len(samples) >= 10
    assert sum(1 for _ms, looking in samples if looking is True) >= len(samples) * 0.8

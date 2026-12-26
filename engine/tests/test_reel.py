"""E4 kinds end to end: extract_audio, rough_cut, render_reel and the transcribe_local gate.

Media is synthetic (test pattern + tone), generated locally. Every rendered reel is checked against
INSTAGRAM_LIMITS.reel with ffprobe.
"""

from __future__ import annotations

import io
import json
import subprocess
from dataclasses import replace
from pathlib import Path
from typing import Any

import pytest

from conftest import ALLOWED_HOST, HAS_MEDIA_TOOLS, FakeResponse, events_of, needs_media, opener_for, public_resolver
from studio_engine.cli import execute
from studio_engine.config import Config

ENGINE = Path(__file__).resolve().parents[1]
FONTS = ENGINE / "studio_engine" / "fonts"


def _ffmpeg(*args: str) -> None:
    subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", "-loglevel", "error", "-y", *args], check=True, timeout=120)


@pytest.fixture(scope="session")
def talk(tmp_path_factory: pytest.TempPathFactory) -> bytes:
    """10 s, 720x1280 portrait, 30 fps, H.264/AAC 48 kHz. Synthetic: no people."""
    if not HAS_MEDIA_TOOLS:
        pytest.skip("ffmpeg/ffprobe not installed")
    out = tmp_path_factory.mktemp("media") / "talk.mp4"
    _ffmpeg("-f", "lavfi", "-i", "testsrc2=size=720x1280:rate=30:duration=10",
            "-f", "lavfi", "-i", "sine=frequency=300:sample_rate=48000:duration=10",
            "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest", str(out))
    return out.read_bytes()


@pytest.fixture(scope="session")
def silent_landscape(tmp_path_factory: pytest.TempPathFactory) -> bytes:
    if not HAS_MEDIA_TOOLS:
        pytest.skip("ffmpeg/ffprobe not installed")
    out = tmp_path_factory.mktemp("media") / "land.mp4"
    _ffmpeg("-f", "lavfi", "-i", "testsrc2=size=640x360:rate=25:duration=6",
            "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p", str(out))
    return out.read_bytes()


@pytest.fixture(scope="session")
def music(tmp_path_factory: pytest.TempPathFactory) -> bytes:
    if not HAS_MEDIA_TOOLS:
        pytest.skip("ffmpeg/ffprobe not installed")
    out = tmp_path_factory.mktemp("media") / "music.mp3"
    _ffmpeg("-f", "lavfi", "-i", "sine=frequency=520:sample_rate=44100:duration=3", "-c:a", "libmp3lame", str(out))
    return out.read_bytes()


@pytest.fixture(scope="session")
def photo(tmp_path_factory: pytest.TempPathFactory) -> bytes:
    if not HAS_MEDIA_TOOLS:
        pytest.skip("ffmpeg/ffprobe not installed")
    out = tmp_path_factory.mktemp("media") / "photo.jpg"
    _ffmpeg("-f", "lavfi", "-i", "color=c=0x2563eb:s=800x600:d=1", "-frames:v", "1", str(out))
    return out.read_bytes()


def transcript(words: list[tuple[str, int, int]], phrases: list[tuple[int, int]], duration: int = 10_000,
               conf: float | None = 0.95) -> dict[str, Any]:
    return {
        "schema": "studio-transcript@1", "language": "es", "durationMs": duration, "source": "provider",
        "words": [{"text": t, "startMs": a, "endMs": b, "confidence": conf} for t, a, b in words],
        "phrases": [{"id": f"p{i + 1}", "wordStart": s, "wordEnd": e} for i, (s, e) in enumerate(phrases)],
    }


TALK_WORDS = [("Hoy", 400, 600), ("te", 620, 700), ("cuento", 720, 1100),
              ("Hoy", 2600, 2820), ("te", 2840, 2920), ("cuento", 2940, 3300), ("cómo", 3320, 3560),
              ("arranco", 3580, 4040), ("el", 4060, 4140), ("día.", 4160, 4520),
              ("Primero", 6000, 6400), ("tomo", 6420, 6700), ("agua.", 6720, 7100)]
TALK = transcript(TALK_WORDS, [(0, 2), (3, 9), (10, 12)])


def run_job(cfg: Config, workdir: Path, kind: str, params: dict[str, Any], files: dict[str, bytes],
            types: dict[str, str] | None = None) -> tuple[int, list[dict[str, Any]]]:
    types = types or {}
    inputs, routes = [], {}
    for name, body in files.items():
        url = f"https://{ALLOWED_HOST}/signed/{name}"
        inputs.append({"name": name, "url": url, "contentType": types.get(name, "application/octet-stream"),
                       "sizeBytes": len(body)})
        routes[url] = FakeResponse(200, body)
    job = {"schema": "studio-engine/job@1", "jobId": "00000000-0000-4000-8000-000000000611", "kind": kind,
           "inputs": inputs, "params": params,
           "limits": {"maxSeconds": 300, "maxOutputBytes": 300 * 1024 * 1024, "maxInputBytes": 200 * 1024 * 1024}}
    path = workdir / "job.json"
    path.write_text(json.dumps(job), encoding="utf-8")
    buf = io.StringIO()
    code = execute(path, workdir, cfg, stream=buf, opener=opener_for(routes), resolver=public_resolver)
    events = events_of(buf)
    assert events[-1]["type"] in {"result", "error"}
    return code, events


def ffprobe(path: Path) -> dict[str, Any]:
    args = ["ffprobe", "-v", "error", "-print_format", "json", "-show_format", "-show_streams", str(path)]
    out = subprocess.run(args, capture_output=True, check=True, timeout=60).stdout
    return json.loads(out)


def assert_instagram_reel(path: Path) -> dict[str, Any]:
    """INSTAGRAM_LIMITS.reel (kit/contracts/instagram.ts)."""
    info = ffprobe(path)
    v = next(s for s in info["streams"] if s["codec_type"] == "video")
    a = next(s for s in info["streams"] if s["codec_type"] == "audio")
    assert info["format"]["format_name"].startswith("mov,mp4")
    assert v["codec_name"] == "h264" and v["pix_fmt"] == "yuv420p"
    assert (v["width"], v["height"]) == (1080, 1920)
    assert v["r_frame_rate"] == "30/1"
    num, den = (int(x) for x in v["avg_frame_rate"].split("/"))
    assert 29.5 <= num / den <= 30.5  # the last frame may last a bit longer; Instagram accepts 23-60 fps
    assert a["codec_name"] == "aac" and int(a["sample_rate"]) <= 48000
    assert int(a.get("bit_rate", 0)) <= 130_000
    assert int(info["format"]["bit_rate"]) <= 25_000_000
    assert path.stat().st_size <= 300 * 1024 * 1024
    head = path.read_bytes()[:4096]
    assert head.find(b"moov") != -1 and (head.find(b"mdat") == -1 or head.find(b"moov") < head.find(b"mdat")), (
        "moov must come first (faststart)")
    return info


# ---- extract_audio ------------------------------------------------------------------------------


@needs_media
@pytest.mark.parametrize(("fmt", "codec"), [("flac", "flac"), ("mp3", "mp3")])
def test_extract_audio(cfg: Config, workdir: Path, talk: bytes, fmt: str, codec: str) -> None:
    code, events = run_job(cfg, workdir, "extract_audio", {"format": fmt, "sampleRate": 16000, "channels": 1},
                           {"source.mp4": talk})
    assert code == 0, events[-1]
    out = events[-1]["outputs"][0]
    assert out["name"] == f"audio.{fmt}" and 9900 <= out["durationMs"] <= 10100
    a = ffprobe(workdir / "out" / out["name"])["streams"][0]
    assert a["codec_name"] == codec and int(a["sample_rate"]) == 16000 and a["channels"] == 1


@needs_media
def test_extract_audio_without_audio_is_unsupported(cfg: Config, workdir: Path, silent_landscape: bytes) -> None:
    code, events = run_job(cfg, workdir, "extract_audio", {}, {"source.mp4": silent_landscape})
    assert code == 3 and events[-1]["code"] == "unsupported_media"


# ---- rough_cut ----------------------------------------------------------------------------------


def test_rough_cut_drops_the_retake_and_is_deterministic(cfg: Config, tmp_path: Path) -> None:
    edls = []
    for k in range(2):
        wd = tmp_path / f"j{k}"
        wd.mkdir()
        code, events = run_job(cfg, wd, "rough_cut", {"silenceMinMs": 450},
                               {"transcript.json": json.dumps(TALK).encode()})
        assert code == 0, events[-1]
        edls.append((wd / "out" / "edl.json").read_bytes())
    assert edls[0] == edls[1]
    edl = json.loads(edls[0])
    verdicts = {d["phraseId"]: (d["verdict"], d["reason"]) for d in edl["decisions"]}
    assert verdicts == {"p1": ("drop", "retake"), "p2": ("keep", None), "p3": ("keep", None)}
    # p2 and p3 are 1.5 s apart: the silence between them is cut.
    assert len(edl["clips"]) == 2
    assert edl["clips"][0]["inMs"] >= 1100 and edl["clips"][0]["outMs"] <= 6000
    assert edl["clips"][1]["inMs"] >= 4520


def test_rough_cut_matches_the_kit_fixture(cfg: Config, workdir: Path) -> None:
    fixture = json.loads((ENGINE.parent / "kit/fixtures/transcript.json").read_text("utf-8"))["transcript"]
    code, _ = run_job(cfg, workdir, "rough_cut", {}, {"transcript.json": json.dumps(fixture).encode()})
    assert code == 0
    edl = json.loads((workdir / "out" / "edl.json").read_text("utf-8"))
    assert [(d["phraseId"], d["verdict"]) for d in edl["decisions"]] == [("p1", "drop"), ("p2", "keep")]


def test_rough_cut_flags_off_camera_and_mumbles_for_review(cfg: Config, workdir: Path) -> None:
    t = transcript(
        [("Esto", 500, 800), ("es", 820, 900), ("lo", 920, 1000), ("importante.", 1020, 1600),
         ("¿Queda", 4000, 4300), ("mal?", 4320, 4600),
         ("eh", 7300, 7500),
         ("Y", 9000, 9100), ("seguimos.", 9120, 9600)],
        [(0, 3), (4, 5), (6, 6), (7, 8)], duration=11_000)
    code, _ = run_job(cfg, workdir, "rough_cut", {}, {"transcript.json": json.dumps(t).encode()})
    assert code == 0
    edl = json.loads((workdir / "out" / "edl.json").read_text("utf-8"))
    got = {d["phraseId"]: (d["verdict"], d["reason"]) for d in edl["decisions"]}
    assert got["p1"] == ("keep", None) and got["p4"] == ("keep", None)
    assert got["p2"] == ("review", "off_camera")
    assert got["p3"] == ("review", "mumble")
    kept = [(c["inMs"], c["outMs"]) for c in edl["clips"]]
    assert all(not (a < 4600 and b > 4000) for a, b in kept), "review phrases are not rendered"


def test_rough_cut_respect_existing_edit_keeps_everything(cfg: Config, workdir: Path) -> None:
    code, _ = run_job(cfg, workdir, "rough_cut", {"respectExistingEdit": True},
                      {"transcript.json": json.dumps(TALK).encode()})
    assert code == 0
    edl = json.loads((workdir / "out" / "edl.json").read_text("utf-8"))
    assert edl["clips"] == [{"inMs": 280, "outMs": 7300}]
    assert {d["verdict"] for d in edl["decisions"]} == {"keep"}


@pytest.mark.parametrize(
    "broken",
    [
        {**TALK, "schema": "other"},
        {**TALK, "phrases": [{"id": "p1", "wordStart": 0, "wordEnd": 99}]},
        {**TALK, "words": [{"text": "x", "startMs": 10, "endMs": 5, "confidence": None}], "phrases": []},
        {**TALK, "extra": 1},
        {**TALK, "phrases": [{"id": "p1", "wordStart": 0, "wordEnd": 0}, {"id": "p1", "wordStart": 1, "wordEnd": 1}]},
    ],
)
def test_rough_cut_rejects_a_transcript_outside_the_contract(cfg: Config, workdir: Path, broken: dict) -> None:
    code, events = run_job(cfg, workdir, "rough_cut", {}, {"transcript.json": json.dumps(broken).encode()})
    assert code == 3 and events[-1]["code"] == "invalid_input"


# ---- render_reel --------------------------------------------------------------------------------


def _render_params(style: str, **extra: Any) -> dict[str, Any]:
    return {"style": style, "title": "Cómo arranco el día", "cta": "Seguime", "fixedPhrase": None,
            "captions": {"enabled": True, "emphasisWordIndexes": [7]}, "music": None, "photos": [], **extra}


EDL = {"schema": "studio-edl@1", "sourceDurationMs": 10_000,
       "decisions": [{"phraseId": "p2", "startMs": 2600, "endMs": 4520, "verdict": "keep", "reason": None},
                     {"phraseId": "p3", "startMs": 6000, "endMs": 7100, "verdict": "keep", "reason": None}],
       "clips": [{"inMs": 2480, "outMs": 4720}, {"inMs": 5880, "outMs": 7300}]}


@pytest.fixture
def render_cfg(cfg: Config) -> Config:
    return replace(cfg, fonts_dir=FONTS)


@needs_media
@pytest.mark.parametrize("style", ["basic", "cinema", "clean_talk"])
def test_render_reel_styles(render_cfg: Config, workdir: Path, talk: bytes, style: str) -> None:
    code, events = run_job(render_cfg, workdir, "render_reel", _render_params(style, fixedPhrase="Mi frase fija"),
                           {"source.mp4": talk, "transcript.json": json.dumps(TALK).encode(),
                            "edl.json": json.dumps(EDL).encode()})
    assert code == 0, events[-1]
    outs = {o["name"]: o for o in events[-1]["outputs"]}
    assert set(outs) == {"final.mp4", "cover.jpg"}
    assert (outs["cover.jpg"]["width"], outs["cover.jpg"]["height"]) == (1080, 1920)
    # Two clips snapped to the frame grid: frames 74-142 and 176-219 = 111 frames = 3.7 s.
    info = assert_instagram_reel(workdir / "out" / "final.mp4")
    v = next(s for s in info["streams"] if s["codec_type"] == "video")
    a = next(s for s in info["streams"] if s["codec_type"] == "audio")
    assert int(v["nb_frames"]) == 111
    assert 3700 <= outs["final.mp4"]["durationMs"] <= 3800
    assert float(v["start_time"]) == 0 and float(a["start_time"]) == 0, "audio and video must start together"
    assert abs(float(v["duration"]) - float(a["duration"])) < 0.05, "audio and video must stay in sync"
    assert sorted(p.name for p in (workdir / "tmp").iterdir()) == []


@needs_media
def test_render_reel_with_photos_and_music(render_cfg: Config, workdir: Path, talk: bytes, music: bytes,
                                           photo: bytes) -> None:
    params = _render_params("basic_photos", music={"input": "music.mp3", "level": "medium"},
                            photos=[{"input": "photo_1.jpg", "atMs": 500, "durationMs": 1200}])
    params["edl"] = EDL
    code, events = run_job(render_cfg, workdir, "render_reel", params,
                           {"source.mp4": talk, "transcript.json": json.dumps(TALK).encode(),
                            "music.mp3": music, "photo_1.jpg": photo})
    assert code == 0, events[-1]
    assert_instagram_reel(workdir / "out" / "final.mp4")


@needs_media
def test_render_reel_from_a_silent_landscape_source(render_cfg: Config, workdir: Path, silent_landscape: bytes) -> None:
    t = transcript([("Hola", 500, 900)], [(0, 0)], duration=6000)
    edl = {**EDL, "sourceDurationMs": 6000, "clips": [{"inMs": 0, "outMs": 5000}]}
    code, events = run_job(render_cfg, workdir, "render_reel", _render_params("basic", edl=edl),
                           {"source.mp4": silent_landscape, "transcript.json": json.dumps(t).encode()})
    assert code == 0, events[-1]
    assert_instagram_reel(workdir / "out" / "final.mp4")


def test_boxed_styles_paint_the_box_in_outline_colour() -> None:
    # libass draws a BorderStyle 3 box in OutlineColour; a black CTA box once hid its black text.
    from studio_engine.render.captions import LOOKS, _header
    header = _header(LOOKS["basic"]).splitlines()
    fields = next(line for line in header if line.startswith("Format: Name")).split(": ", 1)[1].split(", ")
    styles = {}
    for line in header:
        if line.startswith("Style: "):
            values = line.split(": ", 1)[1].split(",")
            styles[values[0]] = dict(zip(fields, values, strict=True))
    assert styles["Cta"]["BorderStyle"] == "3"
    assert styles["Cta"]["OutlineColour"] == "&H00FFFFFF" != styles["Cta"]["PrimaryColour"]
    assert styles["Title"]["OutlineColour"] == "&H80000000"


@needs_media
def test_render_reel_text_cannot_inject_markup(render_cfg: Config, workdir: Path, talk: bytes) -> None:
    hostile = transcript([("{\\fs400\\c&H0000FF&}grande", 2600, 3300), ("\\N", 3320, 3560)], [(0, 1)])
    params = _render_params("basic", title="{\\an5\\fs300}Título", cta="}\\N{", edl=EDL)
    code, events = run_job(render_cfg, workdir, "render_reel", params,
                           {"source.mp4": talk, "transcript.json": json.dumps(hostile).encode()})
    assert code == 0, events[-1]


@needs_media
def test_render_reel_with_an_edit_that_keeps_nothing(render_cfg: Config, workdir: Path, talk: bytes) -> None:
    params = _render_params("basic", edl={**EDL, "clips": []})
    code, events = run_job(render_cfg, workdir, "render_reel", params,
                           {"source.mp4": talk, "transcript.json": json.dumps(TALK).encode()})
    assert code == 3 and events[-1]["code"] == "invalid_input"
    assert not any((workdir / "out").iterdir()) if (workdir / "out").exists() else True


@needs_media
def test_render_reel_missing_music_input_is_invalid(render_cfg: Config, workdir: Path, talk: bytes) -> None:
    params = _render_params("basic", edl=EDL, music={"input": "music.mp3", "level": "soft"})
    code, events = run_job(render_cfg, workdir, "render_reel", params,
                           {"source.mp4": talk, "transcript.json": json.dumps(TALK).encode()})
    assert code == 3 and events[-1]["code"] == "invalid_input"


# ---- transcribe_local -------------------------------------------------------------------------


def test_transcribe_local_is_off_unless_enabled(cfg: Config, workdir: Path) -> None:
    code, events = run_job(cfg, workdir, "transcribe_local", {"language": "es"}, {"audio.flac": b"fLaC" + b"0" * 64})
    assert code == 3 and events[-1]["code"] == "invalid_input"


def test_local_words_become_a_valid_transcript() -> None:
    from studio_engine.jobs.transcribe_local import words_to_transcript
    from studio_engine.reel_docs import validate_transcript

    raw = [{"text": " Hola", "startMs": 100, "endMs": 300, "confidence": 0.9},
           {"text": "  ", "startMs": 300, "endMs": 310, "confidence": 0.1},
           {"text": " mundo.", "startMs": 290, "endMs": 700, "confidence": 1.2},
           {"text": " Sigo", "startMs": 2000, "endMs": 99_999, "confidence": None}]
    t = validate_transcript(words_to_transcript(raw, 3000, "es"))
    assert [w["text"] for w in t["words"]] == ["Hola", "mundo.", "Sigo"]
    assert [p["id"] for p in t["phrases"]] == ["p1", "p2"]
    assert t["words"][2]["endMs"] == 3000 and t["words"][1]["confidence"] == 1.0
    assert all(a["startMs"] <= b["startMs"] for a, b in zip(t["words"], t["words"][1:], strict=False))

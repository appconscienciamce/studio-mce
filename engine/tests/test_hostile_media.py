"""Hostile inputs: playlists that point elsewhere and frames that would explode on decode."""

from __future__ import annotations

import io
import json
import time
from dataclasses import replace
from pathlib import Path

import pytest

from conftest import FakeResponse, events_of, make_job, needs_media, opener_for, public_resolver, write_job
from studio_engine import media
from studio_engine.cli import execute
from studio_engine.config import Config
from studio_engine.errors import EngineError
from studio_engine.jobs.inspect import build_report

URL = "https://files.example/signed/source.mp4"
SENTINEL = b"STUDIO-SENTINEL-not-for-output"


def _run(cfg: Config, workdir: Path, body: bytes) -> tuple[int, list[dict], str]:
    job = make_job()
    job["inputs"][0]["sizeBytes"] = len(body)
    path = write_job(workdir, job)
    buf = io.StringIO()
    code = execute(path, workdir, cfg, stream=buf, opener=opener_for({URL: FakeResponse(200, body)}),
                   resolver=public_resolver)
    return code, events_of(buf), buf.getvalue()


@pytest.fixture
def secret_file(tmp_path: Path) -> Path:
    path = tmp_path / "outside" / "private.ts"
    path.parent.mkdir()
    path.write_bytes(SENTINEL * 100)
    return path


@needs_media
@pytest.mark.parametrize(
    "playlist",
    [
        "#EXTM3U\n#EXT-X-TARGETDURATION:1\n#EXTINF:1.0,\nfile://{p}\n#EXTINF:1.0,\n{p}\n#EXT-X-ENDLIST\n",
        "ffconcat version 1.0\nfile '{p}'\n",
        "#EXTM3U\n#EXTINF:1.0,\nhttps://169.254.169.254/latest/meta-data/\n#EXT-X-ENDLIST\n",
    ],
    ids=["hls-local-file", "concat-local-file", "hls-metadata-url"],
)
def test_playlists_are_never_opened(cfg: Config, workdir: Path, secret_file: Path, playlist: str) -> None:
    code, events, raw = _run(cfg, workdir, playlist.format(p=secret_file).encode())
    assert (code, events[-1]["code"]) == (3, "unsupported_media")
    assert SENTINEL.decode() not in raw
    assert not (workdir / "out").exists()


@needs_media
@pytest.mark.parametrize(
    "playlist",
    [
        "#EXTM3U\n#EXT-X-TARGETDURATION:1\n#EXTINF:1.0,\n{p}\n#EXT-X-ENDLIST\n",
        # A relative name passes the concat demuxer's own "safe" check: only the allowlist stops it.
        "ffconcat version 1.0\nfile '{name}'\n",
    ],
    ids=["hls", "concat-relative"],
)
def test_playlist_demuxers_are_not_loaded_at_all(
    cfg: Config, tmp_path: Path, clip: bytes, playlist: str
) -> None:
    # The referenced file is a valid clip: without the demuxer allowlist the tool would open and describe it.
    target = tmp_path / "outside.mp4"
    target.write_bytes(clip)
    src = tmp_path / "in.mp4"
    src.write_text(playlist.format(p=target, name=target.name), encoding="utf-8")
    with pytest.raises(EngineError) as e:
        media.probe(cfg, src, time.monotonic() + 30)
    assert e.value.code == "unsupported_media"


def _raw(width: int, height: int) -> dict:
    return {
        "format": {"format_name": "mov,mp4,m4a,3gp,3g2,mj2", "duration": "3.0"},
        "streams": [{"codec_type": "video", "codec_name": "h264", "width": width, "height": height}],
    }


@pytest.mark.parametrize(("width", "height"), [(100_000, 100_000), (0, 1080), (8000, 8000)])
def test_declared_frame_over_the_cap_is_refused(width: int, height: int) -> None:
    with pytest.raises(EngineError) as e:
        build_report(_raw(width, height), 1000, 60_000, 50_000_000)
    assert e.value.code == "unsupported_media"


def test_frame_at_the_cap_is_accepted() -> None:
    assert build_report(_raw(7680, 4320), 1000, 60_000, 50_000_000)["video"]["width"] == 7680


@needs_media
def test_real_clip_over_a_lowered_pixel_cap_is_refused_before_decoding(cfg: Config, workdir: Path, clip: bytes) -> None:
    code, events, _ = _run(replace(cfg, max_image_pixels=360 * 640 - 1), workdir, clip)
    assert (code, events[-1]["code"]) == (3, "unsupported_media")
    assert not (workdir / "out").exists()
    assert json.dumps(events).count("thumb.jpg") == 0

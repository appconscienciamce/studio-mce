from __future__ import annotations

import io
import json
import shutil
import subprocess
from collections.abc import Callable
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import pytest

from studio_engine.config import Config

REPO = Path(__file__).resolve().parents[2]
KIT = REPO / "kit"
ALLOWED_HOST = "files.example"
PUBLIC_IP = "93.184.216.34"
HAS_MEDIA_TOOLS = shutil.which("ffmpeg") is not None and shutil.which("ffprobe") is not None
needs_media = pytest.mark.skipif(not HAS_MEDIA_TOOLS, reason="ffmpeg/ffprobe not installed")


@dataclass
class FakeResponse:
    status: int
    body: bytes = b""
    headers: dict[str, str] = field(default_factory=dict)
    chunk_delay: float = 0.0
    _pos: int = 0

    def read(self, n: int = -1) -> bytes:
        if self.chunk_delay:
            import time

            time.sleep(self.chunk_delay)
        if self._pos >= len(self.body):
            return b""
        end = len(self.body) if n < 0 else self._pos + n
        chunk = self.body[self._pos : end]
        self._pos = end
        return chunk

    def close(self) -> None:
        pass


def opener_for(routes: dict[str, FakeResponse | Callable[[], FakeResponse]]) -> Callable[[str, float], FakeResponse]:
    def _open(url: str, _timeout: float) -> FakeResponse:
        route = routes.get(url)
        if route is None:
            return FakeResponse(404)
        return route() if callable(route) else route

    return _open


def public_resolver(_host: str, _port: int) -> list[str]:
    return [PUBLIC_IP]


@pytest.fixture
def cfg(tmp_path: Path) -> Config:
    return Config.from_env(
        {"STUDIO_ENGINE_WORKDIR_ROOT": str(tmp_path), "STUDIO_ENGINE_INPUT_HOSTS": ALLOWED_HOST}
    )


@pytest.fixture
def workdir(tmp_path: Path) -> Path:
    wd = tmp_path / "job"
    wd.mkdir()
    return wd


def make_job(kind: str = "probe", params: dict[str, Any] | None = None, **limits: int) -> dict[str, Any]:
    return {
        "schema": "studio-engine/job@1",
        "jobId": "00000000-0000-4000-8000-000000000601",
        "kind": kind,
        "inputs": [
            {
                "name": "source.mp4",
                "url": f"https://{ALLOWED_HOST}/signed/source.mp4",
                "contentType": "video/mp4",
                "sizeBytes": 1000,
            }
        ],
        "params": params if params is not None else {"thumbnailAtMs": 1000, "thumbnailWidth": 360},
        "limits": {"maxSeconds": 60, "maxOutputBytes": 5 * 1024 * 1024, "maxInputBytes": 50 * 1024 * 1024, **limits},
    }


def write_job(workdir: Path, job: dict[str, Any]) -> Path:
    path = workdir / "job.json"
    path.write_text(json.dumps(job), encoding="utf-8")
    return path


def events_of(buf: io.StringIO) -> list[dict[str, Any]]:
    return [json.loads(line) for line in buf.getvalue().splitlines()]


@pytest.fixture(scope="session")
def clip(tmp_path_factory: pytest.TempPathFactory) -> bytes:
    """A 3 s 360x640 H.264/AAC clip, generated locally (synthetic, no people)."""
    if not HAS_MEDIA_TOOLS:
        pytest.skip("ffmpeg/ffprobe not installed")
    out = tmp_path_factory.mktemp("media") / "clip.mp4"
    subprocess.run(
        [
            "ffmpeg", "-nostdin", "-hide_banner", "-loglevel", "error", "-y",
            "-f", "lavfi", "-i", "testsrc2=size=360x640:rate=30:duration=3",
            "-f", "lavfi", "-i", "sine=frequency=440:sample_rate=48000:duration=3",
            "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest", str(out),
        ],
        check=True,
        timeout=60,
    )
    return out.read_bytes()

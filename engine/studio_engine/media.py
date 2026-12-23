"""Media subprocesses (ffprobe / ffmpeg).

Always an argument list, never a shell; stdin closed; bounded by the job deadline.
"""

from __future__ import annotations

import json
import os
import signal
import subprocess
import time
from pathlib import Path
from typing import Any

from studio_engine.config import Config
from studio_engine.errors import EngineError

_current: subprocess.Popen[bytes] | None = None

# Only these demuxers may open an input. Playlist and concat demuxers (hls, concat, ...) are never
# loaded, so a crafted text file cannot make the tool read other local files or the network.
DEMUXERS = "mov,mp4,m4a,3gp,3g2,mj2,matroska,webm,mp3,wav,ogg,flac,aac"


def kill_current() -> None:
    """Called from the SIGTERM handler: stops the running child (and its group) right away."""
    proc = _current
    if proc is None or proc.poll() is not None:
        return
    try:
        if hasattr(os, "killpg"):
            os.killpg(proc.pid, signal.SIGKILL)
        else:
            proc.kill()
    except (ProcessLookupError, PermissionError):
        pass


def ffmpeg_head(cfg: Config) -> list[str]:
    """Common ffmpeg prefix: no stdin, quiet, bounded threads, local files only, allowlisted demuxers.

    The input options apply to the next `-i`; callers that open extra inputs repeat them through `input_args`."""
    return [cfg.ffmpeg, "-nostdin", "-hide_banner", "-loglevel", "error", "-y", "-threads", str(cfg.threads),
            *input_args()]


def input_args() -> list[str]:
    return ["-protocol_whitelist", "file", "-format_whitelist", DEMUXERS]


def run(
    args: list[str], deadline: float, failure_code: str, failure_message: str, cwd: Path | None = None
) -> bytes:
    global _current
    remaining = deadline - time.monotonic()
    if remaining <= 0:
        raise EngineError("timeout", "time limit reached")
    proc = subprocess.Popen(
        args,
        stdin=subprocess.DEVNULL,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        start_new_session=True,
        cwd=cwd,
    )
    _current = proc
    try:
        out, _err = proc.communicate(timeout=remaining)
    except subprocess.TimeoutExpired:
        kill_current()
        proc.communicate()
        raise EngineError("timeout", "time limit reached") from None
    finally:
        _current = None
    if proc.returncode < 0 and -proc.returncode == signal.SIGKILL:
        raise EngineError("resource_exhausted", "media process was killed")
    if proc.returncode != 0:
        raise EngineError(failure_code, failure_message)
    return out


def probe(cfg: Config, path: Path, deadline: float) -> dict[str, Any]:
    out = run(
        [
            cfg.ffprobe, "-v", "error", "-protocol_whitelist", "file", "-format_whitelist", DEMUXERS,
            "-print_format", "json", "-show_format", "-show_streams", str(path),
        ],
        deadline,
        "unsupported_media",
        "media could not be read",
    )
    try:
        data = json.loads(out)
    except json.JSONDecodeError:
        raise EngineError("unsupported_media", "media could not be read") from None
    if not isinstance(data, dict) or "format" not in data:
        raise EngineError("unsupported_media", "media could not be read")
    return data


def extract_frame(
    cfg: Config, src: Path, dst: Path, at_ms: int, width: int, deadline: float, stream_index: int
) -> None:
    run(
        [
            cfg.ffmpeg, "-nostdin", "-hide_banner", "-loglevel", "error", "-y",
            "-threads", str(cfg.threads),
            "-ss", f"{at_ms / 1000:.3f}",
            "-protocol_whitelist", "file", "-format_whitelist", DEMUXERS, "-i", str(src),
            "-map", f"0:{stream_index}", "-frames:v", "1", "-vf", f"scale={width}:-2", "-q:v", "3",
            "-map_metadata", "-1", str(dst),
        ],
        deadline,
        "decode_failed",
        "frame could not be extracted",
    )
    if not dst.is_file() or dst.stat().st_size == 0:
        raise EngineError("decode_failed", "frame could not be extracted")

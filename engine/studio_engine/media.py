"""Media subprocesses (ffprobe / ffmpeg). Always an argument list, never a shell; stdin closed; bounded by the job deadline."""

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


def run(args: list[str], deadline: float, failure_code: str, failure_message: str) -> bytes:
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
            cfg.ffprobe, "-v", "error", "-protocol_whitelist", "file",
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


def extract_frame(cfg: Config, src: Path, dst: Path, at_ms: int, width: int, deadline: float) -> None:
    run(
        [
            cfg.ffmpeg, "-nostdin", "-hide_banner", "-loglevel", "error", "-y",
            "-threads", str(cfg.threads),
            "-ss", f"{at_ms / 1000:.3f}",
            "-protocol_whitelist", "file", "-i", str(src),
            "-frames:v", "1", "-vf", f"scale={width}:-2", "-q:v", "3",
            "-map_metadata", "-1", str(dst),
        ],
        deadline,
        "decode_failed",
        "frame could not be extracted",
    )
    if not dst.is_file() or dst.stat().st_size == 0:
        raise EngineError("decode_failed", "frame could not be extracted")

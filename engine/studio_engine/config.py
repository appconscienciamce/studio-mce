"""Runtime configuration, read only from STUDIO_ENGINE_* environment variables (master spec §17)."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path


def _int(env: dict[str, str], name: str, default: int, lo: int, hi: int) -> int:
    raw = env.get(name, "").strip()
    if not raw:
        return default
    value = int(raw)
    if not lo <= value <= hi:
        raise ValueError(f"{name} out of range")
    return value


@dataclass(frozen=True)
class Config:
    workdir_root: Path
    input_hosts: frozenset[str]
    threads: int
    ffmpeg: str
    ffprobe: str
    models_dir: Path
    fonts_dir: Path
    local_transcription: bool
    log_level: str
    # Same value as STUDIO_MEDIA_CAPS_DEV.rawVideoMaxDurationMs in the kit. [PENDIENTE: valor final de MCE]
    max_media_ms: int
    # Same value as STUDIO_MEDIA_CAPS_DEV.imageMaxPixels in the kit.
    max_image_pixels: int

    @classmethod
    def from_env(cls, env: dict[str, str] | None = None) -> Config:
        e = dict(os.environ if env is None else env)
        ffmpeg = e.get("STUDIO_ENGINE_FFMPEG_PATH", "").strip() or "ffmpeg"
        hosts = frozenset(
            h.strip().lower() for h in e.get("STUDIO_ENGINE_INPUT_HOSTS", "").split(",") if h.strip()
        )
        level = e.get("STUDIO_ENGINE_LOG_LEVEL", "info").strip() or "info"
        if level not in {"debug", "info", "warn", "error"}:
            raise ValueError("STUDIO_ENGINE_LOG_LEVEL must be debug, info, warn or error")
        return cls(
            workdir_root=Path(e.get("STUDIO_ENGINE_WORKDIR_ROOT", "/work")).resolve(),
            input_hosts=hosts,
            threads=_int(e, "STUDIO_ENGINE_THREADS", 4, 1, 64),
            ffmpeg=ffmpeg,
            ffprobe=_sibling(ffmpeg, "ffprobe"),
            models_dir=Path(e.get("STUDIO_ENGINE_MODELS_DIR", "/opt/studio/models")),
            fonts_dir=Path(e.get("STUDIO_ENGINE_FONTS_DIR", "/opt/studio/fonts")),
            local_transcription=e.get("STUDIO_ENGINE_LOCAL_TRANSCRIPTION", "0").strip() == "1",
            log_level=level,
            max_media_ms=_int(e, "STUDIO_ENGINE_MAX_MEDIA_MS", 20 * 60 * 1000, 1000, 4 * 60 * 60 * 1000),
            max_image_pixels=50_000_000,
        )


def _sibling(ffmpeg: str, name: str) -> str:
    p = Path(ffmpeg)
    if p.parent == Path("."):
        return name
    return str(p.with_name(name + p.suffix))

"""Runtime configuration, read only from STUDIO_ENGINE_* environment variables (master spec §17)."""

from __future__ import annotations

import os
import sys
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


PACKAGED_FONTS = Path(__file__).resolve().parent / "fonts"
WHISPER_MODEL_NAMES = ("large-v3-turbo", "small")


def data_dir(env: dict[str, str]) -> Path:
    """Per-user data folder for the local mode (assets and workdirs)."""
    if env.get("STUDIO_ENGINE_DATA_DIR", "").strip():
        return Path(env["STUDIO_ENGINE_DATA_DIR"].strip())
    home = Path(env.get("HOME") or env.get("USERPROFILE") or Path.home())
    if sys.platform == "win32":
        return Path(env.get("LOCALAPPDATA") or home / "AppData" / "Local") / "studio-engine"
    if sys.platform == "darwin":
        return home / "Library" / "Application Support" / "studio-engine"
    return Path(env.get("XDG_DATA_HOME") or home / ".local" / "share") / "studio-engine"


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
    # "container" (the image: assets provisioned beforehand, never downloaded by a job) or "local" (a person's
    # computer, no Docker: pinned assets are downloaded and checked on first use).
    mode: str = "container"
    asset_downloads: bool = False
    gaze_detection: bool = False
    whisper_model: str = "large-v3-turbo"
    # True when STUDIO_ENGINE_FFMPEG_PATH was set: the local mode then never replaces it with its own build.
    ffmpeg_explicit: bool = False

    @classmethod
    def from_env(cls, env: dict[str, str] | None = None) -> Config:
        e = dict(os.environ if env is None else env)
        mode = e.get("STUDIO_ENGINE_MODE", "container").strip() or "container"
        if mode not in {"container", "local"}:
            raise ValueError("STUDIO_ENGINE_MODE must be container or local")
        local = mode == "local"
        explicit_ffmpeg = e.get("STUDIO_ENGINE_FFMPEG_PATH", "").strip()
        ffmpeg = explicit_ffmpeg or "ffmpeg"
        hosts = frozenset(
            h.strip().lower() for h in e.get("STUDIO_ENGINE_INPUT_HOSTS", "").split(",") if h.strip()
        )
        level = e.get("STUDIO_ENGINE_LOG_LEVEL", "info").strip() or "info"
        if level not in {"debug", "info", "warn", "error"}:
            raise ValueError("STUDIO_ENGINE_LOG_LEVEL must be debug, info, warn or error")
        whisper = e.get("STUDIO_ENGINE_WHISPER_MODEL", "large-v3-turbo").strip() or "large-v3-turbo"
        if whisper not in WHISPER_MODEL_NAMES:
            raise ValueError("STUDIO_ENGINE_WHISPER_MODEL must be large-v3-turbo or small")
        base = data_dir(e) if local else None
        default_root = str(base / "work") if base else "/work"
        default_models = str(base / "assets") if base else "/opt/studio/models"
        default_fonts = str(PACKAGED_FONTS) if local else "/opt/studio/fonts"
        downloads_default = "1" if local else "0"
        return cls(
            workdir_root=Path(e.get("STUDIO_ENGINE_WORKDIR_ROOT", default_root)).resolve(),
            input_hosts=hosts,
            threads=_int(e, "STUDIO_ENGINE_THREADS", 4, 1, 64),
            ffmpeg=ffmpeg,
            ffprobe=_sibling(ffmpeg, "ffprobe"),
            models_dir=Path(e.get("STUDIO_ENGINE_MODELS_DIR", default_models)),
            fonts_dir=Path(e.get("STUDIO_ENGINE_FONTS_DIR", default_fonts)),
            local_transcription=e.get("STUDIO_ENGINE_LOCAL_TRANSCRIPTION", "0").strip() == "1",
            log_level=level,
            max_media_ms=_int(e, "STUDIO_ENGINE_MAX_MEDIA_MS", 20 * 60 * 1000, 1000, 4 * 60 * 60 * 1000),
            max_image_pixels=50_000_000,
            mode=mode,
            asset_downloads=e.get("STUDIO_ENGINE_ASSET_DOWNLOADS", downloads_default).strip() == "1",
            gaze_detection=e.get("STUDIO_ENGINE_GAZE_DETECTION", "0").strip() == "1",
            whisper_model=whisper,
            ffmpeg_explicit=bool(explicit_ffmpeg),
        )


def _sibling(ffmpeg: str, name: str) -> str:
    p = Path(ffmpeg)
    if p.parent == Path():
        return name
    return str(p.with_name(name + p.suffix))

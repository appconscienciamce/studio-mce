"""Turns raw ffprobe output into a ProbeReportV1 and enforces the media allowlist and duration cap."""

from __future__ import annotations

from fractions import Fraction
from typing import Any

from studio_engine.errors import EngineError

CONTAINERS = {"mov,mp4,m4a,3gp,3g2,mj2", "matroska,webm", "mp3", "wav", "ogg", "flac", "aac"}
VIDEO_CODECS = {"h264", "hevc", "vp8", "vp9", "av1", "mpeg4"}
AUDIO_CODECS = {"aac", "mp3", "opus", "vorbis", "flac", "alac", "pcm_s16le", "pcm_s24le", "pcm_f32le"}


def _container(fmt: dict[str, Any], codecs: set[str]) -> str:
    name = str(fmt.get("format_name", ""))
    if name == "mov,mp4,m4a,3gp,3g2,mj2":
        brand = str((fmt.get("tags") or {}).get("major_brand", "")).strip()
        return "mov" if brand.startswith("qt") else "mp4"
    if name == "matroska,webm":
        return "webm" if codecs <= {"vp8", "vp9", "av1", "opus", "vorbis"} else "matroska"
    return name


def _fps(stream: dict[str, Any]) -> float:
    for key in ("avg_frame_rate", "r_frame_rate"):
        try:
            value = Fraction(str(stream.get(key, "0/0")))
        except (ValueError, ZeroDivisionError):
            continue
        if value > 0:
            return round(float(value), 3)
    return 0.0


def _rotation(stream: dict[str, Any]) -> int:
    for side in stream.get("side_data_list") or []:
        if "rotation" in side:
            return int(float(side["rotation"])) % 360
    rotate = (stream.get("tags") or {}).get("rotate")
    return int(float(rotate)) % 360 if rotate is not None else 0


def build_report(raw: dict[str, Any], size_bytes: int, max_media_ms: int, max_pixels: int) -> dict[str, Any]:
    fmt = raw.get("format") or {}
    streams = [s for s in raw.get("streams") or [] if not (s.get("disposition") or {}).get("attached_pic")]
    video = next((s for s in streams if s.get("codec_type") == "video"), None)
    audio = next((s for s in streams if s.get("codec_type") == "audio"), None)
    if video is None and audio is None:
        raise EngineError("unsupported_media", "no audio or video stream")
    if str(fmt.get("format_name", "")) not in CONTAINERS:
        raise EngineError("unsupported_media", "container is not supported")
    if video is not None and video.get("codec_name") not in VIDEO_CODECS:
        raise EngineError("unsupported_media", "video codec is not supported")
    if audio is not None and audio.get("codec_name") not in AUDIO_CODECS:
        raise EngineError("unsupported_media", "audio codec is not supported")
    if video is not None:
        try:
            pixels = int(video["width"]) * int(video["height"])
        except (KeyError, TypeError, ValueError):
            raise EngineError("unsupported_media", "frame size is unknown") from None
        # Decompression bomb: a tiny file can declare a huge frame that would exhaust memory on decode.
        if pixels <= 0 or pixels > max_pixels:
            raise EngineError("unsupported_media", "frame size is not supported")
    try:
        duration_ms = round(float(str(fmt.get("duration"))) * 1000)
    except (TypeError, ValueError):
        raise EngineError("unsupported_media", "duration is unknown") from None
    if duration_ms <= 0:
        raise EngineError("unsupported_media", "duration is unknown")
    if duration_ms > max_media_ms:
        raise EngineError("media_too_long", "media is longer than allowed")
    codecs = {str(s.get("codec_name")) for s in (video, audio) if s is not None}
    return {
        "schema": "studio-probe@1",
        "container": _container(fmt, codecs)[:40],
        "durationMs": duration_ms,
        "sizeBytes": size_bytes,
        "video": None
        if video is None
        else {
            "codec": str(video["codec_name"])[:40],
            "width": int(video["width"]),
            "height": int(video["height"]),
            "fps": _fps(video),
            "rotation": _rotation(video),
        },
        "audio": None
        if audio is None
        else {
            "codec": str(audio["codec_name"])[:40],
            "sampleRate": int(audio["sample_rate"]),
            "channels": int(audio["channels"]),
        },
    }

"""extract_audio: source.* -> audio.flac | audio.mp3 (16 kHz mono by default), for transcription."""

from __future__ import annotations

from studio_engine import media
from studio_engine.errors import EngineError
from studio_engine.jobs.base import JobContext
from studio_engine.jobs.inspect import build_report

# 128 kb/s keeps speech intelligible at a fraction of the FLAC size; providers accept both.
MP3_BITRATE = "128k"


def run_extract_audio(ctx: JobContext) -> list[str]:
    src = ctx.single_input("source")
    ctx.emitter.progress(10, "probing")
    raw = media.probe(ctx.cfg, src, ctx.deadline)
    report = build_report(raw, src.stat().st_size, ctx.cfg.max_media_ms, ctx.cfg.max_image_pixels)
    if report["audio"] is None:
        raise EngineError("unsupported_media", "source has no audio stream")

    fmt = ctx.params.get("format", "flac")
    rate = int(ctx.params.get("sampleRate", 16000))
    channels = int(ctx.params.get("channels", 1))
    name = f"audio.{fmt}"
    dst = ctx.wd.output_path(name)
    if fmt == "flac":
        codec = ["-c:a", "flac", "-compression_level", "5"]
    else:
        codec = ["-c:a", "libmp3lame", "-b:a", MP3_BITRATE]

    ctx.emitter.progress(30, "extracting")
    media.run(
        [
            *media.ffmpeg_head(ctx.cfg), "-i", str(src),
            "-map", "0:a:0", "-vn", "-sn", "-dn", "-ac", str(channels), "-ar", str(rate), *codec,
            "-map_metadata", "-1", str(dst),
        ],
        ctx.deadline,
        "decode_failed",
        "audio could not be extracted",
    )
    if not dst.is_file() or dst.stat().st_size == 0:
        raise EngineError("decode_failed", "audio could not be extracted")
    ctx.output_meta[name] = {"durationMs": int(report["durationMs"])}
    ctx.emitter.progress(95, "encoding")
    return [name]

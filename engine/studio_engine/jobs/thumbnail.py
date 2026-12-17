from __future__ import annotations

from studio_engine import media
from studio_engine.errors import EngineError
from studio_engine.jobs.base import JobContext
from studio_engine.jobs.inspect import build_report


def run_thumbnail(ctx: JobContext) -> list[str]:
    src = ctx.single_input("source")
    ctx.emitter.progress(30, "probing")
    raw = media.probe(ctx.cfg, src, ctx.deadline)
    report = build_report(raw, src.stat().st_size, ctx.cfg.max_media_ms, ctx.cfg.max_image_pixels)
    if report["video"] is None:
        raise EngineError("unsupported_media", "source has no video stream")
    ctx.emitter.progress(60, "rendering")
    # A timestamp past the end is clamped to the last frame instead of failing the job.
    at = min(ctx.params["atMs"], max(0, report["durationMs"] - 50))
    media.extract_frame(ctx.cfg, src, ctx.wd.output_path("thumb.jpg"), at, ctx.params["width"], ctx.deadline)
    return ["thumb.jpg"]

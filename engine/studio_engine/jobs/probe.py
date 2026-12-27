from __future__ import annotations

import json

from studio_engine import media
from studio_engine.jobs.base import JobContext
from studio_engine.jobs.inspect import build_report, primary_video_index


def run_probe(ctx: JobContext) -> list[str]:
    src = ctx.single_input("source")
    ctx.emitter.progress(40, "probing")
    raw = media.probe(ctx.cfg, src, ctx.deadline)
    report = build_report(raw, src.stat().st_size, ctx.cfg.max_media_ms, ctx.cfg.max_image_pixels)
    out = ctx.wd.output_path("probe.json")
    out.write_text(json.dumps(report, ensure_ascii=False, sort_keys=True, separators=(",", ":")), encoding="utf-8")
    names = ["probe.json"]
    if report["video"] is not None:
        ctx.emitter.progress(70, "rendering")
        at = min(ctx.params.get("thumbnailAtMs", 1000), max(0, report["durationMs"] - 50))
        width = ctx.params.get("thumbnailWidth", 360)
        thumb = ctx.wd.output_path("thumb.jpg")
        media.extract_frame(ctx.cfg, src, thumb, at, width, ctx.deadline, primary_video_index(raw))
        names.append("thumb.jpg")
    return names

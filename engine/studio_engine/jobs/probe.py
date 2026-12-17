from __future__ import annotations

import json

from studio_engine import media
from studio_engine.jobs.base import JobContext
from studio_engine.jobs.inspect import build_report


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
        media.extract_frame(
            ctx.cfg, src, ctx.wd.output_path("thumb.jpg"), at, ctx.params.get("thumbnailWidth", 360), ctx.deadline
        )
        names.append("thumb.jpg")
    return names

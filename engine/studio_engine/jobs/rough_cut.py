"""rough_cut: transcript.json (+ source.* only with gazeDetection) -> edl.json (EdlV1)."""

from __future__ import annotations

import json

from studio_engine import gaze, media
from studio_engine.cut_rules import rough_cut
from studio_engine.jobs.base import JobContext
from studio_engine.jobs.inspect import build_report
from studio_engine.reel_docs import read_json, validate_edl, validate_transcript


def _gaze_samples(ctx: JobContext) -> list[gaze.Sample] | None:
    src = ctx.single_input("source")  # the contract requires it whenever gazeDetection is asked
    if not ctx.cfg.gaze_detection:
        ctx.emitter.log("warn", "gaze detection is not enabled in this engine; cut made without it")
        return None
    report = build_report(media.probe(ctx.cfg, src, ctx.deadline), src.stat().st_size, ctx.cfg.max_media_ms,
                          ctx.cfg.max_image_pixels)
    video = report["video"]
    if video is None:
        ctx.emitter.log("warn", "source has no video; cut made without gaze detection")
        return None
    samples = gaze.analyze(ctx.cfg, src, int(video["width"]), int(video["height"]), int(video["rotation"]),
                           int(report["durationMs"]), ctx.deadline, lambda m: ctx.emitter.log("info", m),
                           lambda share: ctx.emitter.progress(10 + 70 * share, "gaze"))
    faces = sum(1 for _ms, looking in samples if looking is not None)
    ctx.emitter.log("info", f"gaze samples: {len(samples)}, with a face: {faces}")
    return samples


def run_rough_cut(ctx: JobContext) -> list[str]:
    ctx.emitter.progress(5, "reading")
    transcript = validate_transcript(read_json(ctx.single_input("transcript"), "transcript"))
    samples = _gaze_samples(ctx) if ctx.params.get("gazeDetection", False) else None
    ctx.emitter.progress(85, "cutting")
    edl = validate_edl(rough_cut(transcript, ctx.params, samples))
    ctx.wd.output_path("edl.json").write_text(
        json.dumps(edl, ensure_ascii=False, sort_keys=True, separators=(",", ":")), encoding="utf-8"
    )
    kept = sum(c["outMs"] - c["inMs"] for c in edl["clips"])
    ctx.emitter.log("info", f"phrases: {len(edl['decisions'])}, clips: {len(edl['clips'])}, kept ms: {kept}")
    return ["edl.json"]

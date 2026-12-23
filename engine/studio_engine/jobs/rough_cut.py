"""rough_cut: transcript.json (+ source.* only with gazeDetection) -> edl.json (EdlV1)."""

from __future__ import annotations

import json

from studio_engine.cut_rules import rough_cut
from studio_engine.jobs.base import JobContext
from studio_engine.reel_docs import read_json, validate_edl, validate_transcript


def run_rough_cut(ctx: JobContext) -> list[str]:
    ctx.emitter.progress(10, "reading")
    transcript = validate_transcript(read_json(ctx.single_input("transcript"), "transcript"))
    if ctx.params.get("gazeDetection", False):
        ctx.single_input("source")  # the contract requires it; checked even though it is not read yet
        # Gaze detection needs a face model that this engine version does not ship (COMPATIBILITY_REPORT).
        ctx.emitter.log("warn", "gaze detection is not available in this engine version; cut made without it")
    ctx.emitter.progress(40, "cutting")
    edl = validate_edl(rough_cut(transcript, ctx.params))
    ctx.wd.output_path("edl.json").write_text(
        json.dumps(edl, ensure_ascii=False, sort_keys=True, separators=(",", ":")), encoding="utf-8"
    )
    kept = sum(c["outMs"] - c["inMs"] for c in edl["clips"])
    ctx.emitter.log("info", f"phrases: {len(edl['decisions'])}, clips: {len(edl['clips'])}, kept ms: {kept}")
    return ["edl.json"]

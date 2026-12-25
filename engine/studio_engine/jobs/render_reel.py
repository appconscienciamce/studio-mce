"""render_reel: source + transcript.json + edl.json (or params.edl) + music? + photos -> final.mp4 + cover.jpg.

final.mp4 is H.264/AAC, 1080x1920, 30 fps, faststart, without edit lists, inside INSTAGRAM_LIMITS.reel.
"""

from __future__ import annotations

import shutil

from studio_engine import media
from studio_engine.errors import EngineError
from studio_engine.jobs.base import JobContext
from studio_engine.jobs.inspect import build_report, primary_video_index
from studio_engine.reel_docs import read_json, validate_edl, validate_transcript
from studio_engine.render.captions import H, W, build_ass
from studio_engine.render.graph import PhotoSlot, build_graph
from studio_engine.render.timeline import FPS, build_timeline

VIDEO_ARGS = [
    "-c:v", "libx264", "-preset", "veryfast", "-crf", "21", "-profile:v", "high", "-level:v", "4.1",
    "-pix_fmt", "yuv420p", "-r", str(FPS), "-g", str(FPS * 2), "-keyint_min", str(FPS * 2), "-sc_threshold", "0",
    # No B-frames: without edit lists (an Instagram requirement) their reorder delay would start the video
    # two frames after the audio.
    "-bf", "0", "-maxrate", "12M", "-bufsize", "24M",
    "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv",
]
AUDIO_ARGS = ["-c:a", "aac", "-b:a", "128k", "-ar", "48000", "-ac", "2"]
MP4_ARGS = ["-movflags", "+faststart", "-use_editlist", "0", "-map_metadata", "-1", "-map_chapters", "-1"]


def _input_named(ctx: JobContext, name: str) -> str:
    if name not in {i["name"] for i in ctx.job["inputs"]}:
        raise EngineError("invalid_input", "a referenced input is missing")
    return str(ctx.wd.input_path(name))


def run_render_reel(ctx: JobContext) -> list[str]:
    p = ctx.params
    style = p["style"]
    src = ctx.single_input("source")
    ctx.emitter.progress(5, "probing")
    raw = media.probe(ctx.cfg, src, ctx.deadline)
    report = build_report(raw, src.stat().st_size, ctx.cfg.max_media_ms, ctx.cfg.max_image_pixels)
    if report["video"] is None:
        raise EngineError("unsupported_media", "source has no video stream")
    video_index = primary_video_index(raw)

    transcript = validate_transcript(read_json(ctx.single_input("transcript"), "transcript"))
    edl = validate_edl(p["edl"]) if "edl" in p else validate_edl(read_json(ctx.single_input("edl"), "edl"))
    ctx.emitter.progress(15, "cutting")
    timeline = build_timeline(edl, int(report["durationMs"]))

    # Input order: 0 source, then music, then photos, then the silent track when the source has no audio.
    args = [*media.ffmpeg_head(ctx.cfg), "-i", str(src)]
    next_index = 1
    music_index = None
    if p.get("music"):
        args += ["-stream_loop", "-1", *media.input_args(), "-i", _input_named(ctx, p["music"]["input"])]
        music_index, next_index = next_index, next_index + 1
    photos: list[PhotoSlot] = []
    if style == "basic_photos":
        for ph in p.get("photos") or []:
            start = int(ph["atMs"])
            if start >= timeline.duration_ms:
                continue
            end = min(start + int(ph["durationMs"]), timeline.duration_ms)
            # image2 without patterns: a crafted name can never expand to other files.
            args += ["-loop", "1", "-framerate", str(FPS), "-t", f"{(end - start) / 1000:.3f}",
                     "-f", "image2", "-pattern_type", "none", "-protocol_whitelist", "file",
                     "-i", _input_named(ctx, ph["input"])]
            photos.append(PhotoSlot(next_index, start, end))
            next_index += 1
    elif p.get("photos"):
        ctx.emitter.log("warn", f"photos are only used by basic_photos; {len(p['photos'])} ignored")
    has_audio = report["audio"] is not None
    silence_index = None
    if not has_audio:
        args += ["-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo"]
        silence_index = next_index

    ass = ctx.wd.tmp_path("captions.ass")
    ass.write_text(build_ass(transcript, timeline, style, p), encoding="utf-8")
    # The fonts are copied next to the captions and named relatively: a filter argument cannot hold every
    # absolute path safely (a Windows drive colon is a separator there).
    fonts = ctx.wd.tmp / "fonts"
    fonts.mkdir(exist_ok=True)
    if ctx.cfg.fonts_dir.is_dir():
        for f in sorted(ctx.cfg.fonts_dir.glob("*.ttf")):
            shutil.copyfile(f, fonts / f.name)
    graph = ctx.wd.tmp_path("graph.txt")
    music_level = p["music"]["level"] if p.get("music") else "soft"
    graph.write_text(
        build_graph(timeline, style, video_index, has_audio, music_index, music_level, photos,
                    "fonts" if any(fonts.iterdir()) else None, silence_index),
        encoding="utf-8",
    )

    final = ctx.wd.output_path("final.mp4")
    ctx.emitter.progress(25, "rendering")
    media.run(
        [*args, *media.filter_script_args(ctx.cfg, graph.name), "-map", "[vout]", "-map", "[aout]",
         *VIDEO_ARGS, *AUDIO_ARGS, "-t", f"{timeline.duration_ms / 1000:.3f}", *MP4_ARGS, str(final)],
        ctx.deadline,
        "decode_failed",
        "reel could not be rendered",
        cwd=ctx.wd.tmp,
    )
    if not final.is_file() or final.stat().st_size == 0:
        raise EngineError("decode_failed", "reel could not be rendered")

    ctx.emitter.progress(90, "encoding")
    out = build_report(media.probe(ctx.cfg, final, ctx.deadline), final.stat().st_size, ctx.cfg.max_media_ms,
                       ctx.cfg.max_image_pixels)
    if out["video"] is None or (out["video"]["width"], out["video"]["height"]) != (W, H):
        raise EngineError("internal", "rendered reel has an unexpected frame size")
    cover = ctx.wd.output_path("cover.jpg")
    at = min(1000, max(0, out["durationMs"] // 2))
    media.extract_frame(ctx.cfg, final, cover, at, W, ctx.deadline, 0)
    ctx.output_meta["final.mp4"] = {"width": W, "height": H, "durationMs": int(out["durationMs"])}
    for f in (ass, graph):
        f.unlink(missing_ok=True)
    shutil.rmtree(fonts, ignore_errors=True)
    return ["final.mp4", "cover.jpg"]

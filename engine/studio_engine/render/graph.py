"""ffmpeg filter graph for a reel: cut, frame to 1080x1920, photos, text layer, voice and music.

The graph is written to a file and passed as a filter script, so its size never hits the argument limit.
Nothing in it comes from a person: times are integers, file names are fixed, text lives in the ASS file.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

from studio_engine.render.captions import CINEMA_WINDOW_H, CINEMA_WINDOW_Y, H, W
from studio_engine.render.timeline import FPS, SAMPLE_RATE, Timeline

MUSIC_VOLUME = {"soft": 0.12, "medium": 0.2, "strong": 0.32}
_SAFE_PATH = re.compile(r"^[A-Za-z0-9_./-]+$")


@dataclass(frozen=True)
class PhotoSlot:
    input_index: int
    start_ms: int
    end_ms: int


def _s(ms: int) -> str:
    return f"{ms / 1000:.3f}"


def _cover(width: int, height: int) -> str:
    return f"scale={width}:{height}:force_original_aspect_ratio=increase,crop={width}:{height},setsar=1"


def build_graph(
    timeline: Timeline,
    style: str,
    video_index: int,
    has_audio: bool,
    music_index: int | None,
    music_level: str,
    photos: list[PhotoSlot],
    fonts_dir: str | None,
    silence_index: int | None,
) -> str:
    """`fonts_dir` is a folder relative to the render's working directory, or None for the system fonts."""
    lines: list[str] = []
    # One pass with select/aselect: trim+concat on a shared input would queue every decoded frame in memory.
    # fps= makes the video constant-rate and asetnsamples cuts audio in one-frame blocks, so both select the same
    # instants (frame k is t = k/FPS) and renumbering (N/FPS, N/SR) gives exact, in-sync output times.
    keep = "+".join(f"between(t,{c.in_f}/{FPS},({c.out_f}-0.5)/{FPS})" for c in timeline.clips)
    lines.append(f"[0:{video_index}]fps={FPS},select='{keep}',setpts=N/{FPS}/TB[vcut]")
    if has_audio:
        lines.append(f"[0:a:0]aresample={SAMPLE_RATE}:first_pts=0,aformat=channel_layouts=stereo,"
                     f"asetnsamples=n={SAMPLE_RATE // FPS}:p=0,aselect='{keep}',asetpts=N/SR/TB[voice0]")
    else:
        lines.append(f"[{silence_index}:a]atrim=end={_s(timeline.duration_ms)},asetpts=PTS-STARTPTS[voice0]")

    # Frame: every style ends as 1080x1920, 30 fps.
    if style == "cinema":
        lines.append(f"[vcut]{_cover(W, CINEMA_WINDOW_H)},fps={FPS}[win]")
        lines.append(f"color=c=black:s={W}x{H}:r={FPS}:d={_s(timeline.duration_ms)}[bg]")
        lines.append(f"[bg][win]overlay=x=0:y={CINEMA_WINDOW_Y}:shortest=1[vframe]")
    else:
        lines.append(f"[vcut]{_cover(W, H)},fps={FPS}[vframe]")

    last = "vframe"
    for k, p in enumerate(photos):
        # A JPEG is full range: converted to video (tv) range here, or newer encoders tag the whole reel yuvj420p.
        lines.append(f"[{p.input_index}:v]{_cover(W, H)},scale=out_range=tv,fps={FPS},format=yuv420p,"
                     f"setpts=PTS-STARTPTS+{_s(p.start_ms)}/TB[ph{k}]")
        lines.append(f"[{last}][ph{k}]overlay=eof_action=pass:enable='between(t,{_s(p.start_ms)},{_s(p.end_ms)})'"
                     f"[vp{k}]")
        last = f"vp{k}"

    fonts = f":fontsdir={fonts_dir}" if fonts_dir and _SAFE_PATH.match(fonts_dir) else ""
    lines.append(f"[{last}]ass=captions.ass{fonts},format=yuv420p[vout]")

    lines.append("[voice0]highpass=f=70,loudnorm=I=-16:TP=-1.5:LRA=11,aresample=48000[voice]")
    if music_index is None:
        lines.append("[voice]anull[aout]")
    else:
        vol = MUSIC_VOLUME[music_level]
        lines.append("[voice]asplit=2[vmix][vkey]")
        lines.append(f"[{music_index}:a:0]aresample=48000,aformat=channel_layouts=stereo,"
                     f"atrim=end={_s(timeline.duration_ms)},volume={vol}[mus]")
        # Ducking: the music dips while someone speaks and comes back in the pauses.
        lines.append("[mus][vkey]sidechaincompress=threshold=0.02:ratio=6:attack=15:release=350[duck]")
        lines.append("[vmix][duck]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.95[aout]")
    return ";\n".join(lines) + "\n"

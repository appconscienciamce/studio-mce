"""Source time -> output time. The reel is the EDL clips played back to back.

Cuts are snapped to the 30 fps frame grid. Video keeps whole frames and audio is cut in blocks of exactly one
frame (1600 samples at 48 kHz), so both cut at the same instants and stay in sync after any number of cuts.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from studio_engine.errors import EngineError

FPS = 30
SAMPLE_RATE = 48_000
# Shorter pieces than this are dropped: they render as a flash.
MIN_CLIP_FRAMES = 3


def frame_of(ms: int) -> int:
    return round(ms * FPS / 1000)


def ms_of(frame: int) -> int:
    return round(frame * 1000 / FPS)


@dataclass(frozen=True)
class Clip:
    in_f: int
    out_f: int  # exclusive
    offset_f: int  # first output frame of the clip

    @property
    def in_ms(self) -> int:
        return ms_of(self.in_f)

    @property
    def out_ms(self) -> int:
        return ms_of(self.out_f)


@dataclass(frozen=True)
class Timeline:
    clips: tuple[Clip, ...]

    @property
    def frames(self) -> int:
        last = self.clips[-1]
        return last.offset_f + last.out_f - last.in_f

    @property
    def duration_ms(self) -> int:
        return ms_of(self.frames)

    def map_range(self, start_ms: int, end_ms: int) -> tuple[int, int] | None:
        """Output range (ms) of a source range, or None if no part of it survives the cut."""
        for c in self.clips:
            a, b = max(start_ms, c.in_ms), min(end_ms, c.out_ms)
            if b > a or (a == b and c.in_ms <= a < c.out_ms):
                base = ms_of(c.offset_f) - c.in_ms
                return base + a, base + max(b, a + 1)
        return None


def build_timeline(edl: dict[str, Any], source_duration_ms: int) -> Timeline:
    clips: list[Clip] = []
    offset = 0
    last_out = 0
    end_f = frame_of(source_duration_ms)
    for c in edl["clips"]:
        a = max(frame_of(int(c["inMs"])), last_out)
        b = min(frame_of(int(c["outMs"])), end_f)
        if b - a < MIN_CLIP_FRAMES:
            continue
        clips.append(Clip(a, b, offset))
        offset += b - a
        last_out = b
    if not clips:
        raise EngineError("invalid_input", "the edit keeps nothing to render")
    return Timeline(tuple(clips))

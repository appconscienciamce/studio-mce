"""Text layer of a reel as an ASS subtitle file: captions, title, fixed phrase and call to action.

Every string here comes from a person (transcript, title, CTA). It is data: `ass_text` strips control
characters and neutralises the characters that ASS reads as markup, so no text can inject override tags.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Any

from studio_engine.render.timeline import Timeline

W, H = 1080, 1920
# Cinema: a 4:3 window centred on a black frame.
CINEMA_WINDOW_H = 810
CINEMA_WINDOW_Y = (H - CINEMA_WINDOW_H) // 2
CTA_MS = 3_000
JOIN_GAP_MS = 300

_CONTROL = re.compile(r"[\x00-\x1f\x7f-\x9f\u2028\u2029]")


def ass_text(value: str, limit: int = 300) -> str:
    s = _CONTROL.sub(" ", value)[:limit]
    return s.replace("\\", "\uff3c").replace("{", "\uff5b").replace("}", "\uff5d").strip()


def _ts(ms: int) -> str:
    cs = max(0, ms) // 10
    return f"{cs // 360000}:{cs // 6000 % 60:02d}:{cs // 100 % 60:02d}.{cs % 100:02d}"


@dataclass(frozen=True)
class Look:
    """Per-style typography. Font names are family names of the files shipped in studio_engine/fonts."""

    caption_font: str
    caption_size: int
    caption_margin_v: int
    words_per_caption: int
    emphasis_font: str
    emphasis_italic: bool
    uppercase: bool
    title: bool
    fixed_phrase: bool


LOOKS: dict[str, Look] = {
    "basic": Look("Montserrat ExtraBold", 76, 560, 3, "Playfair Display", True, False, True, False),
    "basic_photos": Look("Montserrat ExtraBold", 76, 560, 3, "Playfair Display", True, False, True, False),
    "cinema": Look("Nunito ExtraLight Black", 68, H - CINEMA_WINDOW_Y - CINEMA_WINDOW_H + 70, 2,
                   "Nunito ExtraLight Black", False, False,
                   False, True),
    "clean_talk": Look("Inter", 58, 380, 5, "Inter", False, False, False, False),
}

WHITE, BLACK, ACCENT = "&H00FFFFFF", "&H00000000", "&H0000D7FF"
BOX = "&H80000000"  # 50 % black


def _header(look: Look) -> str:
    fmt = ("Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, "
           "Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, "
           "MarginL, MarginR, MarginV, Encoding")

    def style(name: str, font: str, size: int, colour: str, italic: bool, border: int, outline: int, shadow: int,
              align: int, margin_v: int, box: str = BLACK) -> str:
        # With BorderStyle 3 libass paints the opaque box in OutlineColour, so the box colour goes there.
        return (f"Style: {name},{font},{size},{colour},{colour},{box},{BLACK},0,{-1 if italic else 0},0,0,100,100,"
                f"0,0,{border},{outline},{shadow},{align},90,90,{margin_v},1")

    styles = [
        style("Caption", look.caption_font, look.caption_size, WHITE, False, 1, 5, 2, 2, look.caption_margin_v),
        style("Title", "Montserrat ExtraBold", 64, WHITE, False, 3, 18, 0, 8, 250, BOX),
        style("Fixed", "Inter", 60, WHITE, False, 1, 0, 0, 2, H - CINEMA_WINDOW_Y + 50),
        style("Cta", "Montserrat ExtraBold", 56, BLACK, False, 3, 20, 0, 2, 300, WHITE),
    ]
    return ("[Script Info]\nScriptType: v4.00+\nPlayResX: 1080\nPlayResY: 1920\nWrapStyle: 0\n"
            "ScaledBorderAndShadow: yes\nYCbCr Matrix: TV.709\n\n[V4+ Styles]\n" + fmt + "\n" + "\n".join(styles)
            + "\n\n[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n")


def _event(start: int, end: int, style: str, text: str, layer: int = 0) -> str:
    return f"Dialogue: {layer},{_ts(start)},{_ts(end)},{style},,0,0,0,,{text}\n"


def _emphasis(word: str, look: Look) -> str:
    italic = "\\i1" if look.emphasis_italic else ""
    return f"{{\\fn{look.emphasis_font}{italic}\\c{ACCENT}}}{word}{{\\r}}"


def caption_groups(transcript: dict[str, Any], timeline: Timeline, per_group: int) -> list[list[tuple[int, int, int]]]:
    """Words that survive the cut, as (word index, out start, out end), grouped for on-screen captions."""
    groups: list[list[tuple[int, int, int]]] = []
    cur: list[tuple[int, int, int]] = []
    for i, w in enumerate(transcript["words"]):
        mapped = timeline.map_range(int(w["startMs"]), int(w["endMs"]))
        if mapped is None:
            continue
        if cur and (len(cur) >= per_group or mapped[0] - cur[-1][2] > 400
                    or re.search(r"[.,;:!?]$", transcript["words"][cur[-1][0]]["text"])):
            groups.append(cur)
            cur = []
        cur.append((i, mapped[0], mapped[1]))
    if cur:
        groups.append(cur)
    return groups


def _wrap_two_lines(text: str) -> str:
    words = text.split()
    if len(words) < 4:
        return text
    best = min(range(1, len(words)), key=lambda k: abs(len(" ".join(words[:k])) - len(" ".join(words[k:]))))
    return " ".join(words[:best]) + "\\N" + " ".join(words[best:])


def build_ass(transcript: dict[str, Any], timeline: Timeline, style: str, params: dict[str, Any]) -> str:
    look = LOOKS[style]
    total = timeline.duration_ms
    out = [_header(look)]
    title = ass_text(params.get("title") or "", 140)
    fixed = ass_text(params.get("fixedPhrase") or "", 140) or (title if look.fixed_phrase else "")
    cta = ass_text(params.get("cta") or "", 80)
    if look.title and title:
        out.append(_event(0, total, "Title", _wrap_two_lines(title), 2))
    if look.fixed_phrase and fixed:
        out.append(_event(0, total, "Fixed", _wrap_two_lines(fixed), 2))
    if cta:
        out.append(_event(max(0, total - CTA_MS), total, "Cta", cta, 3))

    captions = params.get("captions") or {}
    if captions.get("enabled"):
        emphasis = set(captions.get("emphasisWordIndexes") or [])
        groups = caption_groups(transcript, timeline, look.words_per_caption)
        for n, g in enumerate(groups):
            start = g[0][1]
            end = g[-1][2]
            if n + 1 < len(groups) and groups[n + 1][0][1] - end < JOIN_GAP_MS:
                end = groups[n + 1][0][1]  # no flicker between consecutive captions
            parts = []
            for idx, _a, _b in g:
                word = ass_text(transcript["words"][idx]["text"], 100)
                if look.uppercase:
                    word = word.upper()
                parts.append(_emphasis(word, look) if idx in emphasis else word)
            out.append(_event(start, max(end, start + 1), "Caption", " ".join(parts), 1))
    return "".join(out)

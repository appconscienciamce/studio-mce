"""Rough cut rules: TranscriptV1 (+ optional gaze samples) -> EdlV1. Pure and deterministic (same input, same EDL).

Ported from the current editor's cut, keeping what can be decided from the transcript, plus the optional gaze rule
fed with samples computed by studio_engine.gaze. Each rule, and where it
comes from, is documented in docs/integration/ROUGH_CUT_RULES.md.

The EDL works at phrase level: a phrase is kept, dropped or sent to review. Rules that would cut only part of a
phrase (a retake inside it, a spoken correction) send the whole phrase to review so a person decides.
`review` phrases are left out of `clips`, like the current editor, until someone keeps them.
"""

from __future__ import annotations

import re
import unicodedata
from bisect import bisect_left, bisect_right
from dataclasses import dataclass, field
from difflib import SequenceMatcher
from typing import Any

# Padding around speech, so cuts land in the silence and not on the first/last syllable.
LEAD_MS = 120
TAIL_MS = 200
# Never pad into the next/previous phrase: keep this gap to its words.
GUARD_MS = 30
# A retake is searched for in the following phrases up to this distance.
RETAKE_WINDOW_MS = 45_000
# An off-camera exchange stands alone: this much silence before and after it.
ISOLATED_GAP_MS = 1_200

FILLER = re.compile(r"^(e+h*|e+m+|m+|h+m+|a+h+|a+|u+h*m*|u+m+|i+m*|o+h+|ajam|aja|eeh)$")
CONNECTORS = {"que", "y", "o", "pero", "como", "porque", "entonces", "este", "es", "de", "en", "a", "el", "la"}
CORRECTION_MARKERS = {"no", "perdon", "mejor"}
DIALOGUE = ("lo dijiste", "queda mal", "no ya se", "por que", "no era asi", "te parece", "esta bien asi",
            "lo hago de nuevo", "otra vez", "corta", "arranco de nuevo")
SHORT_REPLIES = (["no", "ya"], ["bueno", "asi"], ["si", "si"])


def norm(text: str) -> str:
    s = unicodedata.normalize("NFD", text.lower())
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    return re.sub(r"[^\w\s]", "", s).strip()


@dataclass
class Phrase:
    id: str
    words: list[dict[str, Any]]
    start: int
    end: int
    tok: list[str]
    text: str
    verdict: str = "keep"
    reason: str | None = None
    notes: list[str] = field(default_factory=list)

    def mark(self, verdict: str, reason: str) -> None:
        # drop wins over review, review over keep: a later, weaker rule never undoes a stronger one.
        rank = {"keep": 0, "review": 1, "drop": 2}
        if rank[verdict] > rank[self.verdict]:
            self.verdict, self.reason = verdict, reason


def _phrases(transcript: dict[str, Any]) -> list[Phrase]:
    words = transcript["words"]
    out = []
    for p in sorted(transcript["phrases"], key=lambda p: (words[p["wordStart"]]["startMs"], p["id"])):
        ws = words[p["wordStart"] : p["wordEnd"] + 1]
        out.append(
            Phrase(
                id=p["id"], words=ws, start=min(w["startMs"] for w in ws), end=max(w["endMs"] for w in ws),
                tok=[norm(w["text"]) for w in ws], text=" ".join(w["text"] for w in ws),
            )
        )
    return out


def _coverage(p: list[str], q: list[str]) -> float:
    """Share of p said again in q. A retake repeats what was said; two phrases that only start alike do not."""
    if not p:
        return 0.0
    return sum(b.size for b in SequenceMatcher(None, p, q, autojunk=False).get_matching_blocks()) / len(p)


def _is_retake_of(fi: Phrase, fj: Phrase) -> bool:
    p, q = fi.tok, fj.tok
    if not p or not q:
        return False
    if len(q) < 4 and len(p) > len(q) + 2:  # a short "pero bueno" does not replace a whole phrase
        return False
    k = min(len(p), len(q))
    sim = SequenceMatcher(None, p[:k], q[:k], autojunk=False).ratio()
    cov = _coverage(p, q)
    started = len(p) <= 3 and q[: len(p)] == p and fi.text.rstrip().endswith(("...", "-", ","))
    same_start = len(p) >= 2 and len(q) >= 2 and p[:2] == q[:2]
    similar = same_start or (k >= 3 and sim >= 0.72) or (k >= 4 and p[0] == q[0] and sim >= 0.55)
    return started or (cov >= 0.6 and similar)


def _retaken_midway(fi: Phrase, fj: Phrase) -> bool:
    """The new take starts in the middle of this phrase ("...a su integridad" -> "sino algo integrado...")."""
    p, q = fi.tok, fj.tok
    if len(q) < 3:
        return False
    return any(p[pos : pos + 3] == q[:3] and _coverage(p[pos:], q) >= 0.6 for pos in range(1, len(p) - 2))


def _internal_retake(f: Phrase) -> bool:
    """Three words repeated close together inside one phrase, when the first try did not close with punctuation."""
    t, ws = f.tok, f.words
    for k in range(len(t) - 3):
        for m in range(k + 3, min(len(t) - 2, k + 9)):
            if t[k : k + 3] != t[m : m + 3]:
                continue
            closed = any(
                re.search(r"[.,;:!?]$", ws[q]["text"]) and not ws[q]["text"].endswith("...") for q in range(k, m)
            )
            if not closed:
                return True
    return False


def _spoken_correction(f: Phrase) -> bool:
    """"...con su conocimiento, no, uniendo su...": a marker followed by words already said just before."""
    t = f.tok
    for pos in range(1, len(t) - 2):
        if t[pos] in CORRECTION_MARKERS and pos + 3 < len(t):
            nxt = t[pos + 1 : pos + 3]
            for k in range(0, pos - 1):
                if k > 0 and t[k - 1] == t[pos]:  # "no es tu ego, no es tu mente" is structure, not a correction
                    continue
                if t[k : k + 2] == nxt:
                    return True
    return False


def _isolated(fs: list[Phrase], i: int) -> bool:
    before = fs[i].start - fs[i - 1].end if i > 0 else ISOLATED_GAP_MS
    after = fs[i + 1].start - fs[i].end if i + 1 < len(fs) else ISOLATED_GAP_MS
    return before >= ISOLATED_GAP_MS and after >= ISOLATED_GAP_MS


def _apply_rules(fs: list[Phrase], retakes: bool) -> None:
    if retakes:
        for f in fs:
            if len(f.tok) == 1 and f.tok[0] in CONNECTORS and f.text.rstrip().endswith("..."):
                f.mark("drop", "retake")  # a lone connector abandoned between pauses
        for i, fi in enumerate(fs):
            if fi.verdict != "keep":
                continue
            for fj in fs[i + 1 :]:
                if fj.start - fi.end > RETAKE_WINDOW_MS:
                    break
                if _is_retake_of(fi, fj):
                    fi.mark("drop", "retake")
                    break
                if _retaken_midway(fi, fj):
                    fi.mark("review", "retake")
                    break
        for f in fs:
            if f.verdict == "keep" and (_internal_retake(f) or _spoken_correction(f)):
                f.mark("review", "retake")

    for i, f in enumerate(fs):  # someone talking to the camera operator
        joined = " ".join(f.tok)
        questions = f.text.count("?") >= 2 and _isolated(fs, i)
        if f.verdict == "keep" and (questions or sum(d in joined for d in DIALOGUE) >= 2):
            f.mark("review", "off_camera")
    for i, f in enumerate(fs):
        short_q = len(f.tok) <= 4 and re.search(r"[¿?]", f.text) is not None and _isolated(fs, i)
        if f.verdict == "keep" and (short_q or (len(f.tok) <= 4 and f.tok[:2] in SHORT_REPLIES)):
            f.mark("review", "off_camera")
    for i in range(1, len(fs)):  # what follows an off-camera exchange closely is part of it
        f, prev = fs[i], fs[i - 1]
        if prev.reason == "off_camera" and f.verdict == "keep" and f.start - prev.end < 2_500 and len(f.tok) <= 6:
            f.mark("review", "off_camera")

    for f in fs:  # loose filler sounds or words the transcriber barely recognised
        if f.verdict == "keep" and len(f.tok) <= 2 and f.end - f.start < 800:
            filler = all(FILLER.match(x) for x in f.tok if x)
            confs = [w["confidence"] for w in f.words if w.get("confidence") is not None]
            unsure = bool(confs) and sum(confs) / len(confs) < 0.3 and f.end - f.start < 500
            if filler or unsure:
                f.mark("review", "mumble")


def _clips(fs: list[Phrase], duration_ms: int, silence_min_ms: int) -> list[dict[str, int]]:
    removed = [(f.start, f.end) for f in fs if f.verdict != "keep"]
    segments: list[list[int]] = []
    for idx, f in enumerate(fs):
        if f.verdict != "keep":
            continue
        seg = [[f.words[0]["startMs"], f.words[0]["endMs"]]]
        for w in f.words[1:]:
            if w["startMs"] - seg[-1][1] > silence_min_ms:
                seg.append([w["startMs"], w["endMs"]])
            else:
                seg[-1][1] = max(seg[-1][1], w["endMs"])
        prev_end = fs[idx - 1].end if idx > 0 else None
        next_start = fs[idx + 1].start if idx + 1 < len(fs) else None
        for a, b in seg:
            lo = a - LEAD_MS if prev_end is None else max(a - LEAD_MS, min(a, prev_end + GUARD_MS))
            hi = b + TAIL_MS if next_start is None else min(b + TAIL_MS, max(b, next_start - GUARD_MS))
            segments.append([max(0, lo), min(duration_ms, hi)])
    segments.sort()
    merged: list[list[int]] = []
    for a, b in segments:
        if b <= a:
            continue
        gap_is_clean = merged and not any(ra < a and rb > merged[-1][1] for ra, rb in removed)
        if merged and (a <= merged[-1][1] or (a - merged[-1][1] < silence_min_ms and gap_is_clean)):
            merged[-1][1] = max(merged[-1][1], b)
        else:
            merged.append([a, b])
    return [{"inMs": a, "outMs": b} for a, b in merged]


# Gaze: a kept phrase goes to review when most of it is said away from the camera (reading notes, talking to
# someone off frame). Only `review`, never `drop`: a person confirms, because looking away can be intended.
GAZE_MIN_PHRASE_MS = 1_000
GAZE_MIN_SAMPLES = 3
GAZE_AWAY_SHARE = 0.6


def _apply_gaze(fs: list[Phrase], samples: list[tuple[int, bool | None]]) -> None:
    """`samples` are (ms, looking at camera?) in time order; None means no face was found in that frame."""
    times = [ms for ms, _ in samples]
    for f in fs:
        if f.verdict != "keep" or f.end - f.start < GAZE_MIN_PHRASE_MS:
            continue
        lo, hi = bisect_left(times, f.start), bisect_right(times, f.end)
        inside = [looking for _ms, looking in samples[lo:hi]]
        if len(inside) < GAZE_MIN_SAMPLES:
            continue
        away = sum(1 for looking in inside if looking is not True)
        if away / len(inside) >= GAZE_AWAY_SHARE:
            f.mark("review", "gaze_off_script")


def rough_cut(transcript: dict[str, Any], params: dict[str, Any],
              gaze: list[tuple[int, bool | None]] | None = None) -> dict[str, Any]:
    duration = int(transcript["durationMs"])
    fs = _phrases(transcript)
    silence_min = int(params.get("silenceMinMs", 450))
    if params.get("respectExistingEdit", False):
        clips = []
        if fs:
            a = max(0, min(f.start for f in fs) - LEAD_MS)
            b = min(duration, max(f.end for f in fs) + TAIL_MS)
            clips = [{"inMs": a, "outMs": b}] if b > a else []
    else:
        _apply_rules(fs, bool(params.get("retakeDetection", True)))
        if gaze is not None:
            _apply_gaze(fs, gaze)
        clips = _clips(fs, duration, silence_min)
    return {
        "schema": "studio-edl@1",
        "sourceDurationMs": duration,
        "decisions": [
            {"phraseId": f.id, "startMs": f.start, "endMs": f.end, "verdict": f.verdict, "reason": f.reason}
            for f in fs
        ],
        "clips": clips,
    }

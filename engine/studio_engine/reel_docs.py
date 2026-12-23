"""TranscriptV1 and EdlV1 (kit/contracts/reel.ts), validated in Python.

Both arrive as job inputs, so they are untrusted: every field, range and cross-reference that the zod schema
checks is checked here too. Word text is data only; it never becomes a command, a filter or markup.
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

from studio_engine.errors import EngineError

TRANSCRIPT_SCHEMA = "studio-transcript@1"
EDL_SCHEMA = "studio-edl@1"
MAX_MS = 4 * 60 * 60 * 1000
MAX_DOC_BYTES = 16 * 1024 * 1024
CUT_REASONS = ("retake", "silence", "off_camera", "mumble", "gaze_off_script", "manual", "ai_suggestion")
VERDICTS = ("keep", "drop", "review")
PHRASE_ID = re.compile(r"^p[0-9]{1,5}$")
LANGUAGE = re.compile(r"^[a-z]{2}$")


def _bad(what: str) -> EngineError:
    return EngineError("invalid_input", f"{what} does not match the contract")


def _obj(value: Any, keys: set[str], required: set[str], what: str) -> dict[str, Any]:
    if not isinstance(value, dict) or not required <= set(value) or not set(value) <= keys:
        raise _bad(what)
    return value


def _ms(value: Any, what: str) -> int:
    if isinstance(value, bool) or not isinstance(value, int) or not 0 <= value <= MAX_MS:
        raise _bad(what)
    return value


def read_json(path: Path, what: str) -> Any:
    if path.stat().st_size > MAX_DOC_BYTES:
        raise EngineError("invalid_input", f"{what} is too large")
    try:
        return json.loads(path.read_bytes())
    except (UnicodeDecodeError, json.JSONDecodeError):
        raise EngineError("invalid_input", f"{what} is not valid JSON") from None


def validate_transcript(doc: Any) -> dict[str, Any]:
    t = _obj(doc, {"schema", "language", "durationMs", "source", "words", "phrases"},
             {"schema", "language", "durationMs", "source", "words", "phrases"}, "transcript")
    if t["schema"] != TRANSCRIPT_SCHEMA or not isinstance(t["language"], str) or not LANGUAGE.match(t["language"]):
        raise _bad("transcript")
    if t["source"] not in ("provider", "engine_local"):
        raise _bad("transcript")
    _ms(t["durationMs"], "transcript")
    words, phrases = t["words"], t["phrases"]
    if not isinstance(words, list) or len(words) > 60000 or not isinstance(phrases, list) or len(phrases) > 5000:
        raise _bad("transcript")
    for w in words:
        _obj(w, {"text", "startMs", "endMs", "confidence"}, {"text", "startMs", "endMs"}, "transcript word")
        if not isinstance(w["text"], str) or not 1 <= len(w["text"]) <= 100:
            raise _bad("transcript word")
        if _ms(w["endMs"], "transcript word") < _ms(w["startMs"], "transcript word"):
            raise _bad("transcript word")
        conf = w.setdefault("confidence", None)
        if conf is not None and (isinstance(conf, bool) or not isinstance(conf, int | float) or not 0 <= conf <= 1):
            raise _bad("transcript word")
    seen: set[str] = set()
    for p in phrases:
        _obj(p, {"id", "wordStart", "wordEnd"}, {"id", "wordStart", "wordEnd"}, "transcript phrase")
        if not isinstance(p["id"], str) or not PHRASE_ID.match(p["id"]) or p["id"] in seen:
            raise _bad("transcript phrase")
        seen.add(p["id"])
        ws, we = p["wordStart"], p["wordEnd"]
        if any(isinstance(x, bool) or not isinstance(x, int) or x < 0 for x in (ws, we)):
            raise _bad("transcript phrase")
        if we < ws or we >= len(words):
            raise _bad("transcript phrase")
    return t


def validate_edl(doc: Any) -> dict[str, Any]:
    e = _obj(doc, {"schema", "sourceDurationMs", "decisions", "clips"},
             {"schema", "sourceDurationMs", "decisions", "clips"}, "edl")
    if e["schema"] != EDL_SCHEMA:
        raise _bad("edl")
    _ms(e["sourceDurationMs"], "edl")
    if not isinstance(e["decisions"], list) or len(e["decisions"]) > 5000:
        raise _bad("edl")
    for d in e["decisions"]:
        _obj(d, {"phraseId", "startMs", "endMs", "verdict", "reason"},
             {"phraseId", "startMs", "endMs", "verdict", "reason"}, "edl decision")
        if not isinstance(d["phraseId"], str) or not PHRASE_ID.match(d["phraseId"]):
            raise _bad("edl decision")
        _ms(d["startMs"], "edl decision")
        _ms(d["endMs"], "edl decision")
        if d["verdict"] not in VERDICTS or (d["reason"] is not None and d["reason"] not in CUT_REASONS):
            raise _bad("edl decision")
    clips = e["clips"]
    if not isinstance(clips, list) or len(clips) > 5000:
        raise _bad("edl")
    last = -1
    for c in clips:
        _obj(c, {"inMs", "outMs"}, {"inMs", "outMs"}, "edl clip")
        a, b = _ms(c["inMs"], "edl clip"), _ms(c["outMs"], "edl clip")
        if b <= a or a < last:
            raise _bad("edl clip")
        last = b
    return e

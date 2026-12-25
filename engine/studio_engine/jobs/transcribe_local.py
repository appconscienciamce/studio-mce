"""transcribe_local (flagged CPU fallback): audio.* -> transcript.json (TranscriptV1, source engine_local).

Off unless STUDIO_ENGINE_LOCAL_TRANSCRIPTION=1. Needs the optional `local-transcription` extra and a
CTranslate2 Whisper model already in STUDIO_ENGINE_MODELS_DIR/whisper: the engine never downloads a model.
"""

from __future__ import annotations

import importlib
import json
import re
import time
from typing import Any

from studio_engine import media
from studio_engine.errors import EngineError
from studio_engine.jobs.base import JobContext
from studio_engine.jobs.inspect import build_report
from studio_engine.reel_docs import validate_transcript

PHRASE_GAP_MS = 700
MAX_PHRASE_WORDS = 40
MAX_WORDS = 60000
MAX_PHRASES = 5000


def _model(ctx: JobContext) -> Any:
    path = ctx.cfg.models_dir / "whisper"
    if not (path / "model.bin").is_file():
        raise EngineError("internal", "local transcription model is not installed")
    try:
        fw = importlib.import_module("faster_whisper")
    except ImportError:
        raise EngineError("internal", "local transcription is not installed") from None
    return fw.WhisperModel(str(path), device="cpu", compute_type="int8", cpu_threads=ctx.cfg.threads,
                           local_files_only=True)


def words_to_transcript(words: list[dict[str, Any]], duration_ms: int, language: str) -> dict[str, Any]:
    """Clean model words into a TranscriptV1: ordered, non-empty, bounded, grouped into phrases."""
    clean: list[dict[str, Any]] = []
    for w in words:
        text = re.sub(r"\s+", " ", str(w["text"])).strip()[:100]
        if not text:
            continue
        start = max(0, min(int(w["startMs"]), duration_ms))
        if clean:
            start = max(start, clean[-1]["startMs"])
        end = max(start, min(int(w["endMs"]), duration_ms))
        conf = w.get("confidence")
        conf = None if conf is None else round(min(1.0, max(0.0, float(conf))), 3)
        clean.append({"text": text, "startMs": start, "endMs": end, "confidence": conf})
        if len(clean) >= MAX_WORDS:
            break
    phrases: list[dict[str, Any]] = []
    start_idx = 0
    for i in range(len(clean)):
        last = i == len(clean) - 1
        ends_sentence = re.search(r"[.!?…]$", clean[i]["text"]) is not None
        gap = not last and clean[i + 1]["startMs"] - clean[i]["endMs"] > PHRASE_GAP_MS
        if last or ends_sentence or gap or i - start_idx + 1 >= MAX_PHRASE_WORDS:
            if len(phrases) < MAX_PHRASES:
                phrases.append({"id": f"p{len(phrases) + 1}", "wordStart": start_idx, "wordEnd": i})
            start_idx = i + 1
    return {"schema": "studio-transcript@1", "language": language, "durationMs": duration_ms,
            "source": "engine_local", "words": clean, "phrases": phrases}


def run_transcribe_local(ctx: JobContext) -> list[str]:
    if not ctx.cfg.local_transcription:
        raise EngineError("invalid_input", "local transcription is not enabled in this engine")
    src = ctx.single_input("audio")
    ctx.emitter.progress(5, "probing")
    report = build_report(media.probe(ctx.cfg, src, ctx.deadline), src.stat().st_size, ctx.cfg.max_media_ms,
                          ctx.cfg.max_image_pixels)
    if report["audio"] is None:
        raise EngineError("unsupported_media", "input has no audio stream")
    duration = int(report["durationMs"])
    language = ctx.params.get("language", "es")
    model = _model(ctx)
    ctx.emitter.progress(15, "transcribing")
    segments, _info = model.transcribe(str(src), language=language, word_timestamps=True, vad_filter=True,
                                       beam_size=5, condition_on_previous_text=False)
    words: list[dict[str, Any]] = []
    for seg in segments:  # a generator: the work happens while iterating
        if time.monotonic() > ctx.deadline:
            raise EngineError("timeout", "time limit reached")
        for w in seg.words or []:
            words.append({"text": w.word, "startMs": round(w.start * 1000), "endMs": round(w.end * 1000),
                          "confidence": w.probability})
        ctx.emitter.progress(15 + 80 * min(1.0, seg.end * 1000 / max(1, duration)), "transcribing")
    transcript = validate_transcript(words_to_transcript(words, duration, language))
    ctx.wd.output_path("transcript.json").write_text(
        json.dumps(transcript, ensure_ascii=False, sort_keys=True, separators=(",", ":")), encoding="utf-8"
    )
    return ["transcript.json"]

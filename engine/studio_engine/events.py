"""NDJSON events on stdout. Exactly one terminal event (`result` or `error`), always the last line."""

from __future__ import annotations

import json
import sys
from typing import Any, TextIO

from studio_engine.contract import validate_event
from studio_engine.errors import ERROR_POLICY

_LEVELS = {"debug": 0, "info": 1, "warn": 2, "error": 3}


class Emitter:
    def __init__(self, stream: TextIO | None = None, log_level: str = "info") -> None:
        self._stream = stream if stream is not None else sys.stdout
        self._min_level = _LEVELS[log_level]
        self.terminal_sent = False

    def progress(self, pct: float, stage: str) -> None:
        self._emit({"type": "progress", "pct": round(max(0.0, min(100.0, pct)), 1), "stage": stage})

    def log(self, level: str, message: str) -> None:
        if _LEVELS[level] >= self._min_level:
            self._emit({"type": "log", "level": level, "message": message[:500]})

    def result(self, outputs: list[dict[str, Any]], cpu_seconds: float, wall_seconds: float) -> None:
        self._emit(
            {
                "type": "result",
                "outputs": outputs,
                "metrics": {"cpuSeconds": round(cpu_seconds, 3), "wallSeconds": round(wall_seconds, 3)},
            },
            terminal=True,
        )

    def error(self, code: str, message: str) -> None:
        self._emit(
            {"type": "error", "code": code, "message": message[:500], "retryable": ERROR_POLICY[code].retryable},
            terminal=True,
        )

    def _emit(self, event: dict[str, Any], terminal: bool = False) -> None:
        if self.terminal_sent:
            raise RuntimeError("no events may follow the terminal event")
        validate_event(event)
        self._stream.write(json.dumps(event, ensure_ascii=False, separators=(",", ":")) + "\n")
        self._stream.flush()
        if terminal:
            self.terminal_sent = True

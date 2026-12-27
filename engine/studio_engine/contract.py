"""Validation against the kit JSON Schemas (vendored copies; a test keeps them byte-equal to kit/engine)."""

from __future__ import annotations

import json
from functools import cache
from importlib import resources
from pathlib import Path
from typing import Any, cast

from jsonschema import Draft202012Validator, FormatChecker

from studio_engine.errors import EngineError

MAX_JOB_BYTES = 1024 * 1024
IMPLEMENTED_KINDS = frozenset({"probe", "thumbnail", "extract_audio", "rough_cut", "transcribe_local", "render_reel"})


@cache
def _validator(name: str) -> Draft202012Validator:
    schema = json.loads(resources.files("studio_engine").joinpath(f"schemas/{name}").read_text("utf-8"))
    Draft202012Validator.check_schema(schema)
    return Draft202012Validator(schema, format_checker=FormatChecker())


def load_job(path: Path) -> dict[str, Any]:
    try:
        raw = path.read_bytes()
    except OSError:
        raise EngineError("invalid_input", "job file could not be read") from None
    if len(raw) > MAX_JOB_BYTES:
        raise EngineError("invalid_input", "job file too large")
    try:
        job = json.loads(raw)
    except (UnicodeDecodeError, json.JSONDecodeError):
        raise EngineError("invalid_input", "job file is not valid JSON") from None
    validate_job(job)
    return cast(dict[str, Any], job)


def validate_job(job: Any) -> None:
    errors = sorted(_validator("job.schema.json").iter_errors(job), key=lambda e: list(e.absolute_path))
    if errors:
        where = "/".join(str(p) for p in errors[0].absolute_path) or "(root)"
        raise EngineError("invalid_input", f"job does not match contract at {where}")
    names = [i["name"] for i in job["inputs"]]
    if len(names) != len(set(names)):
        raise EngineError("invalid_input", "duplicate input names")
    if job["kind"] not in IMPLEMENTED_KINDS:
        raise EngineError("invalid_input", f"kind {job['kind']} is not available in this engine version")


def validate_event(event: dict[str, Any]) -> None:
    errors = list(_validator("events.schema.json").iter_errors(event))
    if errors:
        raise ValueError("engine tried to emit an event outside the contract")

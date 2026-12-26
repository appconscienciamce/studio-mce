"""The engine's vendored contract must stay identical to the kit."""

from __future__ import annotations

import json
import re

import pytest

from conftest import KIT
from studio_engine.contract import validate_job
from studio_engine.errors import ERROR_POLICY, EngineError

SCHEMAS = ["job.schema.json", "events.schema.json"]


@pytest.mark.parametrize("name", SCHEMAS)
def test_vendored_schema_matches_kit(name: str) -> None:
    from importlib import resources

    vendored = resources.files("studio_engine").joinpath(f"schemas/{name}").read_bytes()
    assert vendored == (KIT / "engine" / name).read_bytes()


def test_error_policy_matches_engine_ts() -> None:
    source = (KIT / "contracts" / "engine.ts").read_text("utf-8")
    block = source.split("export const ENGINE_ERROR_POLICY", 1)[1].split("};", 1)[0]
    rows = re.findall(r"(\w+): \{ exit: (\d), retryable: (true|false), maxRetries: (\d) \}", block)
    parsed = {code: (int(ex), rt == "true", int(mr)) for code, ex, rt, mr in rows}
    assert parsed == {k: (p.exit, p.retryable, p.max_retries) for k, p in ERROR_POLICY.items()}


def test_kit_probe_fixture_is_accepted() -> None:
    job = json.loads((KIT / "fixtures" / "engine-job-probe.json").read_text("utf-8"))["job"]
    validate_job(job)


def test_every_contract_kind_is_implemented() -> None:
    from studio_engine.contract import IMPLEMENTED_KINDS
    from studio_engine.jobs import HANDLERS

    schema = json.loads((KIT / "engine" / "job.schema.json").read_text("utf-8"))
    # The kinds are the only plain-word constants in the job schema (the schema id carries "/" and "@").
    contract_kinds = set(re.findall(r'"const":\s*"([a-z_]+)"', json.dumps(schema)))
    assert contract_kinds == set(IMPLEMENTED_KINDS) == set(HANDLERS)
    job = json.loads((KIT / "fixtures" / "engine-job-render-reel.json").read_text("utf-8"))["job"]
    validate_job(job)


@pytest.mark.parametrize(
    "mutate",
    [
        lambda j: j.update(kind="transcode"),
        lambda j: j.update(extra=1),
        lambda j: j["inputs"][0].update(url="http://files.example/a.mp4"),
        lambda j: j["inputs"][0].update(name="../a.mp4"),
        lambda j: j["limits"].update(maxSeconds=3601),
        lambda j: j["inputs"].append(dict(j["inputs"][0])),
    ],
)
def test_contract_violations_are_invalid_input(mutate) -> None:  # type: ignore[no-untyped-def]
    job = json.loads((KIT / "fixtures" / "engine-job-probe.json").read_text("utf-8"))["job"]
    mutate(job)
    with pytest.raises(EngineError) as e:
        validate_job(job)
    assert e.value.code == "invalid_input"

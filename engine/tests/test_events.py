from __future__ import annotations

import io

import pytest

from conftest import events_of
from studio_engine.errors import ERROR_POLICY
from studio_engine.events import Emitter


def test_events_are_one_json_object_per_line() -> None:
    buf = io.StringIO()
    em = Emitter(buf)
    em.progress(10, "fetching")
    em.log("info", "inputs fetched: 1")
    em.error("timeout", "time limit reached")
    assert [e["type"] for e in events_of(buf)] == ["progress", "log", "error"]


def test_nothing_after_the_terminal_event() -> None:
    em = Emitter(io.StringIO())
    em.error("internal", "x")
    with pytest.raises(RuntimeError):
        em.log("info", "late")


@pytest.mark.parametrize("code", sorted(ERROR_POLICY))
def test_error_retryable_follows_policy(code: str) -> None:
    buf = io.StringIO()
    Emitter(buf).error(code, "x")
    assert events_of(buf)[0]["retryable"] is ERROR_POLICY[code].retryable


def test_out_of_contract_event_is_refused() -> None:
    with pytest.raises(ValueError):
        Emitter(io.StringIO()).progress(5, "Not A Stage!")


def test_debug_logs_hidden_at_info_level() -> None:
    buf = io.StringIO()
    Emitter(buf, "info").log("debug", "noise")
    assert buf.getvalue() == ""

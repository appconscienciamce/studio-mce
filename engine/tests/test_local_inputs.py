"""`run --local-inputs`: a person's own files, already in <workdir>/in, are used as they are and nothing is fetched."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import pytest

from studio_engine import cli, fetch

TRANSCRIPT = {
    "schema": "studio-transcript@1", "language": "es", "durationMs": 4000, "source": "engine_local",
    "words": [{"text": "Hoy", "startMs": 100, "endMs": 400, "confidence": 0.9},
              {"text": "arranco.", "startMs": 420, "endMs": 900, "confidence": 0.9}],
    "phrases": [{"id": "p1", "wordStart": 0, "wordEnd": 1}],
}


def _job(size: int, sha: str | None = None) -> dict[str, object]:
    item: dict[str, object] = {"name": "transcript.json", "url": "https://localhost/local/transcript.json",
                               "contentType": "application/json", "sizeBytes": size}
    if sha:
        item["sha256"] = sha
    return {"schema": "studio-engine/job@1", "jobId": "00000000-0000-4000-8000-00000000a001", "kind": "rough_cut",
            "inputs": [item], "params": {},
            "limits": {"maxSeconds": 60, "maxOutputBytes": 1_000_000, "maxInputBytes": 1_000_000}}


def _workdir(root: Path, job: dict[str, object], data: bytes) -> Path:
    wd = root / "job"
    (wd / "in").mkdir(parents=True)
    (wd / "in" / "transcript.json").write_bytes(data)
    (wd / "job.json").write_text(json.dumps(job), encoding="utf-8")
    return wd


@pytest.fixture
def no_network(monkeypatch: pytest.MonkeyPatch) -> None:
    def refuse(*_a: object, **_k: object) -> None:
        raise AssertionError("local inputs must never be fetched")

    monkeypatch.setattr(fetch, "fetch_inputs", refuse)
    monkeypatch.setattr(cli, "fetch_inputs", refuse)


def _run(wd: Path, capsys: pytest.CaptureFixture[str]) -> tuple[int, dict[str, object]]:
    code = cli.main(["run", "--job", str(wd / "job.json"), "--workdir", str(wd), "--local-inputs"])
    lines = [json.loads(x) for x in capsys.readouterr().out.splitlines() if x.strip()]
    return code, lines[-1]


def test_local_inputs_run_without_fetching(tmp_path: Path, monkeypatch: pytest.MonkeyPatch, no_network: None,
                                           capsys: pytest.CaptureFixture[str]) -> None:
    monkeypatch.setenv("STUDIO_ENGINE_WORKDIR_ROOT", str(tmp_path))
    data = json.dumps(TRANSCRIPT).encode()
    wd = _workdir(tmp_path, _job(len(data), hashlib.sha256(data).hexdigest()), data)
    code, last = _run(wd, capsys)
    assert code == 0 and last["type"] == "result"
    assert (wd / "out" / "edl.json").is_file()


@pytest.mark.parametrize("change", ["size", "sha", "extra", "dirty"])
def test_local_inputs_must_match_the_job(tmp_path: Path, monkeypatch: pytest.MonkeyPatch, no_network: None,
                                         capsys: pytest.CaptureFixture[str], change: str) -> None:
    monkeypatch.setenv("STUDIO_ENGINE_WORKDIR_ROOT", str(tmp_path))
    data = json.dumps(TRANSCRIPT).encode()
    size = len(data) + 1 if change == "size" else len(data)
    sha = "0" * 64 if change == "sha" else hashlib.sha256(data).hexdigest()
    wd = _workdir(tmp_path, _job(size, sha), data)
    if change == "extra":
        (wd / "in" / "other.json").write_bytes(b"{}")
    if change == "dirty":
        (wd / "out").mkdir()
        (wd / "out" / "edl.json").write_bytes(b"{}")
    code, last = _run(wd, capsys)
    assert code == 3 and last["type"] == "error" and last["code"] == "invalid_input"
    assert (wd / "in" / "transcript.json").read_bytes() == data  # a refused run never touches the person's file


def test_local_inputs_stay_inside_the_allowed_root(tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
                                                   no_network: None, capsys: pytest.CaptureFixture[str]) -> None:
    monkeypatch.setenv("STUDIO_ENGINE_WORKDIR_ROOT", str(tmp_path / "root"))
    (tmp_path / "root").mkdir()
    data = json.dumps(TRANSCRIPT).encode()
    wd = _workdir(tmp_path, _job(len(data)), data)
    code, last = _run(wd, capsys)
    assert code == 3 and last["code"] == "invalid_input"

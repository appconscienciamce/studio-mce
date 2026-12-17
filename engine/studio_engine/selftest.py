"""`studio-engine selftest`: builds a synthetic 10 s clip and runs every implemented kind on it, with no network."""

from __future__ import annotations

import io
import json
import sys
import tempfile
import time
from dataclasses import replace
from pathlib import Path

from studio_engine import media
from studio_engine.cli import execute
from studio_engine.config import Config
from studio_engine.errors import ERROR_POLICY, Canceled, EngineError

_JOB_ID = "00000000-0000-4000-8000-0000000009f1"


def _synthetic_clip(cfg: Config, dst: Path) -> None:
    media.run(
        [
            cfg.ffmpeg, "-nostdin", "-hide_banner", "-loglevel", "error", "-y",
            "-f", "lavfi", "-i", "testsrc2=size=360x640:rate=30:duration=10",
            "-f", "lavfi", "-i", "sine=frequency=440:sample_rate=48000:duration=10",
            "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-shortest", "-movflags", "+faststart", str(dst),
        ],
        time.monotonic() + 60,
        "internal",
        "selftest clip could not be created",
    )


def _job(kind: str, params: dict[str, int], size: int) -> dict[str, object]:
    return {
        "schema": "studio-engine/job@1",
        "jobId": _JOB_ID,
        "kind": kind,
        "inputs": [
            {
                "name": "source.mp4",
                "url": "https://localhost/selftest/source.mp4",
                "contentType": "video/mp4",
                "sizeBytes": size,
            }
        ],
        "params": params,
        "limits": {"maxSeconds": 120, "maxOutputBytes": 10 * 1024 * 1024, "maxInputBytes": 50 * 1024 * 1024},
    }


def selftest() -> int:
    # Every failure is one JSON line on stderr, never a traceback.
    try:
        return _selftest()
    except Canceled:
        print(json.dumps({"selftest": "fail", "step": "canceled"}), file=sys.stderr)
        return ERROR_POLICY["canceled"].exit
    except ValueError:
        print(json.dumps({"selftest": "fail", "step": "configuration"}), file=sys.stderr)
        return 1
    except OSError:
        # Typically a read-only root without a writable /tmp.
        fail = {"selftest": "fail", "step": "scratch space", "hint": "mount a writable /tmp"}
        print(json.dumps(fail), file=sys.stderr)
        return 1


def _selftest() -> int:
    base_cfg = Config.from_env()
    with tempfile.TemporaryDirectory(prefix="studio-selftest-") as tmp:
        root = Path(tmp)
        cfg = replace(base_cfg, workdir_root=root.resolve())
        cases = [("probe", {"thumbnailAtMs": 1000, "thumbnailWidth": 360}), ("thumbnail", {"atMs": 5000, "width": 180})]
        for kind, params in cases:
            wd = root / kind
            (wd / "in").mkdir(parents=True)
            (wd / "out").mkdir()
            (wd / "tmp").mkdir()
            src = wd / "in" / "source.mp4"
            try:
                _synthetic_clip(cfg, src)
            except EngineError:
                print(json.dumps({"selftest": "fail", "step": "synthetic clip"}), file=sys.stderr)
                return 1
            job_path = wd / "job.json"
            job_path.write_text(json.dumps(_job(kind, params, src.stat().st_size)), encoding="utf-8")
            buf = io.StringIO()
            code = execute(job_path, wd, cfg, stream=buf, prefetched=True)
            events = [json.loads(line) for line in buf.getvalue().splitlines()]
            last = events[-1] if events else {}
            if code != 0 or last.get("type") != "result":
                print(json.dumps({"selftest": "fail", "kind": kind, "exit": code, "last": last}), file=sys.stderr)
                return 1
            print(json.dumps({"selftest": "ok", "kind": kind, "outputs": [o["name"] for o in last["outputs"]]}))
    return 0

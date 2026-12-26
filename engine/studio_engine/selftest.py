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


_CONTENT_TYPES = {".mp4": "video/mp4", ".json": "application/json"}

# A made-up script on the synthetic clip: a retake ("Hoy te cuento" twice) that rough_cut must drop.
_WORDS = [("Hoy", 400, 600), ("te", 620, 700), ("cuento", 720, 1100),
          ("Hoy", 2600, 2820), ("te", 2840, 2920), ("cuento", 2940, 3300), ("cómo", 3320, 3560),
          ("arranco", 3580, 4040), ("el", 4060, 4140), ("día.", 4160, 4520),
          ("Primero", 6000, 6400), ("tomo", 6420, 6700), ("agua.", 6720, 7100)]
_TRANSCRIPT = {
    "schema": "studio-transcript@1", "language": "es", "durationMs": 10_000, "source": "provider",
    "words": [{"text": t, "startMs": a, "endMs": b, "confidence": 0.95} for t, a, b in _WORDS],
    "phrases": [{"id": "p1", "wordStart": 0, "wordEnd": 2}, {"id": "p2", "wordStart": 3, "wordEnd": 9},
                {"id": "p3", "wordStart": 10, "wordEnd": 12}],
}
_REEL: dict[str, object] = {"style": "basic", "title": "Selftest", "cta": "Fin", "fixedPhrase": None,
         "captions": {"enabled": True, "emphasisWordIndexes": [7]}, "music": None, "photos": []}

# (kind, params, inputs). Inputs come from the synthetic clip, the transcript above or an earlier case's outputs.
_CASES: list[tuple[str, dict[str, object], list[str]]] = [
    ("probe", {"thumbnailAtMs": 1000, "thumbnailWidth": 360}, ["source.mp4"]),
    ("thumbnail", {"atMs": 5000, "width": 180}, ["source.mp4"]),
    ("extract_audio", {"format": "flac", "sampleRate": 16000, "channels": 1}, ["source.mp4"]),
    ("rough_cut", {}, ["transcript.json"]),
    ("render_reel", _REEL, ["source.mp4", "transcript.json", "edl.json"]),
]


def _job(kind: str, params: dict[str, object], inputs: dict[str, int]) -> dict[str, object]:
    return {
        "schema": "studio-engine/job@1",
        "jobId": _JOB_ID,
        "kind": kind,
        "inputs": [
            {
                "name": name,
                "url": f"https://localhost/selftest/{name}",
                "contentType": _CONTENT_TYPES[Path(name).suffix],
                "sizeBytes": size,
            }
            for name, size in inputs.items()
        ],
        "params": params,
        "limits": {"maxSeconds": 120, "maxOutputBytes": 20 * 1024 * 1024, "maxInputBytes": 50 * 1024 * 1024},
    }


def selftest(cfg: Config | None = None) -> int:
    # Every failure is one JSON line on stderr, never a traceback.
    try:
        return _selftest(cfg)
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


def _selftest(given: Config | None) -> int:
    base_cfg = given if given is not None else Config.from_env()
    with tempfile.TemporaryDirectory(prefix="studio-selftest-") as tmp:
        root = Path(tmp)
        cfg = replace(base_cfg, workdir_root=root.resolve())
        source = root / "source.mp4"
        try:
            _synthetic_clip(cfg, source)
        except EngineError:
            print(json.dumps({"selftest": "fail", "step": "synthetic clip"}), file=sys.stderr)
            return 1
        available = {"source.mp4": source, "transcript.json": root / "transcript.json"}
        available["transcript.json"].write_text(json.dumps(_TRANSCRIPT, ensure_ascii=False), encoding="utf-8")
        for kind, params, names in _CASES:
            wd = root / kind
            (wd / "in").mkdir(parents=True)
            (wd / "out").mkdir()
            (wd / "tmp").mkdir()
            for name in names:
                (wd / "in" / name).write_bytes(available[name].read_bytes())
            job_path = wd / "job.json"
            sizes = {name: (wd / "in" / name).stat().st_size for name in names}
            job_path.write_text(json.dumps(_job(kind, params, sizes)), encoding="utf-8")
            buf = io.StringIO()
            code = execute(job_path, wd, cfg, stream=buf, prefetched=True)
            events = [json.loads(line) for line in buf.getvalue().splitlines()]
            last = events[-1] if events else {}
            if code != 0 or last.get("type") != "result":
                print(json.dumps({"selftest": "fail", "kind": kind, "exit": code, "last": last}), file=sys.stderr)
                return 1
            for out in last["outputs"]:
                available.setdefault(out["name"], wd / "out" / out["name"])
            print(json.dumps({"selftest": "ok", "kind": kind, "outputs": [o["name"] for o in last["outputs"]]}))
    return 0

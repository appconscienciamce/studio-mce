"""Engine timings for COMPATIBILITY_REPORT §7. Runs inside the engine image (see engine-measure.sh).

prepare <seconds> <dir>: synthetic 1080x1920 source (no people), music, transcript and the rough_cut EDL.
measure <kind> <dir> [style]: runs one job from <dir> in /work/job and prints wall time, CPU seconds and peak RSS.
"""

from __future__ import annotations

import io
import json
import resource
import shutil
import subprocess
import sys
import time
from dataclasses import replace
from pathlib import Path
from typing import Any

from studio_engine.cli import execute
from studio_engine.config import Config

TYPES = {".mp4": "video/mp4", ".mp3": "audio/mpeg", ".json": "application/json"}
WORDS = ["hoy", "te", "cuento", "cómo", "armo", "la", "rutina", "del"]


def ffmpeg(*args: str) -> None:
    subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", "-loglevel", "error", "-y", *args], check=True, timeout=900)


def transcript(seconds: int) -> dict[str, Any]:
    words: list[dict[str, Any]] = []
    phrases: list[dict[str, Any]] = []
    t = 300
    while t + 8 * 400 < seconds * 1000:
        first = len(words)
        for i, w in enumerate(WORDS):
            words.append({"text": w + ("." if i == len(WORDS) - 1 else ""), "startMs": t, "endMs": t + 300,
                          "confidence": 0.95})
            t += 400
        phrases.append({"id": f"p{len(phrases) + 1}", "wordStart": first, "wordEnd": len(words) - 1})
        t += 700
    return {"schema": "studio-transcript@1", "language": "es", "durationMs": seconds * 1000, "source": "provider",
            "words": words, "phrases": phrases}


def run(kind: str, params: dict[str, Any], files: dict[str, Path]) -> tuple[int, dict[str, Any]]:
    cfg = replace(Config.from_env(), workdir_root=Path("/work"))
    wd = Path("/work/job")
    shutil.rmtree(wd, ignore_errors=True)
    for sub in ("in", "out", "tmp"):
        (wd / sub).mkdir(parents=True)
    for name, src in files.items():
        shutil.copyfile(src, wd / "in" / name)
    job = {"schema": "studio-engine/job@1", "jobId": "00000000-0000-4000-8000-0000000009e4", "kind": kind,
           "inputs": [{"name": n, "url": f"https://localhost/m/{n}", "contentType": TYPES[Path(n).suffix],
                       "sizeBytes": (wd / "in" / n).stat().st_size} for n in files],
           "params": params,
           "limits": {"maxSeconds": 1800, "maxOutputBytes": 300 * 1024 * 1024, "maxInputBytes": 1024 * 1024 * 1024}}
    (wd / "job.json").write_text(json.dumps(job), encoding="utf-8")
    buf = io.StringIO()
    code = execute(wd / "job.json", wd, cfg, stream=buf, prefetched=True)
    return code, json.loads(buf.getvalue().splitlines()[-1])


def prepare(seconds: int, d: Path) -> None:
    d.mkdir(parents=True, exist_ok=True)
    ffmpeg("-f", "lavfi", "-i", f"testsrc2=size=1080x1920:rate=30:duration={seconds}",
           "-f", "lavfi", "-i", f"sine=frequency=220:sample_rate=48000:duration={seconds}",
           "-c:v", "libx264", "-preset", "veryfast", "-b:v", "8M", "-pix_fmt", "yuv420p",
           "-c:a", "aac", "-b:a", "128k", "-shortest", "-movflags", "+faststart", str(d / "source.mp4"))
    ffmpeg("-f", "lavfi", "-i", "sine=frequency=440:sample_rate=44100:duration=40", "-c:a", "libmp3lame",
           str(d / "music.mp3"))
    (d / "transcript.json").write_text(json.dumps(transcript(seconds), ensure_ascii=False), encoding="utf-8")
    # The synthetic script repeats one phrase, so retake detection is off here: the render must keep it all.
    code, last = run("rough_cut", {"retakeDetection": False}, {"transcript.json": d / "transcript.json"})
    if code != 0:
        sys.exit(f"rough_cut failed: {last}")
    shutil.copyfile("/work/job/out/edl.json", d / "edl.json")


def measure(kind: str, d: Path, style: str | None) -> None:
    if kind == "extract_audio":
        params: dict[str, Any] = {"format": "flac", "sampleRate": 16000, "channels": 1}
        files = {"source.mp4": d / "source.mp4"}
    elif kind == "rough_cut":
        params, files = {}, {"transcript.json": d / "transcript.json"}
    else:
        music = {"input": "music.mp3", "level": "soft"} if style == "cinema" else None
        params = {"style": style or "basic", "title": "Cómo armo la rutina", "cta": "Seguime", "fixedPhrase": None,
                  "captions": {"enabled": True, "emphasisWordIndexes": [3]}, "music": music, "photos": []}
        files = {"source.mp4": d / "source.mp4", "transcript.json": d / "transcript.json", "edl.json": d / "edl.json"}
        if music:
            files["music.mp3"] = d / "music.mp3"
    start = time.monotonic()
    code, last = run(kind, params, files)
    wall = time.monotonic() - start
    me, kids = resource.getrusage(resource.RUSAGE_SELF), resource.getrusage(resource.RUSAGE_CHILDREN)
    cpu = me.ru_utime + me.ru_stime + kids.ru_utime + kids.ru_stime
    print(json.dumps({"kind": kind, "style": style, "exit": code, "wallS": round(wall, 1), "cpuS": round(cpu, 1),
                      "maxRssMb": round(max(me.ru_maxrss, kids.ru_maxrss) / 1024),
                      "outputs": {o["name"]: o.get("durationMs") for o in last.get("outputs", [])}}))


if __name__ == "__main__":
    if sys.argv[1] == "prepare":
        prepare(int(sys.argv[2]), Path(sys.argv[3]))
    else:
        measure(sys.argv[2], Path(sys.argv[3]), sys.argv[4] if len(sys.argv) > 4 else None)

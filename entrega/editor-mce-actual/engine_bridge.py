"""Runs studio-engine jobs on this computer for the editor (`studio-engine run --local-inputs`).

The engine is installed next to the editor, in STUDIO_HOME/motor (see install/). Each job gets its own workdir
under the engine's allowed root; the person's file is hard-linked into it when the disk allows (a 4 GB video is
not copied) and the workdir is removed afterwards. Jobs never download anything: the bridge forces
STUDIO_ENGINE_ASSET_DOWNLOADS=0, so a model that is not installed yet makes the step fail instead of downloading
in the middle of a video (`studio-engine setup --models` installs them before the first video).

Events are the engine's NDJSON contract (studio-engine/job@1): progress lines are copied to the job log, the last
line is the result or the error. Standard library only.
"""
import json
import os
import shutil
import subprocess
import time
import uuid
from pathlib import Path

import jobprocs
import studio_home as SH

ENGINE_DATA = SH.HOME / "motor"
WORK_ROOT = ENGINE_DATA / "work"
DOCTOR_TTL = 60.0          # seconds a doctor answer is reused (it imports the ML libraries, ~2 s)
_DOCTOR = {"at": 0.0, "report": None}


class EngineUnavailable(RuntimeError):
    """The engine is not installed, or the feature is not ready on this computer."""


class EngineFailed(RuntimeError):
    def __init__(self, code, message):
        super().__init__(f"{code}: {message}")
        self.code = code


def _info():
    """What the engine installer wrote to STUDIO_HOME/motor/engine.json ({launcher, data, version, ml}), or None."""
    try:
        info = json.loads((ENGINE_DATA / "engine.json").read_text(encoding="utf-8-sig"))
    except (OSError, ValueError):
        return None
    return info if isinstance(info, dict) else None


def _python():
    exe = ENGINE_DATA / "venv" / ("Scripts/python.exe" if SH.IS_WIN else "bin/python")
    return str(exe) if exe.is_file() and (ENGINE_DATA / "app" / "studio_engine").is_dir() else None


def command():
    """The engine CLI as an argument list: its own Python, never a shell or a .cmd launcher (paths with spaces or
    symbols in a Windows user name must not be parsed by cmd.exe). None when the engine is not installed."""
    if _info() is None or _python() is None:
        return None
    return [_python(), "-P", "-m", "studio_engine"]


def _env():
    info = _info() or {}
    ml = "1" if info.get("ml") else "0"
    env = dict(os.environ)
    env.update({
        "STUDIO_ENGINE_MODE": "local",
        "STUDIO_ENGINE_DATA_DIR": str(ENGINE_DATA),
        "STUDIO_ENGINE_LOCAL_TRANSCRIPTION": ml,
        "STUDIO_ENGINE_GAZE_DETECTION": ml,
        "STUDIO_ENGINE_ASSET_DOWNLOADS": "0",   # never during a job; setup/doctor are the only places that download
        "STUDIO_ENGINE_THREADS": str(max(1, min(64, os.cpu_count() or 4))),
        "MPLCONFIGDIR": str(ENGINE_DATA / "tmp" / "matplotlib"),
        "PYTHONPATH": str(ENGINE_DATA / "app"),
    })
    for k in ("STUDIO_ENGINE_FFMPEG_PATH", "STUDIO_ENGINE_WORKDIR_ROOT", "STUDIO_ENGINE_MODELS_DIR"):
        env.pop(k, None)
    return env


def doctor(force=False):
    """The engine's own report (`studio-engine doctor`), cached for a minute. {} when the engine is missing."""
    now = time.monotonic()
    if not force and _DOCTOR["report"] is not None and now - _DOCTOR["at"] < DOCTOR_TTL:
        return _DOCTOR["report"]
    report = {}
    cmd = command()
    if cmd:
        try:
            r = subprocess.run([*cmd, "doctor"], capture_output=True, text=True, timeout=120, env=_env())
            lines = [x for x in r.stdout.splitlines() if x.strip().startswith("{")]
            report = json.loads(lines[-1]) if lines else {}
        except (OSError, ValueError, subprocess.TimeoutExpired):
            report = {}
    _DOCTOR.update(at=now, report=report)
    return report


def ready(feature):
    """'transcription' or 'gaze': enabled in the engine, its library imports and its model is installed."""
    f = doctor().get(feature) or {}
    return bool(f.get("ready") and f.get("modelInstalled"))


def _place(src, dst):
    try:
        os.link(src, dst)
    except OSError:
        shutil.copyfile(src, dst)


def run(kind, inputs, params, log, job_key, timeout=3600, cancelled=lambda: False):
    """Runs one engine job. `inputs` maps contract names (`audio.mp4`, `transcript.json`) to local files.
    Returns {output name: Path} inside a folder the caller must pass to `discard()` when done."""
    base = command()
    if not base:
        raise EngineUnavailable("studio-engine is not installed")
    WORK_ROOT.mkdir(parents=True, exist_ok=True)
    wd = WORK_ROOT / f"{kind}-{uuid.uuid4().hex[:12]}"
    (wd / "in").mkdir(parents=True)
    items = []
    for name, src in inputs.items():
        _place(src, wd / "in" / name)
        items.append({"name": name, "url": f"https://localhost/local/{name}",
                      "contentType": _content_type(name), "sizeBytes": (wd / "in" / name).stat().st_size})
    total = sum(i["sizeBytes"] for i in items)
    job = {"schema": "studio-engine/job@1", "jobId": str(uuid.uuid4()), "kind": kind, "inputs": items,
           "params": params,
           "limits": {"maxSeconds": int(max(5, min(3600, timeout))), "maxOutputBytes": 512 * 1024 * 1024,
                      "maxInputBytes": total + 1}}
    (wd / "job.json").write_text(json.dumps(job), encoding="utf-8")
    events = wd / "events.ndjson"
    cmd = [*base, "run", "--job", str(wd / "job.json"), "--workdir", str(wd), "--local-inputs"]
    with open(events, "w", encoding="utf-8") as out, open(log, "a", encoding="utf-8") as lf:
        lf.write(f"\n$ studio-engine run {kind}\n"); lf.flush()
        p = jobprocs.start(job_key, cmd, stdout=out, stderr=lf, text=True, env=_env())
        try:
            deadline = time.monotonic() + timeout + 30
            while p.poll() is None:
                if cancelled() or time.monotonic() > deadline:
                    jobprocs.kill(p); p.wait()
                    break
                time.sleep(0.5)
        finally:
            jobprocs.done(job_key, p)
    last = None
    with open(log, "a", encoding="utf-8") as lf:
        for line in events.read_text(encoding="utf-8").splitlines():
            try:
                ev = json.loads(line)
            except ValueError:
                continue
            if ev.get("type") == "progress":
                lf.write(f"  [{kind}] {ev.get('stage', '')} {ev.get('percent', 0):.0f}%\n")
            elif ev.get("type") == "log":
                lf.write(f"  [{kind}] {ev.get('message', '')}\n")
            last = ev
    if not last or last.get("type") != "result":
        code = (last or {}).get("code", "internal")
        message = (last or {}).get("message", "no result")
        discard(wd)
        raise EngineFailed(code, message)
    return wd, {o["name"]: wd / "out" / o["name"] for o in last.get("outputs", [])}


def discard(wd):
    """Removes a job workdir made by run() (the person's original file is only hard-linked, never moved)."""
    wd = Path(wd)
    if WORK_ROOT.resolve() in wd.resolve().parents:
        shutil.rmtree(wd, ignore_errors=True)


def _content_type(name):
    ext = Path(name).suffix.lower()
    return {".json": "application/json", ".mp4": "video/mp4", ".m4v": "video/mp4", ".mov": "video/quicktime",
            ".webm": "video/webm", ".mkv": "video/x-matroska", ".wav": "audio/wav", ".flac": "audio/flac",
            ".mp3": "audio/mpeg", ".m4a": "audio/mp4"}.get(ext, "application/octet-stream")


# ---------- the editor's two uses ----------
def words_for_recepcion(transcript):
    """TranscriptV1 words (ms) -> the editor's palabras.json rows {w, a, b, s} (seconds)."""
    out = []
    for w in transcript.get("words", []):
        conf = w.get("confidence")
        out.append({"w": w["text"], "a": round(w["startMs"] / 1000, 3), "b": round(w["endMs"] / 1000, 3),
                    "s": round(conf, 2) if conf is not None else 0})
    return out


def gaze_ranges(edl):
    """Spans (seconds) the engine sent to review because the person looks away from the camera."""
    return [[round(d["startMs"] / 1000, 3), round(d["endMs"] / 1000, 3)] for d in edl.get("decisions", [])
            if d.get("verdict") == "review" and d.get("reason") == "gaze_off_script"]


def listen(crudo, out_dir, log, job_key, cancelled=lambda: False):
    """Transcribes the raw video with the engine and, where the engine can, finds where the person looks away.
    Writes out_dir/palabras.json (and mirada.json). Returns {"gaze": bool}. Raises EngineUnavailable when the
    engine cannot transcribe on this computer (the editor then uses its own fallback)."""
    if not ready("transcription"):
        raise EngineUnavailable("local transcription is not ready in the engine")
    crudo = Path(crudo)
    ext = crudo.suffix.lower() if crudo.suffix.lower() in (".mp4", ".mov", ".m4v", ".webm", ".mkv") else ".mp4"
    wd, outs = run("transcribe_local", {f"audio{ext}": crudo}, {"language": "es"}, log, job_key,
                   cancelled=cancelled)
    try:
        transcript = json.loads(outs["transcript.json"].read_text(encoding="utf-8"))
        out_dir = Path(out_dir)
        tmp = out_dir / "transcript_motor.json"
        shutil.copyfile(outs["transcript.json"], tmp)
    finally:
        discard(wd)
    gaze = False
    if ready("gaze"):
        try:
            wd, outs = run("rough_cut", {"transcript.json": tmp, f"source{ext}": crudo}, {"gazeDetection": True},
                           log, job_key, cancelled=cancelled)
            try:
                edl = json.loads(outs["edl.json"].read_text(encoding="utf-8"))
            finally:
                discard(wd)
            (out_dir / "mirada.json").write_text(json.dumps(gaze_ranges(edl)), encoding="utf-8")
            gaze = True
        except EngineFailed as e:    # without gaze the cut still works: the person reviews it as before
            with open(log, "a", encoding="utf-8") as lf:
                lf.write(f"[mirada no disponible: {e.code}]\n")
    (out_dir / "palabras.json").write_text(json.dumps(words_for_recepcion(transcript), ensure_ascii=False),
                                           encoding="utf-8")
    return {"gaze": gaze}

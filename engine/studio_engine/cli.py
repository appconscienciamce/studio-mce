"""studio-engine run | selftest | --version. Exit codes follow ENGINE_ERROR_POLICY (kit/contracts/engine.ts)."""

from __future__ import annotations

import argparse
import importlib
import json
import signal
import sys
import time
import traceback
from dataclasses import replace
from pathlib import Path
from typing import Any, TextIO

from studio_engine import CONTRACT, __version__, assets, media
from studio_engine.config import Config
from studio_engine.contract import load_job
from studio_engine.errors import EXIT_OK, Canceled, EngineError
from studio_engine.events import Emitter
from studio_engine.fetch import Opener, Resolver, fetch_inputs
from studio_engine.jobs import HANDLERS
from studio_engine.jobs.base import JobContext
from studio_engine.outputs import describe
from studio_engine.workdir import Workdir, sha256_of


def _cpu_seconds() -> float:
    try:
        import resource
    except ImportError:  # not on Linux (dev machines); the container always has it
        return time.process_time()
    own = resource.getrusage(resource.RUSAGE_SELF)
    kids = resource.getrusage(resource.RUSAGE_CHILDREN)
    return own.ru_utime + own.ru_stime + kids.ru_utime + kids.ru_stime


class _Run:
    # Set once a terminal path has started (result emitted, or error cleanup running): later SIGTERMs are ignored
    # so they cannot delete announced outputs or interrupt the single terminal event.
    settled = False


def _settle() -> None:
    _Run.settled = True


def _on_sigterm(_signum: int, _frame: Any) -> None:
    if _Run.settled:
        return
    _Run.settled = True
    media.kill_current()
    raise Canceled()


def execute(
    job_path: Path,
    workdir: Path,
    cfg: Config,
    stream: TextIO | None = None,
    opener: Opener | None = None,
    resolver: Resolver | None = None,
    prefetched: bool = False,
) -> int:
    """Runs one job end to end and returns the process exit code. Exactly one terminal event is always emitted."""
    emitter = Emitter(stream, cfg.log_level)
    _Run.settled = False
    started = time.monotonic()
    cpu_start = _cpu_seconds()
    # Only a workdir this run prepared is cleaned: a dirty workdir belongs to someone else and is left untouched.
    owned: Workdir | None = None
    try:
        job = load_job(job_path)
        deadline = started + job["limits"]["maxSeconds"]
        wd = Workdir(workdir, cfg.workdir_root)
        if prefetched:
            owned = wd
        else:
            wd.prepare()
            owned = wd
            emitter.progress(0, "fetching")
            kwargs: dict[str, Any] = {}
            if opener is not None:
                kwargs["opener"] = opener
            if resolver is not None:
                kwargs["resolver"] = resolver
            fetch_inputs(job, wd, cfg, deadline, **kwargs)
            emitter.log("info", f"inputs fetched: {len(job['inputs'])}")
        ctx = JobContext(job=job, cfg=cfg, wd=wd, emitter=emitter, deadline=deadline)
        names = HANDLERS[job["kind"]](ctx)
        if time.monotonic() > deadline:
            raise EngineError("timeout", "time limit reached")
        outputs = describe(wd, names, job["limits"]["maxOutputBytes"], ctx.output_meta)
        _settle()
        emitter.result(outputs, _cpu_seconds() - cpu_start, time.monotonic() - started)
        return EXIT_OK
    except Canceled:
        _settle()
        if owned is not None:
            owned.cleanup()
        emitter.error("canceled", "terminated by SIGTERM")
        return 4
    except EngineError as e:
        _settle()
        if owned is not None:
            owned.cleanup()
        emitter.error(e.code, e.message)
        return e.policy.exit
    except Exception:
        _settle()
        traceback.print_exc(file=sys.stderr)  # stderr is discarded by the runner; stdout stays contract-only
        if owned is not None:
            owned.cleanup()
        emitter.error("internal", "unexpected engine failure")
        return 1


def check_local_inputs(job_path: Path, workdir: Path, cfg: Config) -> None:
    """`run --local-inputs`: the inputs are already in <workdir>/in and must be exactly what the job declares."""
    job = load_job(job_path)
    wd = Workdir(workdir, cfg.workdir_root)
    for sub in ("in", "out", "tmp"):
        d = wd.root / sub
        if d.is_symlink():
            raise EngineError("invalid_input", "workdir contains a symlink")
        d.mkdir(exist_ok=True)
    if any(wd.outputs.iterdir()) or any(wd.tmp.iterdir()):
        raise EngineError("invalid_input", "workdir is not clean")
    declared = {i["name"]: i for i in job["inputs"]}
    present = {p.name for p in wd.inputs.iterdir()}
    if present != set(declared):
        raise EngineError("invalid_input", "local inputs do not match the job")
    if sum(i["sizeBytes"] for i in declared.values()) > job["limits"]["maxInputBytes"]:
        raise EngineError("input_too_large", "inputs are larger than the job allows")
    for name, item in declared.items():
        path = wd.input_path(name)
        if path.is_symlink() or not path.is_file() or path.stat().st_size != item["sizeBytes"]:
            raise EngineError("invalid_input", "local input does not match its declared size")
        if "sha256" in item and sha256_of(path) != item["sha256"]:
            raise EngineError("invalid_input", "local input does not match its checksum")


def with_local_tools(cfg: Config, log: Any = None) -> Config:
    """Local mode: point at the pinned ffmpeg build for this machine, downloading it on first use."""
    if cfg.mode != "local" or cfg.ffmpeg_explicit:
        return cfg
    name = assets.ffmpeg_asset_name()
    if name is None:  # no pinned build for this machine: the ffmpeg on PATH
        return cfg
    folder = assets.ensure(cfg.models_dir, name, cfg.asset_downloads, log or (lambda _m: None))
    suffix = ".exe" if sys.platform == "win32" else ""
    return replace(cfg, ffmpeg=str(folder / f"ffmpeg{suffix}"), ffprobe=str(folder / f"ffprobe{suffix}"))


def _assets_command(args: argparse.Namespace, cfg: Config) -> int:
    if args.action == "list":
        for name, a in assets.ASSETS.items():
            state = "installed" if assets.installed_path(cfg.models_dir, name) else "missing"
            print(f"{name}\t{a.version}\t{a.size // 1_000_000} MB\t{state}\t{a.license}")
        return 0
    names = args.names or []
    unknown = [n for n in names if n not in assets.ASSETS]
    if unknown or not names:
        print("usage: studio-engine assets fetch|verify NAME... (see `assets list`)", file=sys.stderr)
        return 3
    if args.action == "verify":
        bad = [n for n in names if assets.installed_path(cfg.models_dir, n) is None]
        for n in names:
            print(f"{n}\t{'missing or changed' if n in bad else 'ok'}")
        return 1 if bad else 0
    for n in names:  # fetch: an explicit operator command, allowed in every mode
        try:
            path = assets.install(cfg.models_dir, n)
        except EngineError as e:
            print(f"{n}\t{e.code}: {e.message}", file=sys.stderr)
            return e.policy.exit
        print(f"{n}\tok\t{path}")
    return 0


def _importable(module: str) -> bool:
    try:
        importlib.import_module(module)
    except Exception:  # a broken native library raises more than ImportError
        return False
    return True


def _doctor(cfg: Config) -> int:
    """One JSON line describing what this installation can run. Exit 0 when every enabled feature is ready.

    Meant for the runner or the plugin that installs the engine; nothing is downloaded."""
    report: dict[str, Any] = {"version": __version__, "contract": CONTRACT, "mode": cfg.mode}
    ok = True
    try:
        tools = with_local_tools(replace(cfg, asset_downloads=False))
        report["mediaTool"] = {"ready": True, "major": media.major_version(tools)}
    except EngineError:
        report["mediaTool"] = {"ready": False}
        ok = False
    whisper = assets.WHISPER_MODELS[cfg.whisper_model]
    for feature, enabled, module, asset in (
        ("transcription", cfg.local_transcription, "faster_whisper", whisper),
        ("gaze", cfg.gaze_detection, "mediapipe.tasks.python.vision", "face-landmarker"),
    ):
        installed = assets.installed_path(cfg.models_dir, asset) is not None
        importable = enabled and _importable(module)
        # A missing model is fine where it downloads on first use.
        ready = enabled and importable and (installed or cfg.asset_downloads)
        report[feature] = {"enabled": enabled, "importable": importable, "model": asset,
                           "modelInstalled": installed, "ready": ready}
        ok = ok and (ready or not enabled)
    report["ready"] = ok
    print(json.dumps(report, separators=(",", ":")))
    return 0 if ok else 1


def _progress_printer(name: str, total: int) -> Any:
    """Download progress on stderr, one line every 5 % (a person waits for 1.6 GB before the first video)."""
    state = {"done": 0, "shown": -1}

    def step(n: int) -> None:
        state["done"] += n
        pct = min(100, state["done"] * 100 // max(1, total))
        if pct // 5 != state["shown"] // 5:
            state["shown"] = pct
            print(json.dumps({"asset": name, "percent": pct}), file=sys.stderr, flush=True)

    return step


def _setup(cfg: Config, with_models: bool) -> int:
    """Local mode, after install: fetch the pinned ffmpeg, then selftest. The models of the enabled features are
    left for their first use unless asked for (`setup --models`)."""
    if cfg.mode != "local":
        print("setup is for the local mode (STUDIO_ENGINE_MODE=local)", file=sys.stderr)
        return 3
    wanted = [n for n in [assets.ffmpeg_asset_name()] if n]
    if with_models and cfg.local_transcription:
        wanted.append(assets.WHISPER_MODELS[cfg.whisper_model])
    if with_models and cfg.gaze_detection:
        wanted.append("face-landmarker")
    for n in wanted:
        print(f"preparing {n} ({assets.ASSETS[n].size // 1_000_000} MB)", file=sys.stderr)
        try:
            assets.install(cfg.models_dir, n, progress=_progress_printer(n, assets.ASSETS[n].size))
        except EngineError as e:
            print(f"{n}\t{e.code}: {e.message}", file=sys.stderr)
            return e.policy.exit
    cfg.workdir_root.mkdir(parents=True, exist_ok=True)
    from studio_engine.selftest import selftest

    try:
        local = with_local_tools(cfg)
    except EngineError as e:
        print(f"local tools: {e.code}: {e.message}", file=sys.stderr)
        return e.policy.exit
    return selftest(local)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="studio-engine")
    parser.add_argument("--version", action="store_true")
    sub = parser.add_subparsers(dest="command")
    run_p = sub.add_parser("run")
    run_p.add_argument("--job", required=True, type=Path)
    run_p.add_argument("--workdir", required=True, type=Path)
    # The caller already placed every input in <workdir>/in (a person's own files in local mode): nothing is
    # fetched, and each file must match the size (and sha256, when given) the job declares.
    run_p.add_argument("--local-inputs", action="store_true")
    sub.add_parser("selftest")
    sub.add_parser("doctor")
    setup_p = sub.add_parser("setup")
    setup_p.add_argument("--models", action="store_true")
    assets_p = sub.add_parser("assets")
    assets_p.add_argument("action", choices=["list", "fetch", "verify"])
    assets_p.add_argument("names", nargs="*")
    args = parser.parse_args(argv)

    if args.version:
        print(f"studio-engine {__version__} ({CONTRACT})")
        return 0
    signal.signal(signal.SIGTERM, _on_sigterm)
    if sys.platform == "win32":  # a runner on Windows cancels with CTRL_BREAK_EVENT (there is no SIGTERM to send)
        signal.signal(signal.SIGBREAK, _on_sigterm)  # type: ignore[attr-defined,unused-ignore]
    try:
        cfg = Config.from_env()
    except ValueError:
        if args.command == "run":
            Emitter().error("internal", "engine configuration is invalid")
        else:
            print("engine configuration is invalid", file=sys.stderr)
        return 1
    if args.command == "run":
        emitter = Emitter(None, cfg.log_level)
        try:
            cfg = with_local_tools(cfg, lambda m: emitter.log("info", m))
        except EngineError as e:
            emitter.error(e.code, e.message)
            return e.policy.exit
        if args.local_inputs:
            try:
                check_local_inputs(args.job, args.workdir, cfg)
            except EngineError as e:
                emitter.error(e.code, e.message)
                return e.policy.exit
            return execute(args.job, args.workdir, cfg, prefetched=True)
        return execute(args.job, args.workdir, cfg)
    if args.command == "selftest":
        from studio_engine.selftest import selftest

        try:
            local = with_local_tools(cfg) if cfg.mode == "local" else None
        except EngineError as e:
            print(f"local tools: {e.code}: {e.message}", file=sys.stderr)
            return e.policy.exit
        return selftest(local)
    if args.command == "setup":
        return _setup(cfg, args.models)
    if args.command == "assets":
        return _assets_command(args, cfg)
    if args.command == "doctor":
        return _doctor(cfg)
    parser.print_help(sys.stderr)
    return 3

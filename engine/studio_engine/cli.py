"""studio-engine run | selftest | --version. Exit codes follow ENGINE_ERROR_POLICY (kit/contracts/engine.ts)."""

from __future__ import annotations

import argparse
import signal
import sys
import time
import traceback
from pathlib import Path
from typing import Any, TextIO

from studio_engine import CONTRACT, __version__, media
from studio_engine.config import Config
from studio_engine.contract import load_job
from studio_engine.errors import EXIT_OK, Canceled, EngineError
from studio_engine.events import Emitter
from studio_engine.fetch import Opener, Resolver, fetch_inputs
from studio_engine.jobs import HANDLERS
from studio_engine.jobs.base import JobContext
from studio_engine.outputs import describe
from studio_engine.workdir import Workdir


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


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="studio-engine")
    parser.add_argument("--version", action="store_true")
    sub = parser.add_subparsers(dest="command")
    run_p = sub.add_parser("run")
    run_p.add_argument("--job", required=True, type=Path)
    run_p.add_argument("--workdir", required=True, type=Path)
    sub.add_parser("selftest")
    args = parser.parse_args(argv)

    if args.version:
        print(f"studio-engine {__version__} ({CONTRACT})")
        return 0
    signal.signal(signal.SIGTERM, _on_sigterm)
    if args.command == "run":
        try:
            cfg = Config.from_env()
        except ValueError:
            Emitter().error("internal", "engine configuration is invalid")
            return 1
        return execute(args.job, args.workdir, cfg)
    if args.command == "selftest":
        from studio_engine.selftest import selftest

        return selftest()
    parser.print_help(sys.stderr)
    return 3

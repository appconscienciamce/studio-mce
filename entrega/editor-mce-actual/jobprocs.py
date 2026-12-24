"""Tracks the child processes of each video job so a cancel can stop them, on Windows and POSIX."""
import os
import signal
import subprocess
import threading

_LOCK = threading.Lock()
_PROCS = {}   # job id -> set of live Popen objects


def start(job, cmd, **kw):
    """Popen in its own process group (POSIX) / process group (Windows) and remember it under `job`."""
    if os.name == "nt":
        kw["creationflags"] = kw.get("creationflags", 0) | getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0)
    else:
        kw["start_new_session"] = True
    p = subprocess.Popen(cmd, **kw)
    with _LOCK:
        _PROCS.setdefault(job, set()).add(p)
    return p


def done(job, p):
    with _LOCK:
        s = _PROCS.get(job)
        if s:
            s.discard(p)
            if not s:
                _PROCS.pop(job, None)


def kill(p):
    """Stop one tracked process and its children (used when a step runs past its time limit)."""
    _kill_tree(p)


def _kill_tree(p):
    if p.poll() is not None:
        return
    if os.name == "nt":
        subprocess.run(["taskkill", "/T", "/F", "/PID", str(p.pid)], capture_output=True, timeout=15)
    else:
        os.killpg(os.getpgid(p.pid), signal.SIGKILL)


def kill_job(job):
    """Stop every tracked process of the job (and its children). Returns how many it tried to stop."""
    with _LOCK:
        procs = list(_PROCS.get(job, ()))
    n = 0
    for p in procs:
        try:
            _kill_tree(p)
            n += 1
        except Exception:
            try:
                p.kill()
            except Exception:
                pass
    return n

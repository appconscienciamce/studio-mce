#!/usr/bin/env python3
"""Helper for the Studio MCE plugin. Standard library only, no admin rights.

Subcommands:
  home                 print the STUDIO_HOME folder for this computer
  pin                  check that engine-pin.json holds a real release (fails closed otherwise)
  fetch                download the pinned engine archive, verify its sha256, THEN extract it
  start                start the local engine in the background (127.0.0.1 only)
  stop                 stop the engine this script started
  status               say if the engine is running and which version answers

It never reads, prints or sends the device token that emparejar.py stores in config.json.
"""
import hashlib
import io
import json
import os
import re
import shutil
import signal
import subprocess
import sys
import tarfile
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

PLUGIN_ROOT = Path(__file__).resolve().parent.parent
PIN_FILE = PLUGIN_ROOT / "engine-pin.json"
TAG_RE = re.compile(r"^engine-v\d+\.\d+\.\d+$")
SHA_RE = re.compile(r"^[0-9a-f]{64}$")
REPO_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_.-]*/[A-Za-z0-9][A-Za-z0-9_.-]*$")
ASSET_RE = re.compile(r"^studio-engine-v\d+\.\d+\.\d+\.tar\.gz$")
ALLOWED_DOWNLOAD_HOSTS = ("github.com", "objects.githubusercontent.com", "release-assets.githubusercontent.com")
MAX_BYTES = 300 * 1024 * 1024
MAX_MEMBERS = 20000
DEFAULT_PORT = 8800


def die(msg, code=1):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def studio_home():
    env = os.environ.get("STUDIO_HOME")
    if env:
        return Path(env).expanduser().resolve()
    if sys.platform == "win32":
        base = os.environ.get("LOCALAPPDATA") or str(Path.home() / "AppData" / "Local")
        return Path(base) / "StudioMCE"
    if sys.platform == "darwin":
        return Path.home() / "Library" / "Application Support" / "StudioMCE"
    return Path.home() / ".local" / "share" / "studio-mce"


def load_pin(path=PIN_FILE):
    """Return the pin or exit. Placeholders and malformed values are refused."""
    try:
        pin = json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, ValueError) as e:
        die(f"cannot read engine-pin.json: {e}")
    if not isinstance(pin, dict):
        die("engine-pin.json is malformed")
    tag, sha, asset, repo = (pin.get(k) for k in ("tag", "sha256", "asset", "repo"))
    if not (isinstance(tag, str) and TAG_RE.match(tag)):
        die("engine-pin.json has no real release tag yet (placeholder). The engine can NOT be installed until a release is published and pinned. See docs/PLUGIN_RELEASE.md.")
    if not (isinstance(sha, str) and SHA_RE.match(sha)):
        die("engine-pin.json has no real sha256 (placeholder or malformed). Refusing to install.")
    if not (isinstance(repo, str) and REPO_RE.match(repo)):
        die("engine-pin.json repo is malformed")
    if asset != f"studio-engine-{tag[len('engine-'):]}.tar.gz" or not ASSET_RE.match(asset):
        die("engine-pin.json asset name does not match the tag")
    return pin


def cmd_pin(_args):
    pin = load_pin()
    print(f"pin ok: {pin['tag']} sha256 {pin['sha256']}")


class _HttpsOnly(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        u = urllib.parse.urlparse(newurl)
        if u.scheme != "https" or u.hostname not in ALLOWED_DOWNLOAD_HOSTS:
            raise urllib.error.URLError(f"redirect to a host that is not allowed: {u.hostname}")
        return super().redirect_request(req, fp, code, msg, headers, newurl)


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        raise urllib.error.URLError("redirects are not accepted from the local engine")


WIN_RESERVED = re.compile(r"^(con|prn|aux|nul|com[1-9]|lpt[1-9])$", re.I)


def _safe_member(m, dest_root):
    name = m.name
    if not name or name.startswith(("/", "\\")) or ":" in name or "\\" in name:     # absolute, drive letter, ADS, backslashes
        return False
    parts = name.split("/")
    for part in parts:
        if part == "..":
            return False
        if part and (part.endswith((".", " ")) or WIN_RESERVED.match(part.split(".")[0].rstrip())):
            if part != ".":
                return False
    if not (m.isfile() or m.isdir()):       # no symlinks, hardlinks, devices
        return False
    m.mode &= 0o755                          # no setuid/setgid/sticky, nothing world-writable
    target = (dest_root / name).resolve()
    try:
        target.relative_to(dest_root.resolve())
    except ValueError:
        return False
    return True


def cmd_fetch(args):
    pin = load_pin()
    if not hasattr(tarfile, "data_filter"):
        die("this Python cannot extract archives safely (needs Python 3.12). Use Python 3.12 and run again. Nothing was downloaded.")
    home = studio_home()
    dest = home / "descargas" / pin["tag"]
    if dest.exists():
        shutil.rmtree(dest)
    dest.mkdir(parents=True)
    ok = False
    try:
        url = f"https://github.com/{pin['repo']}/releases/download/{pin['tag']}/{pin['asset']}"
        opener = urllib.request.build_opener(urllib.request.ProxyHandler({}), _HttpsOnly())   # no env proxy: direct to GitHub
        print(f"Downloading {url}")
        h = hashlib.sha256()
        buf = io.BytesIO()          # the archive lives in memory: the bytes that are hashed are the bytes that are extracted
        try:
            with opener.open(urllib.request.Request(url, headers={"User-Agent": "studio-mce-plugin"}), timeout=60) as r:
                while True:
                    chunk = r.read(1 << 20)
                    if not chunk:
                        break
                    if buf.tell() + len(chunk) > MAX_BYTES:
                        die("download is larger than expected; stopped. Nothing was extracted.")
                    h.update(chunk)
                    buf.write(chunk)
        except (urllib.error.URLError, OSError) as e:
            die(f"download failed: {e}")
        got = h.hexdigest()
        if got != pin["sha256"]:
            die(f"HASH MISMATCH. Expected {pin['sha256']} but got {got}. NOTHING was extracted. Do not continue; ask the Studio MCE team.", 3)
        print(f"sha256 verified: {got}")
        buf.seek(0)
        out = dest / "engine"
        out.mkdir()
        try:
            with tarfile.open(fileobj=buf, mode="r:gz") as tf:
                members = tf.getmembers()
                if len(members) > MAX_MEMBERS:
                    die("archive has too many entries; refusing to extract")
                for m in members:
                    if not _safe_member(m, out):
                        die(f"archive has an unsafe entry ({m.name!r}); nothing was installed")
                tf.extractall(out, members=members, filter="data")
        except (tarfile.TarError, OSError) as e:
            die(f"the archive could not be read safely: {e}")
        src = out / "editor-mce-actual"
        if not (src / "servidor.py").is_file():
            die("the archive does not contain editor-mce-actual/servidor.py")
        ok = True
        print(f"SOURCE={src}")
    finally:
        if not ok:
            shutil.rmtree(dest, ignore_errors=True)     # die() raises SystemExit: clean up on any failure


def venv_python(home):
    p = home / "venv" / ("Scripts/python.exe" if sys.platform == "win32" else "bin/python")
    return p if p.exists() else None


def engine_port(home):
    port = os.environ.get("STUDIO_PORT")
    if not port:
        try:    # only the port is read; nothing else from config.json is used or shown
            port = json.loads((home / "config.json").read_text(encoding="utf-8")).get("port")
        except (OSError, ValueError, AttributeError):
            port = None
    try:
        port = int(port or DEFAULT_PORT)
    except (TypeError, ValueError):
        port = DEFAULT_PORT
    return port if 1024 <= port <= 65535 else DEFAULT_PORT


VERSION_RE = re.compile(r"^[0-9A-Za-z.\-+]{1,32}$")


def probe(port):
    """Ask 127.0.0.1:<port>/api/version. Returns {"version", "api"} only if the answer looks like the real engine;
    nothing else from the answer is kept (whatever listens there is not trusted). No proxies, no redirects."""
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}), _NoRedirect())
    try:
        with opener.open(f"http://127.0.0.1:{port}/api/version", timeout=3) as r:
            data = json.loads(r.read(4096).decode("utf-8", "replace"))
    except (urllib.error.URLError, OSError, ValueError):
        return None
    if not isinstance(data, dict) or data.get("app") != "studio-mce":
        return None
    ver, api = data.get("version"), data.get("api")
    if not (isinstance(ver, str) and VERSION_RE.match(ver)):
        return None
    out = {"version": ver}
    if isinstance(api, int) and not isinstance(api, bool) and 0 <= api <= 10**6:
        out["api"] = api
    return out


def describe(info):
    return f"version {info['version']}" + (f", api {info['api']}" if "api" in info else "")


# ---------- process identity (so stop only ever kills the engine this plugin started) ----------

class IdentityUnreadable(Exception):
    """The process exists but its identity cannot be read (for example, access denied)."""


def process_identity(pid):
    """{"start": ..., "cmd": ...} for a live pid, or None if it does not exist.

    Raises IdentityUnreadable when the process exists but cannot be inspected."""
    if not isinstance(pid, int) or pid <= 1:
        return None
    if sys.platform == "win32":
        import ctypes
        from ctypes import wintypes
        k = ctypes.WinDLL("kernel32", use_last_error=True)
        k.OpenProcess.argtypes = (wintypes.DWORD, wintypes.BOOL, wintypes.DWORD)
        k.OpenProcess.restype = wintypes.HANDLE
        k.GetProcessTimes.argtypes = (wintypes.HANDLE,) + (ctypes.POINTER(wintypes.FILETIME),) * 4
        k.GetProcessTimes.restype = wintypes.BOOL
        k.QueryFullProcessImageNameW.argtypes = (wintypes.HANDLE, wintypes.DWORD, wintypes.LPWSTR,
                                                 ctypes.POINTER(wintypes.DWORD))
        k.QueryFullProcessImageNameW.restype = wintypes.BOOL
        k.CloseHandle.argtypes = (wintypes.HANDLE,)
        k.CloseHandle.restype = wintypes.BOOL
        h = k.OpenProcess(0x1000, False, pid)       # PROCESS_QUERY_LIMITED_INFORMATION
        if not h:
            if ctypes.get_last_error() == 5:        # ERROR_ACCESS_DENIED: it exists, we just cannot look
                raise IdentityUnreadable(pid)
            return None
        try:
            c, e, kt, ut = (wintypes.FILETIME() for _ in range(4))
            if not k.GetProcessTimes(h, ctypes.byref(c), ctypes.byref(e), ctypes.byref(kt), ctypes.byref(ut)):
                return None
            buf = ctypes.create_unicode_buffer(32768)
            n = wintypes.DWORD(len(buf))
            if not k.QueryFullProcessImageNameW(h, 0, buf, ctypes.byref(n)):
                return None
            return {"start": str((c.dwHighDateTime << 32) | c.dwLowDateTime), "cmd": buf.value.lower()}
        finally:
            k.CloseHandle(h)
    env = dict(os.environ, LC_ALL="C")
    try:
        start = subprocess.run(["ps", "-p", str(pid), "-o", "lstart="], capture_output=True, text=True, env=env, timeout=5).stdout.strip()
        cmd = subprocess.run(["ps", "-p", str(pid), "-o", "command="], capture_output=True, text=True, env=env, timeout=5).stdout.strip()
    except (OSError, subprocess.SubprocessError):
        return None
    return {"start": start, "cmd": cmd} if start and cmd else None


def _pid_file(home):
    return home / "servidor.pid"


def read_pid_record(home):
    try:
        rec = json.loads(_pid_file(home).read_text(encoding="utf-8"))
        pid, start, cmd = rec["pid"], rec["start"], rec["cmd"]
    except (OSError, ValueError, KeyError, TypeError):
        return None
    if not (isinstance(pid, int) and not isinstance(pid, bool) and pid > 1 and isinstance(start, str) and isinstance(cmd, str)):
        return None
    return {"pid": pid, "start": start, "cmd": cmd}


def cmd_status(_args):
    home = studio_home()
    port = engine_port(home)
    info = probe(port)
    if info is not None:
        print(f"RUNNING on http://127.0.0.1:{port}, {describe(info)}")
    else:
        print(f"NOT RUNNING (no Studio MCE engine answers on 127.0.0.1:{port})")
        sys.exit(2)


ENV_KEEP = ("PATH", "HOME", "USERPROFILE", "APPDATA", "LOCALAPPDATA", "PROGRAMDATA", "TEMP", "TMP", "TMPDIR",
            "SYSTEMROOT", "WINDIR", "COMSPEC", "PATHEXT", "HOMEDRIVE", "HOMEPATH", "USERNAME", "USER", "LANG",
            "NUMBER_OF_PROCESSORS", "PROCESSOR_ARCHITECTURE", "CUDA_VISIBLE_DEVICES", "MODELO_ESCUCHA", "CORTES",
            # Network and system paths the engine and its tools need behind corporate proxies or on Windows.
            "HTTP_PROXY", "HTTPS_PROXY", "NO_PROXY", "ALL_PROXY", "SSL_CERT_FILE", "SSL_CERT_DIR",
            "REQUESTS_CA_BUNDLE", "CURL_CA_BUNDLE", "SYSTEMDRIVE", "PROGRAMFILES", "PROGRAMFILES(X86)",
            "PROGRAMW6432", "COMMONPROGRAMFILES")


def engine_env(environ=None):
    """Minimal environment for the engine: no GH_TOKEN, ANTHROPIC_*, cloud keys or anything else inherited."""
    environ = os.environ if environ is None else environ
    return {k: v for k, v in environ.items()
            if k.upper() in ENV_KEEP or k.upper().startswith(("LC_", "STUDIO_"))}


def cmd_start(_args):
    home = studio_home()
    py = venv_python(home)
    server = home / "editor" / "servidor.py"
    if not py or not server.is_file():
        die("the engine is not installed yet. Run the install flow first.")
    port = engine_port(home)
    if probe(port) is not None:
        print(f"Already running on port {port}.")
        return
    log = home / "servidor.log"
    kw = {"cwd": str(server.parent), "stdin": subprocess.DEVNULL, "env": engine_env()}
    if sys.platform == "win32":
        kw["creationflags"] = 0x00000008 | 0x00000200      # DETACHED_PROCESS | CREATE_NEW_PROCESS_GROUP
    else:
        kw["start_new_session"] = True
    with open(log, "ab") as logf:                           # the child keeps its own handle
        proc = subprocess.Popen([str(py), str(server)], stdout=logf, stderr=subprocess.STDOUT, **kw)
    try:
        ident = process_identity(proc.pid)
    except IdentityUnreadable:
        ident = None
    if ident is None:
        proc.terminate()
        die("could not record the engine process identity, so it was not left running")
    _pid_file(home).write_text(json.dumps({"pid": proc.pid, **ident}), encoding="utf-8")
    import time
    for _ in range(60):
        time.sleep(1)
        if proc.poll() is not None:
            die(f"the engine stopped right after starting. Last log lines are in {log}")
        info = probe(port)
        if info is not None:
            print(f"STARTED on http://127.0.0.1:{port} (pid {proc.pid}), {describe(info)}")
            return
    die(f"the engine did not answer within 60 seconds. See {log}")


def cmd_stop(_args):
    home = studio_home()
    pf = _pid_file(home)
    if not pf.exists():
        print("No engine started by this plugin was found (no pid file).")
        return
    rec = read_pid_record(home)
    if rec is None:
        die(f"the pid file is malformed (or has an invalid pid). Nothing was stopped; it was left in place. "
            f"Close the engine by hand (Task Manager on Windows, Activity Monitor on Mac) and then delete {pf}.")
    pid = rec["pid"]
    try:
        live = process_identity(pid)
    except IdentityUnreadable:
        die(f"process {pid} exists but its identity cannot be verified. Nothing was stopped. "
            f"Close the engine by hand and then delete {pf}.")
    if live is None:
        if sys.platform != "win32" and _alive(pid):
            die("that process exists but its identity cannot be verified. Nothing was stopped.")
        pf.unlink(missing_ok=True)
        print("The engine was not running. Old pid file removed.")
        return
    if live["start"] != rec["start"] or live["cmd"] != rec["cmd"]:
        pf.unlink(missing_ok=True)
        print(f"Process {pid} is not the engine this plugin started (it was reused by something else). "
              "NOT stopped; the stale pid file was removed. If the engine is still running, close it by hand.")
        return
    if sys.platform == "win32":
        r = subprocess.run(["taskkill", "/PID", str(pid), "/T", "/F"], capture_output=True, text=True)
        gone = r.returncode == 0
    else:
        try:
            if os.getpgid(pid) == pid:
                os.killpg(pid, signal.SIGTERM)
            else:
                os.kill(pid, signal.SIGTERM)
            gone = True
        except ProcessLookupError:
            gone = True
        except PermissionError:
            die("not allowed to stop that process. The pid file was left in place.")
    if gone:
        pf.unlink(missing_ok=True)
        print(f"Engine (pid {pid}) stopped.")
    else:
        die("could not stop the engine; the pid file was left in place")


def _alive(pid):
    try:
        os.kill(pid, 0)
        return True
    except ProcessLookupError:
        return False
    except PermissionError:
        return True


COMMANDS = {"home": lambda a: print(studio_home()), "pin": cmd_pin, "fetch": cmd_fetch,
            "start": cmd_start, "stop": cmd_stop, "status": cmd_status}


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if len(argv) != 1 or argv[0] not in COMMANDS:
        die("usage: studio_setup.py {" + "|".join(COMMANDS) + "}", 64)
    COMMANDS[argv[0]](argv[1:])


if __name__ == "__main__":
    main()

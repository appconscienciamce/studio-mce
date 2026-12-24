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
MAX_BYTES = 400 * 1024 * 1024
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


def _safe_member(m, dest_root):
    name = m.name
    if name.startswith(("/", "\\")) or re.match(r"^[A-Za-z]:", name):
        return False
    parts = name.replace("\\", "/").split("/")
    if ".." in parts:
        return False
    if not (m.isfile() or m.isdir()):       # no symlinks, hardlinks, devices
        return False
    target = (dest_root / name).resolve()
    try:
        target.relative_to(dest_root.resolve())
    except ValueError:
        return False
    return True


def cmd_fetch(args):
    pin = load_pin()
    home = studio_home()
    dest = home / "descargas" / pin["tag"]
    if dest.exists():
        shutil.rmtree(dest)
    dest.mkdir(parents=True)
    url = f"https://github.com/{pin['repo']}/releases/download/{pin['tag']}/{pin['asset']}"
    part = dest / (pin["asset"] + ".part")
    opener = urllib.request.build_opener(_HttpsOnly())
    print(f"Downloading {url}")
    h = hashlib.sha256()
    total = 0
    try:
        with opener.open(urllib.request.Request(url, headers={"User-Agent": "studio-mce-plugin"}), timeout=60) as r, open(part, "wb") as f:
            while True:
                chunk = r.read(1 << 20)
                if not chunk:
                    break
                total += len(chunk)
                if total > MAX_BYTES:
                    die("download is larger than expected; stopped. Nothing was extracted.")
                h.update(chunk)
                f.write(chunk)
    except (urllib.error.URLError, OSError) as e:
        shutil.rmtree(dest, ignore_errors=True)
        die(f"download failed: {e}")
    got = h.hexdigest()
    if got != pin["sha256"]:
        shutil.rmtree(dest, ignore_errors=True)
        die(f"HASH MISMATCH. Expected {pin['sha256']} but got {got}. The file was deleted and NOTHING was extracted. Do not continue; ask the Studio MCE team.", 3)
    print(f"sha256 verified: {got}")
    out = dest / "engine"
    out.mkdir()
    with tarfile.open(part, "r:gz") as tf:
        members = tf.getmembers()
        if len(members) > MAX_MEMBERS:
            shutil.rmtree(dest, ignore_errors=True)
            die("archive has too many entries; refusing to extract")
        for m in members:
            if not _safe_member(m, out):
                shutil.rmtree(dest, ignore_errors=True)
                die(f"archive has an unsafe entry ({m.name!r}); nothing was installed")
        try:
            tf.extractall(out, members=members, filter="data")
        except TypeError:       # Python < 3.12 without the filter argument: members were already checked above
            tf.extractall(out, members=members)
    part.unlink()
    src = out / "editor-mce-actual"
    if not (src / "servidor.py").is_file():
        die("the archive does not contain editor-mce-actual/servidor.py")
    print(f"SOURCE={src}")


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


def probe(port):
    try:
        with urllib.request.urlopen(f"http://127.0.0.1:{port}/api/version", timeout=3) as r:
            return json.loads(r.read(4096).decode("utf-8", "replace"))
    except (urllib.error.URLError, OSError, ValueError):
        return None


def _pid_file(home):
    return home / "servidor.pid"


def cmd_status(_args):
    home = studio_home()
    port = engine_port(home)
    info = probe(port)
    if info is not None:
        print(f"RUNNING on http://127.0.0.1:{port} version info: {json.dumps(info, ensure_ascii=False)}")
    else:
        print(f"NOT RUNNING (nothing answers on 127.0.0.1:{port})")
        sys.exit(2)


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
    kw = {"cwd": str(server.parent), "stdin": subprocess.DEVNULL}
    logf = open(log, "ab")
    kw.update(stdout=logf, stderr=subprocess.STDOUT)
    if sys.platform == "win32":
        kw["creationflags"] = 0x00000008 | 0x00000200      # DETACHED_PROCESS | CREATE_NEW_PROCESS_GROUP
    else:
        kw["start_new_session"] = True
    proc = subprocess.Popen([str(py), str(server)], **kw)
    _pid_file(home).write_text(str(proc.pid))
    import time
    for _ in range(60):
        time.sleep(1)
        if proc.poll() is not None:
            die(f"the engine stopped right after starting. Last log lines are in {log}")
        info = probe(port)
        if info is not None:
            print(f"STARTED on http://127.0.0.1:{port} (pid {proc.pid}) version info: {json.dumps(info, ensure_ascii=False)}")
            return
    die(f"the engine did not answer within 60 seconds. See {log}")


def cmd_stop(_args):
    home = studio_home()
    pf = _pid_file(home)
    if not pf.exists():
        print("No engine started by this plugin was found (no pid file).")
        return
    try:
        pid = int(pf.read_text().strip())
    except ValueError:
        pf.unlink()
        die("pid file was malformed and was removed")
    if probe(engine_port(home)) is None:
        pf.unlink(missing_ok=True)      # nothing answers: the engine already ended, and the pid may belong to something else now
        print("The engine was not running. Old pid file removed.")
        return
    if sys.platform == "win32":
        r = subprocess.run(["taskkill", "/PID", str(pid), "/T", "/F"], capture_output=True, text=True)
        gone = r.returncode == 0 or "not found" in (r.stdout + r.stderr).lower()
    else:
        try:
            os.killpg(pid, signal.SIGTERM)
        except ProcessLookupError:
            pass
        except PermissionError:
            die("not allowed to stop that process; it is probably not the engine. The pid file was left in place.")
        gone = True
    if gone:
        pf.unlink(missing_ok=True)
        print(f"Engine (pid {pid}) stopped.")
    else:
        die("could not stop the engine; the pid file was left in place")


COMMANDS = {"home": lambda a: print(studio_home()), "pin": cmd_pin, "fetch": cmd_fetch,
            "start": cmd_start, "stop": cmd_stop, "status": cmd_status}


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if len(argv) != 1 or argv[0] not in COMMANDS:
        die("usage: studio_setup.py {" + "|".join(COMMANDS) + "}", 64)
    COMMANDS[argv[0]](argv[1:])


if __name__ == "__main__":
    main()

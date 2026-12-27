#!/usr/bin/env python3
"""Build the deterministic Studio MCE engine archive (what the plugin installs).

  python tools/build-engine-archive.py --tag engine-v0.1.0 [--out dist]

Writes dist/studio-engine-v0.1.0.tar.gz and dist/studio-engine-v0.1.0.tar.gz.sha256.
Packed: entrega/editor-mce-actual/ minus what a local install does not use (capcut, tests, docs, .bak files,
caches), plus studio-engine (engine/ without its tests and image files) at editor-mce-actual/studio-engine/ and the
plugin's start/stop helper at editor-mce-actual/install/studio_setup.py, so one archive installs all of Studio
(install/install.sh or install.ps1). The same inputs give the same bytes: sorted entries, fixed timestamps, no
owner names.
Standard library only.
"""
import argparse
import fnmatch
import gzip
import hashlib
import io
import os
import re
import sys
import tarfile
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
SOURCE = REPO / "entrega" / "editor-mce-actual"
ENGINE = REPO / "engine"
SETUP_HELPER = REPO / "plugin" / "studio-mce" / "scripts" / "studio_setup.py"
# What of engine/ a local install needs (the launcher runs studio_engine from source, the locks are hashed).
ENGINE_KEEP = ("studio_engine", "install", "LICENSES", "pyproject.toml", "README.md", "requirements.lock",
               "requirements-ml.lock", "requirements-ml.in")
PREFIX = "editor-mce-actual"
TAG_RE = re.compile(r"^engine-v\d+\.\d+\.\d+$")

# Names skipped anywhere in the tree.
EXCLUDE_NAMES = ("capcut", "tests", "docs", "__pycache__", "node_modules", ".venv", "transcripcion.py",
                 "INSTALAR-SERVIDOR.md", "LEEME.md", ".DS_Store")
EXCLUDE_GLOBS = ("*.bak", "*.pyc", "*.pyo", "*~", ".*")
# Folders that must never be inside the archive, even if someone moves them under the source.
FORBIDDEN = ("docs-para-lauri", "simulador", "descargador-mce")


def excluded(rel_parts):
    for part in rel_parts:
        if part in EXCLUDE_NAMES or part in FORBIDDEN:
            return True
        if any(fnmatch.fnmatch(part, g) for g in EXCLUDE_GLOBS):
            return True
    return False


def collect(source=SOURCE):
    files = []
    for root, dirs, names in os.walk(source):
        rel_root = Path(root).relative_to(source)
        dirs[:] = sorted(d for d in dirs if not excluded(rel_root.parts + (d,)))
        for n in sorted(names):
            rel = rel_root / n
            if not excluded(rel.parts):
                files.append(rel)
    return sorted(files, key=lambda p: p.as_posix())


def collect_engine(engine=ENGINE):
    """(relative path inside the archive, absolute source path) for the engine part."""
    out = []
    for keep in ENGINE_KEEP:
        top = engine / keep
        if top.is_file():
            out.append((Path("studio-engine", keep), top))
            continue
        for rel in collect(top):
            out.append((Path("studio-engine", keep, *rel.parts), top / rel))
    return out


def build(tag, out_dir, source=SOURCE, engine=ENGINE, helper=SETUP_HELPER):
    if not TAG_RE.match(tag):
        sys.exit("tag must look like engine-v1.2.3")
    entries = [(f, source / f) for f in collect(source)]
    if engine is not None:
        entries += collect_engine(engine)
    if helper is not None:
        entries.append((Path("install", "studio_setup.py"), helper))
    entries.sort(key=lambda e: e[0].as_posix())
    files = [f for f, _ in entries]
    if len(set(files)) != len(files):
        sys.exit("two sources map to the same path in the archive")
    if not any(f.as_posix() == "servidor.py" for f in files):
        sys.exit("servidor.py is missing from the source tree")
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    name = f"studio-engine-{tag[len('engine-'):]}.tar.gz"
    path = out_dir / name
    raw = io.BytesIO()
    with tarfile.open(fileobj=raw, mode="w", format=tarfile.PAX_FORMAT) as tf:
        dirs = sorted({str(Path(PREFIX, *f.parts[:i]).as_posix()) for f in files for i in range(len(f.parts))} | {PREFIX})
        for d in dirs:
            ti = tarfile.TarInfo(d)
            ti.type, ti.mode, ti.mtime = tarfile.DIRTYPE, 0o755, 0
            tf.addfile(ti)
        for f, full in entries:
            data = full.read_bytes()
            ti = tarfile.TarInfo(f"{PREFIX}/{f.as_posix()}")
            ti.size = len(data)
            ti.mtime = 0
            ti.mode = 0o755 if data[:2] == b"#!" else 0o644
            ti.uid = ti.gid = 0
            ti.uname = ti.gname = ""
            tf.addfile(ti, io.BytesIO(data))
    with open(path, "wb") as fh:
        with gzip.GzipFile(filename="", mode="wb", fileobj=fh, compresslevel=9, mtime=0) as gz:
            gz.write(raw.getvalue())
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    (out_dir / (name + ".sha256")).write_text(f"{digest}  {name}\n")
    return path, digest, len(files)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--tag", required=True)
    ap.add_argument("--out", default=str(REPO / "dist"))
    a = ap.parse_args()
    path, digest, n = build(a.tag, a.out)
    print(f"{path}\nfiles: {n}\nsha256: {digest}")


if __name__ == "__main__":
    main()

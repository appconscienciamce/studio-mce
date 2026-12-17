"""Workdir layout: <workdir>/in (downloads), <workdir>/out (results), <workdir>/tmp. Nothing is written elsewhere."""

from __future__ import annotations

import hashlib
import re
import shutil
from pathlib import Path

from studio_engine.errors import EngineError

FILE_NAME = re.compile(r"^(?!\.{1,2}$)[a-z0-9_.-]{1,64}$")
_SUBDIRS = ("in", "out", "tmp")


class Workdir:
    def __init__(self, root: Path, allowed_root: Path) -> None:
        resolved = root.resolve()
        allowed = allowed_root.resolve()
        if resolved != allowed and allowed not in resolved.parents:
            raise EngineError("invalid_input", "workdir is outside the allowed root")
        if not resolved.is_dir():
            raise EngineError("invalid_input", "workdir does not exist")
        self.root = resolved
        self.inputs = resolved / "in"
        self.outputs = resolved / "out"
        self.tmp = resolved / "tmp"

    def prepare(self) -> None:
        for name in _SUBDIRS:
            d = self.root / name
            if d.is_symlink():
                raise EngineError("invalid_input", "workdir contains a symlink")
            d.mkdir(exist_ok=True)
            if any(d.iterdir()):
                raise EngineError("invalid_input", "workdir is not clean")

    def input_path(self, name: str) -> Path:
        return self._child(self.inputs, name)

    def output_path(self, name: str) -> Path:
        return self._child(self.outputs, name)

    def tmp_path(self, name: str) -> Path:
        return self._child(self.tmp, name)

    def cleanup(self) -> None:
        """Removes everything the engine created. job.json and the workdir itself stay (they belong to the runner)."""
        for name in _SUBDIRS:
            d = self.root / name
            if d.is_symlink():
                d.unlink()
            elif d.exists():
                shutil.rmtree(d, ignore_errors=True)

    @staticmethod
    def _child(base: Path, name: str) -> Path:
        if not FILE_NAME.match(name):
            raise EngineError("invalid_input", "invalid file name")
        return base / name


def sha256_of(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()

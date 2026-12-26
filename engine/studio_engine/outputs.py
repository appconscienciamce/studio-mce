"""Describes files in <workdir>/out/ as contract outputs (name, path, type, size, sha256, dimensions)."""

from __future__ import annotations

import struct
from pathlib import Path
from typing import Any

from studio_engine.errors import EngineError
from studio_engine.workdir import Workdir, sha256_of

CONTENT_TYPES = {
    ".json": "application/json",
    ".jpg": "image/jpeg",
    ".mp4": "video/mp4",
    ".flac": "audio/flac",
    ".mp3": "audio/mpeg",
}


def jpeg_size(path: Path) -> tuple[int, int] | None:
    """Reads width/height from the first SOF marker without decoding the image."""
    with path.open("rb") as f:
        if f.read(2) != b"\xff\xd8":
            return None
        while True:
            marker = f.read(2)
            if len(marker) < 2 or marker[0] != 0xFF:
                return None
            kind = marker[1]
            if kind in (0xD8, 0x01) or 0xD0 <= kind <= 0xD7:
                continue
            length_raw = f.read(2)
            if len(length_raw) < 2:
                return None
            (length,) = struct.unpack(">H", length_raw)
            if kind in (0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7, 0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF):
                data = f.read(5)
                if len(data) < 5:
                    return None
                height, width = struct.unpack(">HH", data[1:5])
                return width, height
            f.seek(length - 2, 1)


def describe(
    wd: Workdir, names: list[str], max_output_bytes: int, meta: dict[str, dict[str, int]] | None = None
) -> list[dict[str, Any]]:
    produced = sorted(p.name for p in wd.outputs.iterdir())
    if produced != sorted(names):
        raise EngineError("internal", "outputs do not match the kind contract")
    total = 0
    outputs: list[dict[str, Any]] = []
    for name in names:
        path = wd.output_path(name)
        if path.is_symlink() or not path.is_file():
            raise EngineError("internal", "output is not a regular file")
        size = path.stat().st_size
        total += size
        if total > max_output_bytes:
            raise EngineError("output_too_large", "outputs exceed maxOutputBytes")
        content_type = CONTENT_TYPES.get(path.suffix)
        if content_type is None or size == 0:
            raise EngineError("internal", "output has no known type")
        entry: dict[str, Any] = {
            "name": name,
            "path": f"out/{name}",
            "contentType": content_type,
            "sizeBytes": size,
            "sha256": sha256_of(path),
        }
        if content_type == "image/jpeg":
            dims = jpeg_size(path)
            if dims:
                entry["width"], entry["height"] = dims
        for key, value in (meta or {}).get(name, {}).items():
            if key in {"width", "height", "durationMs"}:
                entry[key] = int(value)
        outputs.append(entry)
    return outputs

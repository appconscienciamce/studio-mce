"""Pinned downloadable assets: ffmpeg for local mode, the Whisper models and the face model.

Every asset has a fixed version, URL, size and sha256 here. It is downloaded once (on first use when downloads are
on, or with `studio-engine assets fetch`), checked, and installed atomically under <assets dir>/<name>-<version>/.
It is checked again by sha256 every time a job uses it, so a truncated or changed file is never loaded. Nothing
outside this table is ever downloaded: the URLs are not configurable.

Licenses and sources are recorded per asset and in docs/integration/ENGINE_ASSETS.md.
"""

from __future__ import annotations

import hashlib
import json
import os
import platform
import shutil
import stat
import sys
import time
import urllib.error
import urllib.request
import zipfile
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from typing import IO, Any

from studio_engine import __version__
from studio_engine.errors import EngineError

USER_AGENT = f"studio-engine/{__version__}"
CHUNK = 1 << 20
LOCK_STALE_S = 2 * 60 * 60
LOCK_WAIT_S = 30 * 60
MARKER = "asset.json"


@dataclass(frozen=True)
class Download:
    url: str
    size: int
    sha256: str
    # A plain file is saved as `target`. A zip is opened only after its own sha256 matched, and only the listed
    # members are extracted, each to its target name.
    target: str | None = None
    members: tuple[tuple[str, str], ...] = ()


@dataclass(frozen=True)
class Asset:
    name: str
    version: str
    license: str
    source: str
    downloads: tuple[Download, ...]
    executables: tuple[str, ...] = ()

    @property
    def dirname(self) -> str:
        return f"{self.name}-{self.version}"

    @property
    def size(self) -> int:
        return sum(d.size for d in self.downloads)


def _hf(repo: str, rev: str, files: list[tuple[str, int, str]]) -> tuple[Download, ...]:
    return tuple(Download(f"https://huggingface.co/{repo}/resolve/{rev}/{name}", size, sha, target=name)
                 for name, size, sha in files)


_RIEDL = "https://ffmpeg.martin-riedl.de/download/macos"
_RIEDL_LINUX = "https://ffmpeg.martin-riedl.de/download/linux"
_GYAN = "https://github.com/GyanD/codexffmpeg/releases/download/9.1/ffmpeg-9.1-essentials_build.zip"

ASSETS: dict[str, Asset] = {
    a.name: a
    for a in (
        Asset(
            "ffmpeg-windows-x64", "9.1", "GPL-3.0-or-later (FFmpeg built with libx264)",
            "https://www.gyan.dev/ffmpeg/builds/ (GitHub release GyanD/codexffmpeg 9.1)",
            (Download(_GYAN, 119467219, "b9bbbb3acece000cbeec994f856649354e52c773807841e78908374b24d658fd",
                      members=(("ffmpeg-9.1-essentials_build/bin/ffmpeg.exe", "ffmpeg.exe"),
                               ("ffmpeg-9.1-essentials_build/bin/ffprobe.exe", "ffprobe.exe"),
                               ("ffmpeg-9.1-essentials_build/LICENSE", "LICENSE"))),),
        ),
        Asset(
            "ffmpeg-macos-arm64", "9.1", "GPL-3.0-or-later (FFmpeg built with libx264)",
            "https://ffmpeg.martin-riedl.de/ (build 1795207104_9.1)",
            (Download(f"{_RIEDL}/arm64/1795207104_9.1/ffmpeg.zip", 28623086,
                      "1f66e9a690a7f1c9e60b012379f8869c11818d1797f45b21dbb2f2564ba61ae1",
                      members=(("ffmpeg", "ffmpeg"),)),
             Download(f"{_RIEDL}/arm64/1795207104_9.1/ffprobe.zip", 28541295,
                      "6ef2df5f575042923a28537ab37adf936f28bf3e7b85de23a1447ed447ec1dbd",
                      members=(("ffprobe", "ffprobe"),))),
            executables=("ffmpeg", "ffprobe"),
        ),
        Asset(
            "ffmpeg-macos-x64", "9.1", "GPL-3.0-or-later (FFmpeg built with libx264)",
            "https://ffmpeg.martin-riedl.de/ (build 1795212433_9.1)",
            (Download(f"{_RIEDL}/amd64/1795212433_9.1/ffmpeg.zip", 34064287,
                      "35b3d82cccc2c1d644d49d15f5e57eb913a08ef68f798042c90eecec62c51f1e",
                      members=(("ffmpeg", "ffmpeg"),)),
             Download(f"{_RIEDL}/amd64/1795212433_9.1/ffprobe.zip", 33959464,
                      "41ca7b7cba7992e33f1da3f1bf54db8ec103a4d387b1bfac3162062e8b1074ad",
                      members=(("ffprobe", "ffprobe"),))),
            executables=("ffmpeg", "ffprobe"),
        ),
        Asset(
            "ffmpeg-linux-x64", "9.1", "GPL-3.0-or-later (FFmpeg built with libx264)",
            "https://ffmpeg.martin-riedl.de/ (build 1795205506_9.1)",
            (Download(f"{_RIEDL_LINUX}/amd64/1795205506_9.1/ffmpeg.zip", 33573944,
                      "707d4fa675932cc310e39e1506ac9224049786119689e345fed1c453a8a0896e",
                      members=(("ffmpeg", "ffmpeg"),)),
             Download(f"{_RIEDL_LINUX}/amd64/1795205506_9.1/ffprobe.zip", 33467313,
                      "5e4c53c9c86d6371027efa83d62c2cea00e02ded0234d8cc952d06c9259e4b33",
                      members=(("ffprobe", "ffprobe"),))),
            executables=("ffmpeg", "ffprobe"),
        ),
        Asset(
            "ffmpeg-linux-arm64", "9.1", "GPL-3.0-or-later (FFmpeg built with libx264)",
            "https://ffmpeg.martin-riedl.de/ (build 1795204341_9.1)",
            (Download(f"{_RIEDL_LINUX}/arm64/1795204341_9.1/ffmpeg.zip", 29002466,
                      "e42242dd20b01cf9fe6cff1902b6e5e72be07c2b551d95abc8f332cdb0ff7d86",
                      members=(("ffmpeg", "ffmpeg"),)),
             Download(f"{_RIEDL_LINUX}/arm64/1795204341_9.1/ffprobe.zip", 28892361,
                      "a1561aa2136bce9f51dac9b13be4480466a3031f82907d551619dcdc3b867ccc",
                      members=(("ffprobe", "ffprobe"),))),
            executables=("ffmpeg", "ffprobe"),
        ),
        Asset(
            "whisper-large-v3-turbo", "0a363e9", "MIT (OpenAI Whisper large-v3-turbo, CTranslate2 conversion)",
            "https://huggingface.co/dropbox-dash/faster-whisper-large-v3-turbo",
            _hf("dropbox-dash/faster-whisper-large-v3-turbo", "0a363e9161cbc7ed1431c9597a8ceaf0c4f78fcf", [
                ("config.json", 2263, "b0253ea6c0d3bea6b1e19e91a02acfd3b53f4467362efcb5a3e6b16c9b3a9b7e"),
                ("model.bin", 1617884929, "e76620f83d5f5b69efd3d87e3dc180c1bd21df9fbebacfd4335e5e1efcc018da"),
                ("preprocessor_config.json", 340, "7ccc62c6f2765af1f3b46c00c9b5894426835a05021c8b9c01eecb6dfb542711"),
                ("tokenizer.json", 2710337, "297b13372ac43916285644fb9687add3cc62ee2a1adb60da3dc25cc94c1871fd"),
                ("vocabulary.json", 1068114, "c69260f2ab26d659b7c398f9a2b2b48ed0df16c3b47d7326782fd9cba71690c1"),
            ]),
        ),
        Asset(
            "whisper-small", "536b066", "MIT (OpenAI Whisper small, CTranslate2 conversion)",
            "https://huggingface.co/Systran/faster-whisper-small",
            _hf("Systran/faster-whisper-small", "536b0662742c02347bc0e980a01041f333bce120", [
                ("config.json", 2370, "b55496ac7940a7ae47d2c01eab40edfd8701feec1229d9cce3b40014383fb828"),
                ("model.bin", 483546902, "3e305921506d8872816023e4c273e75d2419fb89b24da97b4fe7bce14170d671"),
                ("tokenizer.json", 2203239, "fb7b63191e9bb045082c79fd742a3106a12c99513ab30df4a0d47fa6cb6fd0ab"),
                ("vocabulary.txt", 459861, "34ce3fe1c5041027b3f8d42912270993f986dbc4bb34cf27f951e34a1e453913"),
            ]),
        ),
        Asset(
            "face-landmarker", "float16-1", "Apache-2.0 (Google MediaPipe Face Landmarker; model cards)",
            "https://ai.google.dev/edge/mediapipe/solutions/vision/face_landmarker",
            (Download("https://storage.googleapis.com/mediapipe-models/face_landmarker/face_landmarker/float16/1/"
                      "face_landmarker.task", 3758596,
                      "64184e229b263107bc2b804c6625db1341ff2bb731874b0bcc2fe6544e0bc9ff",
                      target="face_landmarker.task"),),
        ),
    )
}

WHISPER_MODELS = {"large-v3-turbo": "whisper-large-v3-turbo", "small": "whisper-small"}


def ffmpeg_asset_name() -> str | None:
    """The pinned ffmpeg build for this machine (the same 9.1 everywhere), or None if there is none."""
    machine = platform.machine().lower()
    arm = machine in {"arm64", "aarch64"}
    if sys.platform == "win32":
        # No Windows arm64 build is pinned: Windows 11 on ARM runs the x64 build under emulation.
        return "ffmpeg-windows-x64"
    if sys.platform == "darwin":
        return "ffmpeg-macos-arm64" if arm else "ffmpeg-macos-x64"
    if sys.platform.startswith("linux") and (arm or machine in {"x86_64", "amd64"}):
        return "ffmpeg-linux-arm64" if arm else "ffmpeg-linux-x64"
    return None


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        while chunk := f.read(CHUNK):
            h.update(chunk)
    return h.hexdigest()


def installed_path(assets_dir: Path, name: str) -> Path | None:
    """The asset's directory if it is installed and every file still matches its recorded sha256."""
    asset = ASSETS[name]
    final = assets_dir / asset.dirname
    marker = final / MARKER
    try:
        data = json.loads(marker.read_text(encoding="utf-8"))
        files: dict[str, dict[str, Any]] = data["files"]
        if data.get("name") != asset.name or data.get("version") != asset.version or not files:
            return None
        if set(files) != _targets(asset):
            return None
        for target, meta in files.items():
            p = final / target
            if not p.is_file() or p.stat().st_size != meta["size"] or sha256_file(p) != meta["sha256"]:
                return None
    except (OSError, ValueError, KeyError, TypeError):
        return None
    return final


def _targets(asset: Asset) -> set[str]:
    out: set[str] = set()
    for d in asset.downloads:
        if d.target:
            out.add(d.target)
        out.update(t for _m, t in d.members)
    return out


Opener = Callable[[str], IO[bytes]]


def _open_url(url: str) -> IO[bytes]:
    # Only the fixed https URLs of ASSETS reach here (checked in _download).
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})  # noqa: S310
    resp: IO[bytes] = urllib.request.urlopen(req, timeout=60)  # noqa: S310
    final = getattr(resp, "url", url)
    if not str(final).startswith("https://"):
        resp.close()
        raise EngineError("input_fetch_failed", "asset download left https")
    return resp


def _download(d: Download, dest: Path, opener: Opener, progress: Callable[[int], None]) -> None:
    if not d.url.startswith("https://"):
        raise EngineError("internal", "asset URL is not https")
    h = hashlib.sha256()
    n = 0
    try:
        with opener(d.url) as resp, dest.open("wb") as f:
            while chunk := resp.read(CHUNK):
                n += len(chunk)
                if n > d.size:
                    raise EngineError("input_fetch_failed", "asset download is larger than expected")
                h.update(chunk)
                f.write(chunk)
                progress(len(chunk))
    except (urllib.error.URLError, OSError, TimeoutError) as e:
        raise EngineError("input_fetch_failed", f"asset download failed ({type(e).__name__})") from None
    if n != d.size or h.hexdigest() != d.sha256:
        raise EngineError("input_fetch_failed", "asset download does not match its checksum")


def _extract(archive: Path, d: Download, into: Path) -> None:
    with zipfile.ZipFile(archive) as z:
        for member, target in d.members:
            with z.open(member) as src, (into / target).open("wb") as dst:
                shutil.copyfileobj(src, dst, CHUNK)


class _Lock:
    """One installer at a time per asset (two jobs starting together on a fresh machine)."""

    def __init__(self, path: Path) -> None:
        self.path = path

    def __enter__(self) -> _Lock:
        start = time.monotonic()
        while True:
            try:
                fd = os.open(self.path, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
                os.write(fd, str(os.getpid()).encode())
                os.close(fd)
                return self
            except FileExistsError:
                try:
                    if time.time() - self.path.stat().st_mtime > LOCK_STALE_S:
                        self.path.unlink(missing_ok=True)
                        continue
                except FileNotFoundError:
                    continue
                if time.monotonic() - start > LOCK_WAIT_S:
                    raise EngineError("resource_exhausted", "another install of this asset is still running") from None
                time.sleep(1)

    def __exit__(self, *_exc: object) -> None:
        self.path.unlink(missing_ok=True)


def install(assets_dir: Path, name: str, opener: Opener = _open_url,
            progress: Callable[[int], None] = lambda _n: None) -> Path:
    """Downloads, checks and installs one asset. Returns its directory. Idempotent."""
    asset = ASSETS[name]
    assets_dir.mkdir(parents=True, exist_ok=True)
    with _Lock(assets_dir / f".{asset.dirname}.lock"):
        found = installed_path(assets_dir, name)
        if found is not None:
            return found
        final = assets_dir / asset.dirname
        work = assets_dir / f".{asset.dirname}.partial-{os.getpid()}"
        shutil.rmtree(work, ignore_errors=True)
        work.mkdir()
        try:
            for i, d in enumerate(asset.downloads):
                if d.target:
                    _download(d, work / d.target, opener, progress)
                else:
                    archive = work / f".download-{i}.zip"
                    _download(d, archive, opener, progress)
                    _extract(archive, d, work)
                    archive.unlink()
            for exe in asset.executables:
                p = work / exe
                p.chmod(p.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)
            files = {t: {"size": (work / t).stat().st_size, "sha256": sha256_file(work / t)}
                     for t in sorted(_targets(asset))}
            (work / MARKER).write_text(json.dumps({"name": asset.name, "version": asset.version,
                                                   "license": asset.license, "source": asset.source,
                                                   "files": files}, indent=1), encoding="utf-8")
            if final.exists():
                shutil.rmtree(final)
            work.rename(final)
        finally:
            shutil.rmtree(work, ignore_errors=True)
    found = installed_path(assets_dir, name)
    if found is None:
        raise EngineError("internal", "asset did not verify after install")
    return found


def ensure(assets_dir: Path, name: str, downloads: bool, log: Callable[[str], None] = lambda _m: None) -> Path:
    """The installed asset, downloading it first when downloads are allowed (local mode, first use)."""
    found = installed_path(assets_dir, name)
    if found is not None:
        return found
    if not downloads:
        raise EngineError("internal", f"{name} is not installed in this engine")
    log(f"downloading {name} ({ASSETS[name].size // 1_000_000} MB, first use)")
    return install(assets_dir, name)

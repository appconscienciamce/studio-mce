"""Pinned assets: download, checksum, atomic install, re-check on use, and the local-mode wiring."""

from __future__ import annotations

import hashlib
import io
import json
import re
import zipfile
from dataclasses import replace
from pathlib import Path
from typing import IO

import pytest

from studio_engine import assets, cli
from studio_engine.assets import ASSETS, Asset, Download
from studio_engine.config import Config, data_dir
from studio_engine.errors import EngineError

FILE_NAME = re.compile(r"^[A-Za-z0-9_.-]{1,64}$")


def _sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def _zip(members: dict[str, bytes]) -> bytes:
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as z:
        for name, data in members.items():
            z.writestr(name, data)
    return buf.getvalue()


MODEL = b"model-bytes" * 100
ARCHIVE = _zip({"pkg/bin/tool": b"#!tool", "pkg/README": b"not extracted"})


@pytest.fixture
def fake_asset(monkeypatch: pytest.MonkeyPatch) -> Asset:
    a = Asset("fake", "1", "MIT", "https://example.invalid/", (
        Download("https://files.example/model.bin", len(MODEL), _sha(MODEL), target="model.bin"),
        Download("https://files.example/tool.zip", len(ARCHIVE), _sha(ARCHIVE), members=(("pkg/bin/tool", "tool"),)),
    ), executables=("tool",))
    monkeypatch.setitem(ASSETS, "fake", a)
    return a


def opener_with(files: dict[str, bytes]) -> assets.Opener:
    calls: list[str] = []

    def _open(url: str) -> IO[bytes]:
        calls.append(url)
        return io.BytesIO(files[url])

    _open.calls = calls  # type: ignore[attr-defined]
    return _open


GOOD = {"https://files.example/model.bin": MODEL, "https://files.example/tool.zip": ARCHIVE}


def test_every_pinned_asset_is_https_hashed_and_safely_named() -> None:
    for name, a in ASSETS.items():
        assert a.name == name and a.license and a.source.startswith("https://")
        assert a.downloads
        for d in a.downloads:
            assert d.url.startswith("https://") and re.fullmatch(r"[0-9a-f]{64}", d.sha256) and d.size > 0
            assert (d.target is None) != (not d.members)
            for target in [d.target] if d.target else [t for _m, t in d.members]:
                assert FILE_NAME.match(target) and target != assets.MARKER
    assert set(assets.WHISPER_MODELS.values()) <= set(ASSETS)


def test_install_downloads_checks_and_extracts_only_the_listed_members(tmp_path: Path, fake_asset: Asset) -> None:
    path = assets.install(tmp_path, "fake", opener=opener_with(GOOD))
    assert path == tmp_path / "fake-1"
    assert (path / "model.bin").read_bytes() == MODEL
    assert (path / "tool").read_bytes() == b"#!tool"
    assert not (path / "README").exists()
    marker = json.loads((path / assets.MARKER).read_text())
    assert set(marker["files"]) == {"model.bin", "tool"}
    assert [p.name for p in tmp_path.iterdir()] == ["fake-1"]  # no partial folder or lock left behind


def test_install_is_idempotent(tmp_path: Path, fake_asset: Asset) -> None:
    assets.install(tmp_path, "fake", opener=opener_with(GOOD))
    second = opener_with(GOOD)
    assets.install(tmp_path, "fake", opener=second)
    assert second.calls == []  # type: ignore[attr-defined]


@pytest.mark.parametrize("body", [MODEL[:-1] + b"X", MODEL + b"extra", MODEL[:10]])
def test_a_download_that_does_not_match_is_rejected_and_nothing_is_installed(tmp_path: Path, fake_asset: Asset,
                                                                            body: bytes) -> None:
    files = dict(GOOD, **{"https://files.example/model.bin": body})
    with pytest.raises(EngineError) as e:
        assets.install(tmp_path, "fake", opener=opener_with(files))
    assert e.value.code == "input_fetch_failed"
    assert list(tmp_path.iterdir()) == []


def test_a_network_failure_is_retryable(tmp_path: Path, fake_asset: Asset) -> None:
    def broken(_url: str) -> IO[bytes]:
        raise OSError("connection reset")

    with pytest.raises(EngineError) as e:
        assets.install(tmp_path, "fake", opener=broken)
    assert e.value.code == "input_fetch_failed" and e.value.policy.retryable


def test_a_changed_file_is_no_longer_installed(tmp_path: Path, fake_asset: Asset) -> None:
    path = assets.install(tmp_path, "fake", opener=opener_with(GOOD))
    assert assets.installed_path(tmp_path, "fake") == path
    data = bytearray((path / "model.bin").read_bytes())
    data[0] ^= 1
    (path / "model.bin").write_bytes(bytes(data))  # same size, different content
    assert assets.installed_path(tmp_path, "fake") is None
    assets.install(tmp_path, "fake", opener=opener_with(GOOD))  # reinstall repairs it
    assert (path / "model.bin").read_bytes() == MODEL


def test_a_marker_for_another_version_is_not_trusted(tmp_path: Path, fake_asset: Asset,
                                                     monkeypatch: pytest.MonkeyPatch) -> None:
    assets.install(tmp_path, "fake", opener=opener_with(GOOD))
    monkeypatch.setitem(ASSETS, "fake", replace(fake_asset, version="2"))
    assert assets.installed_path(tmp_path, "fake") is None


def test_ensure_never_downloads_when_downloads_are_off(tmp_path: Path, fake_asset: Asset) -> None:
    with pytest.raises(EngineError) as e:
        assets.ensure(tmp_path, "fake", downloads=False)
    assert e.value.code == "internal"
    assert list(tmp_path.iterdir()) == []


def test_a_non_https_url_is_refused(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    bad = Asset("bad", "1", "MIT", "https://example.invalid/",
                (Download("http://files.example/m", 1, "0" * 64, target="m"),))
    monkeypatch.setitem(ASSETS, "bad", bad)
    with pytest.raises(EngineError) as e:
        assets.install(tmp_path, "bad", opener=opener_with({"http://files.example/m": b"x"}))
    assert e.value.code == "internal"


@pytest.mark.parametrize(("platform", "machine", "expected"), [
    ("win32", "AMD64", "ffmpeg-windows-x64"), ("win32", "ARM64", "ffmpeg-windows-x64"),
    ("darwin", "arm64", "ffmpeg-macos-arm64"), ("darwin", "x86_64", "ffmpeg-macos-x64"),
    ("linux", "x86_64", "ffmpeg-linux-x64"), ("linux", "aarch64", "ffmpeg-linux-arm64"), ("freebsd14", "amd64", None)])
def test_the_local_ffmpeg_build_follows_the_machine(monkeypatch: pytest.MonkeyPatch, platform: str, machine: str,
                                                    expected: str | None) -> None:
    monkeypatch.setattr(assets.sys, "platform", platform)
    monkeypatch.setattr(assets.platform, "machine", lambda: machine)
    assert assets.ffmpeg_asset_name() == expected


# ---- configuration ----------------------------------------------------------------------------


def test_the_container_mode_is_the_default_and_never_downloads() -> None:
    cfg = Config.from_env({})
    assert cfg.mode == "container" and not cfg.asset_downloads and not cfg.gaze_detection
    assert cfg.models_dir == Path("/opt/studio/models") and cfg.whisper_model == "large-v3-turbo"


def test_the_local_mode_uses_a_per_user_folder_and_packaged_fonts(tmp_path: Path) -> None:
    cfg = Config.from_env({"STUDIO_ENGINE_MODE": "local", "STUDIO_ENGINE_DATA_DIR": str(tmp_path)})
    assert cfg.asset_downloads and cfg.models_dir == tmp_path / "assets"
    assert cfg.workdir_root == (tmp_path / "work").resolve()
    assert (cfg.fonts_dir / "Inter-Regular.ttf").is_file() and (cfg.fonts_dir / "OFL.txt").is_file()


@pytest.mark.parametrize(("platform", "env", "expected"), [
    ("win32", {"LOCALAPPDATA": "C:/Users/a/AppData/Local", "HOME": "/h"}, "C:/Users/a/AppData/Local/studio-engine"),
    ("darwin", {"HOME": "/Users/a"}, "/Users/a/Library/Application Support/studio-engine"),
    ("linux", {"HOME": "/home/a"}, "/home/a/.local/share/studio-engine"),
    ("linux", {"HOME": "/home/a", "XDG_DATA_HOME": "/data"}, "/data/studio-engine")])
def test_data_dir_per_platform(monkeypatch: pytest.MonkeyPatch, platform: str, env: dict[str, str],
                               expected: str) -> None:
    monkeypatch.setattr("studio_engine.config.sys.platform", platform)
    assert data_dir(env) == Path(expected)


@pytest.mark.parametrize("env", [{"STUDIO_ENGINE_MODE": "cloud"}, {"STUDIO_ENGINE_WHISPER_MODEL": "tiny"}])
def test_invalid_settings_are_rejected(env: dict[str, str]) -> None:
    with pytest.raises(ValueError):
        Config.from_env(env)


def test_local_tools_keep_an_explicit_ffmpeg_and_the_container_untouched(tmp_path: Path) -> None:
    container = Config.from_env({})
    assert cli.with_local_tools(container) is container
    explicit = Config.from_env({"STUDIO_ENGINE_MODE": "local", "STUDIO_ENGINE_DATA_DIR": str(tmp_path),
                                "STUDIO_ENGINE_FFMPEG_PATH": "/usr/bin/ffmpeg"})
    assert cli.with_local_tools(explicit).ffmpeg == "/usr/bin/ffmpeg"


def test_local_tools_point_at_the_installed_build(tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
                                                  fake_asset: Asset) -> None:
    monkeypatch.setattr(assets, "ffmpeg_asset_name", lambda: "fake")
    monkeypatch.setattr(cli.sys, "platform", "darwin")
    assets.install(tmp_path / "assets", "fake", opener=opener_with(GOOD))
    cfg = Config.from_env({"STUDIO_ENGINE_MODE": "local", "STUDIO_ENGINE_DATA_DIR": str(tmp_path)})
    local = cli.with_local_tools(cfg)
    assert local.ffmpeg == str(tmp_path / "assets" / "fake-1" / "ffmpeg")
    assert local.ffprobe == str(tmp_path / "assets" / "fake-1" / "ffprobe")


def test_assets_cli_lists_and_verifies(tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
                                       capsys: pytest.CaptureFixture[str]) -> None:
    monkeypatch.setenv("STUDIO_ENGINE_MODELS_DIR", str(tmp_path))
    assert cli.main(["assets", "list"]) == 0
    listed = capsys.readouterr().out
    assert "face-landmarker" in listed and "missing" in listed
    assert cli.main(["assets", "verify", "face-landmarker"]) == 1
    assert cli.main(["assets", "fetch", "not-an-asset"]) == 3


def test_doctor_reports_what_this_installation_can_run(tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
                                                      capsys: pytest.CaptureFixture[str]) -> None:
    from studio_engine import media

    monkeypatch.setattr(media, "major_version", lambda _cfg: 9)
    monkeypatch.setenv("STUDIO_ENGINE_MODELS_DIR", str(tmp_path))
    assert cli.main(["doctor"]) == 0  # nothing optional enabled: ready
    report = json.loads(capsys.readouterr().out)
    assert report["ready"] and report["mediaTool"] == {"ready": True, "major": 9}
    assert report["gaze"]["enabled"] is False
    # Enabled in a container without the model provisioned: not ready, and nothing is downloaded.
    monkeypatch.setenv("STUDIO_ENGINE_GAZE_DETECTION", "1")
    monkeypatch.setattr(cli, "_importable", lambda _m: True)
    assert cli.main(["doctor"]) == 1
    report = json.loads(capsys.readouterr().out)
    assert report["gaze"] == {"enabled": True, "importable": True, "model": "face-landmarker",
                              "modelInstalled": False, "ready": False}
    assert not any(tmp_path.iterdir())


# ---- media tool version ------------------------------------------------------------------------


@pytest.mark.parametrize(("banner", "major", "option"), [
    (b"ffmpeg version 5.1.9-0+deb12u1 Copyright", 5, "-filter_complex_script"),
    (b"ffmpeg version 6.1.1-3ubuntu5 Copyright", 6, "-filter_complex_script"),
    (b"ffmpeg version 9.1-https://www.martin-riedl.de Copyright", 9, "-/filter_complex"),
    (b"ffmpeg version 9.1-essentials_build-www.gyan.dev Copyright", 9, "-/filter_complex"),
    (b"ffmpeg version n7.1 Copyright", 7, "-/filter_complex"),
    (b"ffmpeg version N-122320-g38e89fe502 Copyright", 99, "-/filter_complex")])
def test_the_filter_script_option_follows_the_tool_version(monkeypatch: pytest.MonkeyPatch, banner: bytes,
                                                          major: int, option: str) -> None:
    from studio_engine import media

    monkeypatch.setattr(media, "_majors", {})
    monkeypatch.setattr(media, "run", lambda *_a, **_k: banner)
    cfg = Config.from_env({})
    assert media.major_version(cfg) == major
    assert media.filter_script_args(cfg, "graph.txt") == [option, "graph.txt"]

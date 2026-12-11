# -*- mode: python ; coding: utf-8 -*-
# PyInstaller: arma "Descargador YT.app". Lo llama armar_mac.sh con ARCH (arm64 / x86_64) y
# XDIR (carpeta con yt-dlp, ffmpeg, ffprobe, deno, whisper-cli y yt-dlp-version.txt).
import os
ARCH = os.environ["ARCH"]
X = os.environ["XDIR"]
APP = os.path.join(SPECPATH, "..", "app")
a = Analysis(
    [os.path.join(APP, "descargador.py")],
    binaries=[(f"{X}/yt-dlp", "bin"), (f"{X}/ffmpeg", "bin"), (f"{X}/ffprobe", "bin"),
              (f"{X}/deno", "deno"), (f"{X}/whisper-cli", "whisper")],
    datas=[(os.path.join(APP, "ui.html"), "."), (f"{X}/yt-dlp-version.txt", "bin")],
    excludes=["tkinter", "_tkinter", "PyQt5", "PyQt6", "PySide2", "PySide6", "gi", "cefpython3", "clr", "pythonnet"],
)
pyz = PYZ(a.pure)
exe = EXE(pyz, a.scripts, [], exclude_binaries=True, name="Descargador YT", console=False,
          target_arch=ARCH, codesign_identity=None, argv_emulation=False)
coll = COLLECT(exe, a.binaries, a.datas, name="Descargador YT")
app = BUNDLE(
    coll, name="Descargador YT.app", icon=os.path.join(APP, "icono.icns"),
    bundle_identifier="com.francocoluccio.descargadoryt", version="1.6",
    info_plist={
        "CFBundleDisplayName": "Descargador YT",
        "CFBundleName": "Descargador YT",
        "CFBundleShortVersionString": "1.6",
        "CFBundleVersion": "1.6",
        "LSMinimumSystemVersion": "12.0",
        "NSHighResolutionCapable": True,
    },
)

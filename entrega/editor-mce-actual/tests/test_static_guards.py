"""Static guards for the local build: things that must not come back into the code.
Run:  python -m unittest discover -s tests"""
import os
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "opt" / "creativos" / "edicion"))
SKIP_DIRS = {"tests", "molde", "node_modules", "vendor", "__pycache__"}
CODE = {".py", ".js", ".html", ".sh", ".json", ".css"}
BANNED = {
    "server path": r"(?<![\w}])/opt/(creativos|estudio-ia|editor-consciente|yt-venv)",  # absolute only: $SRC/opt/... is the package
    "ApiMart": r"(?i)apimart",
    "esm.sh": r"esm\.sh",
    "CDN script": r"jsdelivr|unpkg\.com|cdnjs",
    "unpinned npx": r"npx(\.cmd)?[\"', ]+(--yes|-y)\b",
    "token in the URL": r"[?&]k=\$\{|llave_de.*query_params",
    "Anthropic key in the browser": r"sk-ant",
    "licensed-unclear font": r"TikTok ?Sans",
    "diarization": r"(?i)DiarizationPipeline|pyannote\.audio|use_auth_token|HF_TOKEN",
    "WhisperX or pyannote (S-046)": r"(?i)import whisperx|from whisperx|whisperx\.load|pyannote",
    "lock without hashes": r"lock-gpu\.txt|download\.pytorch\.org",
    "removed style id": r"subs_santiago|\"subs\": ?\"santiago\"",
}


def code_files():
    for dp, dn, fn in os.walk(ROOT):
        dn[:] = [d for d in dn if d not in SKIP_DIRS]
        for f in fn:
            p = Path(dp) / f
            if p.suffix in CODE and f != "package-lock.json" and not (f.startswith("requirements")):
                yield p


class Guards(unittest.TestCase):
    def test_banned_strings(self):
        bad = []
        for p in code_files():
            t = p.read_text(encoding="utf-8", errors="ignore")
            for name, rx in BANNED.items():
                if re.search(rx, t):
                    bad.append(f"{p.relative_to(ROOT)}: {name}")
        self.assertEqual(bad, [])

    def test_no_font_without_a_license_file(self):
        self.assertEqual(list(ROOT.rglob("TikTokSans*")), [])
        self.assertTrue((ROOT / "extras" / "fuentes" / "OFL.txt").exists())

    def test_subtitle_fonts_exist_on_disk(self):
        import subs_opciones
        for name in subs_opciones.ARCHIVOS.values():
            self.assertTrue((ROOT / "extras" / "fuentes" / name).exists(), name)

    def test_capcut_is_not_installed_and_stays_off(self):
        import studio_home
        self.assertIn("capcut", studio_home.NOT_INSTALLED)
        self.assertIn("transcripcion.py", studio_home.NOT_INSTALLED)
        src = (ROOT / "servidor.py").read_text(encoding="utf-8")
        self.assertRegex(src, r"(?m)^CAPCUT = False")

    def test_team_styles_default_off(self):
        import studio_home
        self.assertFalse(studio_home.config_defaults()["team_styles"])
        self.assertFalse(studio_home.config_defaults()["allow_music_download"])
        self.assertFalse(studio_home.config_defaults()["enable_hyperframes"])

    def test_serve_ui_off_once_paired(self):
        import studio_home
        self.assertTrue(studio_home.serve_ui({"serve_ui": None, "device_id": ""}))
        self.assertFalse(studio_home.serve_ui({"serve_ui": None, "device_id": "dev-1"}))
        self.assertTrue(studio_home.serve_ui({"serve_ui": True, "device_id": "dev-1"}))
        self.assertFalse(studio_home.serve_ui({"serve_ui": False, "device_id": ""}))

    def test_requirements_have_no_torch_or_whisperx(self):
        lock = (ROOT / "requisitos" / "lock-cpu.txt").read_text(encoding="utf-8")
        for name in ("torch==", "whisperx==", "pyannote", "nvidia-"):
            self.assertNotIn(name, lock)


if __name__ == "__main__":
    unittest.main()

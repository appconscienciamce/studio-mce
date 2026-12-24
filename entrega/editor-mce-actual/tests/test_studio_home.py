"""studio_home: per-OS default folder, override, config and the pre-flight report."""
import importlib
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "opt" / "estudio-ia" / "paquete"))


def fresh(platform, env):
    import studio_home
    with mock.patch.dict(os.environ, env, clear=False), mock.patch.object(sys, "platform", platform):
        os.environ.pop("STUDIO_HOME", None) if "STUDIO_HOME" not in env else None
        return importlib.reload(studio_home)


class Home(unittest.TestCase):
    def tearDown(self):
        importlib.reload(sys.modules["studio_home"])

    def test_defaults_per_os(self):
        h = fresh("win32", {"LOCALAPPDATA": "C:/Users/x/AppData/Local"})
        self.assertTrue(str(h.HOME).replace("\\", "/").endswith("AppData/Local/StudioMCE"))
        h = fresh("darwin", {})
        self.assertTrue(str(h.HOME).replace("\\", "/").endswith("Library/Application Support/StudioMCE"))
        h = fresh("linux", {})
        self.assertTrue(str(h.HOME).replace("\\", "/").endswith(".local/share/studio-mce"))

    def test_env_override_and_layout(self):
        d = tempfile.mkdtemp()
        h = fresh(sys.platform, {"STUDIO_HOME": d})
        self.assertEqual(h.HOME, Path(d).resolve())
        for sub, attr in (("creativos", "CREATIVOS"), ("estudio-ia", "ESTUDIO_IA"), ("editor", "EDITOR"), ("trabajos", "TRABAJOS")):
            self.assertEqual(getattr(h, attr), h.HOME / sub)

    def test_config_roundtrip_ignores_unknown_keys(self):
        d = tempfile.mkdtemp()
        h = fresh(sys.platform, {"STUDIO_HOME": d})
        cfg = h.config_defaults(); cfg["business_url"] = "https://b.example"
        h.save_config(cfg)
        h.CONFIG.write_text(h.CONFIG.read_text(encoding="utf-8").rstrip()[:-1] + ',"evil": 1}', encoding="utf-8")
        self.assertEqual(h.load_config()["business_url"], "https://b.example")
        self.assertNotIn("evil", h.load_config())

    def test_ffpath_escapes_drive_colon(self):
        import studio_home
        self.assertEqual(studio_home.ffpath("C:\\a\\b"), "C\\:/a/b")

    def test_preflight_reports_in_triples(self):
        import preflight
        for estado, nombre, accion in preflight.revisar(tempfile.mkdtemp()):
            self.assertIn(estado, ("OK", "FALTA", "OJO"))


if __name__ == "__main__":
    unittest.main()

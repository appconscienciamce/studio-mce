import io
import os
import sys
import tempfile
import unittest
from unittest import mock

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "opt", "estudio-ia", "paquete"))
import studio_home as SH  # noqa: E402
import urlguard  # noqa: E402
import pins  # noqa: E402


def _res(*ips):
    return lambda host, port, proto=0: [(2, 1, 6, "", (ip, port)) for ip in ips]


class UrlGuard(unittest.TestCase):
    def test_public_ok(self):
        self.assertTrue(urlguard.revisar("https://example.com/v?x=1", resolver=_res("93.184.216.34")))

    def test_blocked_targets(self):
        for u, ips in [("http://localhost:8800/api", ("127.0.0.1",)), ("https://x.test/a", ("10.0.0.5",)),
                       ("https://x.test/a", ("169.254.169.254",)), ("https://x.test/a", ("192.168.1.1",)),
                       ("https://x.test/a", ("::1",)), ("https://x.test/a", ("93.184.216.34", "10.0.0.1")),
                       ("http://127.0.0.1/", ()), ("http://[::ffff:127.0.0.1]/", ()), ("http://0.0.0.0/", ())]:
            with self.assertRaises(urlguard.LinkNoPermitido, msg=u):
                urlguard.revisar(u, resolver=_res(*ips))

    def test_scheme_userinfo_port(self):
        for u in ("file:///etc/passwd", "ftp://example.com/x", "https://u:p@example.com/", "https://example.com:8800/"):
            with self.assertRaises(urlguard.LinkNoPermitido, msg=u):
                urlguard.revisar(u, resolver=_res("93.184.216.34"))


class Offline(unittest.TestCase):
    def test_export_env_forces_offline(self):
        with mock.patch.dict(os.environ, {"HF_HUB_OFFLINE": "0", "TRANSFORMERS_OFFLINE": "0", "HF_HOME": "/elsewhere"}):
            SH.export_env()
            self.assertEqual(os.environ["HF_HUB_OFFLINE"], "1")
            self.assertEqual(os.environ["TRANSFORMERS_OFFLINE"], "1")
            self.assertEqual(os.environ["HF_HOME"], str(SH.hf_home()))

    def test_export_env_puts_the_engine_media_tool_first(self):
        name = "ffmpeg.exe" if SH.IS_WIN else "ffmpeg"
        d = SH.ENGINE / "assets" / "ffmpeg-test-9.1"
        d.mkdir(parents=True, exist_ok=True)
        for n in (name, name.replace("ffmpeg", "ffprobe")):
            (d / n).write_bytes(b"x")
        try:
            self.assertIsNone(SH.ffmpeg_dir())            # no asset.json marker: not a checked install
            (d / "asset.json").write_text("{}", encoding="utf-8")
            with mock.patch.dict(os.environ, {"PATH": "/usr/bin"}):
                SH.export_env()
                self.assertEqual(os.environ["PATH"].split(os.pathsep)[0], str(d))
        finally:
            import shutil
            shutil.rmtree(SH.ENGINE / "assets", ignore_errors=True)


class Download(unittest.TestCase):
    def _resp(self, data):
        r = io.BytesIO(data)
        r.__enter__ = lambda s=r: s
        r.__exit__ = lambda *a: None
        return r

    def test_hash_mismatch_removes_file(self):
        d = tempfile.mkdtemp()
        dest = os.path.join(d, "x.bin")
        with mock.patch.object(pins.urllib.request, "urlopen", return_value=self._resp(b"abc")) as uo:
            with self.assertRaises(SystemExit):
                pins.bajar_verificado("https://example.com/x", dest, "0" * 64)
        self.assertFalse(os.path.exists(dest))
        self.assertFalse(os.path.exists(dest + ".tmp"))
        self.assertEqual(uo.call_args.kwargs["timeout"], pins.TIMEOUT)

    def test_hash_ok(self):
        import hashlib
        d = tempfile.mkdtemp()
        dest = os.path.join(d, "x.bin")
        with mock.patch.object(pins.urllib.request, "urlopen", return_value=self._resp(b"abc")):
            pins.bajar_verificado("https://example.com/x", dest, hashlib.sha256(b"abc").hexdigest())
        self.assertEqual(open(dest, "rb").read(), b"abc")

    def test_http_refused(self):
        with self.assertRaises(OSError):
            pins.bajar_verificado("http://example.com/x", os.path.join(tempfile.mkdtemp(), "x"), "0" * 64)


class Fonts(unittest.TestCase):
    def test_every_face_exists_and_each_family_has_its_ofl_notice(self):
        fams = set()
        for fam, _w, _st, fn in SH.FONT_FACES:
            self.assertTrue((SH.FUENTES / fn).exists() if SH.FUENTES.exists() else os.path.exists(os.path.join(HERE, "extras", "fuentes", fn)), fn)
            fams.add(fam.replace(" ", ""))
        for fam in fams:
            self.assertTrue(os.path.exists(os.path.join(HERE, "extras", "fuentes", f"OFL-{fam}.txt")), fam)

    def test_web_css_matches_the_font_list(self):
        css = open(os.path.join(HERE, "web", "fuentes.css"), encoding="utf-8").read()
        self.assertEqual(css.split("\n", 1)[1], SH.font_css("/fuentes/"))

    def test_no_font_cdn_in_the_ui_or_templates(self):
        for root, _d, files in os.walk(HERE):
            if "tests" in root or "requisitos" in root or "node_modules" in root:
                continue
            for n in files:
                if n.endswith((".py", ".js", ".html", ".css")):
                    t = open(os.path.join(root, n), encoding="utf-8", errors="ignore").read()
                    if n == "pins.py":
                        continue
                    self.assertNotIn("fonts.googleapis", t, os.path.join(root, n))
                    self.assertNotIn("fonts.gstatic", t, os.path.join(root, n))


class Locks(unittest.TestCase):
    def test_every_requirement_has_hashes(self):
        import re
        req = os.path.join(HERE, "requisitos")
        for n in ("lock-cpu.txt", "pip.lock", "ytdlp.lock"):
            txt = open(os.path.join(req, n), encoding="utf-8").read()
            pk = re.findall(r"^[A-Za-z0-9_.\-]+==", txt, re.M)
            blocks = re.split(r"^(?=[A-Za-z0-9_.\-]+==)", txt, flags=re.M)[1:]
            self.assertTrue(pk, n)
            for b in blocks:
                self.assertIn("--hash=sha256:", b, n)


if __name__ == "__main__":
    unittest.main()

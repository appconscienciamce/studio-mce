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
            self.assertTrue(os.environ["NLTK_DATA"].endswith("nltk_data"))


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


class Locks(unittest.TestCase):
    def test_every_requirement_has_hashes(self):
        import re
        req = os.path.join(HERE, "requisitos")
        for n in ("lock-cpu.txt", "lock-gpu.txt", "pip.lock", "ytdlp.lock"):
            txt = open(os.path.join(req, n), encoding="utf-8").read()
            pk = re.findall(r"^[A-Za-z0-9_.\-]+==", txt, re.M)
            blocks = re.split(r"^(?=[A-Za-z0-9_.\-]+==)", txt, flags=re.M)[1:]
            self.assertTrue(pk, n)
            for b in blocks:
                self.assertIn("--hash=sha256:", b, n)


if __name__ == "__main__":
    unittest.main()

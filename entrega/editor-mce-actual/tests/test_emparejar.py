"""Pairing tests against a throwaway local HTTP server (no network, no real token).
Run:  python -m unittest discover -s tests"""
import io
import json
import os
import stat
import sys
import tempfile
import threading
import unittest
from contextlib import redirect_stdout
from http.server import BaseHTTPRequestHandler, HTTPServer

HOME = tempfile.mkdtemp(prefix="studio-pair-test-")
os.environ["STUDIO_HOME"] = HOME
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import ai_provider  # noqa: E402
import emparejar as EM  # noqa: E402
import studio_home as SH  # noqa: E402

TOKEN = "std_" + "A1b2C3d4E5f6G7h8I9j0K1l2M3n4O5p6Q7r8S9t0U1v"[:43]
KEY_A = {"kid": "k-2026-12", "ed25519_public": "A" * 43}
KEY_B = {"kid": "k-2027-01", "ed25519_public": "B" * 43}
STATE = {}
SEEN = {}


def reset(**kw):
    STATE.clear()
    STATE.update(pair=(200, None), device=200, keys=(200, None), **kw)
    SEEN.clear()
    SEEN["calls"] = []


class Fake(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def _send(self, code, obj=None):
        body = json.dumps(obj if obj is not None else {}).encode()
        self.send_response(code); self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body))); self.end_headers(); self.wfile.write(body)

    def origin(self):
        return f"http://127.0.0.1:{self.server.server_port}"

    def do_POST(self):
        n = int(self.headers.get("content-length") or 0)
        SEEN["calls"].append(("POST", self.path))
        SEEN["body"] = json.loads(self.rfile.read(n))
        code, obj = STATE["pair"]
        if obj is None and code == 200:
            obj = {"device_id": "dev-123", "device_token": TOKEN, "business_origin": self.origin(), "signing_keys": [KEY_A]}
        self._send(code, obj)

    def do_GET(self):
        SEEN["calls"].append(("GET", self.path))
        if self.path == "/api/studio/local/device":
            SEEN["device_auth"] = self.headers.get("authorization")
            self._send(STATE["device"], {"status": "active"})
        elif self.path == "/api/studio/local/keys":
            code, obj = STATE["keys"]
            self._send(code, obj if obj is not None else {"signing_keys": [KEY_A], "business_origin": self.origin()})
        else:
            self._send(404)


class Base(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.srv = HTTPServer(("127.0.0.1", 0), Fake)
        threading.Thread(target=cls.srv.serve_forever, daemon=True).start()
        cls.url = f"http://127.0.0.1:{cls.srv.server_port}"

    @classmethod
    def tearDownClass(cls):
        cls.srv.shutdown(); cls.srv.server_close()

    def setUp(self):
        reset()
        EM._wipe()

    def do_pair(self):
        return EM.pair("abcde-23456", self.url, dev=True)


class Pair(Base):
    def test_success_writes_config(self):
        r = self.do_pair()
        cfg = SH.load_config()
        self.assertEqual(r["device_id"], "dev-123")
        self.assertEqual((cfg["business_url"], cfg["device_id"], cfg["device_token"]), (self.url, "dev-123", TOKEN))
        self.assertEqual(cfg["business_public_keys"], [KEY_A])
        self.assertEqual(SEEN["body"]["code"], "ABCDE23456")       # normalised
        self.assertEqual(set(SEEN["body"]), {"code", "device_name", "os", "engine_version", "api_version", "port"})

    @unittest.skipIf(sys.platform == "win32", "POSIX permissions")
    def test_config_is_owner_only(self):
        self.do_pair()
        self.assertEqual(stat.S_IMODE(os.stat(SH.CONFIG).st_mode), 0o600)

    def test_invalid_codes_are_refused_before_any_request(self):
        for bad in ("", "short", "ABCDE-2345!", "ABCDE-23450", "A" * 11, None):   # 0 and O/I/1 are not in the alphabet
            with self.assertRaises(EM.PairError):
                EM.pair(bad, self.url, dev=True)
        self.assertEqual(SEEN["calls"], [])

    def test_business_errors(self):
        for code in (400, 404, 429, 500, 503):
            reset(); STATE["pair"] = (code, {"error": {"code": "X", "message": "SECRET-DETAIL"}})
            with self.assertRaises(EM.PairError) as c:
                self.do_pair()
            self.assertNotIn("SECRET-DETAIL", str(c.exception))
            self.assertEqual(SH.load_config()["device_token"], "")

    def test_404_and_503_have_their_own_message(self):
        STATE["pair"] = (404, {})
        with self.assertRaises(EM.PairError) as a:
            self.do_pair()
        STATE["pair"] = (503, {})
        with self.assertRaises(EM.PairError) as b:
            self.do_pair()
        self.assertIn("habilitado", str(a.exception)); self.assertIn("disponible", str(b.exception))

    def test_malformed_answers_save_nothing(self):
        good = {"device_id": "dev-123", "device_token": TOKEN, "business_origin": self.url, "signing_keys": [KEY_A]}
        for patch in ({"device_token": "nope"}, {"device_token": "std_short"}, {"device_id": "a b"}, {"signing_keys": []},
                      {"signing_keys": [{"kid": "x", "ed25519_public": "short"}]}, {"business_origin": "https://evil.example.com"},
                      {"business_origin": None}):
            STATE["pair"] = (200, {**good, **patch})
            with self.assertRaises(EM.PairError, msg=patch):
                self.do_pair()
            self.assertEqual(SH.load_config()["device_token"], "")

    def test_address_rules(self):
        for bad in ("http://example.com", "ftp://x.com", "https://u:p@x.com", "https://x.com/path", "https://x.com?a=1", "", "http://127.0.0.1:99999"):
            with self.assertRaises(EM.PairError, msg=bad):
                EM.business_base(bad, dev=True)
        with self.assertRaises(EM.PairError):
            EM.business_base("http://127.0.0.1:8000", dev=False)       # http needs the explicit dev flag
        self.assertEqual(EM.business_base("https://business.conscienciamce.com/"), "https://business.conscienciamce.com")

    def test_https_sets_allowed_origin(self):
        # an https pairing narrows the CORS allowlist to the Business origin; here we only check the config rule on the helper
        self.assertEqual(EM.origenes.clean("https://business.conscienciamce.com"), "https://business.conscienciamce.com")

    def test_redirect_is_not_followed(self):
        class R(BaseHTTPRequestHandler):
            def log_message(self, *a): pass
            def do_POST(self):
                self.send_response(302); self.send_header("Location", "http://127.0.0.1:1/x"); self.end_headers()
        s = HTTPServer(("127.0.0.1", 0), R)
        threading.Thread(target=s.serve_forever, daemon=True).start()
        try:
            with self.assertRaises(EM.PairError):
                EM.pair("ABCDE-23456", f"http://127.0.0.1:{s.server_port}", dev=True)
        finally:
            s.shutdown(); s.server_close()


class Check(Base):
    def test_active_keeps_everything_and_sends_bearer(self):
        self.do_pair()
        self.assertEqual(EM.check_device(), "active")
        self.assertEqual(SEEN["device_auth"], "Bearer " + TOKEN)
        self.assertEqual(SH.load_config()["device_token"], TOKEN)

    def test_401_wipes_token_id_and_keys(self):
        self.do_pair()
        STATE["device"] = 401
        self.assertEqual(EM.check_device(), "revoked")
        cfg = SH.load_config()
        self.assertEqual((cfg["device_token"], cfg["device_id"], cfg["business_public_keys"], cfg["business_url"]), ("", "", [], ""))
        self.assertEqual(EM.check_device(), "unpaired")

    def test_transient_errors_keep_state(self):
        self.do_pair()
        for code in (404, 429, 500, 502, 503):
            STATE["device"] = code
            self.assertEqual(EM.check_device(), "unavailable", code)
            self.assertEqual(SH.load_config()["device_token"], TOKEN)

    def test_network_failure_keeps_state(self):
        self.do_pair()
        cfg = SH.load_config(); cfg["business_url"] = "http://127.0.0.1:1"; SH.save_config(cfg)
        self.assertEqual(EM.check_device(), "unavailable")
        self.assertEqual(SH.load_config()["device_token"], TOKEN)

    def test_wipe_does_not_delete_a_newer_pairing(self):
        self.do_pair()
        self.assertFalse(EM._wipe(only_if_token="std_" + "x" * 43))
        self.assertEqual(SH.load_config()["device_token"], TOKEN)

    def test_key_rotation_replaces_the_list(self):
        self.do_pair()
        STATE["keys"] = (200, {"signing_keys": [KEY_B, KEY_A], "business_origin": self.url})
        self.assertEqual(EM.check_device(), "active")
        self.assertEqual(SH.load_config()["business_public_keys"], [KEY_B, KEY_A])
        STATE["keys"] = (200, {"signing_keys": [KEY_B], "business_origin": self.url})      # old key removed = no longer trusted
        EM.check_device()
        self.assertEqual(SH.load_config()["business_public_keys"], [KEY_B])

    def test_bad_key_answers_are_ignored(self):
        self.do_pair()
        for bad in ((200, {"signing_keys": [], "business_origin": self.url}),
                    (200, {"signing_keys": [KEY_B], "business_origin": "https://evil.example.com"}),
                    (200, {"signing_keys": [{"kid": "k", "ed25519_public": "zz"}], "business_origin": self.url}),
                    (500, {}), (404, {})):
            STATE["keys"] = bad
            EM.check_device()
            self.assertEqual(SH.load_config()["business_public_keys"], [KEY_A], bad)


class StatusAndUnpair(Base):
    def test_status_and_unpair(self):
        self.assertFalse(EM.status()["paired"])
        self.do_pair()
        st = EM.status()
        self.assertTrue(st["paired"]); self.assertEqual(st["keys"], 1)
        self.assertTrue(EM.unpair())
        self.assertFalse(EM.status()["paired"])
        self.assertFalse(EM.unpair())
        self.assertEqual(SH.load_config()["allowed_origins"], ["https://business.conscienciamce.com"])

    def test_cli_never_prints_the_token(self):
        out = io.StringIO()
        with redirect_stdout(out):
            self.assertEqual(EM.main(["pair", "ABCDE-23456", "--business", self.url, "--dev"]), 0)
            self.assertEqual(EM.main(["status", "--check"]), 0)
            STATE["device"] = 401
            EM.main(["status", "--check"])
            EM.check_device()
        self.assertNotIn(TOKEN, out.getvalue())
        self.assertNotIn(TOKEN[4:], out.getvalue())

    def test_cli_error_exit_code(self):
        err = io.StringIO()
        sys.stderr, old = err, sys.stderr
        try:
            self.assertEqual(EM.main(["pair", "bad", "--dev"]), 1)
        finally:
            sys.stderr = old

    def test_log_never_has_token(self):
        self.do_pair()
        out = io.StringIO()
        with redirect_stdout(out):
            for code in (401,):
                STATE["device"] = code
                EM.check_device()
        self.assertNotIn(TOKEN, out.getvalue())


class AIClient(Base):
    def test_4mb_cap_and_unpaired_message(self):
        with self.assertRaises(ai_provider.NotPaired):
            ai_provider.ask("text", "s", [], 10)
        self.assertEqual(ai_provider.MAX_REQUEST, 4 * 1024 * 1024)
        self.do_pair()
        big = "A" * (3 * 1024 * 1024)
        with self.assertRaises(ai_provider.AIError) as c:
            ai_provider.ask("vision", "s", [{"role": "user", "content": "x"}], 400, images=[big, big])   # ~6 MB
        self.assertIn("4 MB", str(c.exception))
        self.assertEqual(SEEN["calls"], [("POST", "/api/studio/local/pair")])       # nothing was sent to the AI route

    def test_workspace_header_is_validated(self):
        self.do_pair()
        with self.assertRaises(ai_provider.AIError):
            ai_provider.ask("text", "s", [], 10, workspace="Bad Id!")


if __name__ == "__main__":
    unittest.main()

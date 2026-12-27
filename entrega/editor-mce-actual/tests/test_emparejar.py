"""Pairing tests against a throwaway local HTTP server (no network, no real token).
Run:  python -m unittest discover -s tests"""
import base64
import builtins
import io
import json
import os
import stat
import subprocess
import sys
import tempfile
import threading
import time
import unittest
from unittest import mock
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
        EM._strike.clear()
        EM._clock = time.monotonic
        EM._wipe()
        cfg = SH.load_config(); cfg.update(allowed_origins=[EM.origenes.DEFAULT_ORIGIN], allow_dev_origin=False, pre_pair={}); SH.save_config(cfg)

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
        for bad in ("http://example.com", "ftp://x.example", "https://u:p@x.example", "https://x.example/path", "https://x.example?a=1", "", "http://127.0.0.1:99999"):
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

    def test_401_wipes_token_id_and_keys_only_after_two_in_a_row(self):
        self.do_pair()
        STATE["device"] = 401
        t = [1000.0]; EM._clock = lambda: t[0]
        self.assertEqual(EM.check_device(), "suspect")           # first 401: nothing changes
        self.assertEqual(SH.load_config()["device_token"], TOKEN)
        t[0] += 30
        self.assertEqual(EM.check_device(), "suspect")           # too soon to count as the second
        self.assertEqual(SH.load_config()["device_token"], TOKEN)
        t[0] += 31
        self.assertEqual(EM.check_device(), "revoked")
        cfg = SH.load_config()
        self.assertEqual((cfg["device_token"], cfg["device_id"], cfg["business_public_keys"], cfg["business_url"]), ("", "", [], ""))
        self.assertEqual(EM.check_device(), "unpaired")

    def test_a_good_answer_between_two_401s_resets_the_count(self):
        self.do_pair()
        t = [1000.0]; EM._clock = lambda: t[0]
        STATE["device"] = 401; EM.check_device()
        STATE["device"] = 200; self.assertEqual(EM.check_device(), "active")
        STATE["device"] = 401; t[0] += 120
        self.assertEqual(EM.check_device(), "suspect")           # counts as a first 401 again
        self.assertEqual(SH.load_config()["device_token"], TOKEN)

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
            EM._clock = lambda: time.monotonic() + 1000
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
            STATE["device"] = 401
            EM.check_device()
            EM._clock = lambda: time.monotonic() + 1000
            EM.check_device()
        self.assertNotIn(TOKEN, out.getvalue())


def _sign(priv, kid, claims):
    b = lambda d: base64.urlsafe_b64encode(json.dumps(d).encode()).rstrip(b"=").decode()
    head = b({"alg": "EdDSA", "kid": kid, "typ": "JWT"}); body = b(claims)
    return head + "." + body + "." + base64.urlsafe_b64encode(priv.sign((head + "." + body).encode())).rstrip(b"=").decode()


class HostRules(Base):
    HOST = "https://business.partner.example"

    def fake_pair(self, origin=None):
        return (200, {"device_id": "dev-9", "device_token": TOKEN, "business_origin": origin or self.HOST, "signing_keys": [KEY_A]})

    def test_other_host_needs_the_flag_and_a_confirmation(self):
        with mock.patch.object(EM, "_request", return_value=self.fake_pair()) as rq:
            with self.assertRaises(EM.PairError):
                EM.pair("ABCDE-23456", self.HOST)                                       # no flag
            with self.assertRaises(EM.PairError):
                EM.pair("ABCDE-23456", self.HOST, custom=True)                          # no confirmation
            with self.assertRaises(EM.PairError):
                EM.pair("ABCDE-23456", self.HOST, custom=True, confirm=lambda h: False)  # declined
            rq.assert_not_called()                                                       # nothing was sent to that host
            seen = []
            r = EM.pair("ABCDE-23456", self.HOST, custom=True, confirm=lambda h: seen.append(h) or True)
        self.assertEqual(seen, ["business.partner.example"])
        cfg = SH.load_config()
        self.assertTrue(cfg["custom_business"])
        self.assertEqual(cfg["allowed_origins"], [self.HOST])
        self.assertEqual(EM.origenes.trusted_business(cfg), self.HOST)
        self.assertEqual(r["device_id"], "dev-9")

    def test_default_origin_needs_no_confirmation_and_is_not_custom(self):
        d = EM.origenes.DEFAULT_ORIGIN
        with mock.patch.object(EM, "_request", return_value=self.fake_pair(d)):
            EM.pair("ABCDE-23456")
        cfg = SH.load_config()
        self.assertFalse(cfg["custom_business"]); self.assertEqual(cfg["business_url"], d)

    def test_cli_refuses_a_custom_host_without_a_terminal(self):
        with mock.patch.object(EM, "_request") as rq, mock.patch.object(sys, "stdin", io.StringIO("business.partner.example\n")):
            err = io.StringIO()
            with mock.patch.object(sys, "stderr", err):
                self.assertEqual(EM.main(["pair", "ABCDE-23456", "--custom-business", "--business", self.HOST]), 1)
        rq.assert_not_called()

    def test_saved_config_with_another_host_is_not_honored(self):
        cfg = SH.load_config()
        cfg.update(business_url=self.HOST, device_token=TOKEN, device_id="d", business_public_keys=[KEY_A], custom_business=False)
        SH.save_config(cfg)
        self.assertIsNone(EM.origenes.trusted_business(cfg))
        with mock.patch.object(EM, "_request") as rq:
            self.assertEqual(EM.check_device(), "unpaired")
        rq.assert_not_called()                                     # the token is never sent there
        self.assertFalse(EM.status()["paired"])
        with self.assertRaises(ai_provider.NotPaired):
            ai_provider.ask("text", "s", [], 10)

    def test_http_localhost_needs_allow_dev_origin(self):
        self.do_pair()
        cfg = SH.load_config(); cfg["allow_dev_origin"] = False; SH.save_config(cfg)
        self.assertIsNone(EM.origenes.trusted_business(cfg))
        self.assertEqual(EM.check_device(), "unpaired")
        with self.assertRaises(ai_provider.NotPaired):
            ai_provider.ask("text", "s", [], 10)

    def test_iss_is_bound_to_the_paired_origin(self):
        try:
            from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
        except ImportError:
            self.skipTest("cryptography not installed")
        import business_token as BT
        priv = Ed25519PrivateKey.generate()
        pub = base64.urlsafe_b64encode(priv.public_key().public_bytes_raw()).rstrip(b"=").decode()
        d = EM.origenes.DEFAULT_ORIGIN
        now = int(time.time())

        def tok(iss):
            return _sign(priv, "k1", {"iss": iss, "aud": "studio-engine:dev-9", "sub": "u1", "wsp": "w1", "org": "o1", "scp": "studio",
                                      "iat": now, "exp": now + 200, "jti": "j" * 20})
        for paired_to, other in ((self.HOST, d), (d, self.HOST)):
            reset(); EM._wipe()
            with mock.patch.object(EM, "_request", return_value=(200, {"device_id": "dev-9", "device_token": TOKEN, "business_origin": paired_to,
                                                                       "signing_keys": [{"kid": "k1", "ed25519_public": pub}]})):
                EM.pair("ABCDE-23456", paired_to, custom=paired_to != d, confirm=lambda h: True)
            cfg = SH.load_config()
            keys, issuers = BT.load_keys(cfg), EM.origenes.allowed(cfg)
            self.assertEqual(BT.verify(tok(paired_to), keys=keys, device_id="dev-9", issuers=issuers)["iss"], paired_to)
            with self.assertRaises(BT.TokenError) as c:
                BT.verify(tok(other), keys=keys, device_id="dev-9", issuers=issuers)
            self.assertEqual(c.exception.code, "iss")


class Robustness(Base):
    def test_repairing_warns_and_wipe_restores_the_previous_origins(self):
        cfg = SH.load_config(); cfg.update(allowed_origins=["https://mine.example.com"]); SH.save_config(cfg)
        self.assertFalse(self.do_pair()["replaced"])
        self.assertTrue(self.do_pair()["replaced"])                  # a second pair over the first
        out = io.StringIO()
        with redirect_stdout(out):
            EM.main(["pair", "ABCDE-23456", "--business", self.url, "--dev"])
        self.assertIn("revocá la compu vieja", out.getvalue())
        EM._wipe()
        cfg = SH.load_config()
        self.assertEqual(cfg["allowed_origins"], ["https://mine.example.com"])      # what the person had, not the default
        self.assertFalse(cfg["allow_dev_origin"]); self.assertEqual(cfg["pre_pair"], {})

    def test_code_is_asked_when_omitted(self):
        out = io.StringIO()
        with mock.patch.object(builtins, "input", return_value="abcde 23456"), redirect_stdout(out):
            self.assertEqual(EM.main(["pair", "--business", self.url, "--dev"]), 0)
        self.assertEqual(SEEN["body"]["code"], "ABCDE23456")

    def test_slow_drip_hits_the_total_deadline(self):
        class Slow(BaseHTTPRequestHandler):
            def log_message(self, *a): pass
            def do_GET(self):
                self.send_response(200); self.send_header("Content-Length", "1000"); self.end_headers()
                for _ in range(100):
                    try:
                        self.wfile.write(b"x"); self.wfile.flush()
                    except OSError:
                        return
                    time.sleep(0.2)
        s = HTTPServer(("127.0.0.1", 0), Slow)
        threading.Thread(target=s.serve_forever, daemon=True).start()
        old = EM.DEADLINE; EM.DEADLINE = 1
        t0 = time.monotonic()
        try:
            with self.assertRaises(TimeoutError):
                EM._request("GET", f"http://127.0.0.1:{s.server_port}/x")
            took = time.monotonic() - t0
        finally:
            EM.DEADLINE = old
            threading.Thread(target=s.shutdown, daemon=True).start()
        self.assertLess(took, 5)

    def test_two_processes_never_lose_each_others_writes(self):
        code = ("import sys,os;sys.path.insert(0,%r);import studio_home as SH\n"
                "for _ in range(25):\n SH.update_config(lambda c: c.update(port=c['port']+1) or True)\n") % os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        cfg = SH.load_config(); cfg["port"] = 1000; SH.save_config(cfg)
        env = dict(os.environ, STUDIO_HOME=str(SH.HOME))
        ps = [subprocess.Popen([sys.executable, "-c", code], env=env) for _ in range(3)]
        for p in ps:
            self.assertEqual(p.wait(timeout=60), 0)
        self.assertEqual(SH.load_config()["port"], 1075)
        cfg = SH.load_config(); cfg["port"] = 8800; SH.save_config(cfg)

    @unittest.skipIf(sys.platform == "win32", "POSIX permissions")
    def test_every_rewrite_is_owner_only_and_leaves_no_temp_file(self):
        self.do_pair(); self.do_pair()
        self.assertEqual(stat.S_IMODE(os.stat(SH.CONFIG).st_mode), 0o600)
        self.assertEqual([f for f in os.listdir(SH.HOME) if f.endswith(".tmp")], [])

    def test_status_warns_when_home_is_outside_the_profile_on_windows(self):
        with mock.patch.object(SH, "IS_WIN", True), mock.patch.dict(os.environ, {"LOCALAPPDATA": "C:/nowhere-a", "USERPROFILE": "C:/nowhere-b"}):
            self.assertTrue(SH.home_outside_profile())
        with mock.patch.object(SH, "IS_WIN", True), mock.patch.dict(os.environ, {"LOCALAPPDATA": str(SH.HOME)}):
            self.assertFalse(SH.home_outside_profile())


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

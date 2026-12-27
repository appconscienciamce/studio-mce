"""Contract tests for ai_provider against a throwaway local HTTP server (no network, no real token).
Run:  python -m unittest discover -s tests"""
import json
import os
import sys
import tempfile
import threading
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer

HOME = tempfile.mkdtemp(prefix="studio-ai-test-")
os.environ["STUDIO_HOME"] = HOME
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import ai_provider  # noqa: E402
import studio_home as SH  # noqa: E402

SEEN = {}
MODE = {"kind": "ok"}


class Stub(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def do_POST(self):
        n = int(self.headers.get("content-length") or 0)
        SEEN.update(path=self.path, auth=self.headers.get("authorization"), body=json.loads(self.rfile.read(n)))
        if MODE["kind"] == "redirect":
            self.send_response(302); self.send_header("Location", "http://127.0.0.1:1/steal"); self.end_headers(); return
        code = 401 if MODE["kind"] == "401" else 200
        body = json.dumps({"text": "hola"}).encode()
        self.send_response(code); self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body))); self.end_headers(); self.wfile.write(body)


class AIProvider(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.srv = HTTPServer(("127.0.0.1", 0), Stub)
        cls.url = f"http://127.0.0.1:{cls.srv.server_port}"
        threading.Thread(target=cls.srv.serve_forever, daemon=True).start()

    @classmethod
    def tearDownClass(cls):
        cls.srv.shutdown()

    def pair(self, url=None, token="dev-token-123"):
        cfg = SH.config_defaults(); cfg.update(business_url=url if url is not None else self.url, device_token=token,
                   custom_business=True, allow_dev_origin=True)
        SH.save_config(cfg)

    def test_not_paired_says_how_to_fix_it(self):
        SH.save_config(SH.config_defaults())
        with self.assertRaises(ai_provider.NotPaired) as c:
            ai_provider.ask("text", "s", [{"role": "user", "content": "x"}], 10)
        self.assertIn("Conectá Studio con Business desde Claude", str(c.exception))

    def test_request_shape(self):
        self.pair(); MODE["kind"] = "ok"
        out = ai_provider.ask("vision", "sys", [{"role": "user", "content": "mirá"}], 400, images=["QUJD"])
        self.assertEqual(out, "hola")
        self.assertEqual(SEEN["path"], "/api/studio/local/ai")
        self.assertEqual(SEEN["auth"], "Bearer dev-token-123")
        self.assertEqual(SEEN["body"], {"kind": "vision", "system": "sys", "messages": [{"role": "user", "content": "mirá"}],
                                        "max_tokens": 400, "images": ["QUJD"]})

    def test_too_many_images_and_oversized_bodies_are_refused_before_sending(self):
        self.pair(); MODE["kind"] = "ok"; SEEN.clear()
        with self.assertRaises(ai_provider.AIError):
            ai_provider.ask("vision", "s", [{"role": "user", "content": "x"}], 400, images=["QUJD"] * 9)
        with self.assertRaises(ai_provider.AIError):
            ai_provider.ask("vision", "s", [{"role": "user", "content": "x"}], 400, images=["A" * (8 * 1024 * 1024)] * 2)
        self.assertEqual(SEEN, {})

    def test_text_call_has_no_images_key(self):
        self.pair(); MODE["kind"] = "ok"
        ai_provider.ask("text", "s", [{"role": "user", "content": "x"}], 10)
        self.assertNotIn("images", SEEN["body"])

    def test_401_is_a_clear_message(self):
        self.pair(); MODE["kind"] = "401"
        with self.assertRaises(ai_provider.AIError) as c:
            ai_provider.ask("text", "s", [], 10)
        self.assertIn("no reconoce esta compu", str(c.exception))

    def test_redirects_are_not_followed(self):
        self.pair(); MODE["kind"] = "redirect"
        with self.assertRaises(ai_provider.AIError):
            ai_provider.ask("text", "s", [], 10)

    def test_plain_http_to_a_remote_host_is_refused(self):
        self.pair(url="http://business.example.com")
        with self.assertRaises(ai_provider.AIError):
            ai_provider.ask("text", "s", [], 10)

    def test_llm_wrapper_parses_json(self):
        import formatos_ia
        self.pair(); MODE["kind"] = "ok"
        orig = ai_provider.ask
        ai_provider.ask = lambda *a, **k: 'plan: {"italica": ["a"]}'
        try:
            log = os.path.join(HOME, "log.txt")
            self.assertEqual(formatos_ia.llm("s", "p", log, ""), {"italica": ["a"]})
        finally:
            ai_provider.ask = orig


if __name__ == "__main__":
    unittest.main()

"""Checks for the local-only server: token auth, host check, no CORS, no removed routes.
Run:  STUDIO_HOME=<empty temp folder> python -m unittest discover -s tests   (needs starlette, uvicorn, httpx)"""
import os
import sys
import tempfile
import unittest

HOME = tempfile.mkdtemp(prefix="studio-test-")
os.environ["STUDIO_HOME"] = HOME
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from starlette.testclient import TestClient  # noqa: E402

import servidor  # noqa: E402
import studio_home as SH  # noqa: E402

BASE = "http://127.0.0.1:8800"


class LocalServer(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.c = TestClient(servidor.app, base_url=BASE)
        cls.c.__enter__()                       # one event-loop thread for the whole class (a new one per request can stall on Windows)
        cls.addClassCleanup(cls.c.__exit__, None, None, None)
        cls.tok = SH.local_token()
        cls.auth = {"Authorization": "Bearer " + cls.tok}

    def test_binds_to_loopback_only(self):
        self.assertEqual(servidor.BIND, "127.0.0.1")

    def test_token_is_random_and_private(self):
        self.assertGreaterEqual(len(self.tok), 32)
        self.assertEqual(SH.local_token(), self.tok)          # stable between runs
        if os.name != "nt":
            self.assertEqual(oct(SH.TOKEN_FILE.stat().st_mode & 0o777), "0o600")

    def test_api_needs_bearer(self):
        self.assertEqual(self.c.get("/api/trabajos").status_code, 401)
        self.assertEqual(self.c.get("/api/trabajos", headers={"Authorization": "Bearer nope"}).status_code, 401)
        self.assertEqual(self.c.get("/api/trabajos", headers={"Authorization": "Basic " + self.tok}).status_code, 401)
        self.assertEqual(self.c.get("/api/trabajos", headers=self.auth).status_code, 200)

    def test_query_token_is_ignored(self):
        self.assertEqual(self.c.get("/api/trabajos?k=" + self.tok).status_code, 401)
        self.assertEqual(self.c.get("/api/musica?k=" + self.tok).status_code, 401)

    def test_every_api_route_is_guarded(self):
        for r in servidor.app.app.routes:
            path = getattr(r, "path", "")
            if path.startswith("/api/") and path not in servidor.RUTAS_PUBLICAS:
                url = path.replace("{tid}", "abc123").replace("{mid}", "a" * 12).replace("{rid}", "r12345678").replace("{uid}", "a" * 16)
                for m in ("GET", "POST", "PUT", "DELETE"):
                    self.assertEqual(self.c.request(m, url).status_code, 401, f"{m} {url}")

    def test_wrong_host_is_rejected(self):
        r = self.c.get("/api/trabajos", headers={**self.auth, "Host": "evil.example"})
        self.assertEqual(r.status_code, 421)

    def test_no_cors_and_security_headers(self):
        r = self.c.options("/api/trabajos", headers={"Origin": "https://evil.example", "Access-Control-Request-Method": "GET"})
        self.assertNotIn("access-control-allow-origin", {k.lower() for k in r.headers})
        r = self.c.get("/api/trabajos", headers=self.auth)
        self.assertEqual(r.headers.get("x-content-type-options"), "nosniff")
        csp = r.headers.get("content-security-policy", "")
        for part in ("default-src 'self'", "connect-src 'self'", "font-src 'self'", "frame-ancestors 'none'", "base-uri 'none'"):
            self.assertIn(part, csp)

    def test_bundled_fonts_are_served_without_a_token(self):
        r = self.c.get("/fuentes/Inter-Regular.ttf")
        self.assertEqual(r.status_code, 200)
        self.assertGreater(len(r.content), 10000)
        self.assertEqual(self.c.get("/fuentes.css").status_code, 200)

    def test_login_check(self):
        self.assertEqual(self.c.post("/api/entrar").status_code, 401)
        r = self.c.post("/api/entrar", headers=self.auth)
        self.assertEqual(r.status_code, 200)
        self.assertTrue(r.json()["ok"])

    def test_windows_installer_route_is_gone(self):
        self.assertEqual(self.c.get("/descargar/windows").status_code, 404)

    def test_team_styles_default_off(self):
        self.assertFalse(servidor.es_equipo(servidor.YO))


if __name__ == "__main__":
    unittest.main()

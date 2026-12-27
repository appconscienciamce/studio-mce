"""Origin allowlist, CORS preflight, /api/version and /api/sesion.
Run:  STUDIO_HOME=<empty temp folder> python -m unittest discover -s tests"""
import json
import os
import sys
import tempfile
import unittest

HOME = tempfile.mkdtemp(prefix="studio-test-")
os.environ["STUDIO_HOME"] = HOME
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from starlette.testclient import TestClient  # noqa: E402

import origenes  # noqa: E402
import servidor  # noqa: E402
import studio_home as SH  # noqa: E402

BASE = "http://127.0.0.1:8800"
BUSINESS = "https://business.conscienciamce.com"


def set_config(**kw):
    SH.CONFIG.write_text(json.dumps(kw), encoding="utf-8")


class OriginAllowlist(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.c = TestClient(servidor.app, base_url=BASE)
        cls.auth = {"Authorization": "Bearer " + SH.local_token()}

    def setUp(self):
        if SH.CONFIG.exists():
            SH.CONFIG.unlink()

    def tearDown(self):
        if SH.CONFIG.exists():
            SH.CONFIG.unlink()

    def preflight(self, origin, method="POST", headers="authorization, content-type", pna=True, path="/api/trabajos"):
        h = {"Origin": origin, "Access-Control-Request-Method": method, "Access-Control-Request-Headers": headers}
        if pna:
            h["Access-Control-Request-Private-Network"] = "true"
        return self.c.options(path, headers=h)

    # --- allow / deny ---
    def test_default_allows_the_production_origin_only(self):
        self.assertEqual(origenes.allowed(SH.load_config()), frozenset({BUSINESS}))

    def test_foreign_origin_is_403_even_on_simple_requests(self):
        for origin in ("https://evil.example", "null", "http://localhost:3000", BUSINESS + ".evil.example", "http://business.conscienciamce.com"):
            r = self.c.get("/api/version", headers={"Origin": origin})
            self.assertEqual(r.status_code, 403, origin)
            self.assertNotIn("access-control-allow-origin", {k.lower() for k in r.headers}, origin)
            self.assertEqual(self.c.post("/api/trabajos", headers={"Origin": origin, **self.auth}).status_code, 403, origin)

    def test_foreign_origin_is_refused_before_the_body_is_read(self):
        r = self.c.post("/api/subir?formato=basica", content=b"x" * 10, headers={"Origin": "https://evil.example", **self.auth})
        self.assertEqual(r.status_code, 403)

    def test_preflight_from_business_is_answered_with_exact_origin(self):
        r = self.preflight(BUSINESS)
        self.assertEqual(r.status_code, 204)
        self.assertEqual(r.headers["access-control-allow-origin"], BUSINESS)
        self.assertEqual(r.headers["access-control-allow-private-network"], "true")
        self.assertIn("Origin", r.headers["vary"])
        self.assertIn("Authorization", r.headers["access-control-allow-headers"])
        self.assertIn("X-Upload-Offset", r.headers["access-control-allow-headers"])
        self.assertNotIn("access-control-allow-credentials", {k.lower() for k in r.headers})
        self.assertNotEqual(r.headers["access-control-allow-origin"], "*")

    def test_preflight_without_private_network_header_still_works(self):
        self.assertEqual(self.preflight(BUSINESS, pna=False).status_code, 204)

    def test_preflight_from_other_origin_is_403(self):
        r = self.preflight("https://evil.example")
        self.assertEqual(r.status_code, 403)
        self.assertNotIn("access-control-allow-origin", {k.lower() for k in r.headers})

    def test_preflight_with_unknown_header_or_method_is_refused(self):
        self.assertEqual(self.preflight(BUSINESS, headers="authorization, x-evil").status_code, 403)
        self.assertEqual(self.preflight(BUSINESS, method="PATCH").status_code, 403)

    def test_preflight_needs_no_token_but_a_wrong_host_is_still_421(self):
        r = self.c.options("/api/trabajos", headers={"Origin": BUSINESS, "Access-Control-Request-Method": "GET", "Host": "evil.example"})
        self.assertEqual(r.status_code, 421)

    def test_dev_origin_needs_the_explicit_flag(self):
        dev = "http://localhost:3000"
        self.assertEqual(self.preflight(dev).status_code, 403)
        set_config(allow_dev_origin=True)
        self.assertEqual(self.preflight(dev).status_code, 204)
        self.assertEqual(self.preflight(dev).headers["access-control-allow-origin"], dev)
        set_config(allow_dev_origin=False)
        self.assertEqual(self.preflight(dev).status_code, 403)

    def test_config_list_replaces_the_default_and_bad_entries_are_dropped(self):
        set_config(allowed_origins=["https://preview.example.app/", "*", "null", "http://x.example", "https://a.example/path", 7])
        self.assertEqual(origenes.allowed(SH.load_config()), frozenset({"https://preview.example.app"}))
        self.assertEqual(self.preflight("https://preview.example.app").status_code, 204)
        self.assertEqual(self.preflight(BUSINESS).status_code, 403)

    def test_own_page_origin_and_no_origin_keep_the_local_token(self):
        self.assertEqual(self.c.get("/api/trabajos", headers=self.auth).status_code, 200)
        self.assertEqual(self.c.get("/api/trabajos", headers={**self.auth, "Origin": BASE}).status_code, 200)
        self.assertEqual(self.c.get("/api/trabajos").status_code, 401)

    def test_local_token_is_not_valid_for_a_business_origin(self):
        r = self.c.get("/api/trabajos", headers={**self.auth, "Origin": BUSINESS})
        self.assertEqual(r.status_code, 401)
        self.assertEqual(r.headers["access-control-allow-origin"], BUSINESS)   # so the page can read the 401
        self.assertEqual(self.c.get("/api/sesion", headers={**self.auth, "Origin": BUSINESS}).status_code, 401)

    def test_business_origin_responses_carry_cors_headers(self):
        r = self.c.get("/api/version", headers={"Origin": BUSINESS})
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.headers["access-control-allow-origin"], BUSINESS)
        self.assertIn("Content-Disposition", r.headers["access-control-expose-headers"])
        self.assertEqual(r.headers.get("x-content-type-options"), "nosniff")

    # --- /api/version ---
    def test_version_is_public_and_get_only(self):
        r = self.c.get("/api/version")
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.json(), {"app": "studio-mce", "api": SH.API_VERSION, "version": SH.ENGINE_VERSION, "device_id": None, "paired": False})
        self.assertEqual(self.c.post("/api/version").status_code, 405)
        self.assertEqual(self.c.get("/api/version", headers={"Host": "evil.example"}).status_code, 421)

    def test_version_shows_the_device_id_once_paired(self):
        set_config(device_id="dev_abc123")
        r = self.c.get("/api/version").json()
        self.assertEqual((r["device_id"], r["paired"]), ("dev_abc123", False))     # no trusted key yet: not usable
        set_config(device_id="dev_abc123", business_public_keys=[{"kid": "k1", "ed25519_public": "A" * 43}])
        r = self.c.get("/api/version").json()
        self.assertEqual((r["device_id"], r["paired"]), ("dev_abc123", True))
        self.assertNotIn("device_token", json.dumps(r))

    # --- /api/sesion ---
    def test_sesion_needs_the_token_and_describes_the_engine(self):
        self.assertEqual(self.c.get("/api/sesion").status_code, 401)
        r = self.c.get("/api/sesion", headers=self.auth)
        self.assertEqual(r.status_code, 200)
        j = r.json()
        self.assertTrue(j["ok"])
        self.assertIn("basica", j["formatos"])
        self.assertEqual(j["api"], SH.API_VERSION)
        self.assertGreater(j["limites"]["reel_bytes"], 0)
        self.assertIn("espacio_libre_bytes", j)
        self.assertIn("basico", j["subtitulos"]["estilos"])
        self.assertNotIn("token", json.dumps(j).lower().replace("musica_link", ""))


if __name__ == "__main__":
    unittest.main()

"""Signed Business tokens (Ed25519 JWS): verification, replay protection, key rotation, workspace isolation.
Run:  STUDIO_HOME=<empty temp folder> python -m unittest discover -s tests   (needs cryptography)"""
import base64
import json
import os
import sys
import tempfile
import time
import unittest

HOME = tempfile.mkdtemp(prefix="studio-test-")
os.environ["STUDIO_HOME"] = HOME
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from cryptography.hazmat.primitives import serialization  # noqa: E402
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey  # noqa: E402
from starlette.testclient import TestClient  # noqa: E402

import business_token as BT  # noqa: E402
import servidor  # noqa: E402
import studio_home as SH  # noqa: E402

BASE = "http://127.0.0.1:8800"
BUSINESS = "https://business.conscienciamce.com"
DEVICE = "dev_0123456789"
NOW = 1_800_000_000


def b64(b):
    return base64.urlsafe_b64encode(b).rstrip(b"=").decode()


def make_key():
    k = Ed25519PrivateKey.generate()
    pub = k.public_key().public_bytes(serialization.Encoding.Raw, serialization.PublicFormat.Raw)
    return k, b64(pub)


def mint(key, kid="k1", now=NOW, header=None, signer=None, **over):
    claims = {"iss": BUSINESS, "aud": "studio-engine:" + DEVICE, "sub": "user_1", "wsp": "wsp-a", "org": "org_1",
              "scp": "studio jobs:rw media:r library:rw", "iat": now, "exp": now + 300, "jti": b64(os.urandom(16))}
    claims.update(over)
    claims = {k: v for k, v in claims.items() if v is not None}
    h = {"alg": "EdDSA", "kid": kid, "typ": "JWT", **(header or {})}
    si = b64(json.dumps(h).encode()) + "." + b64(json.dumps(claims).encode())
    return si + "." + b64((signer or key).sign(si.encode()))


class Verify(unittest.TestCase):
    def setUp(self):
        self.key, self.pub = make_key()
        self.keys = BT.load_keys({"business_public_keys": [{"kid": "k1", "ed25519_public": self.pub}]})

    def v(self, tok, now=NOW + 10, **kw):
        args = dict(keys=self.keys, device_id=DEVICE, issuers=frozenset({BUSINESS}), now=now)
        args.update(kw)
        return BT.verify(tok, **args)

    def refused(self, tok, code, **kw):
        with self.assertRaises(BT.TokenError) as cm:
            self.v(tok, **kw)
        self.assertEqual(cm.exception.code, code)

    def test_valid_token(self):
        c = self.v(mint(self.key))
        self.assertEqual((c["wsp"], c["sub"], c["org"]), ("wsp-a", "user_1", "org_1"))
        self.assertEqual(c.owner, "w-wsp-a")

    def test_expired_but_within_clock_leeway_is_ok_and_beyond_is_not(self):
        t = mint(self.key)
        self.v(t, now=NOW + 300 + 59)
        self.refused(t, "expired", now=NOW + 300 + 60)

    def test_issued_in_the_future_is_refused(self):
        self.refused(mint(self.key, now=NOW + 3600), "not-yet")

    def test_lifetime_over_five_minutes_is_refused(self):
        self.refused(mint(self.key, exp=NOW + 301), "lifetime")
        self.refused(mint(self.key, exp=NOW), "lifetime")

    def test_wrong_audience(self):
        self.refused(mint(self.key, aud="studio-engine:dev_other"), "aud")
        self.refused(mint(self.key, aud=["studio-engine:" + DEVICE]), "aud")
        self.refused(mint(self.key, aud=None), "aud")

    def test_audience_needs_a_configured_device(self):
        self.refused(mint(self.key), "not-configured", device_id="")

    def test_wrong_issuer(self):
        self.refused(mint(self.key, iss="https://evil.example"), "iss")
        self.refused(mint(self.key, iss=["x"]), "iss")

    def test_unknown_kid(self):
        self.refused(mint(self.key, kid="k9"), "kid")
        self.refused(mint(self.key, header={"kid": None}), "kid")

    def test_bad_signature(self):
        other, _ = make_key()
        self.refused(mint(self.key, signer=other), "signature")
        h, p, s = mint(self.key).split(".")
        forged = b64(json.dumps({**json.loads(base64.urlsafe_b64decode(p + "==")), "wsp": "wsp-b"}).encode())
        self.refused(h + "." + forged + "." + s, "signature")

    def test_algorithm_is_not_negotiable(self):
        for alg in ("none", "HS256", "RS256", "ES256", "eddsa"):
            self.refused(mint(self.key, header={"alg": alg}), "alg")
        self.refused(mint(self.key, header={"crit": ["x"]}), "alg")
        self.refused(mint(self.key, header={"b64": False}), "alg")
        h, p, _ = mint(self.key).split(".")
        self.refused(h + "." + p + ".", "format")

    def test_malformed_tokens(self):
        for t in ("", "a.b", "a.b.c.d", "....", "!!.!!.!!", "x" * 5000, None, 5):
            with self.assertRaises(BT.TokenError):
                self.v(t)

    def test_claims_must_be_well_formed(self):
        self.refused(mint(self.key, wsp="../etc"), "wsp")
        self.refused(mint(self.key, wsp=None), "wsp")
        self.refused(mint(self.key, sub=5), "sub")
        self.refused(mint(self.key, org="a b"), "org")
        self.refused(mint(self.key, scp=None), "scp")
        self.refused(mint(self.key, scp="jobs:rw media:r"), "scp")          # the "studio" scope is required
        self.refused(mint(self.key, scp="studiox"), "scp")
        self.refused(mint(self.key, wsp="WSP-A"), "wsp")                    # lowercase only
        self.refused(mint(self.key, wsp="wsp_a"), "wsp")
        self.refused(mint(self.key, jti="short"), "jti")
        self.refused(mint(self.key, iat=True), "time")
        self.refused(mint(self.key, exp="soon"), "time")

    def test_fail_closed_without_keys(self):
        self.refused(mint(self.key), "not-configured", keys={})
        self.assertEqual(BT.load_keys({}), {})
        self.assertEqual(BT.load_keys({"business_public_keys": "x"}), {})

    def test_bad_key_entries_are_skipped(self):
        keys = BT.load_keys({"business_public_keys": [{"kid": "a", "ed25519_public": "AAAA"}, {"kid": "b"}, "x", {"kid": "c b", "ed25519_public": self.pub},
                                                      {"kid": "ok", "ed25519_public": self.pub}]})
        self.assertEqual(list(keys), ["ok"])

    def test_key_rotation(self):
        new, newpub = make_key()
        both = BT.load_keys({"business_public_keys": [{"kid": "k1", "ed25519_public": self.pub}, {"kid": "k2", "ed25519_public": newpub}]})
        self.v(mint(self.key, kid="k1"), keys=both)
        self.v(mint(new, kid="k2"), keys=both)
        self.refused(mint(new, kid="k1"), "signature", keys=both)        # a kid is bound to its own key
        only_new = BT.load_keys({"business_public_keys": [{"kid": "k2", "ed25519_public": newpub}]})
        self.refused(mint(self.key, kid="k1"), "kid", keys=only_new)     # the retired key stops working

    def test_replay_cache(self):
        cache = BT.ReplayCache(clock=lambda: NOW)
        c = self.v(mint(self.key))
        BT.check_replay(cache, c, "GET", "fp1"); BT.check_replay(cache, c, "GET", "fp1")     # reads reuse the token
        BT.check_replay(cache, c, "POST", "fp1")
        with self.assertRaises(BT.TokenError) as cm:
            BT.check_replay(cache, c, "POST", "fp1")
        self.assertEqual(cm.exception.code, "replay")
        BT.check_replay(cache, c, "POST", "fp2")                 # same token, another request
        BT.check_replay(cache, self.v(mint(self.key)), "POST", "fp1")   # another token, same request

    def test_replay_cache_is_capped_per_workspace_and_purges_on_an_interval(self):
        t = [NOW]
        cache = BT.ReplayCache(clock=lambda: t[0])
        cache.PER_WSP = 3
        for i in range(3):
            cache.check_and_add("j%016d" % i, "fp", NOW + 300, "wsp-a")
        with self.assertRaises(BT.TokenError) as cm:
            cache.check_and_add("jnew0000000000000", "fp", NOW + 300, "wsp-a")
        self.assertEqual(cm.exception.code, "replay-cache-full")
        cache.check_and_add("jnew0000000000000", "fp", NOW + 300, "wsp-b")      # another workspace is not starved
        t[0] = NOW + 300 + BT.LEEWAY + 1                                       # expired entries are purged, space is back
        cache.check_and_add("jnew1111111111111", "fp", t[0] + 300, "wsp-a")

    def test_replay_entries_expire(self):
        t = [NOW]
        cache = BT.ReplayCache(clock=lambda: t[0])
        c = self.v(mint(self.key))
        BT.check_replay(cache, c, "DELETE", "fp")
        t[0] = NOW + 300 + BT.LEEWAY + 1
        BT.check_replay(cache, c, "DELETE", "fp")


class Server(unittest.TestCase):
    """through the HTTP guard, from a Business origin"""
    @classmethod
    def setUpClass(cls):
        cls.c = TestClient(servidor.app, base_url=BASE)
        cls.local = {"Authorization": "Bearer " + SH.local_token()}
        cls.key, cls.pub = make_key()
        SH.CONFIG.write_text(json.dumps({"device_id": DEVICE, "business_public_keys": [{"kid": "k1", "ed25519_public": cls.pub}]}), encoding="utf-8")
        # jobs of three owners; a music file for two
        for tid, dueno in (("jobAAAAAA", "w-wsp-a"), ("jobBBBBBB", "w-wsp-b"), ("jobLLLLLL", "local")):
            d = servidor.TRAB / tid; d.mkdir(exist_ok=True)
            servidor.escribir({"id": tid, "dueno": dueno, "nombre": tid, "creado": time.time(), "estado": "listo", "formato": "basica"})
        (servidor.TRAB / "jobQueued1").mkdir(exist_ok=True)
        servidor.escribir({"id": "jobQueued1", "dueno": "w-wsp-q", "nombre": "q", "creado": time.time(), "estado": "en cola", "formato": "basica"})
        for dueno in ("w-wsp-a", "w-wsp-b"):
            (servidor.MUSICA / dueno).mkdir(parents=True, exist_ok=True)
        (servidor.MUSICA / "w-wsp-a" / ("a" * 12 + ".mp3")).write_bytes(b"x")

    @classmethod
    def tearDownClass(cls):
        SH.CONFIG.unlink()

    def hdr(self, wsp="wsp-a", **over):
        return {"Origin": BUSINESS, "Authorization": "Bearer " + mint(self.key, now=int(time.time()), wsp=wsp, **over)}

    def test_valid_token_opens_the_api_with_cors_headers(self):
        r = self.c.get("/api/sesion", headers=self.hdr())
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.headers["access-control-allow-origin"], BUSINESS)

    def test_session_says_which_animated_and_photo_styles_this_computer_runs(self):
        cap = self.c.get("/api/sesion", headers=self.hdr()).json()["capacidades"]
        for old in ("clips", "ia", "subidas", "previa", "musica_link", "animados"):
            self.assertIn(old, cap, "existing capability fields stay")
        formatos = self.c.get("/api/sesion", headers=self.hdr()).json()["formatos"]
        self.assertEqual(cap["estilos_animados"], [e for e in ("explicador", "paneles") if e in formatos])
        self.assertEqual(bool(cap["estilos_animados"]), cap["animados"])
        self.assertEqual(cap["fotos_minimas"].get("neon"), 4)
        self.assertEqual(cap["fotos_minimas"].get("puntos"), 4)

    def test_session_lists_the_subtitle_fonts_in_order(self):
        import servidor
        sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "opt", "creativos", "edicion"))
        import subs_opciones
        antes = servidor._subs
        servidor._subs = None                    # without the module (an empty test home) the field is simply absent
        try:
            sin = self.c.get("/api/sesion", headers=self.hdr()).json()["subtitulos"]
            servidor._subs = subs_opciones
            sub = self.c.get("/api/sesion", headers=self.hdr()).json()["subtitulos"]
        finally:
            servidor._subs = antes
        self.assertEqual((sin["disponible"], "fuentes" in sin), (False, False))
        self.assertEqual((sub["disponible"], set(sub["estilos"])), (True, set(servidor.SUBS_CONFIG)))
        self.assertEqual([f["id"] for f in sub["fuentes"]], list(subs_opciones.FUENTES))
        for f in sub["fuentes"]:
            self.assertEqual(set(f), {"id", "nombre", "familia", "peso", "mayusculas", "cursiva"})

    def test_refused_tokens_are_401(self):
        now = int(time.time())
        other, _ = make_key()
        bad = {"expired": mint(self.key, now=now - 1000), "other aud": mint(self.key, now=now, aud="studio-engine:dev_x"),
               "other kid": mint(self.key, now=now, kid="zz"), "bad signature": mint(self.key, now=now, signer=other),
               "garbage": "abc.def.ghi"}
        for name, tok in bad.items():
            r = self.c.get("/api/sesion", headers={"Origin": BUSINESS, "Authorization": "Bearer " + tok})
            self.assertEqual(r.status_code, 401, name)
        self.assertEqual(self.c.get("/api/sesion", headers={"Origin": BUSINESS}).status_code, 401)

    def test_business_token_without_origin_is_not_a_local_token(self):
        # the signed token only counts for a Business origin; the CLI path stays the local token
        tok = mint(self.key, now=int(time.time()))
        self.assertEqual(self.c.get("/api/sesion", headers={"Authorization": "Bearer " + tok}).status_code, 401)

    def test_replayed_mutation_is_401_but_reads_reuse_the_token(self):
        h = self.hdr("wsp-q")
        for _ in range(3):
            self.assertEqual(self.c.get("/api/trabajos", headers=h).status_code, 200)
        first = self.c.post("/api/trabajos/jobQueued1/cancelar", headers=h)
        self.assertEqual(first.status_code, 200)
        again = self.c.post("/api/trabajos/jobQueued1/cancelar", headers=h)
        self.assertEqual(again.status_code, 401)                      # the exact same request with the same token
        self.assertNotEqual(self.c.post("/api/trabajos/jobQueued1/cancelar", headers=self.hdr("wsp-q")).status_code, 401)   # fresh token passes the guard

    def test_no_keys_means_no_access(self):
        keep = SH.CONFIG.read_text(encoding="utf-8")
        try:
            SH.CONFIG.write_text(json.dumps({"device_id": DEVICE}), encoding="utf-8")
            self.assertEqual(self.c.get("/api/sesion", headers=self.hdr()).status_code, 401)
            SH.CONFIG.write_text(json.dumps({"business_public_keys": [{"kid": "k1", "ed25519_public": self.pub}]}), encoding="utf-8")
            self.assertEqual(self.c.get("/api/sesion", headers=self.hdr()).status_code, 401)     # no device id
        finally:
            SH.CONFIG.write_text(keep, encoding="utf-8")

    def test_workspaces_are_isolated(self):
        ids = lambda r: sorted(t["id"] for t in r.json())
        self.assertEqual(ids(self.c.get("/api/trabajos", headers=self.hdr("wsp-a"))), ["jobAAAAAA"])
        self.assertEqual(ids(self.c.get("/api/trabajos", headers=self.hdr("wsp-b"))), ["jobBBBBBB"])
        self.assertEqual(ids(self.c.get("/api/trabajos", headers=self.hdr("wsp-c"))), [])
        self.assertEqual(ids(self.c.get("/api/trabajos", headers=self.local)), ["jobLLLLLL"])
        # reading another workspace's job, or a local one, is a 404
        self.assertEqual(self.c.get("/api/trabajos/jobBBBBBB", headers=self.hdr("wsp-a")).status_code, 404)
        self.assertEqual(self.c.get("/api/trabajos/jobLLLLLL", headers=self.hdr("wsp-a")).status_code, 404)
        self.assertEqual(self.c.get("/api/trabajos/jobAAAAAA", headers=self.local).status_code, 404)
        self.assertEqual(self.c.get("/api/trabajos/jobAAAAAA", headers=self.hdr("wsp-a")).status_code, 200)
        self.assertEqual(self.c.post("/api/trabajos/jobBBBBBB/borrar", headers=self.hdr("wsp-a")).status_code, 404)
        self.assertTrue((servidor.TRAB / "jobBBBBBB").is_dir())

    def test_library_is_per_workspace(self):
        a = self.c.get("/api/musica", headers=self.hdr("wsp-a")).json()["items"]
        b = self.c.get("/api/musica", headers=self.hdr("wsp-b")).json()["items"]
        loc = self.c.get("/api/musica", headers=self.local).json()["items"]
        self.assertEqual(([x["id"] for x in a], b, loc), (["a" * 12], [], []))
        self.assertEqual(self.c.get("/api/musica/" + "a" * 12 + "/archivo", headers=self.hdr("wsp-b")).status_code, 404)

    def test_a_person_with_two_businesses_gets_two_separate_spaces(self):
        a, b = self.hdr("wsp-a", sub="same_person"), self.hdr("wsp-b", sub="same_person")
        self.assertNotEqual(self.c.get("/api/trabajos", headers=a).json(), self.c.get("/api/trabajos", headers=b).json())

    def test_music_id_traversal_is_a_404_and_files_survive(self):
        victim = servidor.MUSICA / "w-wsp-b" / ("b" * 12 + ".mp3"); victim.write_bytes(b"x")
        for mid in ("..%5Cw-wsp-b%5C" + "b" * 12, "..%2Fw-wsp-b%2F" + "b" * 12, "..", "*", "%2A", "b" * 11 + "*", "..%5C..%5C*"):
            h = self.hdr("wsp-a")
            self.assertIn(self.c.get("/api/musica/" + mid + "/archivo", headers=h).status_code, (404, 405), mid)
            r = self.c.delete("/api/musica/" + mid, headers=self.hdr("wsp-a"))
            self.assertIn(r.status_code, (404, 405), mid)
        self.assertEqual(servidor.pista_musica("w-wsp-a", "..\\w-wsp-b\\" + "b" * 12), None)
        self.assertEqual(servidor.pista_musica("w-wsp-a", "b" * 12), None)
        self.assertTrue(victim.exists())

    def test_ajustes_hides_local_paths_from_a_business_session(self):
        self.assertIn("home", self.c.get("/api/ajustes", headers=self.local).json())
        self.assertNotIn("home", self.c.get("/api/ajustes", headers=self.hdr("wsp-a")).json())

    def test_duplicate_origin_authorization_or_host_headers_are_400(self):
        tok = self.hdr("wsp-a")["Authorization"]
        for extra in ((b"origin", BUSINESS.encode()), (b"authorization", tok.encode())):
            r = self.c.get("/api/sesion", headers=[("Origin", BUSINESS), ("Authorization", tok), (extra[0].decode(), extra[1].decode())])
            self.assertEqual(r.status_code, 400, extra[0])

    def test_duplicate_host_header_is_400(self):
        import asyncio
        sent = []

        async def send(m):
            sent.append(m)

        async def receive():
            return {"type": "http.request", "body": b""}
        scope = {"type": "http", "method": "GET", "path": "/api/version", "query_string": b"",
                 "headers": [(b"host", b"127.0.0.1:8800"), (b"host", b"evil.example")]}
        asyncio.run(servidor.app(scope, receive, send))
        self.assertEqual(sent[0]["status"], 400)

    def test_traversal_in_workspace_claim_never_reaches_the_disk(self):
        r = self.c.get("/api/musica", headers=self.hdr(wsp="../../x"))
        self.assertEqual(r.status_code, 401)


if __name__ == "__main__":
    unittest.main()

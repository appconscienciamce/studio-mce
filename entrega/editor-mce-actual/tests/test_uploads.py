"""Slice S4: resumable chunked uploads, the light preview, progress and the workspace sent with AI calls.
Run:  STUDIO_HOME=<empty temp folder> python -m unittest discover -s tests   (needs starlette, httpx, cryptography)"""
import base64
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import unittest

HOME = tempfile.mkdtemp(prefix="studio-test-")
os.environ["STUDIO_HOME"] = HOME
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from cryptography.hazmat.primitives import serialization  # noqa: E402
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey  # noqa: E402
from starlette.testclient import TestClient  # noqa: E402

import ai_provider  # noqa: E402
import formatos_ia  # noqa: E402
import servidor  # noqa: E402
import studio_home as SH  # noqa: E402
import subidas  # noqa: E402

BASE = "http://127.0.0.1:8800"
BUSINESS = "https://business.conscienciamce.com"
DEVICE = "dev_0123456789"


def b64(b):
    return base64.urlsafe_b64encode(b).rstrip(b"=").decode()


def _mint(key, wsp):
    now = int(time.time())
    claims = {"iss": BUSINESS, "aud": "studio-engine:" + DEVICE, "sub": "user_1", "wsp": wsp, "org": "org_1",
              "scp": "studio jobs:rw media:r library:rw", "iat": now, "exp": now + 300, "jti": b64(os.urandom(16))}
    si = b64(json.dumps({"alg": "EdDSA", "kid": "k1", "typ": "JWT"}).encode()) + "." + b64(json.dumps(claims).encode())
    return si + "." + b64(key.sign(si.encode()))


def _blob(n, seed=7):
    return bytes((i * seed) % 251 for i in range(n))


_REAL_SONDEAR = subidas.sondear            # the tests that are not about the container check run with it switched off
_HAY_FFMPEG = bool(shutil.which("ffmpeg") and shutil.which("ffprobe"))


class Uploads(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.c = TestClient(servidor.app, base_url=BASE)
        cls.c.__enter__()                      # one event-loop thread per class (a new one per request can stall on Windows)
        cls.addClassCleanup(cls.c.__exit__, None, None, None)
        cls.local = {"Authorization": "Bearer " + servidor.TOKEN}
        cls.key = Ed25519PrivateKey.generate()
        pub = cls.key.public_key().public_bytes(serialization.Encoding.Raw, serialization.PublicFormat.Raw)
        SH.CONFIG.write_text(json.dumps({"device_id": DEVICE, "business_public_keys": [{"kid": "k1", "ed25519_public": b64(pub)}]}),
                             encoding="utf-8")

    @classmethod
    def tearDownClass(cls):
        SH.CONFIG.unlink(missing_ok=True)

    def setUp(self):
        self._keep = (subidas.PARTE_MAX, servidor.MAX_BYTES, subidas._libre, subidas.MARGEN, servidor.crear_reel, subidas._sha256)
        shutil.rmtree(subidas._raiz(), ignore_errors=True)
        subidas.sondear = lambda *a: None

    def tearDown(self):
        subidas.PARTE_MAX, servidor.MAX_BYTES, subidas._libre, subidas.MARGEN, servidor.crear_reel, subidas._sha256 = self._keep
        subidas.sondear = _REAL_SONDEAR

    # a Business request needs a fresh token every time (replay protection): never reuse these headers
    def biz(self, wsp="wsp-a"):
        return {"Origin": BUSINESS, "Authorization": "Bearer " + _mint(self.key, wsp)}

    def crear(self, h=None, **over):
        body = {"kind": "video", "filename": "mi video.mp4", "size": 25000}
        body.update(over)
        if "sha256" not in over and isinstance(body["size"], int) and not isinstance(body["size"], bool):
            body["sha256"] = hashlib.sha256(_blob(body["size"])).hexdigest()
        return self.c.post("/api/subidas", json=body, headers=h or self.local)

    def poner(self, uid, off, data, h=None):
        return self.c.put(f"/api/subidas/{uid}", content=data, headers={**(h or self.local), "X-Upload-Offset": str(off)})

    # --- happy path and resume ---
    def test_create_upload_in_parts_and_finish_creates_the_job(self):
        data = _blob(25000)
        r = self.crear(params={"formato": "basica", "titulo": "Hola"}, sha256=hashlib.sha256(data).hexdigest())
        self.assertEqual(r.status_code, 201)
        u = r.json()
        self.assertRegex(u["id"], r"^[a-f0-9]{16}$")
        self.assertEqual((u["offset"], u["size"], u["parte_max"]), (0, 25000, subidas.PARTE_MAX))
        subidas.PARTE_MAX = 10000
        o = 0
        while o < len(data):
            p = self.poner(u["id"], o, data[o:o + 10000])
            self.assertEqual(p.status_code, 200, p.text)
            o = p.json()["offset"]
        self.assertTrue(p.json()["completa"])
        f = self.c.post(f"/api/subidas/{u['id']}/terminar", headers=self.local)
        self.assertEqual(f.status_code, 200, f.text)
        job = f.json()["resultado"]
        self.assertTrue(f.json()["terminada"])
        self.assertEqual((job["titulo"], job["estado"], job["formato"]), ("Hola", "en cola", "basica"))
        self.assertEqual((servidor.TRAB / job["id"] / "crudo.mp4").read_bytes(), data)
        self.assertFalse(subidas._parte("local", u["id"]).exists())
        again = self.c.post(f"/api/subidas/{u['id']}/terminar", headers=self.local)      # a retry after a lost answer
        self.assertEqual(again.json()["resultado"]["id"], job["id"])
        self.assertEqual(len([d for d in servidor.TRAB.iterdir() if d.name == job["id"]]), 1)

    def test_resume_asks_where_it_stopped(self):
        data = _blob(25000)
        u = self.crear().json()
        self.assertEqual(self.poner(u["id"], 0, data[:9000]).json()["offset"], 9000)
        g = self.c.get(f"/api/subidas/{u['id']}", headers=self.local).json()
        self.assertEqual((g["offset"], g["size"], g["terminada"]), (9000, 25000, False))
        self.assertEqual(self.poner(u["id"], 9000, data[9000:]).json()["offset"], 25000)

    def test_wrong_offset_is_409_with_the_current_offset(self):
        u = self.crear().json()
        self.poner(u["id"], 0, _blob(5000))
        for off in (0, 4999, 5001, 20000):
            r = self.poner(u["id"], off, _blob(100))
            self.assertEqual(r.status_code, 409, off)
            self.assertEqual(r.json()["offset"], 5000)
        self.assertEqual(self.c.get(f"/api/subidas/{u['id']}", headers=self.local).json()["offset"], 5000)   # nothing was written

    def test_offset_header_is_required_and_strict(self):
        u = self.crear().json()
        for bad in (None, "-1", "1e3", "abc", "0x10", " 0"):
            h = dict(self.local)
            if bad is not None:
                h["X-Upload-Offset"] = bad
            r = self.c.put(f"/api/subidas/{u['id']}", content=b"x" * 10, headers=h)
            self.assertEqual(r.status_code, 400, bad)

    def test_part_limits(self):
        u = self.crear().json()
        subidas.PARTE_MAX = 4000
        self.assertEqual(self.poner(u["id"], 0, _blob(4001)).status_code, 413)             # bigger than a part
        self.assertEqual(self.poner(u["id"], 0, b"").status_code, 400)                      # empty
        self.assertEqual(self.c.get(f"/api/subidas/{u['id']}", headers=self.local).json()["offset"], 0)
        subidas.PARTE_MAX = 16 * 1024 ** 2
        small = self.crear(size=10000).json()
        self.assertEqual(self.poner(small["id"], 0, _blob(10001)).status_code, 413)         # past the declared size

    def test_a_cut_part_leaves_the_file_as_it_was(self):
        u = self.crear().json()
        self.poner(u["id"], 0, _blob(3000))
        # promise 5000 bytes and send 4000: the part is incomplete
        r = self.c.put(f"/api/subidas/{u['id']}", content=_blob(4000),
                       headers={**self.local, "X-Upload-Offset": "3000", "Content-Length": "5000"})
        self.assertIn(r.status_code, (400, 500, 502))
        self.assertEqual(self.c.get(f"/api/subidas/{u['id']}", headers=self.local).json()["offset"], 3000)

    def test_create_validation(self):
        servidor.MAX_BYTES = 30000
        cases = [({"filename": "malo.exe"}, 400), ({"filename": "x.mp4", "size": 5}, 400), ({"size": "25000"}, 400),
                 ({"size": True}, 400), ({"size": 30001}, 413), ({"kind": "otro"}, 400), ({"filename": ""}, 400),
                 ({"sha256": "zz"}, 400), ({"sha256": None}, 400), ({"sha256": "a" * 63}, 400), ({"params": {"hack": "1"}}, 400), ({"params": {"formato": "no-existe"}}, 400),
                 ({"params": []}, 400), ({"kind": "music", "filename": "a.mp4", "size": 5000}, 400),
                 ({"kind": "clips", "filename": "a.mkv", "size": 20000}, 201), ({"filename": "../../etc/passwd.mp4"}, 201)]
        for over, code in cases:
            r = self.crear(**over)
            self.assertEqual(r.status_code, code, (over, r.text))
        self.assertEqual(self.c.post("/api/subidas", content=b"nope", headers=self.local).status_code, 400)
        names = [m["nombre"] for _, m in subidas._todas()]
        self.assertIn("passwd.mp4", names)                                                  # path parts are dropped
        self.assertFalse(any("/" in n or ".." in n for n in names))

    def test_ids_are_strictly_validated(self):
        for bad in ("a" * 15, "a" * 17, "A" * 16, "g" * 16):
            self.assertEqual(self.c.get(f"/api/subidas/{bad}", headers=self.local).status_code, 404, bad)
            self.assertEqual(self.poner(bad, 0, b"x").status_code, 404, bad)

    def test_abort_removes_everything(self):
        u = self.crear().json()
        self.poner(u["id"], 0, _blob(1000))
        self.assertEqual(self.c.delete(f"/api/subidas/{u['id']}", headers=self.local).status_code, 200)
        self.assertEqual(self.c.get(f"/api/subidas/{u['id']}", headers=self.local).status_code, 404)
        self.assertFalse(subidas._parte("local", u["id"]).exists() or subidas._meta("local", u["id"]).exists())
        self.assertEqual(self.c.delete(f"/api/subidas/{u['id']}", headers=self.local).status_code, 404)

    def test_finish_before_all_parts_is_409(self):
        u = self.crear().json()
        self.poner(u["id"], 0, _blob(1000))
        r = self.c.post(f"/api/subidas/{u['id']}/terminar", headers=self.local)
        self.assertEqual(r.status_code, 409)
        self.assertEqual((r.json()["offset"], r.json()["size"]), (1000, 25000))
        self.assertEqual(self.c.get(f"/api/subidas/{u['id']}", headers=self.local).status_code, 200)   # still resumable

    def test_sha256_mismatch_drops_the_session(self):
        u = self.crear(size=20000, sha256="0" * 64).json()
        self.poner(u["id"], 0, _blob(20000))
        r = self.c.post(f"/api/subidas/{u['id']}/terminar", headers=self.local)
        self.assertEqual(r.status_code, 422)
        self.assertEqual(self.c.get(f"/api/subidas/{u['id']}", headers=self.local).status_code, 404)

    def test_sha256_at_finish_must_match_the_one_from_create(self):
        u = self.crear(size=20000).json()
        self.poner(u["id"], 0, _blob(20000))
        r = self.c.post(f"/api/subidas/{u['id']}/terminar", json={"sha256": "1" * 64}, headers=self.local)
        self.assertEqual(r.status_code, 400)
        self.assertEqual(self.c.get(f"/api/subidas/{u['id']}", headers=self.local).status_code, 200)    # still there
        ok = hashlib.sha256(_blob(20000)).hexdigest().upper()
        self.assertEqual(self.c.post(f"/api/subidas/{u['id']}/terminar", json={"sha256": ok}, headers=self.local).status_code, 200)

    @unittest.skipUnless(_HAY_FFMPEG, "needs ffmpeg")
    def test_a_playlist_renamed_to_mp4_is_refused(self):
        subidas.sondear = _REAL_SONDEAR
        lista = (b"#EXTM3U\n#EXT-X-VERSION:3\n#EXT-X-TARGETDURATION:1\n#EXTINF:1,\nfile:///etc/passwd\n#EXTINF:1,\nhttp://127.0.0.1:9/x.ts\n"
                 b"#EXT-X-ENDLIST\n").ljust(12000, b"#")
        for kind, nombre in (("video", "a.mp4"), ("clips", "b.mp4"), ("resource", "c.mp4")):
            antes = set(os.listdir(servidor.TRAB))
            u = self.crear(kind=kind, filename=nombre, size=len(lista), sha256=hashlib.sha256(lista).hexdigest()).json()
            self.poner(u["id"], 0, lista)
            r = self.c.post(f"/api/subidas/{u['id']}/terminar", headers=self.local)
            self.assertEqual((r.status_code, r.json()["error"]), (422, "formato"), kind)
            self.assertEqual(self.c.get(f"/api/subidas/{u['id']}", headers=self.local).status_code, 404)
            self.assertEqual(set(os.listdir(servidor.TRAB)), antes)                       # no job, no file left in a served folder

    @unittest.skipUnless(_HAY_FFMPEG, "needs ffmpeg")
    def test_a_real_mp4_passes_the_container_check(self):
        subidas.sondear = _REAL_SONDEAR
        f = os.path.join(HOME, "real.mp4")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "testsrc=size=640x480:rate=25:duration=5",
                        "-c:v", "libx264", f], check=True)
        data = open(f, "rb").read()
        u = self.crear(size=len(data), sha256=hashlib.sha256(data).hexdigest()).json()
        self.poner(u["id"], 0, data)
        self.assertEqual(self.c.post(f"/api/subidas/{u['id']}/terminar", headers=self.local).status_code, 200)

    def test_two_finishes_at_once_make_one_job(self):
        u = self.crear(size=20000).json()["id"]
        self.poner(u, 0, _blob(20000))
        real = subidas._sha256
        subidas._sha256 = lambda ruta: (time.sleep(0.6), real(ruta))[1]          # opens the window between the first await and the end
        out = []
        t = threading.Thread(target=lambda: out.append(self.c.post(f"/api/subidas/{u}/terminar", headers=self.local)))
        before = set(os.listdir(servidor.TRAB))
        t.start(); time.sleep(0.2)
        second = self.c.post(f"/api/subidas/{u}/terminar", headers=self.local)
        t.join()
        codes = sorted([out[0].status_code, second.status_code])
        self.assertEqual(codes, [200, 409])
        self.assertEqual(len(set(os.listdir(servidor.TRAB)) - before), 1)         # one job
        self.assertEqual(self.c.post(f"/api/subidas/{u}/terminar", headers=self.local).status_code, 200)   # afterwards: same result

    def test_a_busy_session_cannot_be_finished_or_aborted(self):
        u = self.crear().json()["id"]
        subidas._ocupadas.add(u)
        try:
            self.assertEqual(self.c.post(f"/api/subidas/{u}/terminar", headers=self.local).status_code, 409)
            self.assertEqual(self.c.delete(f"/api/subidas/{u}", headers=self.local).status_code, 409)
            self.assertEqual(self.poner(u, 0, b"x").status_code, 409)
        finally:
            subidas._ocupadas.discard(u)

    def test_a_failure_when_creating_the_job_leaves_the_session_finishable(self):
        data = _blob(20000)
        u = self.crear(size=20000).json()["id"]
        self.poner(u, 0, data)
        before = set(os.listdir(servidor.TRAB))

        def boom(*a, **k):
            raise RuntimeError("disk exploded")
        servidor.crear_reel = boom
        r = self.c.post(f"/api/subidas/{u}/terminar", headers=self.local)
        self.assertEqual(r.status_code, 500)
        self.assertEqual(set(os.listdir(servidor.TRAB)), before)                  # no half-made job folder
        g = self.c.get(f"/api/subidas/{u}", headers=self.local).json()
        self.assertEqual((g["offset"], g["terminada"]), (20000, False))           # the file is back, still complete
        self.assertNotIn(u, subidas._ocupadas)
        servidor.crear_reel = self._keep[4]
        ok = self.c.post(f"/api/subidas/{u}/terminar", headers=self.local)
        self.assertEqual(ok.status_code, 200)
        self.assertEqual((servidor.TRAB / ok.json()["resultado"]["id"] / "crudo.mp4").read_bytes(), data)

    def test_a_part_for_a_missing_partial_file_does_not_crash(self):
        u = self.crear().json()["id"]
        subidas._parte("local", u).unlink()
        r = self.poner(u, 0, _blob(100))
        self.assertEqual(r.status_code, 200)

    def test_multi_range_is_refused(self):
        self.assertEqual(self.c.get("/api/trabajos/zzzzzzzz/previa", headers={**self.local, "Range": "bytes=0-1,5-9"}).status_code, 416)
        self.assertEqual(self.c.get("/api/trabajos/zzzzzzzz/previa", headers={**self.local, "Range": "bytes=0-1"}).status_code, 404)

    def test_the_api_version_was_bumped(self):
        self.assertGreaterEqual(SH.API_VERSION, 2)
        self.assertEqual(self.c.get("/api/version").json()["api"], SH.API_VERSION)

    def test_music_and_resource_kinds_reach_their_libraries(self):
        data = _blob(6000)
        m = self.crear(kind="music", filename="tema.mp3", size=6000).json()
        self.poner(m["id"], 0, data)
        r = self.c.post(f"/api/subidas/{m['id']}/terminar", headers=self.local).json()["resultado"]
        self.assertEqual((servidor.MUSICA / "local" / (r["id"] + ".mp3")).read_bytes(), data)
        self.assertIsNotNone(servidor.pista_musica("local", r["id"]))
        rec = self.crear(kind="resource", filename="foto.jpg", size=6000, params={"album": "Egipto"}).json()
        self.poner(rec["id"], 0, data)
        out = self.c.post(f"/api/subidas/{rec['id']}/terminar", headers=self.local).json()["resultado"]
        self.assertEqual((out["tipo"], out["album"]), ("foto", "Egipto"))

    def test_clips_kind_makes_a_clips_job(self):
        u = self.crear(kind="clips", filename="largo.mov", size=12000, params={"cuantos": "4", "tema": "ventas"}).json()
        self.poner(u["id"], 0, _blob(12000))
        j = self.c.post(f"/api/subidas/{u['id']}/terminar", headers=self.local).json()["resultado"]
        self.assertEqual((j["tipo"], j["formato"]), ("clips", "clips"))
        self.assertTrue((servidor.TRAB / j["id"] / "crudo.mov").exists())

    # --- disk ---
    def test_refuses_when_the_disk_is_too_small(self):
        subidas._libre = lambda: 1000
        r = self.crear()
        self.assertEqual(r.status_code, 507)
        self.assertEqual(r.json()["error"], "disco")
        self.assertEqual(self.c.get("/api/sesion", headers=self.local).json()["espacio_libre_bytes"] is not None, True)

    def test_open_sessions_reserve_their_space(self):
        subidas.MARGEN = 1000
        subidas._libre = lambda: 40000
        self.assertEqual(self.crear(size=25000).status_code, 201)
        self.assertEqual(self.crear(size=25000).status_code, 507)       # 40000 - 25000 reserved < 25000 + 1000
        self.assertEqual(self.crear(size=10000).status_code, 201)

    def test_a_part_is_refused_when_the_disk_fills_up(self):
        u = self.crear().json()
        subidas._libre = lambda: 10
        self.assertEqual(self.poner(u["id"], 0, _blob(1000)).status_code, 507)

    def test_too_many_open_sessions(self):
        for _ in range(subidas.MAX_ACTIVAS):
            self.assertEqual(self.crear(size=10000).status_code, 201)
        self.assertEqual(self.crear(size=10000).status_code, 429)

    # --- expiry ---
    def test_stale_sessions_are_removed_and_fresh_ones_stay(self):
        old = self.crear().json()["id"]
        fresh = self.crear().json()["id"]
        self.poner(old, 0, _blob(500))
        past = time.time() - subidas.VENCE - 60
        for f in (subidas._parte("local", old), subidas._meta("local", old)):
            os.utime(f, (past, past))
        orphan = subidas._parte("local", "b" * 16)
        orphan.write_bytes(b"x"); os.utime(orphan, (past, past))
        self.assertEqual(subidas.limpiar_vencidas(), 2)
        self.assertEqual(self.c.get(f"/api/subidas/{old}", headers=self.local).status_code, 404)
        self.assertFalse(orphan.exists())
        self.assertEqual(self.c.get(f"/api/subidas/{fresh}", headers=self.local).status_code, 200)

    def test_activity_keeps_a_session_alive(self):
        u = self.crear().json()["id"]
        past = time.time() - subidas.VENCE - 60
        os.utime(subidas._meta("local", u), (past, past))                   # the meta is old but a part just arrived
        self.poner(u, 0, _blob(500))
        self.assertEqual(subidas.limpiar_vencidas(), 0)

    # --- owners ---
    def test_another_workspace_or_the_local_owner_gets_404_everywhere(self):
        u = self.crear(h=self.biz("wsp-a")).json()["id"]
        self.assertEqual(self.poner(u, 0, _blob(1000), h=self.biz("wsp-a")).status_code, 200)
        for wsp in ("wsp-b",):
            self.assertEqual(self.c.get(f"/api/subidas/{u}", headers=self.biz(wsp)).status_code, 404)
            self.assertEqual(self.poner(u, 1000, _blob(10), h=self.biz(wsp)).status_code, 404)
            self.assertEqual(self.c.post(f"/api/subidas/{u}/terminar", headers=self.biz(wsp)).status_code, 404)
            self.assertEqual(self.c.delete(f"/api/subidas/{u}", headers=self.biz(wsp)).status_code, 404)
        self.assertEqual(self.c.get(f"/api/subidas/{u}", headers=self.local).status_code, 404)
        self.assertEqual(self.poner(u, 1000, _blob(10)).status_code, 404)
        self.assertEqual(self.c.get(f"/api/subidas/{u}", headers=self.biz("wsp-a")).json()["offset"], 1000)
        self.assertTrue(subidas._parte("w-wsp-a", u).exists())               # stored under the owner folder, not served
        self.assertFalse(str(subidas._raiz()).startswith(str(servidor.TRAB)))

    def test_business_finish_creates_a_job_of_that_workspace_with_its_wsp(self):
        data = _blob(20000)
        u = self.crear(h=self.biz("wsp-a"), size=20000).json()["id"]
        self.poner(u, 0, data, h=self.biz("wsp-a"))
        j = self.c.post(f"/api/subidas/{u}/terminar", headers=self.biz("wsp-a")).json()["resultado"]
        self.assertEqual(servidor.leer(j["id"])["dueno"], "w-wsp-a")
        self.assertEqual(servidor.leer(j["id"])["wsp"], "wsp-a")
        self.assertEqual(self.c.get(f"/api/trabajos/{j['id']}", headers=self.biz("wsp-b")).status_code, 404)

    def test_each_part_needs_its_own_token(self):
        u = self.crear(h=self.biz()).json()["id"]
        h = self.biz()
        self.assertEqual(self.c.put(f"/api/subidas/{u}", content=_blob(100), headers={**h, "X-Upload-Offset": "0"}).status_code, 200)
        # same token, same offset, same length: the guard sees a replay, even though the engine would answer 409
        r = self.c.put(f"/api/subidas/{u}", content=_blob(100), headers={**h, "X-Upload-Offset": "0"})
        self.assertEqual(r.status_code, 401)
        # the fingerprint is method + path + query + offset + length: Business still issues one token per part (docs §14)
        r = self.c.put(f"/api/subidas/{u}", content=_blob(100), headers={**h, "X-Upload-Offset": "100"})
        self.assertEqual(r.status_code, 200)
        r = self.c.put(f"/api/subidas/{u}", content=_blob(100), headers={**self.biz(), "X-Upload-Offset": "100"})   # fresh token, retry
        self.assertEqual(r.status_code, 409)                                # the guard let it in; the engine says where the file is
        self.assertEqual(r.json()["offset"], 200)

    def test_a_business_page_cannot_use_the_one_request_upload(self):
        r = self.c.post("/api/subir?formato=basica&nombre=a.mp4", content=_blob(20000), headers=self.biz())
        self.assertEqual((r.status_code, r.json()["error"]), (400, "usar_subidas"))
        r = self.c.post("/api/clips/subir?nombre=a.mp4", content=_blob(20000), headers=self.biz())
        self.assertEqual((r.status_code, r.json()["error"]), (400, "usar_subidas"))
        self.assertEqual(self.c.post("/api/subir?formato=basica&nombre=a.mp4", content=_blob(20000), headers=self.local).status_code, 200)

    def test_cors_allows_the_upload_methods_and_range(self):
        r = self.c.options("/api/subidas/" + "a" * 16, headers={"Origin": BUSINESS, "Access-Control-Request-Method": "PUT",
                           "Access-Control-Request-Headers": "authorization, x-upload-offset, content-type, range"})
        self.assertEqual(r.status_code, 204)
        self.assertIn("Range", r.headers["access-control-allow-headers"])
        self.assertIn("PUT", r.headers["access-control-allow-methods"])
        r = self.c.get("/api/version", headers={"Origin": BUSINESS})
        self.assertIn("Content-Range", r.headers["access-control-expose-headers"])


class Preview(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.c = TestClient(servidor.app, base_url=BASE)
        cls.c.__enter__()                      # one event-loop thread per class (a new one per request can stall on Windows)
        cls.addClassCleanup(cls.c.__exit__, None, None, None)
        cls.local = {"Authorization": "Bearer " + servidor.TOKEN}
        cls.key = Ed25519PrivateKey.generate()
        pub = cls.key.public_key().public_bytes(serialization.Encoding.Raw, serialization.PublicFormat.Raw)
        SH.CONFIG.write_text(json.dumps({"device_id": DEVICE, "business_public_keys": [{"kid": "k1", "ed25519_public": b64(pub)}]}),
                             encoding="utf-8")
        cls.data = _blob(5000)
        for tid, dueno in (("prevAAAAAA", "w-wsp-a"), ("prevLLLLLL", "local"), ("prevNNNNNN", "w-wsp-a")):
            (servidor.TRAB / tid).mkdir(exist_ok=True)
            servidor.escribir({"id": tid, "dueno": dueno, "nombre": tid, "creado": time.time(), "estado": "revisar",
                               "formato": "basica", "paso": 2, "pasos": servidor.PASOS})
        for tid in ("prevAAAAAA", "prevLLLLLL"):
            (servidor.TRAB / tid / "previa.mp4").write_bytes(cls.data)

    @classmethod
    def tearDownClass(cls):
        SH.CONFIG.unlink(missing_ok=True)

    def biz(self, wsp="wsp-a", **extra):
        return {"Origin": BUSINESS, "Authorization": "Bearer " + _mint(self.key, wsp), **extra}

    def test_preview_is_served_as_mp4(self):
        r = self.c.get("/api/trabajos/prevAAAAAA/previa", headers=self.biz())
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.headers["content-type"], "video/mp4")
        self.assertEqual(r.headers["accept-ranges"], "bytes")
        self.assertEqual(r.content, self.data)

    def test_preview_supports_range(self):
        r = self.c.get("/api/trabajos/prevAAAAAA/previa", headers=self.biz(Range="bytes=100-199"))
        self.assertEqual(r.status_code, 206)
        self.assertEqual(r.content, self.data[100:200])
        self.assertEqual(r.headers["content-range"], "bytes 100-199/5000")
        r = self.c.get("/api/trabajos/prevAAAAAA/previa", headers=self.biz(Range="bytes=4900-"))
        self.assertEqual((r.status_code, r.content), (206, self.data[4900:]))
        r = self.c.get("/api/trabajos/prevAAAAAA/previa", headers=self.biz(Range="bytes=9000-9999"))
        self.assertEqual(r.status_code, 416)

    def test_preview_is_scoped_to_its_owner(self):
        self.assertEqual(self.c.get("/api/trabajos/prevAAAAAA/previa", headers=self.biz("wsp-b")).status_code, 404)
        self.assertEqual(self.c.get("/api/trabajos/prevAAAAAA/previa", headers=self.local).status_code, 404)
        self.assertEqual(self.c.get("/api/trabajos/prevLLLLLL/previa", headers=self.biz()).status_code, 404)
        self.assertEqual(self.c.get("/api/trabajos/prevLLLLLL/previa", headers=self.local).status_code, 200)
        self.assertEqual(self.c.get("/api/trabajos/prevAAAAAA/previa").status_code, 401)

    def test_preview_not_ready_is_a_404_the_page_can_tell_apart(self):
        r = self.c.get("/api/trabajos/prevNNNNNN/previa", headers=self.biz())
        self.assertEqual((r.status_code, r.json()["error"]), (404, "previa_pendiente"))
        self.assertEqual(self.c.get("/api/trabajos/zzzzzzzz/previa", headers=self.biz()).json()["error"], "no")

    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "needs ffmpeg")
    def test_hacer_previa_makes_480p_h264_aac(self):
        d = servidor.TRAB / "prevREAL01"; d.mkdir(exist_ok=True)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "testsrc=size=1280x720:rate=25:duration=2",
                        "-f", "lavfi", "-i", "sine=frequency=440:duration=2", "-c:v", "libx264", "-c:a", "aac", "-shortest",
                        str(d / "crudo.mp4")], check=True)
        self.assertTrue(servidor.hacer_previa(d, str(d / "registro.txt")))
        info = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_name,width,height",
                                          "-of", "json", str(d / "previa.mp4")], capture_output=True, text=True).stdout)
        v = next(s for s in info["streams"] if s["codec_name"] == "h264")
        self.assertEqual((v["width"], v["height"]), (854, 480))
        self.assertTrue(any(s["codec_name"] == "aac" for s in info["streams"]))
        self.assertLess((d / "previa.mp4").stat().st_size, (d / "crudo.mp4").stat().st_size * 2)
        self.assertFalse((d / "previa.parcial.mp4").exists())
        # a vertical video: the short side is the width
        v2 = servidor.TRAB / "prevREAL02"; v2.mkdir(exist_ok=True)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "testsrc=size=1080x1920:rate=25:duration=1",
                        "-c:v", "libx264", str(v2 / "crudo.mp4")], check=True)
        self.assertTrue(servidor.hacer_previa(v2, str(v2 / "registro.txt")))
        info = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=width,height", "-of", "json",
                                          str(v2 / "previa.mp4")], capture_output=True, text=True).stdout)
        self.assertEqual((info["streams"][0]["width"], info["streams"][0]["height"]), (480, 854))

    def test_hacer_previa_never_raises(self):
        d = servidor.TRAB / "prevBAD001"; d.mkdir(exist_ok=True)
        (d / "crudo.mp4").write_bytes(b"not a video")
        self.assertFalse(servidor.hacer_previa(d, str(d / "registro.txt")))
        self.assertFalse((d / "previa.mp4").exists() or (d / "previa.parcial.mp4").exists())


class Progress(unittest.TestCase):
    def test_shape_and_bounds(self):
        keys = {"etapa", "paso", "de", "porcentaje", "mensaje"}
        casos = [({"estado": "en cola", "paso": 0, "posicion": 2}, 0, "lugar 2"),
                 ({"estado": "trabajando", "paso": 1, "aviso": "Escuchando"}, None, "Escuchando"),
                 ({"estado": "revisar", "paso": 2}, None, "revises"),
                 ({"estado": "trabajando", "paso": 4}, None, ""),
                 ({"estado": "listo", "paso": 5}, 100, ""),
                 ({"estado": "error", "paso": 3, "error": "x" * 900}, None, "x")]
        prev = -1
        for t, pct, msg in casos:
            p = servidor.progreso({**t, "pasos": servidor.PASOS})
            self.assertEqual(set(p), keys)
            self.assertLessEqual(len(p["mensaje"]), 300)
            self.assertIn(msg, p["mensaje"])
            self.assertTrue(0 <= p["porcentaje"] <= 100)
            if pct is not None:
                self.assertEqual(p["porcentaje"], pct)
            if t["estado"] in ("en cola", "trabajando", "revisar") and t["paso"] >= prev:
                prev = t["paso"]
        self.assertEqual(servidor.progreso({"estado": "trabajando", "paso": 1})["etapa"], "Escuchando el video")
        self.assertLess(servidor.progreso({"estado": "trabajando", "paso": 1})["porcentaje"],
                        servidor.progreso({"estado": "trabajando", "paso": 4})["porcentaje"])
        self.assertEqual(servidor.progreso({"estado": "trabajando", "paso": 99})["paso"], 5)       # a bad number never breaks the poll
        self.assertEqual(servidor.progreso({"estado": "x", "paso": None})["porcentaje"], 0)

    def test_the_job_answer_carries_progress_and_no_log(self):
        c = TestClient(servidor.app, base_url=BASE)
        self.addCleanup(c.__exit__, None, None, None); c.__enter__()
        (servidor.TRAB / "progAAAAAA").mkdir(exist_ok=True)
        servidor.escribir({"id": "progAAAAAA", "dueno": "local", "nombre": "p", "creado": time.time(), "estado": "trabajando",
                           "formato": "basica", "paso": 1, "pasos": servidor.PASOS, "detalle": "SECRET-LOG-TAIL", "tiempos": {"a": 1}})
        (servidor.TRAB / "progAAAAAA" / "registro.txt").write_text("LOG LINE\n" * 5000, encoding="utf-8")
        r = c.get("/api/trabajos/progAAAAAA", headers={"Authorization": "Bearer " + servidor.TOKEN})
        self.assertEqual(r.json()["progreso"]["etapa"], "Escuchando el video")
        self.assertLess(len(r.content), 2000)
        self.assertNotIn("SECRET-LOG-TAIL", r.text)
        lista = c.get("/api/trabajos", headers={"Authorization": "Bearer " + servidor.TOKEN}).json()
        self.assertTrue(all("progreso" in t for t in lista))


class WorkspaceThreading(unittest.TestCase):
    """AI calls carry the business of the job or request; a local job sends none"""
    @classmethod
    def setUpClass(cls):
        cls.key = Ed25519PrivateKey.generate()
        pub = cls.key.public_key().public_bytes(serialization.Encoding.Raw, serialization.PublicFormat.Raw)
        SH.CONFIG.write_text(json.dumps({"device_id": DEVICE, "business_public_keys": [{"kid": "k1", "ed25519_public": b64(pub)}]}),
                             encoding="utf-8")

    @classmethod
    def tearDownClass(cls):
        SH.CONFIG.unlink(missing_ok=True)

    def setUp(self):
        self.calls = []
        self._ask = ai_provider.ask
        ai_provider.ask = lambda kind, system, messages, max_tokens, images=None, workspace=None: (
            self.calls.append(workspace) or '{"descripcion": "d", "hashtags": "#a", "titulos": ["a", "b", "c"]}')
        self._proc = servidor._procesar

    def tearDown(self):
        ai_provider.ask = self._ask
        servidor._procesar = self._proc

    def _job(self, tid, **campos):
        (servidor.TRAB / tid).mkdir(exist_ok=True)
        servidor.escribir({"id": tid, "nombre": tid, "creado": time.time(), "estado": "en cola", "formato": "basica",
                           "paso": 0, "pasos": servidor.PASOS, **campos})

    def run_job(self, tid):
        servidor._procesar = lambda tid, t: formatos_ia.llm("s", "p", str(servidor.TRAB / tid / "registro.txt"), "")
        servidor.procesar(tid)

    def test_a_business_job_sends_its_workspace(self):
        self._job("wsAAAAAAA", dueno="w-wsp-a", wsp="wsp-a")
        self.run_job("wsAAAAAAA")
        self.assertEqual(self.calls, ["wsp-a"])

    def test_a_denied_file_does_not_show_its_path(self):
        self._job("wsPPPPPPP", dueno="local")
        cancelado = servidor.cancelado
        def denied(_d):
            raise PermissionError(13, "Permission denied", "/home/someone/private/file.mp4")
        servidor.cancelado = denied
        try:
            servidor.procesar("wsPPPPPPP")
        finally:
            servidor.cancelado = cancelado
        t = servidor.leer("wsPPPPPPP")
        self.assertEqual(t["estado"], "error")
        self.assertNotIn("/home/", t["error"])
        self.assertIn("private", t.get("detalle", ""))

    def test_a_local_job_sends_none(self):
        self._job("wsLLLLLLL", dueno="local")
        self.run_job("wsLLLLLLL")
        self.assertEqual(self.calls, [None])

    def test_an_older_job_without_wsp_falls_back_to_its_owner(self):
        self._job("wsOLDDDDD", dueno="w-wsp-z")
        self.run_job("wsOLDDDDD")
        self.assertEqual(self.calls, ["wsp-z"])

    def test_the_value_does_not_leak_to_the_next_job(self):
        self._job("wsAAAAAA2", dueno="w-wsp-a", wsp="wsp-a")
        self._job("wsLLLLLL2", dueno="local")
        self.run_job("wsAAAAAA2")
        self.run_job("wsLLLLLL2")
        self.assertEqual(self.calls, ["wsp-a", None])
        self.assertIsNone(formatos_ia.WORKSPACE.get())

    def test_a_request_from_a_business_page_sends_its_workspace(self):
        c = TestClient(servidor.app, base_url=BASE)
        self.addCleanup(c.__exit__, None, None, None); c.__enter__()
        d = servidor.TRAB / "wsTexto01"; d.mkdir(exist_ok=True)
        (d / "recepcion").mkdir(exist_ok=True)
        (d / "recepcion" / "frases.json").write_text(json.dumps([{"i": 0, "a": 0, "b": 1, "txt": "hola a todos los que miran", "estado": "QUEDA"}]),
                                                     encoding="utf-8")
        self._job("wsTexto01", dueno="w-wsp-a", wsp="wsp-a", estado="listo")
        r = c.post("/api/trabajos/wsTexto01/textos", json={"red": "instagram"},
                   headers={"Origin": BUSINESS, "Authorization": "Bearer " + _mint(self.key, "wsp-a")})
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(self.calls, ["wsp-a"])

    def test_the_vision_call_of_the_library_uses_the_owner(self):
        formatos_ia.llm_vision.__globals__["ai_provider"] = ai_provider
        from unittest import mock
        with mock.patch("recursos.imagen_b64", return_value="QUJD"):
            formatos_ia.llm_vision(["x.jpg"], "foto", dueno="w-wsp-q")
            formatos_ia.llm_vision(["x.jpg"], "foto", dueno="local")
        self.assertEqual(self.calls, ["wsp-q", None])

    def test_the_header_reaches_the_wire(self):
        seen = {}

        class Resp:
            def __enter__(self): return self
            def __exit__(self, *a): return False
            def read1(self, n): return b'{"text": "{}"}' if not seen.get("done") and not seen.update(done=True) else b""

        ai_provider.ask = self._ask
        orig = (ai_provider._pairing, ai_provider._OPENER)
        ai_provider._pairing = lambda: (BUSINESS + "/api/studio/local/ai", "std_x")
        ai_provider._OPENER = type("O", (), {"open": lambda s, req, timeout=None: (seen.update(h=dict(req.header_items())), Resp())[1]})()
        try:
            tok = formatos_ia.WORKSPACE.set("wsp-a")
            try:
                formatos_ia.llm("s", "p", os.path.join(HOME, "log.txt"), "")
            except Exception:
                pass
            formatos_ia.WORKSPACE.reset(tok)
        finally:
            ai_provider._pairing, ai_provider._OPENER = orig
        self.assertEqual(seen["h"].get("X-studio-workspace"), "wsp-a")


class ClipPhotoStyles(unittest.TestCase):
    """Clips from a long video with a style made only of the person's photos: each clip takes the whole library, and
    choosing such a style without enough photos is the same 400 as /api/subir"""
    @classmethod
    def setUpClass(cls):
        cls.c = TestClient(servidor.app, base_url=BASE)
        cls.c.__enter__()
        cls.addClassCleanup(cls.c.__exit__, None, None, None)
        cls.local = {"Authorization": "Bearer " + servidor.TOKEN}
        cls.estilo = next((e for e in formatos_ia.FOTOS_MINIMAS if e in servidor.FORMATOS), None)

    def setUp(self):
        if not self.estilo:
            self.skipTest("no photo style on this computer")
        self._para_editar = servidor.BIBLIO.para_editar
        self._a_vertical = servidor._cl.a_vertical
        self._cola = servidor.COLA.put
        self.fotos = []
        servidor.BIBLIO.para_editar = lambda h, album, sin_etiqueta=False: list(self.fotos)
        servidor.COLA.put = lambda tid: None
        self.antes = {d.name for d in servidor.TRAB.iterdir()}

    def tearDown(self):
        if self.estilo:
            servidor.BIBLIO.para_editar = self._para_editar
            servidor._cl.a_vertical = self._a_vertical
            servidor.COLA.put = self._cola
            for d in servidor.TRAB.iterdir():            # the jobs and clips this test made: the other tests list jobs
                if d.name not in self.antes:
                    shutil.rmtree(d, ignore_errors=True)

    def _clips_job(self, tid):
        d = servidor.TRAB / tid
        d.mkdir(exist_ok=True)
        (d / "crudo.mp4").write_bytes(b"x")
        (d / "momentos.json").write_text(json.dumps([{"i": 1, "a": 0.0, "b": 20.0, "titulo": "Uno", "gancho": "Hola"}]),
                                         encoding="utf-8")
        servidor.escribir({"id": tid, "tipo": "clips", "dueno": "local", "alumno": "x", "nombre": tid, "estado": "elegir",
                           "fase": "elegir", "paso": 3, "creado": "2026-12-26T10:00:00"})

    def test_choosing_a_photo_style_without_photos_is_the_usual_400(self):
        self._clips_job("clFOTOS01")
        r = self.c.post("/api/clips/clFOTOS01/elegir", json={"clips": [1], "formato": self.estilo}, headers=self.local)
        self.assertEqual(r.status_code, 400)
        self.assertEqual(r.json()["error"], formatos_ia.faltan_fotos_msg(self.estilo))
        self.assertEqual(servidor.leer("clFOTOS01")["estado"], "elegir")

    def test_each_clip_takes_the_whole_library(self):
        self._clips_job("clFOTOS02")
        self.fotos = [{"id": f"f{i}", "tipo": "foto", "etiqueta": "", "ruta": "x.jpg"} for i in range(6)]
        r = self.c.post("/api/clips/clFOTOS02/elegir", json={"clips": [1], "formato": self.estilo}, headers=self.local)
        self.assertEqual(r.status_code, 200, r.text)

        def vertical(video, a, b, salida, log):
            salida.write_bytes(b"clip")
            return "centrado"
        servidor._cl.a_vertical = vertical
        servidor._cl.procesar("clFOTOS02")
        t = servidor.leer("clFOTOS02")
        self.assertEqual(t["estado"], "listo", t.get("error"))
        hijo = servidor.leer(t["hijos"][0])
        self.assertEqual((hijo["formato"], hijo["recursos"]), (self.estilo, "*"))


class Timeouts(unittest.TestCase):
    def test_a_step_past_its_time_limit_is_killed(self):
        d = servidor.TRAB / "timeout01"; d.mkdir(exist_ok=True)
        t0 = time.time()
        with self.assertRaises(servidor.TiempoAgotado):
            servidor.correr([sys.executable, "-c", "import time; time.sleep(60)"], str(d), str(d / "registro.txt"), timeout=1)
        self.assertLess(time.time() - t0, 15)
        import jobprocs
        self.assertNotIn("timeout01", jobprocs._PROCS)

    def test_the_preview_gets_a_wall_clock_limit_that_scales_with_the_duration(self):
        d = servidor.TRAB / "timeout02"; d.mkdir(exist_ok=True)
        (d / "crudo.mp4").write_bytes(b"x")
        seen = {}
        orig = (servidor.correr, servidor.duracion)
        servidor.correr = lambda cmd, cwd, log, timeout=None: seen.update(t=timeout, cmd=cmd) or (_ for _ in ()).throw(RuntimeError("stop"))
        try:
            servidor.duracion = lambda f: 100
            servidor.hacer_previa(d, str(d / "registro.txt"))
            self.assertEqual(seen["t"], 600)
            servidor.duracion = lambda f: 7200
            servidor.hacer_previa(d, str(d / "registro.txt"))
            self.assertEqual(seen["t"], 14400)
        finally:
            servidor.correr, servidor.duracion = orig
        i = seen["cmd"].index("-i")
        self.assertEqual(seen["cmd"][i - 2:i], ["-protocol_whitelist", "file"])


class Whitelist(unittest.TestCase):
    def test_every_ffmpeg_input_of_the_engine_allows_only_the_file_protocol(self):
        import re
        root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        bad = []
        for rel in ("servidor.py", "recursos.py", "clips_largos.py", "formatos_ia.py", "cambios_audio.py", "subidas.py",
                    os.path.join("opt", "creativos", "edicion", "recepcion.py")):
            for n, ln in enumerate(open(os.path.join(root, rel), encoding="utf-8"), 1):
                if re.search(r'"ff(mpeg|probe)",', ln) and ('"-i"' in ln or '"ffprobe"' in ln) and "lavfi" not in ln and "concat" not in ln:
                    if "protocol_whitelist" not in ln:
                        bad.append(f"{rel}:{n}")
        self.assertEqual(bad, [])


class Chequeo(unittest.TestCase):
    def test_paired_check_uses_the_trusted_business_address(self):
        src = open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "opt", "estudio-ia", "paquete", "chequeo.py"),
                   encoding="utf-8").read()
        self.assertIn('origenes.trusted_business(cfg) and cfg["device_token"]', src)
        self.assertNotIn('if cfg["business_url"] and cfg["device_token"]', src)


if __name__ == "__main__":
    unittest.main()

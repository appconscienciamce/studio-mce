"""engine_bridge: the editor runs studio-engine jobs as a subprocess with the engine's own event contract.

A fake engine (a small Python script) stands in for the real one, so these tests need no models and no network."""
import json
import os
import sys
import tempfile
import textwrap
import unittest
from pathlib import Path
from unittest import mock

HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE))
os.environ.setdefault("STUDIO_HOME", tempfile.mkdtemp(prefix="studio-test-"))
import engine_bridge as EB  # noqa: E402

FAKE = textwrap.dedent('''
    import json, os, sys
    args = sys.argv[1:]
    if args[:1] == ["doctor"]:
        print(json.dumps({"ready": True, "transcription": {"ready": True, "modelInstalled": True},
                          "gaze": {"ready": True, "modelInstalled": True}}))
        sys.exit(0)
    job = json.load(open(args[args.index("--job") + 1]))
    wd = args[args.index("--workdir") + 1]
    assert "--local-inputs" in args
    assert os.environ["STUDIO_ENGINE_ASSET_DOWNLOADS"] == "0"
    seen = sorted(os.listdir(os.path.join(wd, "in")))
    out = os.path.join(wd, "out"); os.makedirs(out, exist_ok=True)
    mode = os.environ.get("FAKE_MODE", "ok")
    print(json.dumps({"type": "progress", "percent": 50, "stage": "working"}))
    if mode == "fail":
        print(json.dumps({"type": "error", "code": "decode_failed", "message": "audio could not be decoded"}))
        sys.exit(3)
    if job["kind"] == "transcribe_local":
        t = {"words": [{"text": "Hoy", "startMs": 100, "endMs": 400, "confidence": 0.91},
                       {"text": "arranco.", "startMs": 450, "endMs": 900, "confidence": None}]}
        json.dump(t, open(os.path.join(out, "transcript.json"), "w"))
        name = "transcript.json"
    else:
        assert job["params"] == {"gazeDetection": True}, job["params"]
        e = {"decisions": [{"phraseId": "p1", "startMs": 100, "endMs": 900, "verdict": "review", "reason": "gaze_off_script"},
                           {"phraseId": "p2", "startMs": 1000, "endMs": 2000, "verdict": "review", "reason": "retake"}]}
        json.dump(e, open(os.path.join(out, "edl.json"), "w"))
        name = "edl.json"
    print(json.dumps({"type": "result", "inputs": seen, "outputs": [{"name": name}]}))
''')


class Bridge(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="bridge-"))
        fake = self.tmp / "fake_engine.py"
        fake.write_text(FAKE, encoding="utf-8")
        self.patches = [mock.patch.object(EB, "command", return_value=[sys.executable, str(fake)]),
                        mock.patch.object(EB, "WORK_ROOT", self.tmp / "work"),
                        mock.patch.dict(EB._DOCTOR, {"at": 0.0, "report": None})]
        for p in self.patches:
            p.start()
        self.crudo = self.tmp / "crudo.mov"
        self.crudo.write_bytes(b"\x00" * 2048)
        self.log = self.tmp / "registro.txt"
        self.rec = self.tmp / "recepcion"
        self.rec.mkdir()

    def tearDown(self):
        for p in self.patches:
            p.stop()

    def test_listen_writes_the_editor_words_and_gaze_spans(self):
        r = EB.listen(self.crudo, self.rec, self.log, "job1")
        self.assertEqual(r, {"gaze": True})
        words = json.loads((self.rec / "palabras.json").read_text(encoding="utf-8"))
        self.assertEqual(words, [{"w": "Hoy", "a": 0.1, "b": 0.4, "s": 0.91}, {"w": "arranco.", "a": 0.45, "b": 0.9, "s": 0}])
        # only the gaze review spans, never other review reasons
        self.assertEqual(json.loads((self.rec / "mirada.json").read_text(encoding="utf-8")), [[0.1, 0.9]])
        self.assertTrue(self.crudo.exists() and self.crudo.stat().st_size == 2048)   # the person's file stays
        self.assertEqual(list((self.tmp / "work").iterdir()), [])                     # every workdir is removed
        self.assertIn("working 50%", self.log.read_text(encoding="utf-8"))

    def test_engine_error_is_reported_and_cleaned(self):
        with mock.patch.dict(os.environ, {"FAKE_MODE": "fail"}):
            with self.assertRaises(EB.EngineFailed) as cm:
                EB.listen(self.crudo, self.rec, self.log, "job2")
        self.assertEqual(cm.exception.code, "decode_failed")
        self.assertFalse((self.rec / "palabras.json").exists())
        self.assertEqual(list((self.tmp / "work").iterdir()), [])

    def test_not_installed_is_unavailable(self):
        with mock.patch.object(EB, "command", return_value=None):
            EB._DOCTOR.update(at=0.0, report=None)
            with self.assertRaises(EB.EngineUnavailable):
                EB.listen(self.crudo, self.rec, self.log, "job3")

    def test_jobs_never_download_and_run_in_local_mode(self):
        with mock.patch.object(EB, "_info", return_value={"ml": True}):
            env = EB._env()
        self.assertEqual(env["STUDIO_ENGINE_ASSET_DOWNLOADS"], "0")
        self.assertEqual(env["STUDIO_ENGINE_MODE"], "local")
        self.assertEqual(env["STUDIO_ENGINE_DATA_DIR"], str(EB.ENGINE_DATA))
        with mock.patch.object(EB, "_info", return_value={"ml": False}):
            self.assertEqual(EB._env()["STUDIO_ENGINE_GAZE_DETECTION"], "0")


class Recepcion(unittest.TestCase):
    def test_gaze_marks_but_never_drops(self):
        src = (HERE / "opt" / "creativos" / "edicion" / "recepcion.py").read_text(encoding="utf-8")
        block = src[src.index("mirada.json"):]
        block = block[block.index("if os.path.exists(_mir)"):block.index("aj = os.path.join")]
        self.assertNotIn('"RETOMA"', block)
        self.assertNotIn('"REVISAR"', block)      # the phrase stays QUEDA (ticked): a person decides
        self.assertIn('f["mirada"] = True', block)

    def test_no_whisperx_left_in_the_cut(self):
        src = (HERE / "opt" / "creativos" / "edicion" / "recepcion.py").read_text(encoding="utf-8")
        self.assertNotIn("import whisperx", src)
        self.assertIn("vad_filter=True", src)


if __name__ == "__main__":
    unittest.main()

"""Pinned downloads that are not Python packages: the HyperFrames browser and the Hugging Face voice models.

The browser must match the sha256 written for its platform before it is used, and the check fails closed."""
import hashlib
import os
import re
import sys
import tempfile
import unittest
from unittest import mock

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "opt", "estudio-ia", "paquete"))
import pins  # noqa: E402
import animados  # noqa: E402

SHA = re.compile(r"^[0-9a-f]{64}$")


class BrowserPin(unittest.TestCase):
    def _file(self, data, version=pins.CHROME_HS_VER):
        d = os.path.join(tempfile.mkdtemp(), f"linux-{version}")
        os.makedirs(d)
        p = os.path.join(d, "chrome-headless-shell")
        with open(p, "wb") as f:
            f.write(data)
        return p

    def test_every_supported_platform_has_a_sha(self):
        self.assertEqual(set(pins.CHROME_HS), {("Linux", "x86_64"), ("Darwin", "arm64"), ("Darwin", "x86_64"), ("Windows", "AMD64")})
        for sha in pins.CHROME_HS.values():
            self.assertRegex(sha, SHA)

    def test_the_right_file_passes(self):
        p = self._file(b"browser")
        want = hashlib.sha256(b"browser").hexdigest()
        with mock.patch.dict(animados.CHROME_HS, {("Linux", "x86_64"): want}), \
             mock.patch.object(animados.platform, "system", return_value="Linux"), \
             mock.patch.object(animados.platform, "machine", return_value="x86_64"):
            self.assertEqual(animados.comprobar_navegador(p), want)

    def test_another_file_fails_closed(self):
        p = self._file(b"something else")
        with mock.patch.object(animados.platform, "system", return_value="Linux"), \
             mock.patch.object(animados.platform, "machine", return_value="x86_64"):
            with self.assertRaises(SystemExit) as e:
                animados.comprobar_navegador(p)
        self.assertIn("no coincide", str(e.exception))

    def test_another_version_fails_closed(self):
        p = self._file(b"browser", version="151.0.0.1")
        with mock.patch.dict(animados.CHROME_HS, {("Linux", "x86_64"): hashlib.sha256(b"browser").hexdigest()}), \
             mock.patch.object(animados.platform, "system", return_value="Linux"), \
             mock.patch.object(animados.platform, "machine", return_value="x86_64"):
            with self.assertRaises(SystemExit):
                animados.comprobar_navegador(p)

    def test_a_platform_without_a_pin_fails_closed(self):
        with mock.patch.object(animados.platform, "system", return_value="Linux"), \
             mock.patch.object(animados.platform, "machine", return_value="aarch64"):
            with self.assertRaises(SystemExit) as e:
                animados.comprobar_navegador(self._file(b"x"))
        self.assertIn("no hay navegador fijado", str(e.exception))

    def test_verify_refuses_a_state_that_is_not_the_pin(self):
        p = self._file(b"x")
        state = {"browser": p, "sha256": hashlib.sha256(b"x").hexdigest()}
        with mock.patch.object(animados.SH, "hyperframes_state", return_value=state), \
             mock.patch.object(animados.platform, "system", return_value="Linux"), \
             mock.patch.object(animados.platform, "machine", return_value="x86_64"):
            with self.assertRaises(SystemExit):
                animados.verificar()


class VoiceModelPins(unittest.TestCase):
    def test_each_model_has_a_commit_and_a_sha_per_file(self):
        self.assertTrue(pins.MODELOS_HF)
        for repo, rev, files in pins.MODELOS_HF:
            self.assertRegex(rev, r"^[0-9a-f]{40}$", repo)
            self.assertEqual(set(files), {"config.json", "model.bin", "tokenizer.json", "vocabulary.txt"}, repo)
            for name, sha in files.items():
                self.assertRegex(sha, SHA, f"{repo}/{name}")

    def test_the_installer_checks_every_file(self):
        src = open(os.path.join(HERE, "opt", "estudio-ia", "paquete", "instalar.py"), encoding="utf-8").read()
        self.assertIn("allow_patterns=sorted(want)", src)
        self.assertIn("no coincide con su sha256", src)


if __name__ == "__main__":
    unittest.main()

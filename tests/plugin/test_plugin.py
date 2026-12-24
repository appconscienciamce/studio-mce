"""Static checks for the Studio MCE Claude Code plugin. Standard library only; no network.

Run: python -m unittest discover -s tests/plugin -v
Schema fields come from https://code.claude.com/docs/en/plugins/manifest-reference.md and
https://code.claude.com/docs/en/plugins/create-marketplace.md
"""
import importlib.util
import io
import json
import re
import sys
import tarfile
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
PLUGIN = REPO / "plugin" / "studio-mce"
MARKET = REPO / ".claude-plugin" / "marketplace.json"


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


setup = load("studio_setup", PLUGIN / "scripts" / "studio_setup.py")
build = load("build_engine_archive", REPO / "tools" / "build-engine-archive.py")

PLUGIN_FIELDS = {"$schema", "name", "displayName", "version", "description", "author", "homepage", "repository",
                 "license", "keywords", "metadata", "icon", "documentationUrl", "supportUrl", "privacyPolicyUrl",
                 "termsOfServiceUrl", "defaultEnabled", "engines", "dependencies", "network", "userConfig", "types",
                 "channels", "skills", "commands", "agents", "hooks", "mcpServers", "lspServers", "outputStyles",
                 "workflows", "experimental"}
RESERVED_PREFIXES = ("claude-", "anthropic-", "anthropics-", "cc-plugin-")


class Manifests(unittest.TestCase):
    def setUp(self):
        self.plugin = json.loads((PLUGIN / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))
        self.market = json.loads(MARKET.read_text(encoding="utf-8"))

    def test_plugin_json(self):
        p = self.plugin
        self.assertEqual(p["name"], "studio-mce")
        self.assertRegex(p["name"], r"^[a-z0-9]+(-[a-z0-9]+)*$")
        self.assertFalse(p["name"].startswith(RESERVED_PREFIXES))
        self.assertEqual(p["version"], "0.1.0")
        self.assertTrue(p["description"])
        self.assertEqual(set(p) - PLUGIN_FIELDS, set(), "unknown top-level fields")
        self.assertIn("name", p["author"])
        self.assertNotIn("email", p["author"], "no personal emails")
        self.assertNotRegex(json.dumps(p), r"[\w.+-]+@[\w-]+\.[\w.]+")
        self.assertTrue(p["homepage"].startswith("https://"))

    def test_marketplace_json(self):
        m = self.market
        self.assertEqual(set(m) - {"$schema", "name", "description", "owner", "plugins", "metadata", "version"}, set())
        self.assertRegex(m["name"], r"^[a-z0-9]+(-[a-z0-9]+)*$")
        self.assertFalse(m["name"].startswith(RESERVED_PREFIXES))
        self.assertIn("name", m["owner"])
        self.assertEqual(len(m["plugins"]), 1)
        e = m["plugins"][0]
        self.assertEqual(e["name"], self.plugin["name"], "entry name must equal the manifest name")
        self.assertTrue(e["source"].startswith("./") and ".." not in e["source"])
        self.assertTrue((REPO / e["source"] / ".claude-plugin" / "plugin.json").is_file())

    def test_layout(self):
        self.assertTrue((PLUGIN / "skills" / "studio-mce" / "SKILL.md").is_file())
        cmds = sorted(p.stem for p in (PLUGIN / "commands").glob("*.md"))
        self.assertEqual(cmds, sorted(["instalar", "emparejar", "estado", "iniciar", "detener", "actualizar", "desinstalar"]))
        self.assertFalse((PLUGIN / "hooks").exists(), "no hooks: nothing may run without a permission prompt")
        self.assertFalse((PLUGIN / ".mcp.json").exists())
        self.assertFalse((PLUGIN / "bin").exists())
        for c in (PLUGIN / "commands").glob("*.md"):
            self.assertTrue(c.read_text(encoding="utf-8").startswith("---\ndescription:"), c.name)


class Pin(unittest.TestCase):
    def pin(self, **kw):
        base = {"repo": "appconscienciamce/studio-mce", "tag": "engine-v1.0.0",
                "asset": "studio-engine-v1.0.0.tar.gz", "sha256": "a" * 64}
        base.update(kw)
        d = tempfile.mkdtemp()
        f = Path(d) / "pin.json"
        f.write_text(json.dumps(base))
        return f

    def test_shipped_pin_fails_closed(self):
        with self.assertRaises(SystemExit):
            setup.load_pin(PLUGIN / "engine-pin.json")

    def test_valid_pin(self):
        self.assertEqual(setup.load_pin(self.pin())["tag"], "engine-v1.0.0")

    def test_bad_pins_refused(self):
        for kw in ({"tag": "main"}, {"tag": "engine-v1.0"}, {"sha256": "abc"}, {"sha256": "A" * 64},
                   {"sha256": "PENDING-RELEASE"}, {"asset": "evil.tar.gz"}, {"repo": "not a repo"},
                   {"repo": "../x"}):
            with self.subTest(kw=kw), self.assertRaises(SystemExit):
                setup.load_pin(self.pin(**kw))

    def test_unsafe_archive_members_refused(self):
        root = Path(tempfile.mkdtemp())
        for name in ("../evil", "/etc/x", "a/../../b", "C:/x"):
            ti = tarfile.TarInfo(name)
            self.assertFalse(setup._safe_member(ti, root), name)
        link = tarfile.TarInfo("ok")
        link.type = tarfile.SYMTYPE
        self.assertFalse(setup._safe_member(link, root))
        self.assertTrue(setup._safe_member(tarfile.TarInfo("editor-mce-actual/servidor.py"), root))


class Fetch(unittest.TestCase):
    """Download is faked: checks that the hash is verified BEFORE anything is extracted."""

    def run_fetch(self, payload, sha):
        import os
        from unittest import mock
        home = tempfile.mkdtemp()
        pin = {"repo": "appconscienciamce/studio-mce", "tag": "engine-v1.0.0",
               "asset": "studio-engine-v1.0.0.tar.gz", "sha256": sha}

        class Resp(io.BytesIO):
            def __enter__(self):
                return self

            def __exit__(self, *a):
                return False

        class Opener:
            def open(self, req, timeout=0):
                return Resp(payload)

        with mock.patch.dict(os.environ, {"STUDIO_HOME": home}), mock.patch.object(setup, "load_pin", lambda: pin), \
                mock.patch.object(setup.urllib.request, "build_opener", lambda *a: Opener()):
            try:
                setup.cmd_fetch([])
                code = 0
            except SystemExit as e:
                code = e.code
        return code, Path(home)

    def archive(self):
        buf = io.BytesIO()
        with tarfile.open(fileobj=buf, mode="w:gz") as tf:
            data = b"print(1)"
            ti = tarfile.TarInfo("editor-mce-actual/servidor.py")
            ti.size = len(data)
            tf.addfile(ti, io.BytesIO(data))
        return buf.getvalue()

    def test_hash_mismatch_extracts_nothing(self):
        code, home = self.run_fetch(self.archive(), "b" * 64)
        self.assertEqual(code, 3)
        self.assertFalse(any((home / "descargas").rglob("servidor.py")) if (home / "descargas").exists() else False)

    def test_good_hash_extracts(self):
        import hashlib
        data = self.archive()
        code, home = self.run_fetch(data, hashlib.sha256(data).hexdigest())
        self.assertEqual(code, 0)
        self.assertTrue((home / "descargas" / "engine-v1.0.0" / "engine" / "editor-mce-actual" / "servidor.py").is_file())


class Archive(unittest.TestCase):
    def test_excludes_forbidden_and_uninstalled(self):
        names = {p.as_posix() for p in build.collect()}
        self.assertIn("servidor.py", names)
        self.assertIn("opt/estudio-ia/paquete/instalar.py", names)
        self.assertIn("requisitos/lock-cpu.txt", names)
        for n in names:
            parts = n.split("/")
            for bad in ("capcut", "tests", "docs", "docs-para-lauri", "simulador", "descargador-mce", "__pycache__"):
                self.assertNotIn(bad, parts, n)
            self.assertFalse(n.endswith((".bak", ".pyc")), n)

    def test_excluded_helper(self):
        for parts in (("capcut", "x.py"), ("a", "tests", "t.py"), ("docs-para-lauri", "a"), ("simulador",),
                      ("descargador-mce", "x"), ("a.bak",), (".env",)):
            self.assertTrue(build.excluded(parts), parts)
        self.assertFalse(build.excluded(("opt", "creativos", "transcribir.py")))

    def test_deterministic(self):
        with tempfile.TemporaryDirectory() as a, tempfile.TemporaryDirectory() as b:
            p1, h1, _ = build.build("engine-v0.0.1", a)
            p2, h2, _ = build.build("engine-v0.0.1", b)
            self.assertEqual(h1, h2)
            self.assertEqual(p1.name, "studio-engine-v0.0.1.tar.gz")
            with tarfile.open(p1) as tf:
                self.assertTrue(all(m.name.startswith("editor-mce-actual") for m in tf.getmembers()))
                self.assertTrue(all(m.uid == 0 and m.mtime == 0 for m in tf.getmembers()))

    def test_rejects_bad_tag(self):
        with self.assertRaises(SystemExit):
            build.build("v1.0.0", tempfile.mkdtemp())


class SkillText(unittest.TestCase):
    def setUp(self):
        self.text = (PLUGIN / "skills" / "studio-mce" / "SKILL.md").read_text(encoding="utf-8")
        m = re.match(r"^---\n(.*?)\n---\n", self.text, re.S)
        self.assertIsNotNone(m, "frontmatter")
        self.front = m.group(1)

    def test_frontmatter(self):
        self.assertIn("name: studio-mce", self.front)
        self.assertRegex(self.front, r"description: .{40,}")

    def test_safety_rules_present(self):
        t = self.text.lower()
        for needle in ("nunca corras nada como administrador", "sudo", "nunca desactives el antivirus",
                       "nunca pegues, leas, imprimas ni pidas el token", "curl | sh", "ramas sin fijar",
                       "si un hash no coincide", "pending-release", "--custom-business",
                       "python 3.12", "10 gb", "127.0.0.1:8800/api/version", "safari", "red local",
                       "smartscreen", "revoque esta compu", "pruebas internas"):
            self.assertIn(needle, t, needle)

    def test_flows_present(self):
        for h in ("## Instalar", "## Iniciar", "## Emparejar", "## Estado", "## Detener", "## Actualizar", "## Desinstalar"):
            self.assertIn(h, self.text)
        self.assertIn("emparejar.py", self.text)
        self.assertIn("--solo-revisar", self.text)
        self.assertIn("unpair", self.text)

    def test_no_secrets_or_emails_anywhere(self):
        for f in list(PLUGIN.rglob("*")) + [MARKET]:
            if f.is_file():
                s = f.read_text(encoding="utf-8", errors="ignore")
                self.assertNotRegex(s, r"[\w.+-]+@[\w-]+\.[a-z]{2,}", f.name)
                self.assertNotRegex(s, r"(?i)(sk-[a-z0-9]{20,}|ghp_[A-Za-z0-9]{20,}|eyJ[A-Za-z0-9_-]{20,})", f.name)

    def test_script_never_touches_token(self):
        src = (PLUGIN / "scripts" / "studio_setup.py").read_text(encoding="utf-8")
        self.assertNotIn("device_token", src.replace("never reads, prints or sends the device token", ""))
        self.assertNotIn("local_token", src)
        self.assertIn('startswith(("/"', src)


if __name__ == "__main__":
    unittest.main()

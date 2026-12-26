"""D2: nothing the editor or the engine runs may point at one machine's folders or at an unpinned place on the internet.

Fails on: an absolute path of some computer (/opt/..., /root, /home/<user>, /Users/<user>, C:\\Users\\...), and any
http(s) address that is not a local origin, the Business origin, an XML namespace, or a download whose sha256 is
written in the same file."""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REPO = ROOT.parent.parent
ENGINE = REPO / "engine"

CODE = {".py", ".sh", ".ps1", ".js", ".mjs", ".html", ".css", ".json", ".toml", ".cmd"}
SKIP_DIRS = {"tests", "docs", "node_modules", "__pycache__", "capcut",      # capcut: out of scope, never installed
             "LICENSES", "vendor"}                                          # vendor: third-party files kept byte for byte
SKIP_FILES = {"package-lock.json"}                                         # npm's own registry URLs, with integrity hashes

ABSOLUTE = re.compile(r"(?<![\w$}./-])(/opt/|/root/|/srv/|/home/[a-z]|/Users/[A-Za-z]|[A-Z]:\\\\?Users\\\\?)")
# The engine container's own layout (Dockerfile and the container-mode defaults) is part of the image, not a machine.
ALLOWED_ABSOLUTE = {("engine/studio_engine/config.py", "/opt/studio/models"), ("engine/studio_engine/config.py", "/opt/studio/fonts")}

URL = re.compile(r"https?://[^\s\"'`)<>\]]+")
LOCAL = re.compile(r"^https?://(localhost|127\.0\.0\.1|\[::1\]|\{BIND\})([:/{]|$)")
NAMESPACES = ("http://www.w3.org/", "https://json-schema.org/")      # identifiers, never fetched
BUSINESS = ("https://business.conscienciamce.com",)
# Hosts from which an installer or the engine downloads, always with the sha256 next to it.
PINNED_HOSTS = ("github.com", "nodejs.org", "pypi.org", "huggingface.co", "storage.googleapis.com",
                "ffmpeg.martin-riedl.de", "raw.githubusercontent.com")
# Pages only named in a comment or a licence header (never fetched).
INFO = ("https://ai.google.dev/", "https://www.gyan.dev/", "https://ffmpeg.martin-riedl.de/\"", "https://gsap.com")
SHA = re.compile(r"\b[0-9a-f]{64}\b")


def files():
    for top in (ROOT, ENGINE / "studio_engine", ENGINE / "install"):
        for p in top.rglob("*"):
            if p.is_file() and p.suffix in CODE and p.name not in SKIP_FILES and not (set(p.relative_to(top).parts) & SKIP_DIRS):
                yield p


def rel(p):
    return p.relative_to(REPO).as_posix()


class OutsideRefs(unittest.TestCase):
    def test_no_absolute_machine_path(self):
        bad = []
        for p in files():
            for n, ln in enumerate(p.read_text(encoding="utf-8", errors="ignore").splitlines(), 1):
                for m in ABSOLUTE.finditer(ln):
                    rest = ln[m.start():m.start() + 40]
                    if any(rel(p) == f and rest.startswith(a) for f, a in ALLOWED_ABSOLUTE):
                        continue
                    bad.append(f"{rel(p)}:{n}: {ln.strip()[:120]}")
        self.assertEqual(bad, [])

    def test_every_url_is_local_or_pinned(self):
        bad = []
        for p in files():
            text = p.read_text(encoding="utf-8", errors="ignore")
            pinned_here = bool(SHA.search(text)) or "--require-hashes" in text
            for n, ln in enumerate(text.splitlines(), 1):
                for u in URL.findall(ln):
                    if LOCAL.match(u) or u.startswith(NAMESPACES + BUSINESS) or any(u.startswith(i.rstrip('"')) for i in INFO):
                        continue
                    host = re.sub(r"^https?://", "", u).split("/")[0]
                    if host.startswith("[a-z") or host.startswith("..."):      # a regex or a placeholder, not an address
                        continue
                    if host in PINNED_HOSTS and pinned_here:
                        continue
                    bad.append(f"{rel(p)}:{n}: {u}")
        self.assertEqual(bad, [])

    def test_the_guard_catches_what_it_should(self):
        self.assertTrue(ABSOLUTE.search('x = "/opt/creativos/edicion"'))
        self.assertTrue(ABSOLUTE.search(r'p = "C:\\Users\\alguien\\x"'))
        self.assertFalse(ABSOLUTE.search('"$SRC/opt/estudio-ia/paquete"'))
        self.assertFalse(LOCAL.match("https://cdn.example.com/x.js"))


if __name__ == "__main__":
    unittest.main()

"""D2: nothing the editor or the engine runs may point at one machine's folders or at an unpinned place on the internet.

Fails on:
- an absolute path of some computer (/opt/..., /root, /home/<user>, /Users/<user>, C:\\Users\\...) in what is installed;
- any http(s) address that is not a local origin, the Business origin or an XML namespace, unless it is a download
  bound to ITS OWN sha256: a 64-character hash a few lines from the address, or (for an address built from variables)
  the check named in DOWNLOADS right after it, against a variable this file binds to a pinned value. A hash somewhere
  else in the same file does not count.

What else is read and why:
- tests/: only reserved hosts (example.com, .example, .test, .invalid) or local ones; nothing there is ever fetched,
  and a real domain in a test could become one. Absolute paths there are fixtures for the guards themselves.
- docs/: no machine paths, and a download host only in a command that checks hashes (--require-hashes or
  --generate-hashes) or next to its sha256.
- capcut/: not read. It is out of scope, never installed and left out of the release archive
  (tools/build-engine-archive.py, EXCLUDE_NAMES); its sample draft keeps the paths it was recorded with.
"""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REPO = ROOT.parent.parent
ENGINE = REPO / "engine"

CODE = {".py", ".sh", ".ps1", ".js", ".mjs", ".html", ".css", ".json", ".toml", ".cmd"}
SKIP_DIRS = {"tests", "docs", "node_modules", "__pycache__", "capcut",      # read by their own rules below (capcut: never)
             "LICENSES", "vendor"}                                          # vendor: third-party files kept byte for byte
SKIP_FILES = {"package-lock.json"}                                         # npm's own registry URLs, with integrity hashes

ABSOLUTE = re.compile(r"(?<![\w$}./-])(/opt/|/root/|/srv/|/home/[a-z]|/Users/[A-Za-z]|[A-Z]:\\\\?Users\\\\?)")
# The engine container's own layout (Dockerfile and the container-mode defaults) is part of the image, not a machine.
ALLOWED_ABSOLUTE = {("engine/studio_engine/config.py", "/opt/studio/models"), ("engine/studio_engine/config.py", "/opt/studio/fonts")}

URL = re.compile(r"https?://[^\s\"'`)<>\]]+")
LOCAL = re.compile(r"^https?://(localhost|127\.0\.0\.1|\[::1\]|\{BIND\})([:/{]|$)")
NAMESPACES = ("http://www.w3.org/", "https://json-schema.org/")      # identifiers, never fetched
BUSINESS = ("https://business.conscienciamce.com",)
# Pages only named in a comment or a licence header (never fetched).
INFO = ("https://ai.google.dev/", "https://www.gyan.dev/", "https://gsap.com")
SHA = re.compile(r"\b[0-9a-f]{64}\b")
NEAR = 3          # lines on each side of an address where its own sha256 has to be

# Addresses built from variables: (file, start of the address) -> (the check that must follow within NEAR lines,
# the binding of the hash that check uses). A binding is a regex over the same file (or pins.py) whose matches must
# all be a 64-character hash, or the placeholder PENDING-RELEASE when the file also refuses anything that is not one.
_SH_REFUSE = "grep -Eq '^[0-9a-f]{64}$'"
_PS_REFUSE = "-notmatch '^[0-9a-f]{64}$'"
DOWNLOADS = {
    ("entrega/editor-mce-actual/install/install.sh", "https://github.com/$RELEASE_REPO/releases/download/"):
        (r'= "\$RELEASE_SHA256" \]', r'^RELEASE_SHA256="([^"]*)"'),
    ("entrega/editor-mce-actual/install/install.sh", "https://github.com/astral-sh/uv/releases/download/"):
        (r'= "\$UV_SHA" \]', r'UV_SHA="([^"]*)"'),
    ("entrega/editor-mce-actual/install/install.sh", "https://nodejs.org/dist/"):
        (r'= "\$NODE_SHA" \]', r'NODE_SHA="([^"]*)"'),
    ("entrega/editor-mce-actual/install/install.ps1", "https://github.com/$ReleaseRepo/releases/download/"):
        (r"-ne \$ReleaseSha256\)", r"^\$ReleaseSha256 = '([^']*)'"),
    ("entrega/editor-mce-actual/install/install.ps1", "https://github.com/astral-sh/uv/releases/download/"):
        (r"-ne \$UvSha\)", r"\$UvSha = '([^']*)'"),
    ("entrega/editor-mce-actual/install/install.ps1", "https://nodejs.org/dist/"):
        (r"-ne \$NodeSha\)", r"\$NodeSha = '([^']*)'"),
    ("engine/install/install.sh", "https://github.com/astral-sh/uv/releases/download/"):
        (r'= "\$UV_SHA" \]', r'UV_SHA="([^"]*)"'),
    ("engine/install/install.sh", "https://github.com/$REPO/archive/refs/tags/"):
        (r'= "\$WANT" \]', r'^DEFAULT_SHA256="([^"]*)"'),
    ("engine/install/install.ps1", "https://github.com/astral-sh/uv/releases/download/"):
        (r"-ne \$UvSha\)", r"\$UvSha = '([^']*)'"),
    ("engine/install/install.ps1", "https://github.com/$Repo/archive/refs/tags/"):
        (r"-ne \$Want\)", r"^\$DefaultSha256 = '([^']*)'"),
    ("entrega/editor-mce-actual/opt/estudio-ia/paquete/instalar.py", "https://github.com/Rikorose/DeepFilterNet/releases/download/"):
        (r"bajar_verificado\(.*, arch\[1\]\)", r'"(?:[^"]*-)?(?:msvc\.exe|darwin|musl|gnu)", "([^"]*)"'),
    # The engine's assets: each Download(url, size, sha256) carries its hash; the helper builds the address from the
    # tuples its callers pass, every one with its own hash.
    ("engine/studio_engine/assets.py", "https://huggingface.co/{repo}/resolve/"):
        (r"size, sha, target=name\)", r'\("[\w.]+", \d+, "([^"]*)"\)'),
}
# Hosts the editor and the engine download from. Only addresses on these hosts can be bound to a hash.
PINNED_HOSTS = ("github.com", "nodejs.org", "pypi.org", "huggingface.co", "storage.googleapis.com",
                "ffmpeg.martin-riedl.de", "raw.githubusercontent.com")
PINS_PY = ROOT / "opt" / "estudio-ia" / "paquete" / "pins.py"
RESERVED = re.compile(r"^(?:[\w-]+\.)*(?:example(?:\.com|\.net|\.org|\.app)?|[\w-]+\.example|[\w-]+\.test|[\w-]+\.invalid)$")


def files():
    for top in (ROOT, ENGINE / "studio_engine", ENGINE / "install"):
        for p in top.rglob("*"):
            if p.is_file() and p.suffix in CODE and p.name not in SKIP_FILES and not (set(p.relative_to(top).parts) & SKIP_DIRS):
                yield p


def rel(p):
    return p.relative_to(REPO).as_posix()


def host_of(u):
    h = re.sub(r"^https?://", "", u).split("/")[0].split("?")[0]
    return h.rsplit("@", 1)[-1].split(":")[0]


def ignorable(u):
    if LOCAL.match(u) or u.startswith(NAMESPACES + BUSINESS) or any(u.startswith(i) for i in INFO):
        return True
    h = re.sub(r"^https?://", "", u).split("/")[0]
    return h.startswith("[a-z") or h.startswith("...") or h.startswith("…")      # a regex or a placeholder


def bound(binding, text):
    """Every value the binding finds is a pinned hash (or a placeholder the file refuses), and there is at least one."""
    vals = re.findall(binding, text, re.M)
    if not vals:
        return False
    refuses = _SH_REFUSE in text or _PS_REFUSE in text
    return all(SHA.fullmatch(v) or (v == "PENDING-RELEASE" and refuses) for v in vals)


def constant_bound(lines, i, u):
    """NAME = "https://<host>/<base>" whose every use in the file is a Download(...) with its own hash next to it."""
    m = re.match(r'^\s*(_?[A-Z][A-Z0-9_]*)\s*=\s*"' + re.escape(u) + '"\s*$', lines[i])
    if not m:
        return False
    name = re.compile(r"(?<![\w])" + m.group(1) + r"(?![\w])")
    uses = [k for k, ln in enumerate(lines) if k != i and name.search(ln)]
    return bool(uses) and all("Download(" in lines[k] and any(SHA.search(w) for w in lines[k:k + NEAR]) for k in uses)


def url_problems(p, text):
    """Each download address in p, bound to its own hash; returns the ones that are not."""
    lines = text.splitlines()
    bad = []
    for i, ln in enumerate(lines):
        for u in URL.findall(ln):
            if ignorable(u):
                continue
            if host_of(u) not in PINNED_HOSTS:
                bad.append(f"{rel(p)}:{i + 1}: {u} (host that nothing should download from)")
                continue
            window = lines[max(0, i - NEAR):i + NEAR + 1]
            if ln.lstrip().startswith("#") and re.search(r"<(commit|tag)>", ln):
                continue                       # the how-to-run line of an installer: the reader picks a pinned commit
            if any("--require-hashes" in w for w in window):
                continue                       # a package index used only with hashed lockfiles
            if any(SHA.search(w) for w in window):
                continue
            if constant_bound(lines, i, u):
                continue
            rule = next((v for (f, start), v in DOWNLOADS.items() if f == rel(p) and u.startswith(start)), None)
            if rule:
                check, binding = rule
                after = lines[i:i + NEAR + 1]
                src = text + (PINS_PY.read_text(encoding="utf-8") if "DeepFilterNet" in u else "")
                if any(re.search(check, w) for w in after) and bound(binding, src):
                    continue
            bad.append(f"{rel(p)}:{i + 1}: {u}")
    return bad


class OutsideRefs(unittest.TestCase):
    def test_no_absolute_machine_path(self):
        bad = []
        for p in list(files()) + [p for p in (ROOT / "docs").rglob("*.md")]:
            for n, ln in enumerate(p.read_text(encoding="utf-8", errors="ignore").splitlines(), 1):
                for m in ABSOLUTE.finditer(ln):
                    rest = ln[m.start():m.start() + 40]
                    if any(rel(p) == f and rest.startswith(a) for f, a in ALLOWED_ABSOLUTE):
                        continue
                    bad.append(f"{rel(p)}:{n}: {ln.strip()[:120]}")
        self.assertEqual(bad, [])

    def test_every_download_is_bound_to_its_own_sha256(self):
        bad = []
        for p in files():
            bad += url_problems(p, p.read_text(encoding="utf-8", errors="ignore"))
        self.assertEqual(bad, [])

    def test_every_rule_still_matches_something(self):
        """A rule for an address that is gone would hide nothing, but it means the table is stale."""
        texts = {rel(p): p.read_text(encoding="utf-8", errors="ignore") for p in files()}
        for (f, start) in DOWNLOADS:
            self.assertIn(start, texts.get(f, ""), f"{f}: {start}")

    def test_docs_download_only_with_hashes(self):
        bad = []
        for p in sorted((ROOT / "docs").rglob("*.md")):
            lines = p.read_text(encoding="utf-8").splitlines()
            for i, ln in enumerate(lines):
                for u in URL.findall(ln):
                    if ignorable(u) or host_of(u) not in PINNED_HOSTS + ("download.pytorch.org",):
                        continue
                    window = lines[max(0, i - NEAR):i + NEAR + 1]
                    if not any(SHA.search(w) or "--require-hashes" in w or "--generate-hashes" in w for w in window):
                        bad.append(f"{rel(p)}:{i + 1}: {u}")
        self.assertEqual(bad, [])

    def test_tests_use_only_reserved_hosts(self):
        bad = []
        for p in sorted((ROOT / "tests").glob("*.py")):
            for n, ln in enumerate(p.read_text(encoding="utf-8").splitlines(), 1):
                for u in URL.findall(ln):
                    if ignorable(u) or u.startswith("http://business.conscienciamce.com"):
                        continue
                    h = host_of(u)
                    if RESERVED.match(h) or re.fullmatch(r"[\d.]+", h) or h.startswith("[") or h in PINNED_HOSTS + ("ffmpeg.martin-riedl.de",):
                        continue
                    bad.append(f"{rel(p)}:{n}: {u}")
        self.assertEqual(bad, [])

    def test_the_guard_catches_what_it_should(self):
        self.assertTrue(ABSOLUTE.search('x = "/opt/creativos/edicion"'))
        self.assertTrue(ABSOLUTE.search(r'p = "C:\\Users\\alguien\\x"'))
        self.assertFalse(ABSOLUTE.search('"$SRC/opt/estudio-ia/paquete"'))
        self.assertFalse(LOCAL.match("https://cdn.example.com/x.js"))
        fake = REPO / "entrega" / "editor-mce-actual" / "x.py"
        far = 'U = "https://github.com/o/r/releases/download/v1/a.zip"\n' + "\n" * 10 + f'S = "{"a" * 64}"\n'
        self.assertTrue(url_problems(fake, far), "a hash far from its address must not count")
        near = f'U = "https://github.com/o/r/releases/download/v1/a.zip"\nS = "{"a" * 64}"\n'
        self.assertFalse(url_problems(fake, near))
        self.assertTrue(url_problems(fake, 'U = "https://cdn.example.net/x.js"\n'))
        base = '_B = "https://github.com/o/r/releases/download"\n'
        self.assertFalse(url_problems(fake, base + f'Download(f"{{_B}}/a.zip", 1,\n "{"a" * 64}")\n' + "\n" * 8))
        self.assertTrue(url_problems(fake, base + "\n" * 8 + 'fetch(f"{_B}/a.zip")\n'), "a base used without a hash")
        self.assertFalse(bound(r'^X="([^"]*)"', 'X="PENDING-RELEASE"\n'), "a placeholder the file does not refuse")
        self.assertTrue(bound(r'^X="([^"]*)"', f'X="PENDING-RELEASE"\n{_SH_REFUSE}\n'))


if __name__ == "__main__":
    unittest.main()

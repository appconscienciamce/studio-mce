"""What is internal stays out of the public repo: no notes for one person, no test-server host, only fictional photos."""
import hashlib
import os
import re
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
SKIP = {".git", "node_modules", "__pycache__", ".venv", "dist", "dist-check"}
TEXT = {".py", ".sh", ".ps1", ".js", ".mjs", ".ts", ".tsx", ".html", ".css", ".json", ".md", ".txt", ".yml", ".toml"}
# A test server's address: wildcard-DNS names (sslip.io, nip.io) or a host made of an IP (1-2-3-4.something).
HOST = re.compile(r"(?i)\b(sslip|nip)\.io\b|\b\d{1,3}-\d{1,3}-\d{1,3}-\d{1,3}\.[a-z]")
# The simulator's photos are the generated ones (fotos/generar.sh: fictional people). sha256 of each file.
PHOTOS = {
    "i1.jpg": "367ad9c08e4a4f65ec3d2c23e6b2772e1dcf5378a07998e5ba0aed04e24cfa1d",
    "i2.jpg": "3d587eadf2a8bcaad633c7e6646ba0a7d54683b762046d658d7f8522538ad462",
    "i3.jpg": "a91f0647d08aa65c38fd92e1e42ea5cb3d16ce6b8f3ebb478d8ece13e9959c55",
    "i4.jpg": "aa03bee953d725d02463854e1c12c8c8fe49aff0e8d3235fe0a2b5f46123bc64",
    "s1.jpg": "b799ab08d4d95fa7866bd1a923fb181c16b4b5b5523ae26ab4f90eff553d2fd8",
    "s2.jpg": "a9d1aaba06653d1c5b8f53160f9a8388a4c32710f08d4d861356f92670b32bc0",
}


def walk():
    for root, dirs, files in os.walk(REPO):
        dirs[:] = [d for d in dirs if d not in SKIP]
        for f in files:
            yield Path(root) / f


class PublicRepo(unittest.TestCase):
    def test_no_internal_notes_folder(self):
        self.assertFalse((REPO / "entrega" / "docs-para-lauri").exists())

    def test_no_test_server_host(self):
        bad = []
        for p in walk():
            if p.suffix in TEXT and p.name != Path(__file__).name:
                for n, ln in enumerate(p.read_text(encoding="utf-8", errors="ignore").splitlines(), 1):
                    if HOST.search(ln):
                        bad.append(f"{p.relative_to(REPO).as_posix()}:{n}")
        self.assertEqual(bad, [])

    def test_simulator_photos_are_the_fictional_ones(self):
        fotos = REPO / "entrega" / "simulador" / "fotos"
        for name, sha in PHOTOS.items():
            self.assertEqual(hashlib.sha256((fotos / name).read_bytes()).hexdigest(), sha, name)
        self.assertEqual(sorted(p.name for p in fotos.glob("*.jpg")), sorted(PHOTOS))


if __name__ == "__main__":
    unittest.main()

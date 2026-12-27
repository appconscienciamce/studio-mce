"""The GitHub workflows run only pinned code: every action by its full commit sha, with the version in a comment."""
import re
import unittest
from pathlib import Path

WORKFLOWS = Path(__file__).resolve().parents[2] / ".github" / "workflows"
USES = re.compile(r"^\s*-?\s*uses:\s*(\S+)(.*)$")
PINNED = re.compile(r"^[\w.-]+/[\w.-]+(/[\w./-]+)?@[0-9a-f]{40}$")


class Workflows(unittest.TestCase):
    def test_every_action_is_pinned_by_commit_sha(self):
        files = sorted(WORKFLOWS.glob("*.yml"))
        self.assertTrue(files)
        seen, bad = 0, []
        for f in files:
            for n, ln in enumerate(f.read_text(encoding="utf-8").splitlines(), 1):
                m = USES.match(ln)
                if not m:
                    continue
                seen += 1
                ref, rest = m.group(1), m.group(2)
                if not PINNED.match(ref) or not re.search(r"#\s*v\d+(\.\d+)*\s*$", rest):
                    bad.append(f"{f.name}:{n}: {ln.strip()}")
        self.assertGreater(seen, 0)
        self.assertEqual(bad, [])

    def test_the_guard_catches_a_tag(self):
        self.assertIsNone(PINNED.match("actions/checkout@v4"))
        self.assertIsNotNone(PINNED.match("actions/checkout@" + "a" * 40))


if __name__ == "__main__":
    unittest.main()

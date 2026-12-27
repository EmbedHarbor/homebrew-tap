"""Run with python3 -m unittest discover -s scripts."""

from hashlib import sha256
from pathlib import Path
import tempfile
import unittest

import update


class ReleaseTest(unittest.TestCase):
    def setUp(self):
        root = tempfile.TemporaryDirectory()
        self.addCleanup(root.cleanup)
        self.manifest = Path(root.name) / "SHA256SUMS"
        self.rows = []
        for platform in update.REQUIRED + update.WINDOWS:
            ext = "zip" if platform in update.WINDOWS else "tar.gz"
            filename = f"ehbom-0.1.0-{platform}.{ext}"
            sample = filename.encode("ascii")
            (self.manifest.parent / filename).write_bytes(sample)
            self.rows.append(f"{sha256(sample).hexdigest()}  {filename}")

    def parse(self, rows):
        self.manifest.write_text("\n".join(rows) + "\n", encoding="ascii")
        return update.parse("0.1.0", self.manifest)

    def test_only_four_homebrew_platforms(self):
        entries = self.parse(self.rows)
        formula = update.formula("0.1.0", entries)
        self.assertEqual(4, formula.count("sha256 "))
        self.assertNotIn(".zip", formula)
        for name, digest in entries.items():
            if name.endswith(".tar.gz"):
                self.assertIn(f"releases/download/v0.1.0/{name}", formula)
                self.assertIn(digest, formula)
        self.assertEqual(formula, update.formula("0.1.0", self.parse(reversed(self.rows))))

    def test_reject_incomplete_or_unexpected_assets(self):
        for rows in [self.rows[:-1], self.rows + self.rows[:1],
                     self.rows + ["0" * 64 + "  ../other.tar.gz"],
                     [row.replace("0.1.0", "0.1.1") for row in self.rows],
                     ["malformed"] + self.rows[1:]]:
            with self.subTest(rows=rows), self.assertRaises(ValueError):
                self.parse(rows)

    def test_current_release_installs_the_repair_reference(self):
        self.manifest.write_text("\n".join(self.rows).replace("0.1.0", "0.1.1"), encoding="ascii")
        current = update.formula("0.1.1", update.parse("0.1.1", self.manifest))
        self.assertIn('"internal"', current)
        self.assertIn('"README.md", "docs"', current)

    def test_detect_modified_tarball(self):
        entries = self.parse(self.rows)
        update.verify_archives(self.manifest.parent, entries)
        (self.manifest.parent / next(iter(entries))).write_bytes(b"modified")
        with self.assertRaisesRegex(ValueError, "checksum mismatch"):
            update.verify_archives(self.manifest.parent, entries)


if __name__ == "__main__":
    unittest.main()

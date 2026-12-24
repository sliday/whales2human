"""Offline stdlib unit tests for tools/prior_work_scan.py."""
from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prior_work_scan as pws


class PriorWorkScanTests(unittest.TestCase):
    def _make_repo(self, tmp: Path) -> Path:
        for d in ("discoveries", "theories/current", "theories/failed", "experiments"):
            (tmp / d).mkdir(parents=True, exist_ok=True)
        (tmp / "discoveries/README.md").write_text("# Index\n", encoding="utf-8")
        (tmp / "discoveries/closing.md").write_text(
            "# A slowdown near the end\n\nIn fast sequences, a long gap from click nine onward often leaves at most two more clicks.\n",
            encoding="utf-8",
        )
        (tmp / "theories/current/dive-intention.md").write_text(
            "# Dive intentions\n\nDoes a fast five-click opening predict a deep dive by the listening sperm whale?\n",
            encoding="utf-8",
        )
        (tmp / "theories/failed/monterey-codas.md").write_text(
            "# Monterey codas\n\nQuiet Monterey Bay samples show no excess of coda-like patterns over shuffled controls.\n",
            encoding="utf-8",
        )
        (tmp / "theories/failed/tempo-mismatch.md").write_text(
            "# Tempo mismatch\n\nDoes a tempo mismatch within five seconds predict a reply in sperm whale codas?\n",
            encoding="utf-8",
        )
        (tmp / "experiments/a.py").write_text(
            "def load(p):\n    rows = []\n    for x in open(p):\n        rows.append(x.strip())\n    return rows\n\ndef score(rows):\n    return len(rows)\n",
            encoding="utf-8",
        )
        (tmp / "experiments/b.py").write_text(
            "def load(p):\n    rows = []\n    for x in open(p):\n        rows.append(x.strip())\n    return rows\n\ndef other():\n    return 42\n",
            encoding="utf-8",
        )
        return tmp

    def test_query_finds_closest_study_and_excludes_readme(self):
        with tempfile.TemporaryDirectory() as td:
            root = self._make_repo(Path(td))
            hits, mode, _ties = pws.query_prior_work(root, "fast five-click opening predict deep dive listening sperm whale", top_k=5)
            self.assertTrue(hits)
            self.assertIn("IDF", mode)
            self.assertEqual(hits[0]["path"], "theories/current/dive-intention.md")
            self.assertFalse(any(h["path"].endswith("README.md") for h in hits))

    def test_query_idf_prefers_rare_terms(self):
        with tempfile.TemporaryDirectory() as td:
            root = self._make_repo(Path(td))
            hits, _mode, _ties = pws.query_prior_work(root, "sperm whale tempo mismatch", top_k=5)
            self.assertEqual(hits[0]["path"], "theories/failed/tempo-mismatch.md")

    def test_query_from_file_excludes_self(self):
        with tempfile.TemporaryDirectory() as td:
            root = self._make_repo(Path(td))
            q = root / "theories/current/dive-intention.md"
            hits, mode, _ties = pws.query_prior_work(root, str(q), top_k=5)
            self.assertIn("Jaccard", mode)
            self.assertFalse(any(h["path"] == "theories/current/dive-intention.md" for h in hits))

    def test_long_query_does_not_raise_oserror(self):
        with tempfile.TemporaryDirectory() as td:
            root = self._make_repo(Path(td))
            long_q = ("deep dive listening sperm whale opening clicks " * 12).strip()
            self.assertGreater(len(long_q), 400)
            hits, _mode, _ties = pws.query_prior_work(root, long_q, top_k=3)
            self.assertTrue(hits)
            self.assertEqual(hits[0]["path"], "theories/current/dive-intention.md")

    def test_stdlib_clone_scan_and_missing_against_fails(self):
        with tempfile.TemporaryDirectory() as td:
            root = self._make_repo(Path(td))
            hits = pws.stdlib_clone_scan(root / "experiments/a.py", root / "experiments", threshold=0.2)
            self.assertEqual(len(hits), 1)
            self.assertTrue(hits[0]["file"].endswith("b.py"))
            with self.assertRaises(SystemExit):
                pws.stdlib_clone_scan(root / "experiments/a.py", root / "does-not-exist", threshold=0.2)


if __name__ == "__main__":
    unittest.main()

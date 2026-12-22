"""Run with python3 -I tools/test_cards.py."""

import json
import runpy
import tempfile
import unittest
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path

cards = runpy.run_path(str(Path(__file__).with_name("cards.py")))
sample = json.loads((cards["ROOT"] / "records/144.json").read_text())


class TestCards(unittest.TestCase):
    def test_bad_card(self):
        for delta in [
            {"owner": ""},
            {"discovery_changed": True},
            {"discovery_changed": 0},
            {"review_reason": ""},
            {"pr": 7},
            {"report": "../private.md"},
            {"use": "reused"},
            {"sources": ["S999999"]},
            {"support": "passed"},
            {"unknown": True},
        ]:
            with self.subTest(delta=delta), self.assertRaises(ValueError):
                cards["validate"](sample | delta, Path("144.json"), {"S01"})
        with self.assertRaises(ValueError):
            json.loads('{"pr":1,"pr":2}', object_pairs_hook=cards["unique"])

    def test_source_headings(self):
        ledger = (cards["ROOT"] / "SOURCES.md").read_text()
        known = cards["source_ids"](ledger)
        self.assertTrue({"SP1", "SP2", "SP3", "S-Schulz-2008", "GAL-OISST"} <= known)
        with tempfile.TemporaryDirectory() as d:
            folder = Path(d)
            card = sample | {"sources": ["SP1", "SP2", "SP3"], "use": "Check tags"}
            (folder / "144.json").write_text(json.dumps(card))
            self.assertEqual(cards["read"](folder), [card])
        self.assertEqual(
            cards["source_ids"](
                "## Use log\n## SP1 First\n## SP1 Second\n## S01 Other"
            ),
            {"S01"},
        )

    def test_entry_locations(self):
        url = "(https://github.com/DenisSergeevitch/whales2human/pull/144)"
        files = {
            "DISCOVERY_REVIEWS.md": "*Reviewed 2026-12-20 in [#144]" + url,
            "LOG.md": "## Contributions\n| 2026-12-20 | T | @a | [#144]" + url + " |",
            "SOURCES.md": "## Use log\n| 2026-12-20 | @a [#144]" + url + " |",
        }
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            for name, text in files.items():
                (root / name).write_text(text)
            cards["check_entries"](144, root)
            for name, bad in [
                ("DISCOVERY_REVIEWS.md", ""),
                (
                    "DISCOVERY_REVIEWS.md",
                    "*Reviewed 2026-12-20 in [#1](other) citing [#144]" + url,
                ),
                ("LOG.md", files["LOG.md"].replace("Contributions", "Open tracks")),
                ("SOURCES.md", files["SOURCES.md"].replace("log\n", "log\n## S01\n")),
                (
                    "LOG.md",
                    "## Contributions\n| 2026-12-20 | T | @a | other | [#144]" + url,
                ),
            ]:
                (root / name).write_text(bad)
                with self.subTest(name=name), self.assertRaisesRegex(ValueError, name):
                    cards["check_entries"](144, root)
                (root / name).write_text(files[name])

    def test_drafts_do_not_publish(self):
        names = ["DISCOVERY_REVIEWS.md", "LOG.md", "SOURCES.md"]
        paths = [cards["ROOT"] / name for name in names]
        before = [path.read_bytes() for path in paths]
        output = StringIO()
        with redirect_stdout(output):
            cards["render"]([sample])
        text = output.getvalue()
        self.assertIn("Draft only", text)
        for name in names:
            self.assertIn(name, text)
        self.assertIn("No discovery changed. " + sample["review_reason"], text)
        self.assertEqual(text.count("[#144]"), 3)
        rows = [line for line in text.splitlines() if line.startswith("|")]
        self.assertEqual([line.count("|") for line in rows], [9, 5])
        self.assertEqual(before, [path.read_bytes() for path in paths])

    def test_order_and_escaping(self):
        with tempfile.TemporaryDirectory() as d:
            for n in (100, 9):
                record = sample | {"pr": n, "sources": ["S01"], "use": "Date check"}
                (Path(d) / f"{n}.json").write_text(json.dumps(record))
            self.assertEqual([r["pr"] for r in cards["read"](Path(d))], [9, 100])
        self.assertEqual(cards["escape"]("<b>|"), r"&lt;b&gt;\|")


if __name__ == "__main__":
    unittest.main()

import unittest
from dataclasses import dataclass
from types import SimpleNamespace

import check
import recount as c
import replay as r


@dataclass(frozen=True)
class Row:
    row: int
    t: tuple


class Checks(unittest.TestCase):
    def ipi_reports(self, first, third, fourth="3.1583330"):
        row = {
            "Tag": "test",
            "REC": "r",
            "codaNUM2018": "9",
            "nClicks": 4,
            "IPI1": "3",
            "IPI2": "65535",
            "IPI3": "4",
            "IPI4": "3.158333",
        }
        book = dict(row, IPI1=first, IPI2="Inf", IPI3=third, IPI4=fourth)
        yield "\n".join(check.call(c.source, {2: row}, {4: book}))
        slots = [(2, 4, k, row[k], book[k]) for k in row if k.startswith("IPI")]
        yield "\n".join(check.call(check.ipis, slots))

    def test_swapped_positive_ipis(self):
        for report in self.ipi_reports("4", "3"):
            self.assertIn(
                "exact matches 1 differences 2 availability discrepancies 0", report
            )
            self.assertIn("max abs difference ms 1", report)
            self.assertIn("CSV row 2 book row 4 IPI1 3 vs 4", report)

    def test_blank_book_cell_is_not_a_match_or_a_missing_column(self):
        for report in self.ipi_reports(None, "4"):
            self.assertIn(
                "exact matches 2 differences 0 availability discrepancies 1", report
            )
            self.assertIn("CSV row 2 book row 4 IPI1 3 vs None", report)

    def test_serialization_difference_is_not_rounded_away(self):
        for report in self.ipi_reports("3", "4", "3.1583329999999998"):
            self.assertIn(
                "exact matches 2 differences 1 availability discrepancies 0", report
            )
            self.assertIn("IPI4 3.158333 vs 3.1583329999999998", report)

    def test_declared_beyond_table(self):
        from contextlib import redirect_stdout
        from io import StringIO

        r = {
            "nClicks": 41,
            "Tag": "test",
            "REC": "r",
            "codaNUM2018": 1,
            **{f"IPI{k}": 3 for k in range(1, 41)},
        }
        out = StringIO()
        with redirect_stdout(out):
            c.source({2: r}, {4: r})
        self.assertIn("'no column': 1", out.getvalue())

    def test_missing_not_same(self):
        p = {2: (None, 5), 3: (None, 5)}
        self.assertEqual(
            c.fingerprint([(2, 3, 0, 0, 8), (2, 3, 1, 1, 9)], p)[:6], (2, 1, 1, 1, 0, 0)
        )

    def test_alt_excludes_missing(self):
        p = {2: (3,), 3: (None, 3, 3, 4)}
        self.assertEqual(c.fingerprint([(2, 3, 0, 1, 5)], p)[-1], 0.5)

    def test_tie(self):
        def call(i, start):
            return SimpleNamespace(i=i, t=(start, start + 40000 + i * 3000), role=i)

        self.assertFalse(list(c.adjacent([call(2, 0), call(3, 0), call(4, 50000)])))

    def test_copy(self):
        def call(i):
            return SimpleNamespace(i=i, t=(i * 70000, i * 70000 + 40000), role=i)

        self.assertFalse(list(c.adjacent([call(2), call(3)])))

    def test_translate(self):
        original = [
            Row(3758, (800, 900, 1000)),
            Row(3759, (900, 1000)),
            Row(10, (1301, 1500)),
        ]
        self.assertEqual(
            [v.t for v in r.translate(original, -20, 20)],
            [(780, 880, 980), (920, 1020), (1301, 1500)],
        )
        with self.assertRaises(ValueError):
            r.translate(original, 60, 0)
        with self.assertRaises(ValueError):
            r.translate(original + original, 0, 0)

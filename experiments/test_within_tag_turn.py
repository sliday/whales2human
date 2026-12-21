"""Synthetic checks of within-recording matches and turn rankings."""
import unittest
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from runpy import run_path

import numpy as np

model = run_path(str(Path(__file__).with_name("within_tag_turn.py")))
NS, MS = model["NS"], model["MS"]
TAG = "sw061b"


def opening(row, sec, wearer, counts=(1, 1), rec="a"):
    issue = sec*NS
    start = issue + 250*MS
    mark = model["Mark"](row, TAG, TAG+rec, start, start+400*MS, (100*MS,)*4, wearer)
    return model["Opening"](mark, row+100, issue, counts, True, True)


class TurnTests(unittest.TestCase):
    def test_strict_endpoints_and_trailing_width(self):
        for step, width, ends in [(100*MS, 5, [119, 109, 99, 89, 79, 69, 59]),
                                  (80*MS, 6, [149, 137, 124, 112, 99, 87, 74])]:
            pitch = np.zeros(160)
            for i, end in enumerate(ends):
                for sample in (end, end-width+1):
                    head = np.zeros(160)
                    head[sample] = np.pi/2
                    head[ends[0]+1:] = np.nan
                    turns, level = model["turns"](head, pitch, step, 12*NS)
                    expected = np.zeros(6)
                    expected[max(0, i-1):i+1] = 100/width
                    np.testing.assert_allclose(turns, expected)
                    self.assertTrue(level)
            pitch[ends[1]-width+1] = -np.pi/3
            self.assertFalse(model["turns"](head, pitch, step, 12*NS)[1])

    def test_stable_heading_and_constant_offset(self):
        pitch = np.zeros(160)
        head = np.full(160, 0.5)
        turns = model["turns"]
        np.testing.assert_equal(turns(head, pitch, 80*MS, 12*NS)[0], 0)
        head[140:] += np.pi/2
        for offset in (0, np.pi):
            scores, _ = turns(head+offset, pitch, 80*MS, 12*NS)
            np.testing.assert_allclose(scores, [100, 0, 0, 0, 0, 0], atol=1e-12)


class SelectionTests(unittest.TestCase):
    def test_missing_interval_keeps_start_and_unknown_role_abstains(self):
        missing = opening(2, 10, True).mark
        missing = missing._replace(start=10*NS, gaps=missing.gaps+(0,))
        other = opening(3, 35, False).mark._replace(end=40*NS-300*MS)
        target = opening(4, 40, True).mark
        primary = {TAG: [missing, other, target]}
        secondary = {TAG: [missing, other._replace(wearer=None), target]}
        valid = np.ones(500, bool)
        with redirect_stdout(StringIO()):
            kept, = model["select"](primary, secondary, TAG, valid, 100*MS)
            self.assertEqual((kept.mark.row, kept.counts, kept.clear), (4, (1, 1), True))
            valid[299] = False
            self.assertEqual(model["select"](primary, secondary, TAG, valid, 100*MS), [])

    def test_unique_links_before_credit(self):
        a = opening(2, 10, True).mark
        b = a._replace(row=7, start=a.start+5*MS)
        c = b._replace(row=8, wearer=False)
        self.assertEqual(model["link"]([a], [b]), {2: b})
        self.assertEqual(model["link"]([a], [b, c]), {})
        self.assertEqual(model["link"]([b, c], [a]), {})

    def test_count_priority_then_distance_then_rows_without_reuse(self):
        marks = [opening(2, 0, True), opening(3, 10, True, (1, 2)),
                 opening(4, 2, False, (1, 2)), opening(5, 4, False),
                 opening(6, 6, False, (1, 2)), opening(7, 4, False),
                 opening(8, 1, False), opening(9, 2, False, rec="b")]
        pairs = model["match"](list(reversed(marks)))
        self.assertEqual([(a.mark.row, b.mark.row) for a, b in pairs], [(2, 5), (3, 6)])

    def test_equal_day_weight_and_exact_sign_count(self):
        rows = []
        for i, (day, value) in enumerate([("a", 2), ("a", 2), ("b", 1), ("c", 0)]):
            a = opening(2*i+2, i*10, True, rec=day)
            b = opening(2*i+3, i*10+2, False, rec=day)
            rows.append(model["Pair"](day, a, b, np.array([[1.]*6, [value]*6]), True))
        out = StringIO()
        with redirect_stdout(out):
            model["summary"]("primary", rows)
        self.assertIn("hits 2.5 balanced 0.5", out.getvalue())
        self.assertIn("as favorable 6 of 8", out.getvalue())

    def test_repeat_wearers_link_dates_across_tags(self):
        rows = []
        for day, name in [("a", "X"), ("b", "X"), ("b", "Y"), ("c", "Y"), ("d", "Z")]:
            a = opening(2, 10, True)
            a = a._replace(mark=a.mark._replace(name=name))
            rows.append(model["Pair"](day, a, opening(3, 12, False), np.zeros((2, 6)), True))
        scores = np.full((4, 9), 0.5)
        scores[:, 5] = 0.0
        out = StringIO()
        with redirect_stdout(out):
            model["time_check"](rows, list("abcd"), scores)
        self.assertIn("largest deviation 0.5 as large 2 of 4", out.getvalue())


if __name__ == "__main__":
    unittest.main()

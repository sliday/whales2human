"""Artificial opening sequences and boundary cases. Run with python3 -I."""
from collections import Counter
from decimal import Decimal as D
from pathlib import Path
import runpy
import unittest

mod = runpy.run_path(str(Path(__file__).with_name("compare.py")))
Mark, select, controls, rotate = (mod[k] for k in ("Mark", "select", "controls", "rotate"))
KEY = ("2020-01-01", "T", "R")


def mark(i, t, role, opening, issue="", dur=1):
    return Mark(i, D(t), D(t) + D(dur), role, opening, issue, False)


def rows():
    return [mark(2, 0, 2, -2.0), mark(3, 1, 1, -1.0), mark(4, 2, 2, -1.0), mark(5, 3, 1, -0.75)]


def events(data):
    return list(select(KEY, data, Counter()))


class History(unittest.TestCase):
    def test_exact_quarter_update(self):
        (c,) = events(rows())
        self.assertEqual([x.row for x in c.marks], [5, 3, 4, 2])
        self.assertEqual((c.repeat, c.test), (0.25, 0))

    def test_opposite_movement(self):
        (c,) = events(rows()[:-1] + [mark(5, 3, 1, -1.25)])
        self.assertEqual((c.repeat, c.test), (0.25, 0.5))

    def test_tied_start_and_overlap(self):
        self.assertEqual(events(rows() + [mark(6, 2, 3, -1)]), [])
        self.assertEqual(events([mark(2, 0, 2, -2.0, dur=2)] + rows()[1:]), [])

    def test_bad_immediate_cue_does_not_get_replaced(self):
        chain = rows()[:-1] + [mark(6, 3, 2, -1.5, "credit"), mark(7, 4, 1, -0.5)]
        self.assertFalse(any(c.b.row == 7 for c in events(chain)))

    def test_time_boundaries(self):
        def at(t):
            return events(rows()[:-1] + [mark(5, t, 1, -1.25)])

        self.assertEqual(len(at(122)), 1)
        self.assertEqual(len(at("122.001")), 0)

    def test_later_rows_only_enable_offline_control(self):
        chain = rows()
        (c,) = events(chain)
        controls([c], chain)
        self.assertIsNone(c.future)
        extended = chain + [mark(6, 4, 2, -2.0), mark(7, 62, 2, -1.0)]
        d = events(extended)[0]
        controls([d], extended)
        self.assertEqual((d.future, d.test, d.gain, d.shrink10), (0, c.test, c.gain, c.shrink10))

    def test_rotation_is_within_recording(self):
        data = rows() + [mark(6, 4, 2, -2.0), mark(7, 5, 1, -1.0)]
        first, other, last = events(data)
        self.assertEqual(rotate([first, other, last])["singleton"], 1)
        self.assertEqual((first.rotation, last.rotation), (0.5, 0.5))
        self.assertIsNone(other.rotation)
        last.key = (KEY[0], KEY[1], "next")
        first.rotation = last.rotation = None
        self.assertEqual(rotate([first, last])["singleton"], 2)
        self.assertIsNone(first.rotation)


class CueAudit(unittest.TestCase):
    def test_exact_starts_and_tied_short_calls(self):
        row = dict(REC="sw100a001", nClicks="4", TsTo="9.100", ICI1="1", ICI2="2", ICI3="1")
        alt = dict(row, REC="sw100a00", TsTo="9.1")
        index, link = mod["gap_index"], mod["cue_links"]
        self.assertEqual(link(*index([row]), *index([alt])), {2: 2})
        self.assertEqual(link(*index([row]), *index([dict(alt, nClicks="5")])), {2: 2})
        bad = dict(row, nClicks="2")
        self.assertFalse(link(*index([row, bad]), *index([alt])))
        self.assertFalse(link(*index([row]), *index([alt, bad])))
        self.assertFalse(link(*index([row]), *index([dict(alt, TsTo="9.10001")])))
        self.assertFalse(link(*index([row]), *index([dict(alt, ICI3="0")])))

    def test_only_first_three_and_include_boundary(self):
        short = mod["short_opening"]
        self.assertTrue(short([D("1"), D("2"), D("0.001")]))
        self.assertFalse(short([D("1"), D("2"), D("0.0010001"), D("0.000001")]))


if __name__ == "__main__":
    unittest.main()

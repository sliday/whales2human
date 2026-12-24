import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dataclasses import replace

import tags as t
from test_rounds import four, row


class Tags(unittest.TestCase):
    def test_openings(self):
        p = row(1, 1, 0)
        self.assertTrue(t.similar(p, row(2, 3, 1000000, (101999, 301999, 600000))))
        self.assertFalse(t.similar(p, row(2, 3, 1000000, (102000, 302000))))
        self.assertFalse(t.similar(p, row(2, 3, 1000000, (20000, 630000))))

    def test_offsets(self):
        self.assertEqual(t.mode([500000] * 5 + [1000000]), 0)
        self.assertIsNone(t.mode([0] * 5 + [1000000] * 5))
        self.assertIsNone(t.mode([0] * 4))

    def test_degree_one(self):
        p, q, a, b = four()
        self.assertEqual(t.links([(p, q, 0), (p, a, 500000), (b, a, 0)], 0), {})
        self.assertEqual(t.links([(p, q, 1500000), (p, a, -1500001)], 0), {p: q})

    def test_pattern(self):
        w = four()
        v = [replace(m, role=m.role + 1) for m in w]
        self.assertTrue(t.ordered(w, v))
        self.assertFalse(t.ordered(w, v[:3] + [v[0]]))
        self.assertFalse(t.ordered(w, [v[0], v[1], v[3], v[2]]))
        self.assertFalse(t.ordered(w, v[:3] + [replace(v[3], role=7)]))

    def test_restrictions(self):
        w = four()[:3] + [row(4, 2, 1300000, (130000, 290000))]

        def shift(d):
            return [
                replace(x, t=tuple(z + (d if x.role == 2 else 0) for z in x.t))
                for x in w
            ]

        self.assertFalse(t.strict(w, shift(2000)))
        v = shift(2001)
        self.assertTrue(t.strict(w, v))
        v[0] = replace(v[0], t=(0, 100000, 302001))
        self.assertFalse(t.strict(w, v))

    def test_drift(self):
        self.assertEqual(t.saving(four()), 100000)

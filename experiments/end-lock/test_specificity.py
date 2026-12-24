import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dataclasses import replace

import rounds as r
import specificity as s
from test_carry import example


class Tests(unittest.TestCase):
    def test_edge(self):
        x = example()
        y = replace(x, h=r.Forecast(500000, 100000, 200000, 250000))
        self.assertEqual(s.votes(y), (False, True, True))
        self.assertEqual(
            s.votes(replace(y, h=r.Forecast(499999, 100000, 200000, -150000))),
            (True, True, False),
        )

    def test_donor_specificity(self):
        x = example()
        y = replace(
            x,
            h=r.Forecast(400000, 300000, 200000, 100000),
            w=tuple(replace(m, row=m.row + 6) for m in x.w),
        )
        self.assertEqual(s.rotated([x, y]), {x.key: (0.5, True), y.key: (0.5, True)})
        z = replace(y, h=r.Forecast(400000, 300000, 200000, -100000))
        self.assertEqual(s.rotated([x, z]), {x.key: (1, False), z.key: (0, False)})

    def test_cross_marks(self):
        self.assertFalse(s.separate((0, 30000, 60000), (32000, 73000, 125000)))
        self.assertTrue(s.separate((0, 30000, 60000), (32001, 73000, 125000)))
        self.assertFalse(s.separate((0, 30000, 60000), (100000, 131999, 160000)))

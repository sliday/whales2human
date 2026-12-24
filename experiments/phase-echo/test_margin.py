import sys
from pathlib import Path
from unittest import TestCase

sys.path.insert(0, str(Path(__file__).resolve().parent))
import margin as m
from test_echo import mark


class TestMargin(TestCase):
    def test_move(self):
        a = mark(2, [0, 95, 200, 300])
        b = mark(3, [40, 200, 330])
        data = [a, b]
        out = m.move(data, (a.rec, 2), 1)
        self.assertEqual(out[0].t, (0, 95000, 200001, 300000))
        self.assertEqual(out[1], b)
        self.assertEqual(a.t[2], 200000)
        self.assertEqual(m.cross(data, out), [((2, 3), (3, 2), 0, 1)])

    def test_no_change(self):
        a = mark(2, [0, 150, 200, 350])
        b = mark(3, [130, 240, 420])
        self.assertEqual(m.cross([a, b], m.move([a, b], (a.rec, 2), -100)), [])

    def test_reject(self):
        a = mark(2, [0, 95, 200, 300])
        for key, d in [((a.rec, 3), 0), ((a.rec, 2), 100000)]:
            with self.assertRaises(ValueError):
                m.move([a], key, d)

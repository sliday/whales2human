"""Boundary, leakage and synthetic controls for H03."""
import contextlib
from dataclasses import replace
import io
from pathlib import Path
import random
from statistics import mean
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rhythm as h
from rhythm import h2


def b(row, start, gaps=(100_000, 100_000)):
    return h2.Call(row, 'sw106a001', 1, start * h2.SEC, gaps)


def sample(prior=None, target=None, bits=2.):
    a = replace(b(3, 3), role=2)
    f = h2.Forecast(a, prior or (b(1, 1), b(2, 2)), (1.,), (0.,), (1., 1.), bits)
    return h2.Case(f, target or b(4, 4), True)


def screen(c, extra=()):
    with contextlib.redirect_stdout(io.StringIO()):
        return h.screen([c], [*c.f.prior, c.f.a, c.target, *extra])


class RhythmTests(unittest.TestCase):
    def test_symmetric_exact_cutoff(self):
        x = b(1, 1)
        for gap, expected in [(124999, 0), (125000, 1), (80001, 0), (80000, 1)]:
            y = b(2, 2, (100000, gap))
            self.assertEqual(h.change(x, y)[0], expected)
            self.assertEqual(h.change(y, x)[0], expected)
        self.assertEqual(h.change(x, b(2, 2, (230000, 230000))), (0, 0.))

    def test_invalid_is_not_replaced(self):
        for gaps in [(15000,), (14999, 15000), (20000, 600001)]:
            self.assertFalse(screen(sample(target=b(4, 4, gaps)), [b(5, 5)]))
            self.assertFalse(screen(sample(prior=(b(1, 1), b(2, 2, gaps)))))
        self.assertTrue(screen(sample(target=b(4, 4, (15000, 600000)))))
        self.assertFalse(screen(sample(prior=(b(2, 2, (500000, 500000)),))))

    def test_history(self):
        for prior in [(b(2, 2),), (b(1, 1, (100000,)), b(2, 2)),
                      (b(1, 2, (600000, 500000)), b(2, 2))]:
            self.assertEqual(h.history(sample(prior).f)[-2:], (0., 1))
        self.assertEqual(h.history(sample().f)[-2:], (0., 0))

    def test_collision_screen_only(self):
        for start in [2, 4]:
            for offset in [-2000, 2000, 2001]:
                other = replace(b(6, start), start=start*h2.SEC + 200000 + offset, gaps=())
                row, = screen(sample(), [other])
                self.assertEqual(row.overlap, abs(offset) <= 2000)

    def test_predictions_ignore_future(self):
        a, = screen(sample())
        z, = screen(sample(target=b(9, 7, (180000, 300000, 90000))))
        self.assertNotEqual(a.switch, z.switch)
        self.assertEqual(a.features(4), z.features(4))

    def test_wearer_exclusion_and_rotations(self):
        # 114b shares a wearer with 133a. Only 106a can train this later fold.
        rows = []
        for tag, bit, label in [('106a', 1, 0), ('106a', 2, 1), ('114b', 1, 1),
                                ('133a', 1, 0), ('133a', 2, 0), ('133a', 3, 1)]:
            c = sample(bits=bit, target=b(4, 4, (100000, 100000 + 50000*label)))
            c = replace(c, f=replace(c.f, a=replace(c.f.a, rec='sw'+tag+'001')))
            rows.extend(screen(c))
        scores = h.score(rows, h2.TEST)
        self.assertEqual(len(scores), 3)
        for s in scores:
            self.assertEqual(s.pred[0], .5)
            self.assertAlmostEqual(s.rotated, mean((d.pred[-1]-s.event.switch)**2
                                                   for d in scores if d is not s))
        self.assertIsNone(h.score(rows[:-2], h2.TEST)[0].rotated)

    def test_synthetic_response(self):
        rng = random.Random(385)
        samples = [(tag, rng.choice([1., 3.]), rng.random()) for tag in h2.DEV+h2.TEST
                   for _ in range(60)]
        for planted in (False, True):
            rows = []
            for tag, bits, noise in samples:
                switch = noise < (.5 + .35*(bits-2) if planted else .5)
                c = sample(bits=bits, target=b(4, 4, (100000, 140000 if switch else 100000)))
                c = replace(c, f=replace(c.f, a=replace(c.f.a, rec='sw'+tag+'001')))
                rows.extend(screen(c))
            ls = h.losses(h.score(rows, h2.TEST))
            gain = h.gain(ls) / ls[3]
            print('planted' if planted else 'sham', f'{gain:.3%}')
            if planted:
                self.assertGreater(gain, .25)
            else:
                self.assertLess(abs(gain), .02)


if __name__ == '__main__':
    unittest.main(verbosity=2)

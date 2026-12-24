"""Small-sample integrity checks and end-to-end synthetic response controls."""
import contextlib
import io
import importlib.util
import math
from pathlib import Path
import random
import sys
import unittest
from collections import Counter

spec = importlib.util.spec_from_file_location('surprise', Path(__file__).with_name('surprise.py'))
s = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = s
spec.loader.exec_module(s)


def call(row, role, start, gaps=(.12, .12), tag='106a'):
    return s.Call(row, 'sw'+tag+'001', role, round(start*s.SEC),
                  tuple(round(v*s.SEC) for v in gaps))


def sample():
    return [call(1, 2, 1), call(2, 1, 1.8), call(3, 2, 3), call(4, 1, 4)]


def forecasts(rows):
    return list(s.candidates(rows, Counter()))


def simulation(effect):
    rng = random.Random(147)
    cases = []
    for tag in s.DEV + s.TEST:
        for i in range(90):
            # Two local histories with independent first/second bins.
            # Plant a latency adjustment after feature extraction, with noise.
            seq = [call(k, 2, k, (rng.choice([.09, .18]), rng.choice([.09, .18])), tag)
                   for k in range(1, 10)]
            seq += [call(10, 1, 11, tag=tag),
                    call(11, 2, 13, (rng.choice([.09, .18]), rng.choice([.09, .18])), tag)]
            f, = forecasts(seq)
            delay = math.exp(.12 + effect*(f.bits-1.3) + rng.gauss(0, .13))
            target = call(12, 1, f.a.t/s.SEC+delay, tag=tag)
            cases.append(s.Case(f, target, True))
    base, full = s.losses(s.score(cases, s.TEST))[2:]
    return 1-full/base


class ValidatorTests(unittest.TestCase):
    def test_bits(self):
        p, q, n = s.surprise((2, 3), [(2, 3), (2, 3), (1, 4)])
        self.assertAlmostEqual(2**-p, 2.5/7)
        self.assertAlmostEqual(2**-q, (2+4*(2.5/7))/6)
        self.assertEqual(n, 2)
        self.assertAlmostEqual(sum(2**-s.surprise((2, k), [(2, 3)])[1] for k in range(8)), 1)

    def test_identical_current_gap_different_context(self):
        one = [(2, 3), (1, 4)]*5
        two = [(1, 3), (2, 4)]*5
        self.assertEqual(s.surprise((2, 3), one)[0], s.surprise((2, 3), two)[0])
        self.assertLess(s.surprise((2, 3), one)[1], s.surprise((2, 3), two)[1])

    def test_prefix_invariance(self):
        seq = sample()
        actual, = forecasts(seq)
        seq[2] = call(3, 2, 3, (.12, .12, .05, .09))
        seq[3] = call(4, 1, 7, (.4, .2))
        seq.append(call(5, 2, 8))
        self.assertEqual(actual.features(4), forecasts(seq)[0].features(4))
        self.assertEqual(actual.features(4), forecasts(sample()[:-1])[0].features(4))

    def test_overlap_collision_echo(self):
        for other in (call(5, 1, 3.06), call(5, 3, 3.121), call(5, 3, 2.51)):
            self.assertFalse(any(f.a.row == 3 for f in forecasts(sample()+[other])))

    def test_no_history_borrowed_from_other_role(self):
        self.assertFalse(forecasts([call(1, 3, 1)]+sample()[1:]))

    def test_one_forecast_per_return(self):
        a, = forecasts(sample()+[call(5, 2, 3.5, (.09, .07))])
        self.assertEqual(a.a.row, 3)

    def test_disputed_wearer(self):
        self.assertEqual(s.disputes(sample()+[call(9, 1, 7, (.121, .119), '106b')]), {2,4,9})
        self.assertFalse(s.disputes(sample()+[call(9, 1, 7, tag='114b')]))

    def test_group_split(self):
        rows = [s.Case(forecasts([call(1, 2, 1, tag=t), call(2, 1, 1.8, tag=t),
                                 call(3, 2, 3, tag=t)])[0], call(4, 1, 4, tag=t), True)
                for t in s.DEV + s.TEST]
        for tag in s.DEV+s.TEST:
            keep = {r.tag for r in s.training(rows, tag)}
            self.assertTrue(keep <= set(s.DEV)-{tag})
            for pair in s.SAME:
                if tag in pair:
                    self.assertFalse(keep.intersection(pair))

    def test_missing_and_horizon(self):
        seq = sample()[:-1]
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(s.select(seq, seq), [])
            for seconds, expected in ((.1, 0), (.100001, 1), (5, 1), (5.000001, 0)):
                series = seq + [call(4, 1, 3.24+seconds)]
                self.assertEqual(len(s.select(series, series)), expected)

    def test_no_replacement_after_early_return(self):
        seq = sample()[:-1] + [call(4, 1, 3.3), call(5, 1, 4)]
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(s.select(seq, seq), [])

    def test_recording_boundaries(self):
        seq = sample()
        old = seq[0]
        seq[0] = s.Call(old.row, 'sw106a002', old.role, old.start, old.gaps)
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(s.select(seq, seq), [])

    def test_ridge(self):
        model, slope = s.ridge([(1,), (3,)], [2, 4])
        self.assertAlmostEqual(slope, 2/12)
        self.assertAlmostEqual(model((2,)), 3.)

    def test_controls(self):
        null, signal = simulation(0), simulation(-.4)
        print(f'synthetic later relative MSE reduction: sham {null:.2%}, planted {signal:.2%}')
        self.assertLess(abs(null), .02)
        self.assertGreater(signal, .20)


if __name__ == '__main__':
    unittest.main(verbosity=2)

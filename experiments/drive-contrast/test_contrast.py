import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import choose as c


class Challenge(unittest.TestCase):
    def test_count_by_receiver_not_reference(self):
        mat = np.array([[1.0, 0.15, 0.2], [0.08, 1.0, 0.07], [0.0, 0.16, 1.0]])
        self.assertEqual(c.rivals(mat), [2, 0, 1])
        mat[0, 0] = 0.15
        with self.assertRaises(ValueError):
            c.rivals(mat)

    def test_choice_uses_isolated_counts(self):
        self.assertEqual(c.pick([0, 0, 179], [0, 1, 1]), 7)
        self.assertEqual(c.pick([0, 1], [0, 0]), 12)
        self.assertIsNone(c.pick([0, 1], [2, 0]))

    def test_both_windows_three_sensors_not_necessarily_same_three(self):
        x = np.full((2, 4, 2), 0.15)
        x[0, 0, :] = x[1, 3, :] = 0
        x[1, 1, 1] = np.nextafter(0.15, 0.0)
        self.assertEqual(c.combine(x, 3).tolist(), [0.15, x[1, 1, 1]])
        x[1, 3, 0] = float("nan")
        with self.assertRaises(ValueError):
            c.combine(x, 3)

    def test_peaks_self_boundary_inversion_and_shift(self):
        x = np.random.default_rng(45).standard_normal((2, 100000))
        bank = c.bank(x)
        for offset in (-400, 400):
            y = -2 * np.roll(x[0], offset)
            self.assertEqual(c.scan.hits(c.match(bank, [y], 0)), [0])
            self.assertEqual(c.scan.hits(c.match(bank, [y], 13700)), [])


class Panel(unittest.TestCase):
    def test_both_ranges_required_and_no_imputation(self):
        from receive import near

        self.assertTrue(near([0.001, 149.99]))
        for ds in ([0, 1], [149, 150], [151, 149]):
            self.assertFalse(near(ds))
        with self.assertRaises(ValueError):
            near([3, np.nan])

    def test_full_schedule(self):
        from datetime import datetime

        from receive import FILES, schedule

        utc = [
            (datetime.strptime(name[:20], c.cuts.FMT)).strftime(c.cuts.FMT)
            for name in FILES
        ]
        self.assertEqual(schedule(FILES[0], utc), {0: 0})
        self.assertEqual(schedule(FILES[-1], utc), {3: 0})


class Decision(unittest.TestCase):
    def test_counterfactual_keeps_ties_and_wraps(self):
        from hold import stats

        real = {179: [0], 2: [2, 3], 3: [], 4: [4]}
        self.assertEqual(stats(real), ([4], [179], [2], [3], [179]))

    def test_exact_eighty_needed_both_dates(self):
        from hold import decide

        days = [(2, 2, 0), (10, 8, 7)]
        self.assertEqual(decide(7, days, 0, 0), "pass")
        for other in [
            [(2, 1, 0), days[1]],
            [days[0], (10, 7, 0)],
            [days[0], (10, 8, 8)],
        ]:
            self.assertEqual(decide(7, other, 0, 0), "reject")
        self.assertEqual(decide(7, days, 1, 0), "reject")
        self.assertEqual(decide(12, days, 0, 0), "reject")
        self.assertEqual(decide(None, days, 0, 0), "reject")
        self.assertEqual(decide(7, days, 0, 1), "invalid")
        self.assertEqual(decide(7, days, 1, 1), "invalid")

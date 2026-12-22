"""Synthetic timing and weighting checks for beat_forward.py."""
import runpy
import unittest
from collections import Counter
from pathlib import Path

import numpy as np
from numpy.testing import assert_allclose, assert_array_equal

beat = runpy.run_path(str(Path(__file__).with_name("beat_forward.py")))
Track, History, Data = beat["Track"], beat["History"], beat["Data"]
SEC = 100_000


class BeatForwardTest(unittest.TestCase):
    def test_truncate_before_next_click(self):
        k = np.arange(245)
        tracks = [
            Track(1, k * 50_000, {i: 20_000 for i in range(13)}),
            Track(2, k * 53_000 + 15_000 + k % 3 * 1_000, {i: 0 for i in range(13)}),
        ]
        now = tracks[1].t[77]
        prefix = [
            Track(a.name, a.t[a.t <= now], {i: d for i, d in a.way.items() if (i + 1) * 10 * SEC <= now})
            for a in tracks
        ]
        full = beat["prepare"](tracks, certified=True)
        short = beat["prepare"](prefix, certified=True)
        issued = beat["local"](short)
        expected = beat["local"](full)
        expected = expected[full.history.t[expected[:, 0].astype(int)] <= now]
        # A later minute can renumber groups but cannot change a forecast.
        assert_allclose(np.delete(issued, 2, axis=1), np.delete(expected, 2, axis=1))
        shared = beat["shared_features"](full)
        mask = full.history.t[shared[:, 0].astype(int)] <= now
        assert_allclose(beat["shared_features"](short), shared[mask])
        latest = issued[short.history.t[issued[:, 0].astype(int)] == now]
        self.assertEqual(len(latest), 1)
        self.assertNotEqual(latest[0, 3], 0)
        self.assertEqual(short.history.target[int(latest[0, 0])], -1)
        scored = beat["sample"]("day", short, issued)
        self.assertNotIn(now, scored.keys[:, 2])
        self.assertGreaterEqual(short.cuts["unknown B"], 1)

    def test_certificate_waits_for_five_subsequent_intervals(self):
        t = np.r_[np.arange(20) * 250_000, 50 * SEC + np.arange(20) * 50_000]
        # Five regular intervals begin at indices 20 through 24.
        for n in (27, 30, 31, 40):
            self.assertEqual(beat["certificate"](t[:n]), min(n, 30))

    def test_previous_bin_age_and_copy_boundaries(self):
        now = 30 * SEC
        b = Track(2, now - np.arange(17, -1, -1) * 60_000, {2: 0, 3: 30_000})
        history, _ = beat["histories"]([b], {2: 17})
        assert_array_equal(history.direction, [0])

        def accepted(age, separation, strict=False, matches=0):
            gaps = np.full(17, 50_000)
            gaps[-12:-12 + matches] = 60_150
            ticks = now - age - np.r_[np.cumsum(gaps[::-1])[::-1], 0]
            directions = {1: 0, 3: 30_000}
            if separation is not None:
                directions[2] = separation
            a = Track(1, ticks, directions)
            _, phase, _ = beat["phase_rows"](a, history, 0, strict, 17, Counter())
            return phase

        for strict, age, separation in ((False, 1_500, 10_000), (True, 10_000, 20_000)):
            assert_allclose(accepted(age, separation, strict), [2 * np.pi * age / 50_000])
            self.assertEqual(len(accepted(age - 1, separation, strict)), 0)
            self.assertEqual(len(accepted(age, separation - 1, strict)), 0)
            assert_allclose(accepted(62_500, separation, strict), [2.5 * np.pi])
            self.assertEqual(len(accepted(62_501, separation, strict)), 0)
        self.assertEqual(len(accepted(5_000, None)), 0)
        self.assertEqual(len(accepted(5_000, 10_000, matches=9)), 1)
        self.assertEqual(len(accepted(5_000, 10_000, matches=10)), 0)

    @staticmethod
    def data(t, target, phase, raw, extra):
        n = len(t)
        b = History(t, np.full(n, 2), np.full(n, SEC), np.full((n, 12), SEC),
                    np.zeros(n), target)
        pairs = np.column_stack((np.arange(n), np.ones(n), phase, np.full(n, SEC)))
        partner = pairs[extra].copy()
        partner[:, 1] = 3
        return Data(b, raw, Counter(), np.vstack((pairs, partner)))

    def test_local_centering_and_strict_midpoint(self):
        t = np.r_[np.arange(5, 18), 30, 59] * SEC
        target = np.r_[t[1:], 61 * SEC]
        phase = np.r_[np.tile([0, np.pi / 2, -np.pi / 2], 4), 0, np.pi, np.pi / 4]
        angle = 0.7
        raw = 7 + 5 * np.cos(phase + angle)
        raw[12:] = 50
        # The second partner has only eleven completed targets before 30 s.
        data = self.data(t, target, phase, raw, np.arange(1, len(t)))
        rows = beat["local"](data)
        assert_array_equal(rows[:, :2], [[13, 1], [14, 1]])
        self.assertEqual(data.cuts["incomplete at split"], 2)
        self.assertEqual(data.cuts["too few prior"], 2)
        # The centered Gram diagonal is (8/3, 8). Ridge adds 20 to each.
        shrink = np.array([2 / 17, 2 / 7])
        held = np.column_stack((np.cos(phase[-2:]), np.sin(phase[-2:])))
        response = (held - [1 / 3, 0]) * shrink
        assert_allclose(rows[:, 4:6], response, atol=1e-14)
        assert_allclose(rows[:, 3], response @ [5 * np.cos(angle), -5 * np.sin(angle)])
        w = shrink * [5 * np.cos(angle), -5 * np.sin(angle)]
        assert_allclose(rows[:, 6], (held - [1 / 3, 0]) @ [-w[1], w[0]])

    def test_both_extrema_can_have_interior_missing_targets(self):
        # A missing target y gives gain (2y-1)/(100+y^2) in this fixture.
        x = (1 + np.array([-1, 1])*np.sqrt(401))/2
        limits = beat["envelope"](np.array([100., 100.]), np.array([[0., -2., 1.]]),
                                  np.array([[0., 1.]]))
        assert_allclose(limits, (2*x-1)/(100+x*x))

    def test_one_track_has_no_forecasts(self):
        data = beat["prepare"]([Track(8, np.arange(60)*50_000, {0: 0, 1: 0})])
        self.assertEqual(len(beat["local"](data)), 0)
        self.assertEqual(len(beat["shared_features"](data)), 0)

    def test_shared_fit_holds_out_date_and_splits_each_vote(self):
        samples = {}
        for day, size, offset in (("a", 4, 4), ("b", 8, 8), ("held", 4, -20)):
            t = np.arange(size) * SEC
            phase = np.arange(size) * np.pi / 2
            raw = offset + np.cos(phase) + 2 * np.sin(phase)
            data = self.data(t, t + SEC, phase, raw, [0])
            samples[day] = beat["sample"](day, data, beat["shared_features"](data))
        assert_allclose(samples["a"].weights, [1/8, 1/4, 1/4, 1/4, 1/8])
        base, model = beat["held_predictions"](samples, "held")
        assert_allclose(base[:, 0], 6)
        assert_allclose(model[:, 0], [7, 8, 5, 4, 7])
        samples["held"] = samples["held"]._replace(target=np.full(5, 50))
        assert_allclose(beat["held_predictions"](samples, "held"), [base, model])


if __name__ == "__main__":
    unittest.main()

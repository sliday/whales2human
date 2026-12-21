"""Synthetic checks for coordinated_turns.py. No tag files required."""
import unittest
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from runpy import run_path
from unittest.mock import patch

import numpy as np

model = run_path(str(Path(__file__).with_name("coordinated_turns.py")))
turns, compare = model["turns"], model["compare"]


def single_turn(second, angle=90, offset=0, pitch=0):
    head = np.deg2rad(offset + angle * (np.arange(55) >= 10 * second))
    return turns(head, np.full(55, np.deg2rad(pitch)), 4)


class TurnTests(unittest.TestCase):
    def test_coincident_opposite_and_staggered(self):
        a = single_turn(2)
        np.testing.assert_allclose(a, [0, 100, 0, 0, 0], atol=1e-12)
        for b, expected in [
            (single_turn(2, offset=-123), (20, 0)),
            (single_turn(2, angle=-90), (-20, 0)),
            (single_turn(4), (0, 5)),
            (np.zeros(5), (0, 0)),
        ]:
            np.testing.assert_allclose(compare(a, b), expected, atol=1e-12)

    def test_wrap_and_pitch(self):
        head = np.deg2rad(np.where(np.arange(55) < 10, 170, -170))
        actual = turns(head, np.full(55, np.pi / 3), 4)
        self.assertAlmostEqual(actual[0], 25 * np.sin(np.deg2rad(20)))
        np.testing.assert_allclose(actual, single_turn(1, 20, 47, 60), atol=1e-12)

    def test_trailing_vectors_keep_their_length(self):
        head = np.full(55, np.pi / 2)
        head[:5] = [np.pi, np.pi, 0, 0, 0]
        self.assertAlmostEqual(turns(head, np.zeros(55), 4)[0], 20)

    def test_all_twenty_unequal_pairs(self):
        a = np.array([1, -4, 0, 5, -2])
        b = np.array([2, 3, 7, -4, -1])
        self.assertEqual(compare(a, b), (-1, 4 / 20))
        same, other = compare(a, np.full(5, 3))
        self.assertAlmostEqual(same, other)


def direct_fit(x, y, held):
    train = x[~held]
    scale = train.std(axis=0)
    z = (x - train.mean(axis=0)) / np.where(scale == 0, 1, scale)
    design = np.column_stack((np.ones(len(y)), z))
    penalty = np.sqrt(5) * np.eye(design.shape[1])[1:]
    coef = np.linalg.lstsq(np.vstack((design[~held], penalty)),
                           np.r_[y[~held], np.zeros(len(penalty))], rcond=None)[0]
    return design[held] @ coef


class ForecastTests(unittest.TestCase):
    def test_decision_clock_and_first_pitch_sample(self):
        ns = model["NS"]
        call = model["paired"]["Call"]
        a = call(2, "sw001a", "", 19*ns + ns//10, (ns//4,)*4, "W")
        b = call(3, "sw001b", "", 22*ns, (ns//4,)*4, "N")
        prior = a._replace(row=4, start=10*ns)
        calls = {a.tag: [prior, a], b.tag: [b]}
        case = model["Case"]("2015-01-01", a.start, a.tag, b.fifth, 9*ns//10, (2, 3), True, (), .5, 0, 0, 0)
        motion = {k: (np.arange(320.), np.zeros(320), np.ones(320, bool)) for k in calls}
        motion[a.tag][1][205] = np.pi/3
        head = np.full(320, np.deg2rad(-135))
        head[128:] = np.deg2rad(135)
        head[130:] = np.deg2rad(44)
        derived = {"inputs": lambda root: (calls, {}, motion), "select": lambda *_: [case],
                   "PAIRS": [(case.date, a.tag, b.tag, 3*ns)]}
        records = iter([{"head": head}, {"head": np.zeros(320)}])
        observations = model["observations"]
        with patch.dict(model["paired"], derived), patch.dict(
                observations.__globals__, loadmat=lambda *args, **kwargs: next(records)):
            sample = observations(Path("."))
        output = StringIO()
        with redirect_stdout(output):
            event, = sample()
            shifted, = sample(shift=5)
            earlier, = sample(anchor=-9)
            motion[b.tag][2][299] = False
            self.assertEqual(sample(), [])
        self.assertIn("unique jumps 1", output.getvalue().splitlines()[0])
        self.assertEqual(event.time, 20*ns)
        self.assertEqual((event.inputs[6], event.inputs[17], event.inputs[10]), (199, 229, 1))
        self.assertEqual((shifted.inputs[6], shifted.inputs[17], shifted.inputs[10]), (204, 229, 0))
        self.assertEqual((earlier.inputs[6], earlier.inputs[17]), (109, 139))
        self.assertTrue(event.steep)
        self.assertFalse(shifted.steep)

    def test_direct_ridge_and_equal_date_weight(self):
        rng = np.random.default_rng(42)
        dates = np.repeat(["d1", "d2", "d3"], [3, 4, 6])
        x = rng.normal(size=(len(dates), 5))
        x[:, 1] = 1
        h = rng.random(len(dates))
        y = 2 + x[:, 0] + 3 * h
        rows = []
        for i, date in enumerate(dates):
            case = model["Case"](date, i, "A", i, 1, (i,), True, (), h[i], 0, 0, 0)
            rows.append(model["Event"](case, i, tuple(x[i]), y[i], 0., False))
        output = StringIO()
        with redirect_stdout(output):
            model["score"]("toy", rows, details=True, rotations=5)
        lines = [line.split() for line in output.getvalue().splitlines()]
        actual = np.array([s[-3:-1] for s in lines if s[0] == "case"], dtype=float)
        errors = []
        for date in np.unique(dates):
            held = dates == date
            expected = np.column_stack([direct_fit(m, y, held) for m in (x, np.column_stack((x, h)))])
            np.testing.assert_allclose(actual[held], expected, atol=1e-12, rtol=1e-12)
            errors.append(np.mean((y[held, None] - expected) ** 2, axis=0))
        summary = next(s for s in lines if s[0] == "toy")
        start = summary.index("MSE") + 3
        np.testing.assert_allclose(np.array(summary[start:start+2], float), np.mean(errors, axis=0))


if __name__ == "__main__":
    unittest.main()

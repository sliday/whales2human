"""Synthetic boundary checks for the paired caller-credit forecast."""
import hashlib
import unittest
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from runpy import run_path
from unittest.mock import patch

import numpy as np

model = run_path(str(Path(__file__).with_name("turn_before_call.py")))
Call, Event = model["Call"], model["Event"]
NS, STEP = model["NS"], model["STEP"]
L, R = "sw078a", "sw078c"


def mark(row, tag, start, wearer=True, gaps=(STEP,)*4):
    return Call(row, tag, tag+"001", start, start+sum(gaps), gaps, wearer)


def grid_events(onset, extra=None):
    offset = -2*NS - STEP//2
    pair = ("2015-03-19", L, R, offset, "FORK")
    a = mark(2, L, onset+NS//2)
    b = mark(3, R, onset+offset, False)
    tables = iter([{L: [a], R: [b]}, {L: [a], R: [b] if extra is None else [b, extra]}])
    files = ("S01/sperm-whale-dialogues.csv", "retagged/"+model["RETAGS"],
             "S06/sw15_078aprh10.mat", "S06/sw15_078cprh10.mat")
    manifest = "\n".join(f"{hashlib.sha256(b'').hexdigest()}  {name}" for name in files)
    data = {k: np.zeros(1100) for k in ("head", "pitch", "A", "roll")}
    data.update(fs=10, p=np.arange(1100.))
    events = model["events"]
    with (patch.object(Path, "read_text", return_value=manifest),
          patch.object(Path, "read_bytes", return_value=b""),
          patch.dict(events.__globals__, PAIRS=[pair], calls=lambda path: next(tables),
                     loadmat=lambda *args, **kwargs: data),
          redirect_stdout(StringIO())):
        return events(Path("."))


class SelectionTests(unittest.TestCase):
    def test_earlier_aligned_onset_and_grid_edges(self):
        t = 40*NS
        for delay, expected in [(NS//4-1, -NS//2), (NS//4, 0), (3*NS//4-1, 0), (3*NS//4, NS//2)]:
            row, = grid_events(t+delay)
            self.assertEqual(row.time, t+expected)
            np.testing.assert_equal(row.inputs[:, 3], np.array([397, 377])+expected//STEP)

    def test_intervening_or_tied_second_table_start(self):
        issue = 38*NS - STEP//2
        for start in [issue, issue+1, issue+NS//4]:
            self.assertEqual(grid_events(40*NS+NS//4, mark(4, R, start, gaps=())), [])

    def test_first_four_link_and_full_dispute(self):
        a = mark(2, L, NS, gaps=(STEP,)*5)
        b = mark(3, R, NS, False)
        c = mark(4, "sw078b", 100*NS, gaps=(STEP,)*4+(STEP+2_000_000,))
        table = {L: [a], R: [b], c.tag: [c]}
        self.assertEqual(model["links"](table, L, R, 0), [(a, b)])
        self.assertFalse(model["matches"](a, b, full=True))
        self.assertFalse(model["disputed"](a, table))
        table[c.tag] = [c._replace(gaps=(STEP,)*4+(STEP+1_999_999,))]
        self.assertTrue(model["disputed"](a, table))
        table[R].append(b._replace(row=5))
        self.assertEqual(model["links"](table, L, R, 0), [])

    def test_strict_history_and_no_future_samples(self):
        t = 40*NS
        starts = [t-30*NS-1, t-30*NS, t-5*NS-1, t-5*NS, t]
        marks = [mark(i, L, s) for i, s in enumerate(starts)]
        marks.append(mark(8, L, t-NS, False)._replace(end=t-3*STEP))
        depth, pitch, head = np.arange(500.), np.zeros(500), np.zeros(500)
        pitch[384] = np.pi/3
        head[395:400] = np.pi/2
        motion = {L: (depth, pitch, head, None)}
        for value in [0, 1000]:
            depth[400:] = pitch[400:] = head[400:] = value
            x, turns, clear, level = model["history"]({L: marks}, motion, L, t)
            np.testing.assert_equal(x, [1, 3, 5, 397, 0, 20, 0, 0])
            np.testing.assert_allclose(turns, [100, 0, 0, 0, 0, 0])
            self.assertTrue(clear and level)
        marks[-1] = marks[-1]._replace(end=t-3*STEP+1)
        pitch[385] = -np.pi/3
        self.assertEqual(model["history"]({L: marks}, motion, L, t)[2:], (False, False))


class ForecastTests(unittest.TestCase):
    def test_monotone_response_pools_violations_and_equal_sizes(self):
        curve = model["curve"]
        d = np.array([0., .1, -.2, .2, .3])
        p = np.full(5, .5)
        y = np.array([1., 1., 1., 1., 1.])
        weight = np.array([10., 2., 2., 1., 1.])
        test = np.array([0., .05, -.1, .2, .25, .3, -.9])
        # At .1 and .2 the unbounded responses are 2 and -2/3 with weights 2 and 3.
        expected = [0, 0, .4, .4, .4, 1, 1]
        np.testing.assert_allclose(curve(d, p, y, weight, test), expected)
        np.testing.assert_allclose(curve(-d, 1-p, 1-y, weight, -test), expected)

    def test_repeat_wearers_stay_out_of_training(self):
        groups = np.array([pair[-1] for pair in model["PAIRS"]])
        self.assertEqual(groups.tolist(), ["TBB", "FORK", "FORK", "TBB"])
        x = np.array([[1., 0], [2, 0], [3, 0], [-4, 1]])
        y = np.array([0., 1, 1, 1])
        predict = model["predict"]
        p = predict(x, y, groups)
        np.testing.assert_allclose(p, 1-predict(-x, 1-y, groups))
        changed = groups == "TBB"
        y[changed] = 1-y[changed]
        np.testing.assert_equal(p[changed], predict(x, y, groups)[changed])
        x[-1] *= 1000
        self.assertEqual(p[0], predict(x, y, groups)[0])

    def test_exact_thirty_seconds_and_swap(self):
        x = np.array([[0, 1, 30], [0, 0, 30]], float)
        rows = [Event(day, group, (), 0, True, True, True, True, x, ((0, 0), (10, 0)))
                for day, *_, group in model["PAIRS"]]
        def losses(events):
            output = StringIO()
            with redirect_stdout(output):
                model["score"]("synthetic", events)
            return np.array(output.getvalue().split("Brier")[1].split()[:7], float)

        measured = losses(rows)
        self.assertEqual(measured[2], 0)
        self.assertLess(measured[4], measured[3])
        flipped = [e._replace(left=False, inputs=x[::-1], turns=e.turns[::-1]) for e in rows]
        np.testing.assert_allclose(losses(flipped), measured)


if __name__ == "__main__":
    unittest.main()

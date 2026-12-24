"""Small, deterministic checks of the search geometry. No field data needed."""
import runpy
import unittest
from pathlib import Path

import numpy as np

run = runpy.run_path(str(Path(__file__).with_name("run.py")))
m = run["model"]


def scene(ms):
    x = np.zeros(1350*ms, dtype=np.int16)
    a = tuple(t*ms for t in range(700, 1200, 100))
    b = tuple(t*ms for t in range(765, 1265, 100))
    x[list(a)] = 8000
    x[list(b)] = -2000
    return x, a, b


class Geometry(unittest.TestCase):
    def test_two_hidden(self):
        for ms in (60, 96):
            x, a, b = scene(ms)
            hits, _ = m["search"](x, [a[1:], b[1:]], ms)
            self.assertEqual(hits["H"][:2], (a[0], b[0]))
            self.assertEqual(m["search"](-x, [a[1:], b[1:]], ms)[0], hits)
            empty, _ = m["search"](x, [a[:4], b[:4]], ms)
            self.assertEqual(empty["H"], m["NONE"])

    def test_mask(self):
        x, a, b = scene(60)
        def trial(r, s):
            return run["score_case"](x, 60, "test", (2, 3, r, s), 1)
        normal = trial(a, b)
        # Relabel both answers, reversing their order. Both visible tails stay fixed.
        wrong = trial((b[0], *a[1:]), (a[0], *b[1:]))
        self.assertEqual(normal["hidden"], wrong["hidden"])
        self.assertEqual(normal["hidden"], trial(b, a)["hidden"])
        self.assertEqual((normal["status"]["H"], wrong["status"]["H"]), ("both", "swap"))

    def test_tie_and_minimum_distance(self):
        a, b = np.array([0, 1200]), np.array([360])
        u, v = np.ones((2, 6), int), np.ones((1, 6), int)
        self.assertEqual(m["winners"](a, b, u, v, 60)["H"], m["NONE"])
        self.assertEqual(m["winners"](a, b-1, u, v, 60)["H"][:2], (1200, 359))
        self.assertEqual(run["grade"]((120, 480, 0), (0, 360), 120), "both")
        self.assertEqual(run["grade"]((121, 480, 0), (0, 360), 120), "one")

    def test_cutoff_and_shortlist(self):
        x, a, b = scene(60)
        x[:] = 0
        first = 66000
        peaks = first - np.array([600, 200, 25])*60
        x[peaks] = 32000
        found = m["shortlist"](x, first, [first], 60)
        self.assertEqual([p for p, _, _ in found], list(peaks))
        self.assertEqual(m["search"](x, [a[1:], b[1:]], 60)[0]["H"], m["NONE"])
        self.assertEqual(m["search"](x, [a[:4], b[:4]], 96)[0]["H"], m["NONE"])

    def test_integer_height(self):
        x = np.array([32767, -32768, 127, 0, -5, 16, 103, 58, 236], dtype=np.int16)
        actual = m["heights"](x, 2, 6, 1)
        expected = [abs(5*int(x[j])-sum(map(int, x[j-2:j+3]))) for j in range(2, 7)]
        self.assertEqual(actual.tolist(), expected)

    def test_separate_search(self):
        check = runpy.run_path(str(Path(__file__).with_name("check.py")))
        rng = np.random.default_rng(2633)
        for ms in (60, 96):
            x, a, b = scene(ms)
            x += rng.integers(-150, 151, len(x), dtype=np.int16)
            for start in (0, 1):
                tracks = (a[start:start+4], b[start:start+4])
                found, peaks = m["search"](x, tracks, ms)
                other, scores = check["solve"](x, tracks, ms)
                self.assertEqual(peaks, tuple(map(tuple, other)))
                self.assertEqual(list(found.values()), scores)

    def test_pruning_keeps_the_swap_available(self):
        diag = runpy.run_path(str(Path(__file__).with_name("diagnose.py")))
        for ms in (60, 96):
            x, a, b = scene(ms)
            t = (a[1:], b[1:])
            # Both of the supplied openings are possible for either track.
            positions = [b[0], a[0]]
            peaks = ((a[0], b[0], 400*ms), (b[0], a[0]))
            pairs, guessed = diag["prune"](x, t, positions, peaks, ms)
            self.assertEqual(set(pairs), {(a[0], b[0]), (b[0], a[0])})
            self.assertEqual(guessed["H"][:2], (a[0], b[0]))
            forced = diag["prune"](x, t, positions, ((a[0],), peaks[1]), ms)
            self.assertEqual(forced, ([(a[0], b[0])], {}))
            absent = diag["prune"](x, t, positions, ((a[0],), (a[0],)), ms)
            self.assertEqual(absent, ([], {}))

    def test_control_ties_at_the_budget(self):
        diag = runpy.run_path(str(Path(__file__).with_name("diagnose.py")))
        rows = [dict(control={"H": (0, 1, v)}, hidden={"H": (0, 1, j)},
                     status={"H": "one" if j == 9 else "both"})
                for j, v in enumerate([8, 6, 6, 4, 3, 2, 1, 0, 0, -1])]
        # Strictly over six leaves one control and correct hidden scores seven and eight.
        self.assertEqual(diag["ceiling"](rows, "H"), (6, 1, 2))


if __name__ == "__main__":
    unittest.main()

"""Synthetic constraints and planted effects for the two H09 stages."""

from dataclasses import replace
from math import exp
from pathlib import Path
import random
import sys
import unittest

sys.path[:0] = [str(Path(__file__).resolve().parent), str(Path(__file__).resolve().parents[1] / "second-gap-surprise")]
import ending as e
from ending import h2


def opening(i, tag="106a", u=100000, v=100000, tail=0, start=0, bout="a", rec="001"):
    gaps = (u, v) + ((tail,) if tail else ())
    return e.Opening(h2.Call(i, "sw" + tag + rec, 2, start, gaps), bout, ())


def simulate(effect):
    rng = random.Random(819)
    library, cases = {}, []
    for tag in e.TAGS:
        for i in range(48):
            u, v = (rng.choice([70000, 180000]) for _ in range(2))
            code = int(u == v)
            row = 10 * len(library) + 1
            a = opening(row, tag, u, v, code * 700000, start=i * 10 * h2.SEC)
            library[row] = a
            b = h2.Call(row + 1, a.call.rec, 1, a.call.start - h2.SEC, (120000, 120000))
            f = h2.Forecast(a.call, (b,), (1.0,), (u / 1e6, v / 1e6), (), 0.0)
            delay = exp(effect * code + rng.gauss(0, 0.1))
            target = replace(b, row=row + 2, start=a.call.t + round(delay * h2.SEC))
            cases.append(h2.Case(f, target, True))
    model = e.Endings(library)
    tag = h2.TEST[0]
    chosen = {k: model.score(k, h2.DEV) for k, r in library.items() if r.tag == tag}
    out = list(e.returns(cases, model, tag, h2.DEV, chosen))
    return e.compare(list(chosen.values()), "history")["gain_pct"], e.compare(out, "base")[
        "gain_pct"
    ]


class EndingTests(unittest.TestCase):
    def test_crps(self):
        self.assertAlmostEqual(e.crps({0.4: 1}, 0.9), 0.5)
        self.assertAlmostEqual(e.crps({0: 0.5, 2: 0.5}, 1), 0.5)
        self.assertAlmostEqual(e.crps({0: 1}, 0), 0.0)
        self.assertAlmostEqual(e.crps({0: 0.75, 2: 0.25}, 0), 0.125)

    def test_zero_and_cap(self):
        self.assertEqual(opening(1).tail, 0)
        self.assertEqual(opening(1, tail=6000000).tail, 5)

    def test_history_clock(self):
        events = [opening(i, start=i * 1000000).call for i in range(10)]
        a = opening(10, start=13200000).call
        # Row 8's third click plus exactly five seconds equals A onset.
        self.assertEqual(e.past_rows(a, events), (3, 4, 5, 6, 7))
        events[7] = replace(events[7], role=3)
        self.assertEqual(e.past_rows(a, events), (2, 3, 4, 5, 6))
        self.assertFalse(e.past_rows(replace(a, rec="sw106a002"), events))

    def test_current_suffix_unavailable(self):
        lib = {1: opening(1, tail=500000), 2: opening(2, "114b", tail=200000)}
        first = e.Endings(lib).forecast(1, ("114b",))
        lib[1] = opening(1, tail=0)
        self.assertEqual(first, e.Endings(lib).forecast(1, ("114b",)))
        self.assertEqual(first, (0.2, 0.2, (2,)))

    def test_nested_exclusion(self):
        outer = e.allowed(h2.DEV, "133a")
        self.assertNotIn("114b", outer)
        inner = e.allowed(outer, "078a")
        self.assertEqual(set(inner), set(h2.DEV) - {"078a", "085a", "114b"})
        with self.assertRaises(ValueError):
            e.Endings({1: opening(1, "078a")}).forecast(1, ("085a",))

    def test_history_weight_and_neighbor_ties(self):
        library = {i: opening(i, "114b") for i in range(40, 0, -1)}
        library[41] = opening(41, tail=1500000)
        library[42] = replace(opening(42, start=8000000), past=(41,))
        model = e.Endings(library)
        h, n, ids = model.forecast(42, ("114b",))
        self.assertEqual((h, n), (0.5, 0))
        self.assertEqual(ids, tuple(range(1, 33)))
        self.assertAlmostEqual(model.score(42, ("114b",))["full"], 1.5 / 36)

    def test_decoy_conditions(self):
        a = opening(1)
        bad = [
            opening(2, bout="b"),
            opening(3, rec="002"),
            opening(4, rec="002", bout="b", u=140001),
            opening(5, "114b", rec="002", bout="b"),
        ]
        self.assertIsNone(e.decoy(a, bad))
        ok = opening(6, bout="b", rec="002", u=140000)
        self.assertEqual(e.decoy(a, bad + [ok]), ok)

    def test_signal_and_noise(self):
        caller, signal = simulate(0.55)
        _, noise = simulate(0.0)
        print(f"planted A {caller:.3f}%, B {signal:.3f}%, sham B {noise:.3f}%")
        self.assertGreater(caller, 50)
        self.assertGreater(signal, 50)
        self.assertLess(abs(noise), 5)


if __name__ == "__main__":
    unittest.main(verbosity=2)

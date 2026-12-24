"""Offline tests of tools/cutoff_check.py: python3 -I tools/test_cutoff_check.py"""
import random
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "experiments")]
import cutoff_join_cycle as real  # noqa: E402
from cutoff_check import check, report, sweep  # noqa: E402

AT_T = "the predicted event at the forecast time"


def at(*times, voice="B"):
    return [{"start": t, "voice": voice} for t in times]


def counter(seen, cue=None):
    """Own starts in the last 60 s by the rule seen(start, t), and an optional cue of voice A."""
    def build(events, t):
        out = {"own": sum(e["voice"] == "B" and t - 60 < e["start"] and seen(e["start"], t) for e in events)}
        if cue:
            out["cue"] = any(e["voice"] == "A" and t - 1 < e["start"] and cue(e["start"], t) for e in events)
        return out
    return build


def upto(s, t):
    return s <= t


def before(s, t):
    return s < t


class Table(unittest.TestCase):
    """The four rows of issue #2007, forecast at 100 s."""

    def test_rows(self):
        for times, old, right in ((at(50, 75), 2, 2), (at(50, 75, 100), 3, 2), (at(50, 75, 100, 101), 3, 2), (at(50, 75, 99), 3, 3)):
            self.assertEqual(counter(upto)(times, 100)["own"], old)
            self.assertEqual(counter(before)(times, 100)["own"], right)


class Check(unittest.TestCase):
    def run_on(self, build, **more):
        return check(build, at(50, 75), at(100)[0], 100, tick=1, later=at(101), times=("start",), **{"history": ("own",), **more})

    def test_counts_the_target(self):
        self.assertEqual(self.run_on(counter(upto)), [(AT_T, "own", 2, 3)])

    def test_right_window_passes(self):
        self.assertEqual(self.run_on(counter(before)), [])
        self.assertEqual(report([]), "no problem found")

    def test_blind_history_is_caught(self):
        self.assertEqual([p[0] for p in self.run_on(counter(lambda s, t: False))], ["an event one tick earlier is not seen"])
        self.assertEqual([p[0] for p in self.run_on(counter(lambda s, t: s < t - 5))], ["an event one tick earlier is not seen"])

    def test_later_events_are_caught(self):
        cases = {p[0] for p in self.run_on(counter(lambda s, t: True))}
        self.assertEqual(cases, {AT_T, "the predicted event one tick later", "later events"})

    def test_allowed_cue(self):
        cue = {"cue": at(100, voice="A")[0]}
        self.assertEqual(self.run_on(counter(before, upto), cues=cue), [])
        self.assertEqual([p[0] for p in self.run_on(counter(before, before), cues=cue)], ["an allowed cue at the forecast time is not seen"])

    def test_an_input_that_vanishes_is_caught(self):
        """Found by @eugeneasib (#2338): the builder drops the name instead of moving the value."""
        def build(events, t):
            out = counter(before, upto)(events, t)
            return {k: v for k, v in out.items() if not (k == "own" and v == 3 or k == "cue" and v)}
        self.assertEqual(self.run_on(build), [("an event one tick earlier is not seen", "own", 2, None)])
        found = self.run_on(build, history=(), cues={"cue": at(100, voice="A")[0]})
        self.assertEqual(found, [("an allowed cue at the forecast time is not seen", "cue", False, None)])

    def test_leak_only_beside_a_cue(self):
        def build(events, t):
            now = {e["voice"] for e in events if e["start"] == t}
            return {"own": counter(before)(events, t)["own"], "cue": "A" in now, "both": {"A", "B"} <= now}
        found = self.run_on(build, cues={"cue": at(100, voice="A")[0]})
        self.assertEqual(found, [("the predicted event beside an allowed cue", "both", False, True)])

    def test_bad_calls(self):
        with self.assertRaises(ValueError):
            self.run_on(counter(before), history=("owm",))
        with self.assertRaises(ValueError):
            check(counter(before), [], at(100)[0], 100, tick=0)

    def test_the_table_is_not_changed(self):
        events = at(50, 75)
        check(lambda e, t: e.clear() or {"own": 0}, events, at(100)[0], 100, tick=1, times=("start",))
        self.assertEqual(events, at(50, 75))


class Rounding(unittest.TestCase):
    """Times read to the millisecond: the end of a call plus the silence need not equal the next start."""

    def cases(self):
        r = random.Random(1)
        for _ in range(2000):
            end, silence = round(r.uniform(0, 30000), 3), round(r.uniform(1, 60), 3)
            yield at(end - 5), at(round(end + silence, 3))[0], end + silence

    def test_sweep(self):
        options = dict(tick=1e-3, history=("own",), times=("start",))
        n, found = sweep(counter(upto), self.cases(), **options)
        self.assertEqual((n, found[AT_T, "own"]), (2000, 1760))      # the table in cutoff-check.md
        n, found = sweep(counter(before), self.cases(), **options)
        self.assertEqual((n, found[AT_T, "own"]), (2000, 258))
        self.assertEqual(sweep(counter(lambda s, t: s < t - 1e-6), self.cases(), **options), (n, {}))


class JoinCycle(unittest.TestCase):
    """The real builder of T-548 (experiments/join_cycle.py)."""

    def problems(self, window):
        m = real.load(window)
        return check(real.builder(m), **real.example(m))

    def test_both_windows(self):
        self.assertEqual({(p[0], p[1]) for p in self.problems("up to and including t")},
                         {(c, k) for c in (AT_T, "the predicted event beside an allowed cue") for k in ("own", "score")})
        self.assertEqual(self.problems("before t"), [])


if __name__ == "__main__":
    unittest.main()

"""Synthetic checks for score.py. No source data is read."""

import random
import sys
from collections import Counter
from dataclasses import replace
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import score as s

MS = 1000


def call(row, rec, role, start_s, kind="A", gaps=(200, 200, 200, 200)):
    gaps = tuple(g * MS for g in gaps)
    return s.Call(row, rec, role, round(start_s * s.SEC), gaps, len(gaps) + 1, kind)


def scene():
    """B at 0 s, A at 2 s and 5 s, a reply at 6.5 s."""
    return [call(2, "sw106a001", 1, 0.0), call(3, "sw106a001", 2, 2.0),
            call(4, "sw106a001", 2, 5.0, "B"), call(5, "sw106a001", 1, 6.5)]


def reasons(seq):
    counts = Counter()
    cases = s.select(seq, set(), counts)
    return cases, counts


def test_selection():
    cases, counts = reasons(scene())
    # Line 3 has no predecessor. Line 4 follows it by 3 s and B replied 0.7 s after its end.
    assert counts == {"2 no predecessor": 1, "kept": 1}
    case = cases[0]
    assert (case.a.row, case.p.row, case.last.row, case.target.row, case.y) == (4, 3, 2, 5, 1)
    assert abs(case.lead - 0.7) < 1e-9
    seq = scene()
    seq[2] = call(4, "sw106a001", 2, 5.0, "B", gaps=(200, 200, 700, 200))
    assert reasons(seq)[1]["1 incomplete or out of range"] == 1
    seq = scene() + [call(6, "sw106a001", 1, 5.3)]
    assert reasons(seq)[1]["4 B active"] == 1
    seq = scene() + [call(6, "sw106a001", 3, 5.4)]
    assert reasons(seq)[1]["5 other start"] >= 1
    seq = scene()
    seq[0] = call(2, "sw106a001", 1, -6.0)
    assert reasons(seq)[1]["6 no unique recent B"] == 1
    seq = scene()
    seq[3] = call(5, "sw106a001", 1, 11.0)
    assert reasons(seq)[1]["7 no target in 5 s"] == 1
    seq = scene()
    seq[3] = call(5, "sw106a001", 1, 5.85)
    assert reasons(seq)[1]["7 early"] == 1
    seq = scene() + [call(6, "sw106a001", 3, 6.5)]
    assert reasons(seq)[1]["7 tie"] == 1
    assert s.select(scene(), {5}, Counter()) == []
    late = [replace(c, start=c.start + 30640 * s.SEC) for c in scene()]
    assert reasons(late)[1]["9 release"] == 1


def test_no_future_in_features():
    seq = scene()
    case = reasons(seq)[0][0]
    seq[3] = call(5, "sw106a001", 2, 9.0, "Z")
    other = reasons(seq)[0][0]
    assert case.base() == other.base() and case.y != other.y
    encode = s.cues(seq, ("106a",))
    assert encode(case) == encode(other)


def test_dispute():
    a = call(2, "sw106a001", 1, 0.0)
    b = call(9, "sw106b001", 1, 40.0, gaps=(201, 199, 200, 200))
    c = call(10, "sw119a001", 1, 40.0)
    assert s.disputes([a, b, c]) == {2, 9}


def world(lift, seed):
    """Seven development dates. B answers at 0.35, plus lift after a rare type."""
    rng = random.Random(seed)
    calls, row = [], 2
    for tag in s.DEV:
        for k in range(3):
            rec, t, prev = f"sw{tag}00{k}", 0.0, "A"
            for _ in range(40):
                kind = "A" if rng.random() < 0.85 else "B"
                rare = kind != prev and kind == "B"
                calls.append(call(row, rec, 1, t))
                calls.append(call(row + 1, rec, 2, t + 2, kind))
                wearer = rng.random() < 0.35 + lift * rare
                calls.append(call(row + 2, rec, 1 if wearer else 3, t + 4))
                row, t, prev = row + 3, t + 8, kind
    return calls


def run(lift, seed):
    calls = world(lift, seed)
    cases = []
    for seq in s.group(calls, lambda c: c.rec).values():
        cases.extend(s.select(seq, set(), Counter()))
    rows = s.score(cases, calls)
    return s.gain(rows), s.slope(cases, calls), rows


def test_planted_and_sham():
    gain, slope, rows = run(0.5, 1)
    assert gain > 2 and slope > 0 and s.supported(rows)
    moved = [r for r in rows if r["shift"] is not None]
    assert s.equal(moved, "between") < s.equal(moved, "shift")
    # Without an effect the cue should not help on average.
    gains = [run(0.0, seed)[0] for seed in range(2, 12)]
    assert sum(g >= 2 for g in gains) <= 1, gains


def test_training_leaves_out_same_wearer():
    assert "085a" not in s.training("078a") and "078a" not in s.training("078a")
    assert s.training("091a") == s.DEV
    assert "114b" not in s.training("133a")


if __name__ == "__main__":
    tests = [v for k, v in sorted(globals().items()) if k.startswith("test_")]
    for test in tests:
        test()
    print(f"{len(tests)} tests passed")

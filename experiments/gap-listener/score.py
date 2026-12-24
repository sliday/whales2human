"""T-2571. Change only the scored endpoints of the T-49 gap forecasts."""
import argparse
from collections import defaultdict
from pathlib import Path
from runpy import run_path
from statistics import fmean

import numpy as np


def observed(trials, name, expected):
    groups = defaultdict(list)
    for t in trials:
        q = t.adjusted if t.fast else t.base
        groups[t.day].append((abs(t.actual - t.base), abs(t.actual - q)))
    h, q = np.mean([np.mean(v, axis=0) for v in groups.values()], axis=0)
    result = len(trials), sum(t.fast for t in trials), *(round(float(x), 6) for x in (h, q, h-q))
    print(name, "n fast history cue saved", *result[:2], *(f"{x:.6f}" for x in result[2:]))
    if result != expected:
        raise ValueError("T-49 replay mismatch")


def endpoints(trace, k):
    def z(i):
        return max(0., float(np.median(trace[i-9:i+1, 0])))
    return z(k+50), max(0., 2*z(k)-z(k-50)), z(k)  # observed, continued, held


def evaluate(t, a, b):
    x, da, ha = a
    y, db, hb = b
    q = t.adjusted if t.fast else t.base

    def closure(u, v):
        return t.gap - abs(u-v)

    def save(u, v):
        c = closure(u, v)
        value = abs(c-t.base) - abs(c-q)
        d = q - t.base
        assert abs(value - (2*min(max(c-t.base, 0.), d)-d)) < 1e-9
        return value

    assert abs(closure(x, y) - t.actual) < 1e-9
    observed_gain = save(x, y)
    row = dict(obs=observed_gain)
    for mode, u, v in (("drift", da, db), ("hold", ha, hb)):
        s_b, s_a, both = save(x, v), save(u, y), save(u, v)
        for suffix, value in zip(("B", "A", "AB", "lossB", "lossA", "interaction"),
                                 (s_b, s_a, both, observed_gain-s_b, observed_gain-s_a,
                                  observed_gain-s_b-s_a+both)):
            row[mode+suffix] = value
        row[mode+"ClosureChanged"] = abs(t.actual-closure(x, v)) > 1e-9
        row[mode+"SavingChanged"] = abs(observed_gain-s_b) > 1e-9
    lo, hi = sorted((hb, db))
    row["low"] = min(save(x, lo), save(x, hi))
    row["high"] = save(x, min(hi, max(lo, x)))
    # No directional interpretation of the interval above outside the 53.
    choices = [row["driftB"]] if t.focal else [row["driftB"], row["driftA"]]
    row["roleMin"], row["roleMax"] = min(choices), max(choices)
    return row


def report(groups, columns):
    print("sample n", *columns)
    dates = sorted(groups)
    for label, days in ([(d, [d]) for d in dates] + [("equal-date", dates)] +
                        [("omit-"+d, [j for j in dates if j != d]) for d in dates]):
        print(label, sum(len(groups[d]) for d in days),
              *(f"{fmean(fmean(r[k] for r in groups[d]) for d in days):+.9f}" for k in columns))


def counts(rows):
    print("n", len(rows), "better/tied/worse vs history")
    for key in ("obs", "driftB", "driftA", "driftAB", "holdB", "holdA", "holdAB"):
        better = sum(r[key] > 1e-9 for r in rows)
        worse = sum(r[key] < -1e-9 for r in rows)
        print(key, better, len(rows)-better-worse, worse)
    for mode in ("drift", "hold"):
        print(mode+"B changed closure / saving",
              *(sum(r[mode+k+"Changed"] for r in rows) for k in ("Closure", "Saving")))


def main(root):
    parent = run_path(str(Path(__file__).resolve().parents[1] / "convergence.py"))
    sensors, calls, labels = parent["read"](root)
    traces, kept = parent["select"](parent["links"](calls), calls, labels, sensors)
    starts = {tag: sorted(x.t for x in rows) for tag, rows in calls.items()}
    trials = parent["forecast"](kept, traces, starts)
    directed = [t for t in trials if t.focal]
    observed(trials, "all", (127, 35, .670960, .647206, .023753))
    observed(directed, "one focal", (53, 15, .781004, .723229, .057775))
    for subset in (trials, directed):
        print("n / with another mark", len(subset), sum(not t.clean for t in subset))
    full, primary, fast = defaultdict(list), defaultdict(list), []
    cols = "obs driftB driftA driftAB holdB holdA holdAB low high".split()
    print("fast A/B lines, clean, h, q, closure,", *cols)
    for t, (a, b, _, _) in zip(trials, kept, strict=True):
        if t.focal and b.role == 1:
            a, b = b, a
        row = evaluate(t, *(endpoints(traces[x.tag], parent["index"](x)) for x in (a, b)))
        full[t.day].append(row)
        if t.focal:
            primary[t.day].append(row)
            if t.fast:
                fast.append(row)
                print(f"{a.line}/{b.line}", int(t.clean),
                      *(f"{v:+.9f}" for v in (t.base, t.adjusted, t.actual, *(row[k] for k in cols))))
    report(primary, cols)
    report(primary, [mode+s for mode in ("drift", "hold") for s in ("lossB", "lossA", "interaction")])
    counts([row for group in primary.values() for row in group])
    counts(fast)
    print("Continue one tag, ambiguous roles either way")
    report(full, ["obs", "roleMin", "roleMax"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    main(parser.parse_args().root)

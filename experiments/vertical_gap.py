"""Predict absolute depth separation 20 seconds after the fifth click on tag B."""
import argparse
from collections import defaultdict
from pathlib import Path
from runpy import run_path
from typing import NamedTuple

import numpy as np

paired = run_path(str(Path(__file__).with_name("paired_motion.py")))
Case = paired["Case"]


class Event(NamedTuple):
    case: Case
    inputs: tuple
    depth: tuple
    projected_change: tuple
    actual: tuple


def events(root):
    calls, other, motion = paired["inputs"](root)
    by_row = {c.row: c for rows in calls.values() for c in rows}
    cases = paired["select"](calls, other, motion)
    data = []
    for c in cases:
        x, y = (by_row[i] for i in c.rows[:2])
        a, b = (x, y) if x.tag == c.caller else (y, x)
        # Transfer B's decision to A's clock. A's fifth may be later.
        indices = [(t-1)//paired["STEP"] for t in (a.start+c.lead, c.decision)]
        if not all(motion[m.tag][2][i-20:i+201].sum() == 221 for m, i in zip((a, b), indices)):
            continue
        depth, pitch, _ = motion[a.tag]
        i, j = indices[0], (a.start-1)//paired["STEP"]
        during = (depth[i]-depth[j], pitch[i]-pitch[j])
        ends = [(motion[m.tag][0], k) for m, k in zip((a, b), indices)]
        now = tuple(d[k] for d, k in ends)
        change = tuple(10*(d[k]-d[k-20]) for d, k in ends)
        actual = tuple(d[k+200] for d, k in ends)
        data.append(Event(c, c.features+during+change, now, change, actual))
    print("missing aligned coverage", len(cases)-len(data))
    return data


def score(label, rows, primary=False, details=False):
    dates = np.array([r.case.date for r in rows])
    masks = {d: dates == d for d in np.unique(dates)}
    features = np.array([r.inputs for r in rows])
    h = np.array([r.case.h for r in rows])
    now = np.array([r.depth for r in rows]).T
    speed = np.maximum(0, now + np.array([r.projected_change for r in rows]).T)
    actual = np.array([r.actual for r in rows]).T
    gap = abs(actual[0]-actual[1])

    def forecast(role, cue=None):
        x = features if cue is None else np.column_stack((features, cue))
        y = actual[role]-speed[role]
        out = np.empty_like(y)
        for held in masks.values():
            out[held] = paired["ridge"](x, y, held)
        return np.maximum(0, speed[role]+out)

    def loss(a, b):
        return (abs(a-b)-gap)**2

    def balanced(values):
        return np.mean([values[m].mean() for m in masks.values()])

    a, b = forecast(0), forecast(1)
    ha, hb = forecast(0, h), forecast(1, h)
    base, update = loss(a, b), loss(a, hb)
    gain = base-update
    errors = np.array([loss(*np.maximum(0, now)), loss(*speed), base, update, loss(ha, b),
                       (a-actual[0])**2, (ha-actual[0])**2, (b-actual[1])**2, (hb-actual[1])**2, gain])
    print(label, len(rows), "dates", len(masks), *map(balanced, errors))
    if not primary:
        return
    for day, m in masks.items():
        print(day, m.sum(), *errors[:, m].mean(axis=1))
    extra = abs(speed[0]-speed[1])-gap
    share_b = (extra + abs(actual[0]-speed[1])-abs(speed[0]-actual[1]))/2
    print("wins, losses, ties", (gain > 0).sum(), (gain < 0).sum(), (gain == 0).sum())
    worse_b = abs(hb-actual[1]) > abs(b-actual[1])
    print("gap improved but B worsened", ((gain > 0) & worse_b).sum())
    print("caller S01(left right) S22(left right) h depthAB projectedAB actualAB historyAB hAB gain closureAB")
    groups = defaultdict(list)
    for i, event in enumerate(rows):
        c = event.case
        groups[c.date, c.caller].append(i)
        if details or i in (gain.argmax(), gain.argmin()):
            print("case", c.caller, *c.rows, c.h, *now[:, i], *speed[:, i], *actual[:, i],
                  a[i], b[i], ha[i], hb[i], gain[i], extra[i]-share_b[i], share_b[i])
    rng = np.random.default_rng(0)
    count = 0
    for _ in range(999):
        rotated = h.copy()
        for key in sorted(groups):
            idx = groups[key]
            rotated[idx] = np.roll(h[idx], rng.integers(len(idx)))
        count += balanced(base-loss(a, forecast(1, rotated))) >= balanced(gain)
    print("movable", sum(len(g) for g in groups.values() if len(g) > 1),
          "as good", count, "of 999 fraction", (1+count)/1000)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--details", action="store_true")
    args = parser.parse_args()
    data = events(args.root)
    print("Gap MSE (flat, speed, history, update-B, update-A). Depth MSE (A, A+h, B, B+h). Gap saving for B.")
    score("primary", data, True, args.details)
    for day, *_ in paired["PAIRS"]:
        score("omit "+day, [r for r in data if r.case.date != day])
    runs = [r for i, r in enumerate(data) if not i or r.case.date != data[i-1].case.date
            or r.case.start-data[i-1].case.start > 60*paired["NS"]]
    score("first in run", runs)
    score("full match", [r for r in data if r.case.full])

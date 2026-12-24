"""Recount matched settling with #1112's alternate selector and scalar arithmetic.

Run with retagged.csv and the S06 folder as arguments. Redirect stdout to JSON.
"""
import json
import math
import sys
from collections import defaultdict
from fractions import Fraction
from itertools import pairwise, product
from pathlib import Path
from statistics import mean

import numpy as np
from scipy.io import loadmat

from quiet_offsets import windows
from recount_quiet import BREAK, HASHES, STOP, verify

METRICS = ("pitch", "norm_sd", "rms_change", "all")
SCALES = (10, .3, 10, 1, 1, 1)  # log features in base 2


def anchor(mark):
    return math.ceil(mark.onset * 10)


def read(folder, mark):
    tag = mark.tag[2:]
    path = folder / f"sw{mark.day[2:4]}_{tag}prh10.mat"
    verify(path, HASHES[tag])
    mat = loadmat(path, variable_names=["fs", "p", "pitch", "A"], squeeze_me=True)
    assert mat["fs"] == 10 and mat["A"].shape == (len(mat["pitch"]), 3)
    return np.column_stack((mat["p"], mat["pitch"], mat["A"]))


def usable(data, mark, shift):
    tag, t = mark.tag[2:], anchor(mark)
    k = t + 10 * shift
    if k < 100 or k + 40 > min(len(data), 10 * STOP.get(tag, 999999)) - 300:
        return False
    if min(t, k) - 100 <= 10 * BREAK.get(tag, -1) < max(t, k) + 40:
        return False
    return np.isfinite(data[k-100:k+40]).all()


def tilt(rows):
    return math.fsum(abs(b[1] - a[1]) for a, b in pairwise(rows)) / 19


def motion(rows):
    return math.sqrt(math.fsum(math.dist(a[2:], b[2:])**2 for a, b in pairwise(rows)) / 19)


def features(data, t):
    rows = data[t-40:t].tolist()
    # OLS times in tenths of a second, centered at 19.5 samples.
    slope = (10 * math.fsum((i - 19.5) * r[0] for i, r in enumerate(rows))
             / sum((i - 19.5)**2 for i in range(40)))
    raw = tilt(rows[:20]), tilt(rows[20:]), motion(rows[20:])
    return (mean(r[0] for r in rows), slope, math.degrees(mean(r[1] for r in rows)),
            *(math.log2(max(1e-10, item)) for item in raw))


def phase(slope):
    return (slope > .3) - (slope < -.3)


def choose(pair, traces, blocked):
    if not all(usable(traces[m.tag], m, 0) for m in pair):
        return []
    ref = [features(traces[m.tag], anchor(m)) for m in pair]
    ranked = []
    for s in range(-120, 121):
        gaps = []
        for m, f in zip(pair, ref):
            k = anchor(m) + s * 10
            if any(abs(q-k) < 80 for q in blocked[m.tag]) or not usable(traces[m.tag], m, s):
                break
            g = features(traces[m.tag], k)
            if (phase(f[1]) != phase(g[1]) or abs(f[0]-g[0]) > 15 or abs(f[2]-g[2]) > 20):
                break
            gaps.extend((x-y)/scale for x, y, scale in zip(f, g, SCALES))
        else:
            ranked.append((math.fsum(x*x for x in gaps), abs(s), s))
    accepted = []
    for _, _, s in sorted(ranked):
        if all(abs(s-u) >= 8 for u in accepted):
            accepted.append(s)
            if len(accepted) == 3:
                break
    return accepted


def triple(rows):
    norm = [math.hypot(*row[2:]) for row in rows]
    center = mean(norm)
    sd = math.sqrt(math.fsum((x-center)**2 for x in norm) / len(norm))
    return tilt(rows), sd, motion(rows)


def score(pair, traces, s):
    hits = [True] * 3
    for m in pair:
        t, d = anchor(m) + 10*s, traces[m.tag]
        before = triple(d[t-20:t].tolist())
        after = triple(d[t+20:t+40].tolist())
        hits = [h and 5*b < 4*a for h, a, b in zip(hits, before, after)]
    return dict(zip(METRICS, map(int, hits + [all(hits)])))


def main(table, folder):
    pairs = list(windows(table))
    assert len(pairs) == 51
    blocked, traces = defaultdict(list), {}
    for pair in pairs:
        for m in pair:
            blocked[m.tag].append(anchor(m))
            if m.tag not in traces:
                traces[m.tag] = read(folder, m)
    events = []
    for pair in pairs:
        shifts = choose(pair, traces, blocked)
        events.append(dict(day=pair[0].day, rows=[m.line for m in pair], shifts=shifts,
                           case=score(pair, traces, 0) if shifts else None,
                           controls=[score(pair, traces, s) for s in shifts]))
    days = {}
    deltas = {}
    for day in sorted({e["day"] for e in events}):
        rows = [r for r in events if r["day"] == day and r["shifts"]]
        days[day] = dict(n=len(rows))
        if not rows:
            continue
        for key in METRICS:
            hits = sum(r["case"][key] for r in rows)
            baseline = mean(Fraction(sum(c[key] for c in r["controls"]), len(r["controls"]))
                            for r in rows)
            gain = Fraction(hits, len(rows)) - baseline
            days[day][key] = dict(hits=hits, control=float(baseline), gain=float(gain))
            if key == "pitch":
                deltas[day] = gain
    effects = [g for g in deltas.values() if g]
    null = [sum(a*b for a, b in zip(signs, effects))
            for signs in product([-1, 1], repeat=len(effects))]
    print(json.dumps(dict(days=days, pitch_gain=float(mean(deltas.values())),
                          omit={d: float(mean(g for k, g in deltas.items() if k != d))
                                for d in deltas},
                          sign_tail=sum(v >= sum(effects) for v in null) / len(null),
                          events=events), indent=2, allow_nan=False))


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))

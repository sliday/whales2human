#!/usr/bin/env python3
"""Near-join: looks taken after the score. None of them enters a reading.

near_join_posthoc.py [TAGS_CSV]
"""

import csv
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import near_join as nj

WINDOWS = ((0.15, 1), (1, 3), (3, 10), (10, 20), (20, 60))
SPLITS = ((0, 0.15), (0.15, 0.3), (0.3, 1), (1, np.inf))


def by_separation():
    print("pairs per second of lag at " + " ".join(f"{a:g}-{b:g}" for a, b in WINDOWS) + " s")
    nj.APART = 0.15  # drop echoes from every direction
    calls = nj.load("near-join-calls.csv")
    for lo, hi in SPLITS:
        x, _ = nj.pool(calls, lo, hi)
        print(f"  {lo:g} to {hi:g} ms:", *(f"{nj.count(x, w) / (w[1] - w[0]):.1f}" for w in WINDOWS))
    nj.APART = 1.0


def against_tags():
    c, tags = nj.ratio(*nj.pool(nj.load("near-join-calls.csv"), nj.APART)), nj.TAGS
    se = math.hypot(c[1], math.log(tags[2] / tags[1]) / 2 / nj.Z)
    print("C here over C on tags:", nj.shown((c[0] / tags[0], se)))


def loss():
    _, x, _ = nj.scored(nj.load("near-join-calls.csv"))
    cue = np.array([q[0, :2] for q in x]) > 0
    late = np.array(nj.FULL) * [0, 0, 1, 1]
    without = (nj.logs(x, late) - nj.logs([q[:, 2:] for q in x], nj.OWN)).mean()
    print(f"starts with a call 0.15-3 s before: {cue.any(1).sum()} of {len(x)}; gain without those two weights {without:+.4f}")


def on_tags(path):
    """Lags from the start of another whale's coda to the wearer's starts, both ways round."""
    tags = {id(o): (day, o, w) for _, day, o, w in nj.on_tags(path)}.values()
    x = np.concatenate([(w[:, None] - o[None]).ravel() for _, o, w in tags])
    for name, v in (("wearer after other", x), ("other after wearer", -x)):
        print(f"  tags, {name}:", *(f"{nj.count(v, w) / (w[1] - w[0]):.1f}" for w in WINDOWS))
    edges = np.arange(-10, 11) / 10
    print("  tags, starts per 0.1 s from -1 to 1 s:", *np.histogram(x, edges)[0])
    days = [day.replace("מרץ", "03") for day, _, _ in tags]  # March is spelled in two ways
    block = np.repeat([sorted(set(days)).index(d) for d in days], [len(o) * len(w) for _, o, w in tags])
    print(f"  tags, both orders, join over wait on {len(set(days))} dates:", nj.shown(nj.ratio(np.abs(x), block)))


def unshared(path):
    """The tag ratio without pairs that share a click within 1 ms, which may be one coda split between two callers."""
    tags = {}
    with open(path, newline="") as f:
        for r in csv.DictReader(f):
            if r["Focal"] in ("0.0", "1.0"):
                gaps = [float(r[f"ICI{k}"]) for k in range(1, min(41, int(float(r["nClicks"]))))]
                both = tags.setdefault((r["Tag"], r["Date"].replace("מרץ", "03")), ([], []))
                both[int(float(r["Focal"]))].append(float(r["TsTo"]) + np.concatenate([[0], np.cumsum(gaps)]))
    days = sorted({day for _, day in tags})
    kept = [
        (abs(a[0] - b[0]), days.index(day))
        for (_, day), (others, wearer) in tags.items()
        for a in wearer
        for b in others
        if len(wearer) > 1 and abs(a[0] - b[0]) < nj.REACH and np.abs(a[:, None] - b).min() > 0.001
    ]
    x, block = np.array(kept).T
    print("  tags, both orders, pairs without a shared click:", nj.shown(nj.ratio(x, block)))


by_separation()
against_tags()
loss()
if len(sys.argv) > 1:
    on_tags(sys.argv[1])
    unshared(sys.argv[1])

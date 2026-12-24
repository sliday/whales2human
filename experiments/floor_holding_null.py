"""How often does the rule of T-255 pass when no whale answers another? Written after the outcomes of T-255 were known.

Usage: python3 -I experiments/floor_holding_null.py [CSV] [--worlds 200] [--procs 4]
CSV defaults to $D/S01/sperm-whale-dialogues.csv. Needs NumPy and floor_holding.py beside this file. Prints counts, writes nothing.

No real cue is compared with a real outcome here. Inside every recording each role's calls get new times, independent of the others:
  reorder  its runs (gaps up to 60 s) and the pauses between them come in a new random order
  turn     all its calls are turned round the recording by one random amount
Every table is scored by floor_holding.py with its own baseline and with REC_START, the baseline that knows when the marks began.
Support needs the page's whole rule. A control stops when a second shuffle or rotation reaches the gain, since that already breaks it.
"""
import argparse
import multiprocessing as mp
import os
import sys
from collections import Counter
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import floor_holding as fh  # noqa: E402

SEED, FIRST, NOMINAL = 20261222, 99, 4  # at most 4 of 99 draws reach the gain: p <= .05
RECS = {}


def moved(start, end, lo, hi, kind, rng):
    """New onsets for one role's calls between lo and hi."""
    if kind == "turn":
        return lo + (start - lo + rng.uniform(0, hi - lo)) % (hi - lo)
    run = np.r_[0, np.cumsum(np.diff(start) > 60)]
    first = np.array([start[run == j][0] for j in range(run[-1] + 1)])
    last = np.array([end[run == j].max() for j in range(run[-1] + 1)])
    pause = np.maximum(np.r_[first, hi] - np.r_[lo, last], 0)
    # one or two runs leave too few orders of the pauses, so their sum is shared out at random
    pause = rng.permutation(pause) if len(first) > 2 else rng.dirichlet(np.ones(len(pause))) * pause.sum()
    out, at = np.zeros(len(start)), lo
    for j, p in zip(rng.permutation(len(first)), pause):
        at += p
        out[run == j] = start[run == j] - first[j] + at
        at += last[j] - first[j]
    return out


def world(kind, rng):
    out = {}
    for rec, calls in RECS.items():
        lo, hi, new = calls[0]["start"], max(c["end"] for c in calls), []
        for role in sorted({c["role"] for c in calls}):
            mine = [c for c in calls if c["role"] == role]
            t = moved(np.array([c["start"] for c in mine]), np.array([c["end"] for c in mine]), lo, hi, kind, rng)
            new += [dict(c, start=float(s), end=float(s) + c["dur"]) for c, s in zip(mine, t)]
        out[rec] = sorted(new, key=lambda c: (c["start"], c["row"]))
    return out


def score(recs, rng):
    """(gain above 0, both controls p <= .05, support) by the published rule."""
    freq = fh.frequencies(recs)
    dev = fh.collect(recs, fh.DEV, freq, Counter())
    fs = fh.folds(fh.views_of(recs, freq, dev))
    per = [b - a for b, a, _, _ in fh.lodo(fs).values()]
    gain = float(np.mean(per))
    if gain <= 0:
        return False, False, False
    if fh.coefficient(dev) <= 0:
        return True, False, False
    reach, five = [0, 0], sum(x > 0 for x in per) >= 5
    for n in range(fh.PERMUTATIONS):
        if max(reach) > (NOMINAL if n < FIRST else 1) or n == FIRST and not five:
            break
        for i, draw in enumerate((fh.shuffle, fh.rotate)):
            reach[i] += fh.mean_gain(fh.lodo(fs, draw(dev, rng))) >= gain
        if n == FIRST - 1:
            nominal = max(reach) <= NOMINAL
    else:
        return True, True, max(reach) <= 1
    return True, n >= FIRST and nominal, False


def one(job):
    kind, i = job
    recs, out = world(kind, np.random.default_rng([SEED, i, len(kind)])), []
    for fh.REC_START in (False, True):
        out.append(score(recs, np.random.default_rng([SEED, i])))
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("csv", type=Path, nargs="?", default=Path(os.environ.get("D", ".")) / "S01/sperm-whale-dialogues.csv")
    ap.add_argument("--worlds", type=int, default=200)
    ap.add_argument("--procs", type=int, default=4)
    a = ap.parse_args()
    RECS.update({r: c for r, c in fh.read(a.csv).items() if c[0]["tag"] in fh.DEV})
    print(f"{a.worlds} tables of each kind, no whale answers another\n{'':9}{'baseline':26}{'gain > 0':>10}{'both p <= .05':>15}{'support':>9}")
    with mp.get_context("fork").Pool(a.procs) as pool:
        for kind in ("reorder", "turn"):
            rows = np.array(pool.map(one, [(kind, i) for i in range(a.worlds)], chunksize=1))
            for j, name in enumerate(("as published", "knows when the marks began")):
                g, p, s = rows[:, j].sum(0)
                print(f"{kind:9}{name:26}{g:>10}{p:>15}{s:>9}", flush=True)


if __name__ == "__main__":
    main()

"""Second calculation for turn-speed-plan.md in plain Python, sharing no code with the scorer's main path.

  python -I turn_speed_check.py sperm-whale-dialogues.csv
It also counts how many codas the planted-reply check really moved (this part imports turn_speed.py).
"""
import csv
import math
import pathlib
import random
import statistics
import sys


def load(path):
    tables = {}
    with open(path, newline="") as f:
        for r in csv.DictReader(f):
            tables.setdefault(r["REC"], []).append((float(r["TsTo"]), r["Whale"], float(r["Duration"])))
    bouts = []
    for rec, codas in tables.items():
        codas.sort()
        bouts.append([codas[0]])
        for a, b in zip(codas, codas[1:]):
            if b[0] - a[0] > 30:
                bouts.append([])
            bouts[-1].append(b)
    return bouts


def pairs(bouts, clear):
    same, other = [], []
    for bout in bouts:
        for a, b in zip(bout, bout[1:]):
            gap = b[0] - a[0]
            if 0 < gap <= 30 and (not clear or gap > a[2]):
                (same if a[1] == b[1] else other).append(gap)
    return statistics.fmean(same), statistics.fmean(other), len(same), len(other)


def without_replies(bouts, rng):
    out = []
    for bout in bouts:
        new = []
        for v in sorted({c[1] for c in bout}):
            own = [c for c in bout if c[1] == v]
            waits = [b[0] - a[0] for a, b in zip(own, own[1:])]
            rng.shuffle(waits)
            t = own[0][0]
            new.append(own[0])
            for wait, c in zip(waits, own[1:]):
                t += wait
                new.append((t, v, c[2]))
        out.append(sorted(new))
    return out


def main():
    bouts, rng = load(sys.argv[1]), random.Random(7)
    worlds = [without_replies(bouts, rng) for _ in range(600)]
    for clear in (False, True):
        s, o, ns, no = pairs(bouts, clear)
        sims = [pairs(w, clear) for w in worlds]
        ratios = sorted(a / b for a, b, _, _ in sims)
        mean = math.exp(statistics.fmean(map(math.log, ratios)))
        print("after the earlier coda ended" if clear else "all gaps",
              f"\n  real {s:.2f} s (n={ns}) / {o:.2f} s (n={no}) = {s / o:.3f}"
              f"\n  without replies {statistics.fmean(x[0] for x in sims):.2f} / {statistics.fmean(x[1] for x in sims):.2f} = {mean:.3f}"
              f", as large as the real ratio in {sum(r >= s / o for r in ratios)}/600")

    import numpy as np
    sys.path.insert(0, str(pathlib.Path(__file__).parent))
    import turn_speed as T
    with open(sys.argv[1], newline="") as f:
        x = T.Table([(r["REC"], r["Whale"], float(r["TsTo"]), float(r["Duration"])) for r in csv.DictReader(f)])
    g = np.random.default_rng(3)
    for kind in T.KINDS:
        moved = []
        for _ in range(10):
            t = T.shuffle(x, g)
            moved.append((T.plant(x, t, .3, g, kind) != t).mean())
        print(f"planted {kind}, 30% picked: {np.mean(moved):.1%} of all codas really moved")


main()

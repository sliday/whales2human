"""Second count, written from plan.md without importing score.py.  python3 -I experiments/coda-hush/check.py D

Shares with the scorer only the inputs, #1090's coda finder and #1171's tracker. Own interval rule, outcome, encounters,
moves (another random stream) and statistics, in plain loops.
"""
import csv
import random
import statistics as st
import sys
from bisect import bisect_left
from collections import defaultdict
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE))
import array_codas  # noqa: E402
import beat_pace  # noqa: E402

D, MOVES = Path(sys.argv[1]), int(sys.argv[2]) if len(sys.argv) > 2 else 300
where = {(r["date"], r["detection"]): r["encounter"] for r in csv.DictReader(open(HERE / "hawaii-coda-effect-detections.csv"))}
first = {"2017-07-16": "53", "2017-07-31": "121", "2017-09-18": "287", "2017-10-28": "264"}


def regular(t):
    gaps = [b - a for a, b in zip(t, t[1:])]
    good = []
    for i, g in enumerate(gaps):
        m = st.median(gaps[max(0, i - 5): i + 6])
        good.append(0.3 < m < 2 and abs(g / m - 1) < 0.25)
    return gaps, good


recordings = []
for path in sorted([*(D / "S08K").glob("20*.npy"), *(D / "coda").glob("20*.npy")]):
    raw = np.load(path, allow_pickle=False)
    time, way = raw[:, 0] / 1e5, raw[:, 1] / 1e4
    whales = []
    for idx in beat_pace.follow(time, way):
        t, z, last = [], [], None
        for i in idx:  # a click at most 30 ms after the one before it is an echo
            if last is None or time[i] - last > 0.03:
                t.append(float(time[i])), z.append(float(way[i]))
            last = time[i]
        whales.append((t, z, *regular(t)))
    table = array_codas.table(np.column_stack([time, 0 * time, way, 0 * time]))
    edge = np.abs(way).max() - 0.4
    calls = [(r[0], r[1], r[3]) for r in table if r[5] == "coda" and r[6] <= 8 and abs(r[3]) <= edge]
    date, _, number = path.stem[:10], 0, path.stem[11:] or first.get(path.stem[:10])
    recordings.append((where[date, number], whales, calls, float(time[-1])))


def look(whale, t0, t1, way):
    t, z, gaps, good = whale
    now, old = bisect_left(t, t0), bisect_left(t, t0 - 15)
    if t[0] > t0 - 15 or now == 0:
        return None
    mine = [g for g, k in zip(gaps[old:now - 1], good[old:now - 1]) if k]
    if len(mine) < 8:
        return None
    pace = st.median(mine)
    need = max(4.0, 3 * pace)
    if max(gaps[old:now - 1]) >= need or t0 - t[now - 1] > 2 * pace or abs(st.median(z[old:now]) - way) < 1:
        return None
    for i in range(now - 1, len(t)):
        if t[i] > t1 + 4:
            return 0
        if i + 1 == len(t):
            return 2
        if gaps[i] >= need:
            return 1
    return 0


def tally(rng):
    got = defaultdict(lambda: [0, 0, 0])
    for where_, whales, calls, end in recordings:
        move = rng.choice([-1, 1]) * rng.uniform(60, 600) if rng else 0
        for a, b, way in calls:
            if b + move + 16 > end:
                continue
            for w in whales:
                if w[0][0] <= a + move - 15 and w[0][-1] >= a + move - 4:
                    k = look(w, a + move, b + move, way)
                    if k is not None:
                        got[where_][0] += 1
                        got[where_][k] += k > 0
    return got


real = tally(None)
moved = [tally(random.Random(k)) for k in range(MOVES)]
rate = {}
for e in {e for m in moved for e in m}:
    rate[e] = sum(m[e][1] for m in moved if e in m) / sum(m[e][0] for m in moved if e in m)
excess = lambda g: sum(v[1] - v[0] * rate.get(e, 0) for e, v in g.items()) / sum(v[0] for v in g.values())
x = excess(real)
p = (1 + sum(abs(excess(m)) >= abs(x) for m in moved)) / (1 + MOVES)
n = sum(v[0] for v in real.values())
print(f"{sum(v[1] for v in real.values())} pauses and {sum(v[2] for v in real.values())} losses in {n} pairs, "
      f"{sum(v[0] * rate[e] for e, v in real.items()):.1f} pauses expected, excess {x:+.4f}, p {p:.3f}, {MOVES} moves")

"""Second implementation of stillness-plan.md, predictions 1, 2 and 3.

    OMP_NUM_THREADS=1 python -I stillness_check.py INPUTS

INPUTS holds S19A/retag.csv and S06/*.mat (NumPy and SciPy needed, one process,
about a minute). heard-call.sha256 must sit beside this script.

Written from stillness-plan.md, heard-call-plan.md and the release times in
dive.py, without seeing the scorer. Where the plan can be read in more than one
way, the main reading is the one that reproduces every count printed in the
plan. That choice used counts only, but a first run had already shown scores
under other readings. For prediction 3 the counts were checked before the score.
The main reading:
- The prior 5 s rate is the mean of five one-second logs, the baseline of the
  measure. The prior 2 s rate is the log of 1 degree plus half the net turn.
- Movement must cover 5 s before to 8 s after a moment, all that the measure
  uses. T-429 asked for 13 s before, which loses one call in prediction 3.
- Prediction 2 takes a coda's end from Duration, leaves out calls that start
  before the previous coda ended, compares pulse intervals as raw floats and
  keeps matched calls 2 s apart.
Two other readings of the prior rates follow for predictions 1 and 3.
"""
import csv
import hashlib
import sys
from collections import Counter, defaultdict
from itertools import product
from math import floor
from pathlib import Path
from types import SimpleNamespace

import numpy as np
from scipy.io import loadmat
from scipy.spatial.transform import Rotation, Slerp

# Suspected release times in file seconds, from dive.py. Stop 30 s before.
RELEASE = {"sw061b": 26830, "sw078a": 35600, "sw085a": 34260, "sw090b": 32485, "sw106a": 30655,
           "sw106b": 32175, "sw114b": 23390, "sw119a": 33470, "sw119b": 31620}
MONTHS = {"מרץ": "03", "מאי": "05"}  # the table spells some months in Hebrew
MAIN, LOGS, RATE = "main reading", "both rates as means of 1 s logs", "both rates as logs of the mean 1 s rate"


def load(folder):
    listed = Path(__file__).resolve().with_name("heard-call.sha256").read_text().split("\n")
    paths = {}
    for digest, name in (line.split() for line in listed if line):
        if hashlib.sha256((folder / name).read_bytes()).hexdigest() != digest:
            raise ValueError(f"{name}: unexpected version")
        paths[name.split("_")[-1][:4]] = folder / name
    by_tag = defaultdict(list)
    with (folder / "S19A/retag.csv").open(encoding="utf-8-sig", newline="") as stream:
        for row in csv.DictReader(stream):
            by_tag[row["Tag"]].append(row)
    tags = []
    for name, rows in sorted(by_tag.items()):
        names = Counter(r["Name"] for r in rows if r["Focal"] == "1.0")
        if not names:
            continue  # 133b credits no wearer, so it cannot be a listener
        rows.sort(key=lambda r: float(r["TsTo"]))
        columns = lambda key: np.array([[float(r[f"{key}{k}"] or 0) for k in range(1, 41)] for r in rows])
        day, month, year = rows[0]["Date"].split("-")
        g = SimpleNamespace(name=name, whale=names.most_common(1)[0][0],
                            date=f"{year}-{MONTHS.get(month, month)}-{day}")
        g.start = np.array([float(r["TsTo"]) for r in rows])
        g.end = g.start + columns("ICI").sum(1)
        g.stop = g.start + [float(r["Duration"]) for r in rows]
        g.wearer = np.array([r["Whale"] == "1" for r in rows])
        g.calls = np.flatnonzero([r["Focal"] == "0.0" and int(r["nClicks"]) >= 3 for r in rows])
        g.voice = np.array([np.median(x[x > 0]) for x in columns("IPI")])
        d = loadmat(paths[name[2:]], squeeze_me=True, variable_names=["p", "pitch", "roll", "head", "fs"])
        # Roll changes sign. Only then do gravity and the magnetic field stay put in fixed axes.
        angles = np.c_[d["head"], d["pitch"], -d["roll"]]
        g.ok = np.isfinite(np.c_[d["p"], angles]).all(1)
        q, g.depth = Rotation.from_euler("ZYX", np.where(g.ok[:, None], angles, 0)), d["p"]
        if d["fs"] != 10:
            old = np.arange(len(g.depth)) / d["fs"]
            new = np.arange(floor(10 * old[-1]) + 1) / 10
            q, g.depth, g.ok = Slerp(old, q)(new), np.interp(new, old, g.depth), np.interp(new, old, g.ok) == 1
        g.q = q.as_quat()
        g.n = min(len(g.depth), 10 * (RELEASE.get(name, 1e9) - 30))
        tags.append(g)
    return tags


def index(t):
    return floor(10 * t + 1e-7)


def covered(g, t, back=5):
    first, last = index(t) - 10 * back, index(t) + 80
    return first >= 0 and last < g.n and g.ok[first:last + 1].all()


def turn(g, i, j):
    """Degrees between the orientations at two samples."""
    a, b = g.q[i], g.q[j]
    b = b if a @ b >= 0 else -b
    return np.degrees(4 * np.arctan2(np.linalg.norm(a - b), np.linalg.norm(a + b)))


def before(g, t, reading=MAIN):
    """Log rotation rate over the previous 5 s and the previous 2 s."""
    i = index(t)
    steps = np.array([turn(g, i - k - 10, i - k) for k in range(0, 50, 10)])
    if reading == RATE:
        return np.log1p(steps.mean()), np.log1p(steps[:2].mean())
    logs = np.log1p(steps)
    return logs.mean(), logs[:2].mean() if reading == LOGS else np.log1p(turn(g, i - 20, i) / 2)


def measure(g, t, a):
    """Log rotation rate from a to a + 2 s, minus its mean over the previous 5 s."""
    i = index(t) + 10 * a
    return np.log1p(turn(g, i, i + 20) / 2) - before(g, t)[0]


def alike(g, s, t):
    """Depth within 5 m or 25%, and the same vertical direction over the previous 5 s."""
    i, j = index(s), index(t)
    way = [int(np.sign(v) * (abs(v) > .3)) for v in ((g.depth[k] - g.depth[k - 50]) / 5 for k in (i, j))]
    return way[0] == way[1] and abs(g.depth[i] - g.depth[j]) <= max(5, .25 * abs(g.depth[i]))


def starts(g, who, a, b):
    return ((g.start[who] >= a) & (g.start[who] <= b)).any()


def apart(t, others, gap):
    return all(abs(t - u) >= gap - 1e-6 for u in others)


def behind_lead(g):
    """The calls of T-429, chosen as in heard-call-plan.md."""
    quiet = lambda a, b: not ((g.start < b) & (g.end > a)).any()
    cues = []
    for s in g.start[g.calls]:
        if quiet(s - 3, s) and not starts(g, g.wearer, s, s + 8) and apart(s, cues[-1:], 13) and covered(g, s, 13):
            cues.append(s)
    pools = [[t for k in range(13, 601) for t in (s - k, s + k)
              if covered(g, t, 13) and quiet(t - 3, t + 8 + 1e-9) and alike(g, s, t)] for s in cues]
    used, count = list(cues), Counter()
    for _ in range(8):
        for s, pool in zip(cues, pools):
            t = next((t for t in pool if apart(t, used, 13)), None)
            if t is not None:
                used.append(t)
                count[s] += 1
    return [s for s in cues if count[s] >= 2]


def choose(g, calls, options, reading, tolerance, need, left):
    """Keep calls in time order, each with up to eight matches, nearest first."""
    kept = {}
    for s in calls:
        if starts(g, g.wearer, s, s + 4):
            left["wearer within 4 s"] += 1
        elif not covered(g, s):
            left["no movement"] += 1
        elif not apart(s, list(kept)[-1:], 4):
            left["overlap"] += 1
        else:
            found, own = [], before(g, s, reading)
            for t in options(s):
                if (apart(t, found, 2) and covered(g, t) and not starts(g, g.wearer, t, t + 4) and alike(g, s, t)
                        and np.abs(np.subtract(own, before(g, t, reading))).max() <= tolerance):
                    found.append(t)
                    if len(found) == 8:
                        break
            if len(found) >= need:
                kept[s] = found
            else:
                left["too few matches"] += 1
    return kept


def against_moments(g, blocked, reach, reading, tolerance, need, left):
    """Predictions 1 and 3. blocked lists (earlier calls, distance to keep from them)."""
    calls = [s for s in g.start[g.calls] if all(apart(s, others, gap) for others, gap in blocked)]
    options = lambda s: (t for k in range(5, reach + 1) for t in (s - k, s + k)
                         if not starts(g, g.calls, t - 2, t + 2))
    return choose(g, calls, options, reading, tolerance, need, left)


def against_calls(g, left):
    """Prediction 2."""
    wait, new, same = {}, [], []
    for a, b in zip(g.calls, g.calls[1:]):
        s, gap, change = g.start[b], g.start[b] - g.stop[a], abs(g.voice[b] - g.voice[a])
        if 0 <= gap <= 15 and (change <= .05 or change > .10):
            wait[s] = gap
            (same if change <= .05 else new).append(s)
    options = lambda s: (t for t in sorted(same, key=lambda t: abs(t - s))
                         if abs(t - s) <= 300 and abs(wait[t] - wait[s]) <= 2)
    return choose(g, new, options, MAIN, .5, 1, left)


def whale_groups(tags):
    """Join dates on which the same whale wore a tag."""
    group = {g.date: g.date for g in tags}
    for a, b in product(tags, tags):
        if a.whale == b.whale:
            old, new = group[a.date], group[b.date]
            group = {d: new if v == old else v for d, v in group.items()}
    return group


def flip(shares, groups):
    """One-sided p with whole groups flipped: 9,999 draws, then every combination."""
    total = np.array([sum(x - .5 for x, h in zip(shares, groups) if h == name) for name in sorted(set(groups))])
    draws = np.random.default_rng(1).choice([-1, 1], (9999, len(total))) @ total
    every = np.array(list(product([-1, 1], repeat=len(total)))) @ total
    low = total.sum() + 1e-9
    return f"{(1 + (draws <= low).sum()) / 10000:.4f} (all {(every <= low).mean():.4f})"


def report(title, tags, kept, left, score=True):
    sets = [(g, s, found) for g in tags for s, found in kept[g.name].items()]
    dates = [g.date for g, _, _ in sets]
    largest, size = Counter(dates).most_common(1)[0]

    def shares(value):
        pairs = ((value(g, s), np.array([value(g, t) for t in found])) for g, s, found in sets)
        return np.array([np.mean((x > y) + .5 * (x == y)) for x, y in pairs])

    print(f"\n{title}\n  {len(sets)} calls, {len({g.name for g, _, _ in sets})} tags, {len(set(dates))} dates, "
          f"{sum(len(f) for *_, f in sets)} matches, {size} calls on {largest}\n  left out: "
          + ", ".join(f"{k} {v}" for k, v in sorted(left.items())))
    print("  outranked before time zero: " + ", ".join(
        f"{shares(lambda g, t: before(g, t)[k]).mean():.1%} ({name})" for k, name in enumerate(("5 s", "2 s"))))
    if not score:
        return
    bins = {a: shares(lambda g, t: measure(g, t, a)) for a in (0, 2, 4, 6)}
    print("  mean share: " + ", ".join(f"{a}-{a + 2} s {x.mean():.2%}" for a, x in bins.items()))
    main, group = bins[2], whale_groups(tags)
    rest = [i for i, d in enumerate(dates) if d != largest]
    joined = [group[d] for d in dates]
    print(f"  2-4 s, p by date {flip(main, dates)}\n  p without {largest} {flip(main[rest], [dates[i] for i in rest])}, "
          f"share {main[rest].mean():.2%}\n  p by shared whale {flip(main, joined)}, {len(set(joined))} groups")
    print("  by date: " + ", ".join(f"{d} {np.mean([x for x, e in zip(main, dates) if e == d]):.1%} ({dates.count(d)})"
                                   for d in sorted(set(dates))))


def run(folder, score=True):
    tags = load(folder)
    print(sum(len(g.calls) for g in tags), "non-wearer codas of three or more clicks")
    lead = {g.name: behind_lead(g) for g in tags}
    print(sum(map(len, lead.values())), "calls behind the lead")
    left = Counter()
    first = {g.name: against_moments(g, [(lead[g.name], 13)], 60, MAIN, .3, 3, left) for g in tags}
    report(f"Prediction 1, {MAIN}", tags, first, left, score)
    left = Counter()
    report(f"Prediction 2, {MAIN}", tags, {g.name: against_calls(g, left) for g in tags}, left, score)
    for reading in (MAIN, LOGS, RATE):
        if reading != MAIN:
            left = Counter()
            report(f"Prediction 1, {reading}", tags, {g.name: against_moments(
                g, [(lead[g.name], 13)], 60, reading, .3, 3, left) for g in tags}, left, score)
        # Under every reading, leave out the calls that prediction 1 scored under the main one.
        left = Counter()
        report(f"Prediction 3, {reading}", tags, {g.name: against_moments(
            g, [(lead[g.name], 13), (first[g.name], 4)], 300, reading, .5, 2, left) for g in tags}, left, score)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    # A 10 degree roll must read as 10 degrees even when the body is nearly vertical.
    roll = SimpleNamespace(q=Rotation.from_euler("ZYX", [[1, 1.5, 0], [1, 1.5, np.radians(10)]]).as_quat())
    assert abs(turn(roll, 0, 1) - 10) < 1e-6
    run(Path(sys.argv[1]))

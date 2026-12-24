"""Do more or fewer whales hunt near the recorder in the hours after slow clicks than in the hours before?

    python3 hours.py table WORK SEASON      directions of all hunting whales, from the clicks of ../slow-listeners/slow.py, written to SEASON-around.csv
    python3 hours.py score SEASON [...]     the rule of hours-plan.md

Every hour with slow clicks counts, not only the first of a series: the first hour of a series is by choice an hour in which whales begin to be heard.
Whole hours are compared, because an hour was read only if its first recording had clicks. An hour that was not read had few or none and counts as 0."""
import csv
import json
import re
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "slow-listeners"))
import slow  # noqa: E402

HERE = Path(__file__).resolve().parent
FAR = 60                      # degrees between the caller and a whale that counts as another
SPANS = ((1, 3), (4, 12))     # hours, the first decides
MARGIN = 0.25                 # of the mean number of others


def recording(a):
    path, cal = a
    d = np.load(path)["d"]
    if len(d) >= 40:
        d, u = slow.lander.directions(d, cal, 11.8)
    if len(d) < 40:
        return path.stem, ""
    return path.stem, " ".join(f"{c:.0f}" for c, _ in slow.listeners(d[:, 0].astype(float), slow.lander.azel(u, cal["up"])[0], []))


def table(work, season):
    cal = {k: np.array(v) for k, v in json.loads((slow.HERE / "array.json").read_text())[season].items()}
    with Pool(4) as p, open(HERE / f"{season}-around.csv", "w") as f:
        f.write("recording,bearings\n")
        f.writelines(f"{n},{b}\n" for n, b in p.map(recording, [(q, cal) for q in sorted(Path(work).glob("clicks/*.npz"))], chunksize=20))


def hour(name):
    y, m, d, h = re.search(r"(\d{4})(\d\d)(\d\d)T(\d\d)", name).groups()
    return int(np.datetime64(f"{y}-{m}-{d}").astype(int)) * 24 + int(h)


def read(season):
    around, calls = {}, {}
    for r in csv.DictReader(open(HERE / f"{season}-around.csv")):
        around.setdefault(hour(r["recording"]), []).append(np.array(r["bearings"].split(), float))
    for r in csv.DictReader(open(slow.HERE / f"{season}-bouts.csv")):
        calls.setdefault(hour(r["recording"]), []).append(float(r["bearing"]))
    return around, calls


def others(around, h, callers):
    """whales in the mean recording of an hour, further than FAR from every caller"""
    if h not in around:
        return 0.0
    return np.mean([sum(min(abs(slow.turn(x - c)) for c in callers) > FAR for x in b) for b in around[h]])


def profile(season, lags):
    around, calls = read(season)
    hours = sorted(calls)
    return np.array([[others(around, h + k, calls[h]) for k in lags] for h in hours]), [f"{season}-{h // 168}" for h in hours]


def score(seasons):
    last = SPANS[-1][1]
    lags = np.arange(-last, last + 1)
    P, week = zip(*(profile(s, lags) for s in seasons))
    P, week = np.concatenate(P), np.unique(np.concatenate(week), return_inverse=True)[1]
    n = week.max() + 1
    draws = np.random.default_rng(0).integers(n, size=(10000, n))
    print(f"{' and '.join(seasons)}: {len(P)} hours with slow clicks in {n} weeks")
    print("  others in the hour -6 to +6: " + " ".join(f"{v:.2f}" for v in P.mean(0)[last - 6:last + 7]))
    for a, b in SPANS:
        after, before = P[:, last + a:last + b + 1].mean(1), P[:, last - b:last - a + 1].mean(1)
        s = np.array([np.bincount(week, x, n) for x in (after - before, (after + before) / 2, np.ones(len(P)))])
        value = lambda q: (q[0] / q[2], q[0] / q[1])
        e, share = value(s.sum(1))
        c, cs = (np.percentile(x, [2.5, 97.5]) for x in value(s[:, draws].sum(2)))
        print(f"  {a} to {b} hours, after less before: {e:+.3f} whales ({c[0]:+.3f} to {c[1]:+.3f}), {share:+.0%} ({cs[0]:+.0%} to {cs[1]:+.0%}) of {s[1].sum() / s[2].sum():.2f}")
        if (a, b) == SPANS[0]:
            print("  " + ("neither drawn nor driven away" if max(abs(cs)) < MARGIN else "DRAWN" if c[0] > 0 else "DRIVEN AWAY" if c[1] < 0 else "undecided"))


if __name__ == "__main__":
    table(*sys.argv[2:]) if sys.argv[1] == "table" else score(sys.argv[2:])

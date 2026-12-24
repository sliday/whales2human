"""checks.py TABLES CASES.csv ECHOES.csv OUT.csv: the three checks added to the plan after review.

TABLES as for score.py, CASES.csv its output, ECHOES.csv the output of echo.py. Prints: the score with peers that meet the quiet rule of a slow run at the same silence;
the score without 17 and 19 March 2017, and in and outside the visits that other plans have used; and whether the echo of the slow clicks fits their own stop better than the other
stops of the same date. OUT.csv gets one row per case and stop of its date. Nothing of score.py or echo.py is changed.
"""
import csv
import datetime as dt
import glob
import json
import sys
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import echo
from detect import WIDE, fetch
from score import FAULT, HERE, Stops, block, by_day, cases, chains, report, slow

name = lambda s: dt.datetime.fromtimestamp(s, dt.timezone.utc).strftime("%Y%m%d")


def clicks(task):
    """Slow clicks of one date, seconds since 1970."""
    folder, date = task
    u = dt.datetime.strptime(date, "%Y%m%d").replace(tzinfo=dt.timezone.utc).timestamp()
    parts = [np.empty((0, 5))]
    for f in sorted(glob.glob(f"{folder}/{date}_??.l.npy")):
        x = np.load(f)
        if max(len(x), len(np.load(f.replace(".l.npy", ".w.npy"), mmap_mode="r"))) <= FAULT:
            parts.append(x)
    t, a = slow(np.concatenate(parts))
    return date, (t + u, a)


def quiet(low, stop, begin, end, limit):
    """At most one slow click over the limit from 30 s to 1 s before `begin`, and at most one from `begin` to `end`."""
    t, a = low[name(stop)]
    count = lambda x, y: (a[np.searchsorted(t, stop + x) : np.searchsorted(t, stop + y)] > limit).sum()
    return count(begin - 30, begin - 1) <= 1 and count(begin, end) <= 1


class QuietStops(Stops):
    """Peers must also meet the quiet rule of the case, at the same silence and with the level limit of its first click."""

    def __init__(self, rows, overlap, low):
        super().__init__(rows, overlap)
        self.low = low

    def peers(self, i, age):
        s, (t, a) = self.s[i], self.low[name(self.stop[i])]
        limit = a[np.searchsorted(t, s["first"] - 1e-6)] - 6
        begin, end = s["first"] - s["stop"], s["fourth"] - s["stop"]
        p = super().peers(i, age)
        for j in np.flatnonzero(p):
            p[j] = quiet(self.low, self.stop[j], begin, end, limit)
        return p


def hunting(task):
    """The three strongest echoes of the last hunting clicks before a stop, as in echo.py."""
    folder, stop = task
    when = dt.datetime.strptime(stop, "%Y-%m-%dT%H:%M:%SZ")
    date, s = when.strftime("%Y%m%d"), when.hour * 3600 + when.minute * 60 + when.second
    if s < 200 or s > 86000:
        return []
    tab = np.concatenate([np.load(f"{folder}/{date}_{h:02d}.w.npy") for h in range((s - 150) // 3600, (s + 2) // 3600 + 1)])
    p = tab[(tab[:, 0] > s - 150) & (tab[:, 0] < s + 1.01)]
    last = p[max(chains(p), key=lambda c: p[c[-1], 0])]
    x = fetch(date, s - 64, s + 6)
    return echo.echoes(echo.stack(x, WIDE, last[last[:, 0] >= s - 60, 0] - (s - 64)), 3)


def everything(folder):
    """The stops of score.py and the slow clicks of every complete date."""
    have = {}
    for f in glob.glob(f"{folder}/*.l.npy"):
        have[Path(f).name[:8]] = have.get(Path(f).name[:8], 0) + 1
    groups = []
    for d in sorted(d for d in have if have[d] == 24):
        x = dt.datetime.strptime(d, "%Y%m%d")
        if groups and x - dt.datetime.strptime(groups[-1][-1], "%Y%m%d") == dt.timedelta(1):
            groups[-1].append(d)
        else:
            groups.append([d])
    with ProcessPoolExecutor(8) as pool:
        rows = sum((r[0] for r in pool.map(block, [(g, folder) for g in groups])), [])
        low = dict(pool.map(clicks, [(folder, d) for g in groups for d in g]))
    return rows, low


def same_date(folder, table, echoes, out):
    """Own stop against the other stops of the date."""
    stops = [r["stop_utc"] for r in csv.DictReader(open(table))]
    case = {r["stop_utc"]: ([float(v) for v in r["hunting_echoes_s"].split()], [float(v) for v in r["slow_echo_s"].split()]) for r in csv.DictReader(open(echoes))}
    use = [k for k, (h, s) in case.items() if h and s]
    days = {k[:10] for k in use}
    others = [s for s in stops if s[:10] in days and s not in use]
    with ThreadPoolExecutor(8) as pool:
        heard = dict(zip(others, pool.map(hunting, [(folder, s) for s in others])))
    heard.update({k: case[k][0] for k in use})
    fits = lambda k, j: any(abs(h - case[k][1][0]) <= echo.TOLERANCE for h in heard[j])
    lines, day, own, rest = [], [], [], []
    for k in use:
        peers = [j for j in stops if j[:10] == k[:10] and j != k and heard[j]]
        lines += [(k, j, int(fits(k, j))) for j in [k] + peers]
        if peers:
            day.append(k[:10])
            own.append(fits(k, k))
            rest.append([np.mean([fits(k, j) for j in q] or [np.nan]) for q in (peers, [j for j in peers if j in use])])
    with open(out, "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow("case_utc stop_utc fits".split())
        w.writerows(lines)
    if len(set(day)) < 2:
        return print("same date: too few cases")
    day, own, rest = np.unique(day, return_inverse=True)[1], np.array(own, float), np.array(rest)
    print(f"echo against the other stops of the date: {len(own)} cases, {int(own.sum())} fit, {own.mean():.3f} against {rest[:, 0].mean():.3f}", by_day(day, own, rest[:, 0]))
    k = np.isfinite(rest[:, 1])
    if k.any():
        print(f"   against the other cases of the date only: {k.sum()} cases, {own[k].mean():.3f} against {rest[k, 1].mean():.3f}", by_day(day, own, rest[:, 1]))


if __name__ == "__main__":
    folder, table, echoes, out = sys.argv[1:]
    rows, low = everything(folder)
    weights = np.array(json.load(open(HERE / "baseline.json")))
    apart = [r for r in rows if name(r["stop"]) not in ("20170317", "20170319")]
    for label, r in (("PEERS UNDER THE QUIET RULE", rows), ("the same without 17 and 19 March 2017", apart)):
        c = cases(QuietStops(r, 0.15, low), weights)
        report(label, c)
        print("   peers per case, median", np.median(c[:, 9]), "and", np.median(c[:, 10]), "of the same date")
    report("without 17 and 19 March 2017", cases(Stops(apart, 0.15), weights))
    shared = open(HERE / "dates-shared.txt").read().split()
    for label, keep in (
        ("dates outside the visits shared with #1651 and #1673", lambda d: d not in shared),
        ("dates in those visits", lambda d: d in shared),
    ):
        report(label, cases(Stops([r for r in rows if keep(name(r["stop"]))], 0.15), weights))
    same_date(folder, table, echoes, out)

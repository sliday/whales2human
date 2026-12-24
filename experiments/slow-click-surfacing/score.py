"""score.py TABLES OUT [--dates FILE] [--fit FILE]: slow clicks after the last hunting click, and what the caller does next.

Reads the hourly tables of detect.py. Writes OUT.csv, one row per stop of hunting, and prints the scores.
--fit also writes a refit of the background model to FILE. The score always uses baseline.json.
"""
import argparse
import csv
import datetime as dt
import glob
import json
import os
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
QUIET, DECIDE = 60, 60  # s: silence that makes a stop; earliest decision after it
HORIZON, BACK = 600, 2100  # s: no hunting for 10 min; hunting again before 35 min
SURFACE = 600  # s: silence that starts a new dive clock
RUN_AGE = 300  # s: the run must be complete within 5 min of the stop
CLOCKS = (15, 60)  # min: borders of the dive clock classes
MOVED = 5
FAULT = 60000  # pulses in one hour
AGES = (1, 1.5, 2, 3, 4, 5)  # min: background rows used to fit the model


def chains(p):
    """Chains of at least 8 pulses with a nearly equal gap of 0.35-1.7 s, up to 3 missed. No pulse is used twice."""
    t, a, tilt = p[:, 0], p[:, 1], p[:, 3]
    free, out = np.ones(len(t), bool), []

    def alike(x, y, limit):
        return free[y] and abs(a[y] - a[x]) <= limit and abs(tilt[y] - tilt[x]) <= limit

    def chain(i, j, k):
        c, gaps = [i, j, k], [t[j] - t[i], t[k] - t[j]]
        while True:
            h, found = np.median(gaps[-5:]), None
            for m in range(1, 5):
                due, slack = t[c[-1]] + m * h, 0.14 * h * (1 + 0.35 * (m - 1))
                near = [q for q in range(*np.searchsorted(t, [due - slack, due + slack])) if q > c[-1] and alike(c[-1], q, 7)]
                if near:
                    found = min(near, key=lambda q: abs(t[q] - due))
                    break
            if found is None:
                return c
            gaps.append((t[found] - t[c[-1]]) / m)
            c.append(found)

    def best_from(i):
        best = []
        for j in range(*np.searchsorted(t, [t[i] + 0.35, t[i] + 1.7])):
            if not alike(i, j, 5):
                continue
            g = t[j] - t[i]
            for k in range(*np.searchsorted(t, [t[j] + 0.9 * g, t[j] + 1.1 * g])):
                if alike(j, k, 5):
                    c = chain(i, j, k)
                    if len(c) > len(best):
                        best = c
                    if len(c) >= 8:
                        return best
        return best

    for i in range(len(t)):
        if free[i]:
            c = best_from(i)
            if len(c) >= 8:
                free[c] = False
                out.append(c)
    return out


def trains(p):
    """Hunting trains by start time: start, end, median gap, spread of the gaps, median level."""
    h = []
    for c in chains(p):
        d = np.diff(p[c, 0])
        g = np.median(d)
        h.append((p[c[0], 0], p[c[-1], 0], g, np.std(d / np.maximum(np.round(d / g), 1)) / g, np.median(p[c, 1])))
    h = np.array(h).reshape(-1, 5)
    h = h[(h[:, 4] >= 9) & (h[:, 3] <= 0.12) & (h[:, 2] >= 0.4) & (h[:, 2] <= 1.7)]
    return h[np.argsort(h[:, 0], kind="stable")]


def slow(q):
    """Low, short pulses: time and level."""
    k = (q[:, 1] >= 8.5) & (q[:, 2] <= 25) & (q[:, 3] >= 9) & (q[:, 4] <= np.maximum(6, q[:, 3] - 7))
    return q[k, 0], q[k, 1]


def first_run(t, a, start, end):
    """Earliest four slow clicks with equal gaps of 4-10 s after `start`, complete by `end`.

    Pulses above the first click's level - 6 dB count as others: at most one in the 30 s before the run and
    at most one inside it, where an echo within 0.6 s after a click of the run is excepted.
    """
    best = None

    def grow(c, others):
        nonlocal best
        if len(c) == 4:
            g = np.diff(t[c])
            if (abs(g - np.median(g)) <= 0.06 * np.median(g)).all() and np.median(a[c]) >= 10 and np.ptp(a[c]) <= 8:
                best = c
            return
        for j in range(c[-1] + 1, len(t)):
            wait = t[j] - t[c[-1]]
            if others > 1 or wait > 10 or t[j] > end or (best is not None and t[j] >= t[best[-1]]):
                return
            fits = len(c) < 2 or abs(wait - (t[c[-1]] - t[c[-2]])) <= 0.13 * (t[c[-1]] - t[c[-2]])
            if wait >= 4 and fits and abs(a[j] - a[c[0]]) <= 8:
                grow(c + [j], others)
            others += wait > 0.6 and a[j] > a[c[0]] - 6

    for s in range(*np.searchsorted(t, [start, end], side="right")):
        i, k = np.searchsorted(t, [t[s] - 30, t[s] - 1])
        if (a[i:k] > a[s] - 6).sum() <= 1:
            grow([s], 0)
    return best


def block(task):
    """One stretch of consecutive dates: a row per stop of hunting, then the same with moved slow pulses."""
    dates, folder = task
    parts, hours = {"w": [], "l": []}, set()
    for d in dates:
        u = dt.datetime.strptime(d, "%Y%m%d").replace(tzinfo=dt.timezone.utc).timestamp()
        for f in sorted(glob.glob(f"{folder}/{d}_??.w.npy")):
            pair = [np.load(f[:-5] + k + ".npy") for k in "wl"]
            if max(map(len, pair)) > FAULT:  # a dropout: this hour counts as not recorded
                continue
            hours.add(u + 3600 * int(f[-8:-6]))
            for k, x in zip("wl", pair):
                x[:, 0] += u
                parts[k].append(x)
    if not hours:
        return [[]] * (1 + MOVED)
    h = trains(np.concatenate(parts["w"]))
    t, a = slow(np.concatenate(parts["l"]))
    out = [stops(h, t, a, hours)]
    for seed in range(MOVED):  # chance control: every slow pulse moved by up to 8 s
        m = t + np.random.default_rng(seed).uniform(-8, 8, len(t))
        o = np.argsort(m)
        out.append(stops(h, m[o], a[o], hours))
    return out


def stops(h, t, a, hours):
    rows, surfaced = [], np.nan
    ends = np.maximum.accumulate(h[:, 1]) if len(h) else []
    for i in range(len(h)):
        if i < len(h) - 1 and h[i + 1, 0] <= ends[i] + QUIET:
            continue
        stop, after = ends[i], h[i + 1, 0] if i < len(h) - 1 else np.inf
        end = stop // 3600 * 3600 + 3600
        begin = end - 3600
        while end in hours:
            end += 3600
        while begin - 3600 in hours:
            begin -= 3600
        after = after if after <= end else np.inf
        if stop - begin >= 3600 and end - stop >= QUIET:
            past = h[(h[:, 1] > stop - 3600) & (h[:, 0] < stop)]
            grid = np.arange(stop - 3600, stop, 5.0)
            count = ((past[:, 0][:, None] <= grid) & (past[:, 1][:, None] > grid)).sum(0)
            run = first_run(t, a, stop, min(after, end, stop + RUN_AGE))
            row = dict(stop=stop, after=after, end=end, hunting=(count > 0).mean(), overlap=(count > 1).mean())
            row.update(level=np.median(past[past[:, 1] > stop - 600, 4]), clock=(stop - surfaced) / 60)
            row.update(first=t[run[0]] if run else np.nan, fourth=t[run[3]] if run else np.nan)
            row.update(gap=np.median(np.diff(t[run])) if run else np.nan, loud=np.median(a[run]) if run else np.nan)
            rows.append(row)
        if after - stop >= SURFACE:
            surfaced = after if np.isfinite(after) else np.nan  # the record broke off: not known
    return rows


def features(s, age):
    clock = 30.0 if np.isnan(s["clock"]) else s["clock"]
    return [1, np.log(age), min(clock, 60) / 30, float(clock > 60), (s["level"] - 11) / 3, s["hunting"], s["overlap"]]


class Stops:
    def __init__(self, rows, overlap):
        self.s = [r for r in rows if r["hunting"] >= 0.1 and r["overlap"] <= overlap]
        col = lambda k: np.array([r[k] for r in self.s])
        self.stop, self.after, self.end, self.level, clock = map(col, ("stop", "after", "end", "level", "clock"))
        self.day = self.stop // 86400
        self.clock = np.where(np.isnan(clock), -1, np.digitize(np.nan_to_num(clock), CLOCKS))
        self.age = np.maximum(col("fourth") - self.stop, DECIDE)  # nan without a run
        self.age[self.stop + self.age >= np.minimum(self.after, self.end)] = np.nan  # hunting is back before the decision

    def outcome(self, i, age, horizon=HORIZON):
        """(no hunting for the horizon, hunting again between the horizon and 35 min); None if the record ends first."""
        wait = self.after[i] - self.stop[i] - age
        if min(wait, self.end[i] - self.stop[i] - age) < horizon and not wait < horizon:
            return None
        known = wait < BACK or self.end[i] - self.stop[i] - age >= BACK
        return float(wait >= horizon), float(horizon <= wait < BACK) if known else None

    def peers(self, i, age):
        """Stops still silent at this age with no run completed by then."""
        still = np.minimum(self.after, self.end) - self.stop > age
        return still & ~(self.age <= age) & (np.arange(len(self.s)) != i)

    def matched(self, i, age):
        p = self.peers(i, age) & (self.day != self.day[i]) & (abs(self.level - self.level[i]) <= 3)
        c = p & (self.clock == self.clock[i])
        return np.flatnonzero(c if c.sum() >= 10 else p)

    def same_day(self, i, age):
        return np.flatnonzero(self.peers(i, age) & (self.day == self.day[i]))


def background(st):
    x, y = [], []
    for i, s in enumerate(st.s):
        for age in AGES:
            if min(st.after[i], st.end[i]) - st.stop[i] <= age * 60 or st.age[i] <= age * 60:
                break
            o = st.outcome(i, age * 60)
            if o:
                x.append(features(s, age))
                y.append(o[0])
    return np.array(x), np.array(y)


def fit(x, y):
    """Logistic model by Newton steps with a ridge of 1 on every weight but the first."""
    w, ridge = np.zeros(x.shape[1]), np.diag([0.0] + [1.0] * (x.shape[1] - 1))
    for _ in range(50):
        p = 1 / (1 + np.exp(-x @ w))
        w = w - np.linalg.solve((x * (p * (1 - p))[:, None]).T @ x + ridge, x.T @ (p - y) + ridge @ w)
    return w


def by_day(day, y, expected):
    """Mean of the date means of y - expected, its standard error and a one-sided p, the larger of two.

    First p: the signs of the date means are turned at random. Second p: y is drawn from `expected`,
    where all cases of a date share one random number.
    """
    k = np.isfinite(y) & np.isfinite(expected)
    y, expected, (days, at) = y[k], expected[k], np.unique(day[k], return_inverse=True)
    means = lambda v: (np.apply_along_axis(lambda r: np.bincount(at, r), -1, v) / np.bincount(at))
    d = means(y - expected)
    if len(d) < 2:
        return f"on {len(d)} date, no test"
    rng = np.random.default_rng(1)
    signs = rng.choice([-1, 1], (200000, len(d))) if len(d) > 16 else 1 - 2 * (np.arange(2 ** len(d))[:, None] >> np.arange(len(d)) & 1)
    luck = means((rng.random((20000, len(d)))[:, at] < expected) - expected)
    p = [((draw >= d.mean() - 1e-9).sum() + 1) / (len(draw) + 1) for draw in (signs @ d / len(d), luck.mean(1))]
    return f"dates {len(d)}, difference {d.mean():.3f}, se {d.std(ddof=1) / len(d) ** 0.5:.3f}, p {max(p):.5f} (signs {p[0]:.5f}, luck {p[1]:.5f})"


def cases(st, weights, horizon=HORIZON):
    out = []
    mean = lambda idx, age, k: np.mean([v[k] for v in (st.outcome(j, age, horizon) for j in idx) if v and v[k] is not None] or [np.nan])
    for i in np.flatnonzero(np.isfinite(st.age)):
        age, o = st.age[i], st.outcome(i, st.age[i], horizon)
        if o is None:
            continue
        m, d = st.matched(i, age), st.same_day(i, age)
        model = 1 / (1 + np.exp(-np.dot(features(st.s[i], age / 60), weights))) if weights is not None else np.nan
        back = np.nan if o[1] is None else o[1]
        out.append((i, st.day[i], age, o[0], mean(m, age, 0), mean(d, age, 0), model, back, mean(m, age, 1), len(m), len(d)))
    return np.array(out, float).reshape(-1, 11)


def report(name, c):
    if not len(c):
        return print(name, "no cases")
    y = c[:, 3]
    print(f"{name}: {len(c)} cases on {len(np.unique(c[:, 1]))} dates, no hunting for 10 min {int(y.sum())}/{len(y)} = {y.mean():.3f}")
    for label, col, target in (("matched", 4, y), ("same date", 5, y), ("model", 6, y), ("back in 10-35 min, matched", 8, c[:, 7])):
        k = np.isfinite(c[:, col]) & np.isfinite(target)
        if k.any():
            print(f"   {label}: {target[k].mean():.3f} against {c[k, col].mean():.3f}", by_day(c[:, 1], target, c[:, col]))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("tables")
    ap.add_argument("out")
    ap.add_argument("--dates")
    ap.add_argument("--fit")
    o = ap.parse_args()
    have = {}
    for f in glob.glob(f"{o.tables}/*.l.npy"):
        have[os.path.basename(f)[:8]] = have.get(os.path.basename(f)[:8], 0) + 1
    wanted = set(open(o.dates).read().split()) if o.dates else set(have)
    dates = sorted(d for d in have if have[d] == 24 and d in wanted)
    groups = []
    for d in dates:
        x = dt.datetime.strptime(d, "%Y%m%d")
        if groups and x - dt.datetime.strptime(groups[-1][-1], "%Y%m%d") == dt.timedelta(1):
            groups[-1].append(d)
        else:
            groups.append([d])
    with ProcessPoolExecutor(8) as pool:
        rows, *moved = [sum(x, []) for x in zip(*pool.map(block, [(g, o.tables) for g in groups]))]
    print(len(dates), "complete days of", len(wanted), "|", len(rows), "stops of hunting")
    main = Stops(rows, 0.15)
    if o.fit:
        x, y = background(main)
        json.dump([round(v, 4) for v in fit(x, y)], open(o.fit, "w"))
        print("model fitted on", len(y), "rows, mean", y.mean().round(3))
    weights = np.array(json.load(open(HERE / "baseline.json")))
    print(len(main.s), "eligible stops")
    c = cases(main, weights)
    report("MAIN", c)
    if len(c):
        top = max(np.unique(c[:, 1]), key=lambda q: (c[:, 1] == q).sum())
        report("without the date with most cases", c[c[:, 1] != top])
    report("any overlap", cases(Stops(rows, 1.0), weights))
    report("overlap up to 0.05", cases(Stops(rows, 0.05), weights))
    for m in (5, 15, 20):
        z = cases(main, None, m * 60)
        print(f"horizon {m} min: {z[:, 3].mean():.3f} against {np.nanmean(z[:, 4]):.3f}", by_day(z[:, 1], z[:, 3], z[:, 4]))
    winter = [(lambda x: x.year - (x.month < 7))(dt.datetime.fromtimestamp(q * 86400, dt.timezone.utc)) for q in c[:, 1]]
    for w in sorted(set(winter)):
        report(f"winter from {w}", c[np.array(winter) == w])
    print("chance runs with moved pulses:", [int(np.isfinite(Stops(m, 0.15).age).sum()) for m in moved], "against", int(np.isfinite(main.age).sum()))
    chosen = {int(i): r for i, r in zip(c[:, 0], c)}
    with open(o.out + ".csv", "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow("stop_utc hunting overlap level clock_min first_s decision_s gap_s loud_db next_hunt_min record_left_min quiet_10 matched same_day model".split())
        z = lambda x, n=2: "" if not np.isfinite(x) else f"{x:.{n}f}"
        for i, s in enumerate(main.s):
            r = chosen.get(i)
            tail = ["", "", "", ""] if r is None else [int(r[3]), z(r[4], 3), z(r[5], 3), z(r[6], 3)]
            when = dt.datetime.fromtimestamp(s["stop"], dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
            w.writerow([when, z(s["hunting"]), z(s["overlap"]), z(s["level"], 1), z(s["clock"], 1), z(s["first"] - s["stop"], 1), z(main.age[i], 1), z(s["gap"]), z(s["loud"], 1), z((s["after"] - s["stop"]) / 60, 1), z((s["end"] - s["stop"]) / 60, 1)] + tail)

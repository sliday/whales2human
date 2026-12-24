"""Second program for experiments/joining-when-busy-plan.md. Imports nothing from this repository.

    python3 -s -E experiments/joining_when_busy_check.py "$D" [--studies 1000] [--procs 8]

It reads the two tables itself, applies the rules written in join-cycle-plan.md, deletes a date's or a
wearer's starts and refits. The planted worlds use other random numbers than the first program and
draw each start by its probability.
"""
import argparse
import csv
import hashlib
import math
import multiprocessing as mp
import os
from bisect import bisect_right
from collections import Counter, defaultdict
from decimal import Decimal
from fractions import Fraction
from pathlib import Path
from statistics import median

for _v in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import numpy as np  # noqa: E402

S = 10 ** 16                               # one second; the table has at most 16 decimals
TABLE, DAYS = "S19A/dswp-2014-2016-retagged-maor-2025.csv", "S01/DominicaCodas.csv"
BIG = "02-03-2015"                         # the table writes the day first


def read(root):
    want = {}
    for line in Path(__file__).with_name("own-cycle.sha256").read_text().splitlines():
        if line.split():
            digest, name = line.split()
            want[name] = digest
    for name in (TABLE, DAYS):
        assert hashlib.sha256((root / name).read_bytes()).hexdigest() == want[name], name
    with open(root / DAYS, encoding="utf-8-sig", newline="") as f:
        day = {r["codaNUM2018"]: r["Date"].strip().replace("/", "-") for r in csv.DictReader(f)}
    tags = defaultdict(list)
    with open(root / TABLE, encoding="utf-8-sig", newline="") as f:
        for i, r in enumerate(csv.DictReader(f)):
            n, t = int(r["nClicks"]), int(Decimal(r["TsTo"].strip()) * S)
            gaps = [int(Decimal(r[f"ICI{k}"].strip()) * S) for k in range(1, min(n, 41))]
            good = next((k for k, g in enumerate(gaps) if g <= 0), len(gaps))
            pulse = [Fraction(x) for k in range(1, 41) if (x := (r[f"IPI{k}"] or "").strip())]
            pulse = [x for x in pulse if x > 0 and x != 65535]
            tags[r["Tag"]].append(dict(
                i=i, n=n, gaps=gaps, on=t, off=t + sum(gaps[:good]), whole=n <= 40 and good == n - 1,
                who={"1.0": "wearer", "0.0": "other"}.get(r["Focal"].strip()), idn=r["IDN"].strip(),
                pulse=median(pulse) if pulse else None,
                voice=(r["REC"].strip(), r["Whale"].strip()), day=day.get(r["codaNUM2018"])))
    return tags


def doubles(tags, date):
    """Rows of two tags on one date with equal gaps within 2 ms, one of them a wearer's."""
    bad, by = set(), defaultdict(list)
    for t in tags:
        for r in tags[t]:
            by[date[t], r["n"]].append((t, r))
    for near in by.values():
        for t, r in near:
            if r["who"] == "wearer":
                for u, q in near:
                    if u != t and all(abs(x - y) <= S // 500 for x, y in zip(r["gaps"], q["gaps"])):
                        bad |= {r["i"], q["i"]}
    return bad


def within(times, low, high):
    return bisect_right(times, high) - bisect_right(times, low)


def silences(rows, bad):
    """(start of the silence, its length, did a start end it, voice) of every silence that counts."""
    rows = sorted(rows, key=lambda r: (r["on"], r["i"]))
    bout, end, far = {}, {}, None
    for r in rows:
        if far is None or r["on"] > far + 30 * S:
            k, far = len(end), r["off"]
        far = max(far, r["off"])
        bout[r["i"]], end[k] = k, far
    hidden = [(r["off"], r["off"] + 3 * S) for r in rows if r["who"] == "wearer" and not r["whole"]]
    marked = [(r["on"], r["off"]) for r in rows if r["i"] in bad]
    lines = defaultdict(list)
    for r in rows:
        if r["who"] == "other":
            lines[r["voice"]].append(r)
    for voice, own in lines.items():
        for r, q in zip(own, own[1:] + [None]):
            e = r["off"]
            if not r["whole"] or r["i"] in bad or (q and q["on"] <= e) or any(a <= e < b for a, b in hidden):
                continue
            stop, hit = min(e + 60 * S, end[bout[r["i"]]]), False
            if q and bout[q["i"]] == bout[r["i"]] and q["on"] <= stop:
                stop, hit = q["on"], True
            cuts = [a for a, _ in hidden + marked if e < a < stop]
            if cuts:
                stop, hit = min(cuts), False
            skip = (q and q["i"] in bad and q["on"] <= stop) or any(a <= e and b >= e - 60 * S for a, b in marked)
            if not skip and stop > e:
                yield e, stop - e, hit, voice


def cases(tags, date, bad, no_near=False):
    """Per start: day, wearer, and [cue, end, wearer's rate, busy, other start] of each silence, the real one first."""
    out = []
    for t in sorted(tags):
        rows = tags[t]
        own = [r for r in rows if r["who"] == "wearer"]
        if not own:
            continue
        mark = [r["pulse"] for r in own if r["i"] not in bad and r["pulse"] is not None]
        if no_near and len(mark) >= 10:
            mark = median(mark)
            rows = [dict(r, who=None) if r["who"] == "other" and r["pulse"] is not None
                    and abs(r["pulse"] - mark) <= Fraction(1, 10) else r for r in rows]
        good = [r for r in rows if r["i"] not in bad]
        w_on = sorted(r["on"] for r in good if r["who"] == "wearer")
        w_off = sorted(r["off"] for r in good if r["who"] == "wearer" and r["whole"])
        of = defaultdict(list)
        for r in good:
            if r["who"] == "other":
                of[r["voice"]].append(r["on"])
        for v in of.values():
            v.sort()
        quiet = list(silences(rows, bad))
        idn = Counter(r["idn"] for r in own).most_common(1)[0][0]

        def look(now, voice):
            rest = [v for k, v in of.items() if k != voice]
            return (within(w_on, now - S, now) > 0, within(w_off, now - 2 * S, now) > 0,
                    math.log1p(within(w_on, now - 60 * S, now - S)),
                    math.log1p(sum(within(v, now - 60 * S, now - S) for v in rest)),
                    any(within(v, now - S, now) for v in rest))
        for e, long, hit, voice in quiet:
            if hit:
                risk = [(e, voice)] + [(a, v) for a, b, _, v in quiet if b >= long and v == voice and a != e]
                if len(risk) > 1:
                    out.append((date[t], idn, np.array([look(a + long, v) for a, v in risk], float)))
    return out


class Fit:
    """Penalised partial likelihood. First column: cue x (busy - the day's mean of busy after a cue)."""

    def __init__(self, data):
        self.days, self.whales = (np.array([c[k] for c in data]) for k in (0, 1))
        size = [len(c[2]) for c in data]
        self.first = np.cumsum([0] + size[:-1])
        self.set = np.repeat(np.arange(len(size)), size)
        X, share = np.concatenate([c[2] for c in data]), np.repeat(1 / np.array(size), size)
        slope = np.zeros(len(X))
        for g in np.unique(self.days):
            k = (self.days[self.set] == g) & (X[:, 0] == 1)
            if k.any():
                slope[k] = X[k, 3] - (share[k] * X[k, 3]).sum() / share[k].sum()
        self.X, self.share = np.column_stack([slope, X]), share

    def solve(self, seen, keep=None, b=None, no_slope=False):
        p = self.X.shape[1]
        b = np.zeros(p) if b is None else b.copy()
        keep = np.ones(len(self.first), bool) if keep is None else keep
        on = keep[self.set]
        size = np.bincount(self.set[on], minlength=len(keep))[keep]
        X, first, rep = self.X[on], np.r_[0, np.cumsum(size)[:-1]], np.repeat(np.arange(len(size)), size)
        goal, low = self.X[seen][keep].sum(0), int(no_slope)
        for _ in range(60):
            q = np.exp(X @ b)
            q /= np.add.reduceat(q, first)[rep]
            Q = X * q[:, None]
            m = np.add.reduceat(Q, first)
            g, H = goal - m.sum(0) - b, X.T @ Q - m.T @ m + np.eye(p)
            step = np.linalg.solve(H[low:, low:], g[low:])
            b[low:] += step
            if np.abs(step).max() < 1e-8:
                return b
        raise RuntimeError("no convergence")

    def error(self, seen, groups, b):
        """Leave out each date or wearer that has something to say about the slope."""
        say = [g for g in np.unique(groups) if np.ptp(self.X[groups[self.set] == g, 0]) > 1e-9]
        v = np.array([self.solve(seen, groups != g, b)[0] for g in say])
        return math.sqrt((len(v) - 1) / len(v) * ((v - v.mean()) ** 2).sum()), len(v)


_W = {}


def study(job):
    kind, k = job
    F, b0, sd = _W["F"], _W["b0"], _W["sd"]
    rng = np.random.default_rng([77, kind, k])
    names, at = np.unique((F.days, F.whales)[kind], return_inverse=True)
    u, v = rng.normal(0, .6, len(names)), rng.normal(0, sd, len(names))
    e = F.X @ b0 + u[at][F.set] * F.X[:, 1] + v[at][F.set] * F.X[:, 0]
    p = np.exp(e)
    p /= np.add.reduceat(p, F.first)[F.set]
    run = np.cumsum(p)
    base, last = np.r_[0, run][F.first], np.r_[F.first[1:], len(p)] - 1
    seen = np.clip(np.searchsorted(run, base + rng.random(len(base)) * (run[last] - base), "right"), F.first, last)
    b = F.solve(seen, b=b0)
    return b[0], F.error(seen, F.days, b)[0], F.error(seen, F.whales, b)[0]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("root", type=Path)
    ap.add_argument("--sd", type=float, default=0.3)
    ap.add_argument("--studies", type=int, default=1000)
    ap.add_argument("--procs", type=int, default=8)
    a = ap.parse_args()
    tags = read(a.root)
    date = {t: c.most_common(1)[0][0] for t in tags if (c := Counter(r["day"] for r in tags[t] if r["day"]))}
    tags = {t: r for t, r in tags.items() if t in date}
    bad = doubles(tags, date)
    every = cases(tags, date, bad)
    F = Fit([c for c in every if c[0] != BIG])
    b = F.solve(F.first)
    (sd, nd), (sw, nw) = F.error(F.first, F.days, b), F.error(F.first, F.whales, b)
    print(f"13 days: {len(F.first)} starts, slope {b[0]:+.4f}, error by date {sd:.4f} ({nd}), by wearer {sw:.4f} ({nw})")
    N = Fit([c for c in cases(tags, date, bad, True) if c[0] != BIG])
    print(f"1. without the suspicious calls: {len(N.first)} starts, slope {N.solve(N.first)[0]:+.4f}")
    G = Fit([c for c in every if c[0] == BIG])
    print(f"9. inside {BIG}: {len(G.first)} starts, slope {G.solve(G.first)[0]:+.4f}")
    A = Fit(every)
    b14 = A.solve(A.first)
    print(f"post hoc, all 14 days: slope {b14[0]:+.4f}, error by date {A.error(A.first, A.days, b14)[0]:.4f}, "
          f"by wearer {A.error(A.first, A.whales, b14)[0]:.4f}")
    for title, f in (("13 days", F), (BIG, G)):
        n = np.rint(np.expm1(f.X[:, 4]))
        for name, on in (("no other call", n == 0), ("one or two", (n > 0) & (n < 3)), ("three or more", n > 2)):
            cue = (f.X[:, 1] == 1) & on
            O, E = int(cue[f.first].sum()), (cue * f.share).sum()
            print(f"8. {title}, {name:14s}: joins {O:3d}, expected {E:7.2f}, ratio {O / E:.2f}")
    _W.update(F=F, b0=F.solve(F.first, no_slope=True), sd=a.sd)
    with mp.get_context("fork").Pool(a.procs) as pool:
        for kind, name in enumerate(("days differ", "wearers differ")):
            r = np.array(pool.map(study, [(kind, k) for k in range(a.studies)], 10))
            print(f"no slope, {name}: calibrated p by date {(r[:, 0] / r[:, 1] <= b[0] / sd).mean():.4f}, "
                  f"by wearer {(r[:, 0] / r[:, 2] <= b[0] / sw).mean():.4f}")


if __name__ == "__main__":
    main()

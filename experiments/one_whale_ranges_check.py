"""Second program for experiments/one-whale-ranges-plan.md. Imports nothing from this repository.

    python3 -s -E experiments/one_whale_ranges_check.py "$D" T-465 --tau 0.3 [--studies 1000] [--procs 6]
    python3 -s -E experiments/one_whale_ranges_check.py "$D" T-548 --tau 0.6
    ... --days                                                         # each date alone, 1 s

It reads the two tables itself, applies the rules written in own-cycle-plan.md and join-cycle-plan.md,
deletes a date's or a wearer's starts and refits. The planted worlds use other random numbers than the
first program and draw each start by its probability.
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
from pathlib import Path

for _v in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import numpy as np  # noqa: E402

S = 10 ** 16                               # one second; the table has at most 16 decimals
FILES = {"S19A/dswp-2014-2016-retagged-maor-2025.csv": None, "S01/DominicaCodas.csv": None}
T975 = {12: 2.178813, 13: 2.160369, 14: 2.144787}


def read(root):
    for line in Path(__file__).with_name("own-cycle.sha256").read_text().splitlines():
        if line.split():
            want, name = line.split()
            assert hashlib.sha256((root / name).read_bytes()).hexdigest() == want, name
            FILES[name] = want
    assert all(FILES.values())
    with open(root / "S01/DominicaCodas.csv", encoding="utf-8-sig", newline="") as f:
        day = {r["codaNUM2018"]: r["Date"].strip().replace("/", "-") for r in csv.DictReader(f)}
    tags = defaultdict(list)
    with open(root / "S19A/dswp-2014-2016-retagged-maor-2025.csv", encoding="utf-8-sig", newline="") as f:
        for i, r in enumerate(csv.DictReader(f)):
            n, t = int(r["nClicks"]), int(Decimal(r["TsTo"].strip()) * S)
            gaps = [int(Decimal(r[f"ICI{k}"].strip()) * S) for k in range(1, min(n, 41))]
            good = 0
            while good < len(gaps) and gaps[good] > 0:
                good += 1
            tags[r["Tag"]].append(dict(
                i=i, n=n, gaps=gaps, on=t, off=t + sum(gaps[:good]), whole=n <= 40 and good == n - 1,
                who={"1.0": "wearer", "0.0": "other"}.get(r["Focal"].strip()), idn=r["IDN"].strip(),
                voice=(r["Tag"], r["REC"].strip(), r["Whale"].strip()), day=day.get(r["codaNUM2018"])))
    return tags


def doubles(tags, date):
    """Rows of two tags on one date with equal gaps within 2 ms, one of them a wearer's."""
    bad = set()
    for d in set(date.values()):
        near = [(t, r) for t in tags if date[t] == d for r in tags[t]]
        by_n = defaultdict(list)
        for t, r in near:
            by_n[r["n"]].append((t, r))
        for t, r in near:
            if r["who"] == "wearer":
                for u, q in by_n[r["n"]]:
                    if u != t and all(abs(x - y) <= S // 500 for x, y in zip(r["gaps"], q["gaps"])):
                        bad |= {r["i"], q["i"]}
    return bad


def within(times, low, high):
    return bisect_right(times, high) - bisect_right(times, low)


def silences(rows, bad, which):
    """(start of the silence, its length, did a start end it, voice) of every silence that counts."""
    rows = sorted(rows, key=lambda r: (r["on"], r["i"]))
    bout, end, far = {}, {}, None
    for r in rows:
        if far is None or r["on"] > far + 30 * S:
            k = len(end)
            far = r["off"]
        far = max(far, r["off"])
        bout[r["i"]], end[k] = k, far
    mine, rival, unknown = ("wearer", "other", 7) if which == "T-465" else ("other", "wearer", 3)
    hidden = [(r["off"], r["off"] + unknown * S) for r in rows if r["who"] == rival and not r["whole"]]
    marked = [(r["on"], r["off"]) for r in rows if r["i"] in bad]
    lines = defaultdict(list)
    for r in rows:
        if r["who"] == mine:
            lines["wearer" if which == "T-465" else r["voice"]].append(r)
    for voice, own in lines.items():
        for r, q in zip(own, own[1:] + [None]):
            e = r["off"]
            if not r["whole"] or r["i"] in bad or (q and q["on"] <= e) or any(a <= e < b for a, b in hidden):
                continue
            stop, hit = min(e + 60 * S, end[bout[r["i"]]]), False
            if q and bout[q["i"]] == bout[r["i"]] and q["on"] <= stop:
                stop, hit = q["on"], True
            cuts = [a for a, _ in hidden if e < a < stop]
            if which == "T-548":
                cuts += [a for a, _ in marked if e < a < stop]
            if cuts:
                stop, hit = min(cuts), False
            if which == "T-465":
                skip = (q and q["i"] in bad) or any(a <= stop and b >= e - 60 * S for a, b in marked)
            else:
                skip = (q and q["i"] in bad and q["on"] <= stop) or any(a <= e and b >= e - 60 * S for a, b in marked)
            if not skip and stop > e:
                yield e, stop - e, hit, voice


def cases(root, which):
    tags = read(root)
    date = {t: c.most_common(1)[0][0] for t in tags if (c := Counter(r["day"] for r in tags[t] if r["day"]))}
    tags = {t: r for t, r in tags.items() if t in date}
    bad, out, days, whales = doubles(tags, date), [], [], []
    for t in sorted(tags):
        rows = tags[t]
        ids = Counter(r["idn"] for r in rows if r["who"] == "wearer")
        if not ids:
            continue
        def times(who, key, bads=False):
            return sorted((r[key]) for r in rows if r["who"] == who and (bads or r["i"] not in bad)
                          and (key == "on" or r["whole"]))
        w_on, w_off, o_on = times("wearer", "on"), times("wearer", "off"), times("other", "on")
        o_off = times("other", "off", True)
        of = defaultdict(list)
        for r in rows:
            if r["who"] == "other" and r["i"] not in bad:
                of[r["voice"]].append(r["on"])
        of = {k: sorted(v) for k, v in of.items()}

        def look(now, voice):
            if which == "T-465":
                return (within(o_off, now - 2 * S, now) > 0, math.log1p(within(o_off, now - 60 * S, now - 2 * S)),
                        math.log1p(within(w_off, now - 60 * S, now)))
            me = of.get(voice, [])
            return (within(w_on, now - S, now) > 0, within(w_off, now - 2 * S, now) > 0,
                    math.log1p(within(w_on, now - 60 * S, now - S)),
                    math.log1p(within(o_on, now - 60 * S, now) - within(me, now - 60 * S, now)),
                    within(o_on, now - S, now) > within(me, now - S, now))
        quiet = list(silences(rows, bad, which))
        for e, long, hit, voice in quiet:
            if hit:
                risk = [(e, voice)] + [(a, v) for a, b, _, v in quiet if b >= long and v == voice and a != e]
                out.append(np.array([look(a + long, v) for a, v in risk], float))
                days.append(date[t])
                whales.append(ids.most_common(1)[0][0])
    return out, np.array(days), np.array(whales)


class Fit:
    """Penalised partial likelihood on flat arrays; `seen` holds the row that started in each set."""

    def __init__(self, sets, lam=1.0):
        self.X, self.lam = np.concatenate(sets), lam
        self.first = np.cumsum([0] + [len(s) for s in sets[:-1]])
        self.set = np.repeat(np.arange(len(sets)), [len(s) for s in sets])

    def chance(self, b, shift=0.0):
        e = self.X @ b + shift
        e = np.exp(e - np.maximum.reduceat(e, self.first)[self.set])
        return e / np.add.reduceat(e, self.first)[self.set]

    def solve(self, seen, keep=None, b=None, fixed=False):
        p = self.X.shape[1]
        b = np.zeros(p) if b is None else b.copy()
        keep = np.ones(len(self.first), bool) if keep is None else keep
        if not keep.all():
            on = keep[self.set]
            size = np.bincount(self.set[on], minlength=len(keep))[keep]
            X, first, rep = self.X[on], np.r_[0, np.cumsum(size)[:-1]], np.repeat(np.arange(len(size)), size)
        else:
            X, first, rep = self.X, self.first, self.set
        goal = self.X[seen][keep].sum(0)
        for _ in range(60):
            q = np.exp(X @ b)
            q /= np.add.reduceat(q, first)[rep]
            Q = X * q[:, None]
            m = np.add.reduceat(Q, first)
            g, H = goal - m.sum(0) - self.lam * b, X.T @ Q - m.T @ m + self.lam * np.eye(p)
            if fixed:
                g, H = g[1:], H[1:, 1:]
            step = np.linalg.solve(H, g)
            b[1 if fixed else 0:] += step
            if np.abs(step).max() < 1e-8:
                return b
        raise RuntimeError("no convergence")


def deleted(F, seen, groups, b):
    v = np.array([F.solve(seen, groups != g, b)[0] for g in np.unique(groups)])
    return math.sqrt((len(v) - 1) / len(v) * ((v - v.mean()) ** 2).sum())


_W = {}


def study(job):
    kind, k = job
    F, b0, groups, days, whales, tau = (_W[x] for x in ("F", "b0", "groups", "days", "whales", "tau"))
    rng = np.random.default_rng([99, kind, k])
    names, at = np.unique(groups[kind], return_inverse=True)
    p = F.chance(b0, rng.normal(0, tau, len(names))[at][F.set] * F.X[:, 0])
    run = np.cumsum(p)
    base = np.r_[0, run][F.first]
    last = np.r_[F.first[1:], len(p)] - 1
    seen = np.clip(np.searchsorted(run, base + rng.random(len(base)) * (run[last] - base), "right"), F.first, last)
    b = F.solve(seen, b=b0)
    return b[0], deleted(F, seen, days, b), deleted(F, seen, whales, b)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("root", type=Path)
    ap.add_argument("result", choices=("T-465", "T-548"))
    ap.add_argument("--tau", type=float)
    ap.add_argument("--days", action="store_true", help="also fit each date alone and without it")
    ap.add_argument("--studies", type=int, default=1000)
    ap.add_argument("--procs", type=int, default=6)
    a = ap.parse_args()
    sets, days, whales = cases(a.root, a.result)
    F = Fit(sets)
    seen = F.first
    b = F.solve(seen)
    d, sd, sw = b[0], deleted(F, seen, days, b), deleted(F, seen, whales, b)
    nd, nw = len(set(days)), len(set(whales))
    print(f"{a.result}: {len(sets)} starts, {nd} dates, {nw} wearers, hazard ratio {math.exp(d):.4f}, coefficient {d:.6f}")
    for name, se, q in (("dates, 1.96", sd, 1.96), ("dates, t", sd, T975[nd - 1]),
                        ("wearers, 1.96", sw, 1.96), ("wearers, t", sw, T975[nw - 1])):
        print(f"  {name:14s} SE {se:.4f}  {math.exp(d - q * se):.4f} to {math.exp(d + q * se):.4f}")
    if a.days:
        size = {g: int((days == g).sum()) for g in set(days)}
        gone = {g: F.solve(seen, days != g, b)[0] for g in size}
        mid = sum(gone.values()) / nd
        total = sum((v - mid) ** 2 for v in gone.values())
        for g in sorted(size, key=lambda g: (-size[g], g)):
            k = np.flatnonzero(days == g)
            one = Fit([sets[i] for i in k])
            print(f"  {g}: {size[g]:3d} starts, {int(sum(sets[i][0][0] for i in k)):3d} with the cue, alone "
                  f"{math.exp(one.solve(one.first)[0]):.2f}, without it {math.exp(gone[g]):.2f}, "
                  f"share of the squared error {100 * (gone[g] - mid) ** 2 / total:.0f}%")
    if a.tau is None:
        return
    sign = 1 if d > 0 else -1
    _W.update(F=F, b0=F.solve(seen, b=np.r_[0.0, b[1:]], fixed=True), groups=(days, whales), days=days, whales=whales, tau=a.tau)
    with mp.get_context("fork").Pool(a.procs) as pool:
        for kind, name in enumerate(("dates differ", "wearers differ")):
            r = np.array(pool.map(study, [(kind, k) for k in range(a.studies)], 10))
            z = [sign * r[:, 0] / r[:, k] for k in (1, 2)]
            print(f"no effect, {name}, spread {a.tau}: published rule wrong in {100 * (z[0] > 1.96).mean():.2f}%, "
                  f"dates t {100 * (z[0] > T975[nd - 1]).mean():.2f}%, wearers t {100 * (z[1] > T975[nw - 1]).mean():.2f}%; "
                  f"calibrated p by date {(z[0] >= sign * d / sd).mean():.4f}, by wearer {(z[1] >= sign * d / sw).mean():.4f}")


if __name__ == "__main__":
    main()
